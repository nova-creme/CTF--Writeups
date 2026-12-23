# CHAINED WORDLE — BSides Algiers 2026

**Category:** reverse
**Points:** 498
**Flag:** `shellmates{3x3cut3_th3n_d3crypt}`

---

## Poking at the binary

A stripped x86-64 ELF that plays a terminal wordle-style game: three parts, 7/4/7 characters, `[a-z0-9]` only, one guess each, no per-letter feedback. A wrong guess ends the game immediately — so there's no information leak from the game loop itself.

`objdump -d` on the interesting-looking sections (`.chk1`, `.chk2`, `.chk3`, `.fin`) came back as garbage, not valid instructions. So those are encrypted/packed blobs, not code — the first thing to find was the thing that un-packs them.

## Finding the loader and the first wrong decrypt

Found `main` calling a small loader at `0x400cd0` with `(start, end, seed)` for each section. It `mprotect`s the region RWX, runs some per-byte transform, `mprotect`s back to RX, and calls into it. The seed for `.chk1` is a hardcoded constant (`0xb10c5eed`), so that section is statically decryptable.

My first guess at the transform was "probably just XOR with a rolling keystream" — I wrote a quick ad hoc script (`dec.py`) that XORed with a plain xorshift32 output. The result wasn't anything readable — no `CHNK` marker, no ASCII. So the transform had to be doing more than a bare XOR. Going back to the disassembly more carefully, the actual per-byte op is:

```text
s ^= s << 13; s ^= s >> 17; s ^= s << 5      # xorshift32, advanced once per byte
out[i] = (ror8(in[i], 3) - i) ^ (s & 0xff)
```

i.e. rotate right by 3, subtract the byte index, then XOR with the keystream byte. Order matters — I had the rotate/subtract and the XOR in the wrong order at first, which is exactly why my quick script produced noise. Fixing the order gave a clean `CHNK` header immediately.

## The chaining mechanic

Each decrypted stage is identical code: read a guess of the right length, MD5 it, `memcmp` against a stored 16-byte digest, and — critically — call the loader on the next section using the first 4 bytes of the stored digest as the seed. Since that stored digest is the same value regardless of whether your guess was right, the whole chain of `.chk1` → `.chk2` → `.chk3` → `.fin` decrypts statically, without ever knowing a correct answer. That was the "aha" — you don't need to solve the wordle to read the rest of the binary; the encryption chain is keyed off data that's already sitting in the file.

## Cracking three MD5 preimages

This is where it turned into "pick the right wordlist strategy per length":

- The 4-char part: `36^4` is only ~1.7M, straightforward full brute force. Got `th3n` almost instantly.
- The two 7-char parts: `36^7` is ~78 billion — not happening in reasonable time as a blind brute force. The game's called "wordle," so I assumed real English words were involved, and the charset being `[a-z0-9]` with no obvious uppercase strongly hinted at leetspeak substitutions rather than literal dictionary words. Built a 7-letter English wordlist (`english_words` + `wordfreq`, to cover slang/common words the stock dictionary lacks), and for each word tried every combination of `a→4 e→3 i→1 l→1 o→0 s→5 t→7 b→8 g→9 z→2`. That found `3x3cut3` and `d3crypt` in about a second each.

## Verifying

Chaining the three stored digests gives the next seed each time, and the `.fin` section's own digest should match `md5("shellmates{3x3cut3_th3n_d3crypt}")`. It did. I also just ran the actual binary and typed in the three answers to double check — printed "All three parts correct!".

## Solve script

```python
#!/usr/bin/env python3
"""CHAINED WORDLE solver.  Usage: python3 solve.py ./chained_wordle

Needs (for the leetspeak wordlist): pip install english-words wordfreq
"""
import hashlib
import itertools
import string
import struct
import sys

M32 = 0xFFFFFFFF


def decrypt(data: bytes, seed: int) -> bytes:
    """Reimplementation of the loader at 0x400cd0 (xorshift32 keystream)."""
    s, out = seed, bytearray()
    for i, b in enumerate(data):
        s = (s ^ (s << 13)) & M32
        s ^= s >> 17
        s = (s ^ (s << 5)) & M32
        r = ((b >> 3) | (b << 5)) & 0xFF      # ror8(b, 3)
        out.append(((r - i) & 0xFF) ^ (s & 0xFF))
    return bytes(out)


def sections(elf: bytes):
    shoff, = struct.unpack_from("<Q", elf, 0x28)
    shentsize, shnum, shstrndx = struct.unpack_from("<HHH", elf, 0x3A)
    hdrs = [struct.unpack_from("<IIQQQQIIQQ", elf, shoff + i * shentsize) for i in range(shnum)]
    stroff = hdrs[shstrndx][4]
    res = {}
    for name, _t, _f, _a, off, size, *_ in hdrs:
        end = elf.index(b"\0", stroff + name)
        res[elf[stroff + name:end].decode()] = (off, size)
    return res


def find_chunk(blob: bytes):
    """Data block: b'CHNK' + len byte + 16-byte MD5."""
    i = blob.rindex(b"CHNK")
    return blob[i + 4], blob[i + 5:i + 21]


def crack(length: int, digest: bytes) -> str:
    alpha = string.ascii_lowercase + string.digits
    if length <= 5:
        for c in itertools.product(alpha, repeat=length):
            w = "".join(c)
            if hashlib.md5(w.encode()).digest() == digest:
                return w
    # leetspeak variants of English words
    from english_words import get_english_words_set
    from wordfreq import top_n_list
    leet = {"a": "a4", "e": "e3", "i": "i1", "l": "l1", "o": "o0",
            "s": "s5", "t": "t7", "b": "b8", "g": "g9", "z": "z2"}
    words = set(get_english_words_set(["web2", "gcide"], lower=True, alpha=True))
    words |= {w for w in top_n_list("en", 500000) if w.isalpha()}
    for w in (w for w in words if len(w) == length):
        for v in itertools.product(*(leet.get(c, c) for c in w)):
            s = "".join(v)
            if hashlib.md5(s.encode()).digest() == digest:
                return s
    raise SystemExit(f"no match for {digest.hex()}")


def main():
    elf = open(sys.argv[1], "rb").read()
    sec = sections(elf)
    seed = 0xB10C5EED                          # hardcoded in main (0x401006)
    parts = []
    for name in (".chk1", ".chk2", ".chk3"):
        off, size = sec[name]
        stage = decrypt(elf[off:off + size], seed)
        length, digest = find_chunk(stage)
        print(f"{name}: len={length} md5={digest.hex()}")
        parts.append(crack(length, digest))
        print(f"  -> {parts[-1]}")
        seed = struct.unpack("<I", digest[:4])[0]   # next stage's seed
    flag = "shellmates{%s}" % "_".join(parts)

    # sanity check against the final stage's digest
    off, size = sec[".fin"]
    _, final = find_chunk(decrypt(elf[off:off + size], seed))
    assert hashlib.md5(flag.encode()).digest() == final
    print(flag)


if __name__ == "__main__":
    main()

```

## Flag

```
shellmates{3x3cut3_th3n_d3crypt}
```
