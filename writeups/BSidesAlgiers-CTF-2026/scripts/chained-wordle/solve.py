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
