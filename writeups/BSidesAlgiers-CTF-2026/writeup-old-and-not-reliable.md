# OLD AND NOT RELIABLE — BSides Algiers 2026

**Category:** forensics / pwn
**Points:** 500
**Flag:** `shellmates{m3mfd_3x3c_th3_l4st_f4ult_n3v3r_r4n}`

---

## The scene

This one had the most twists — the "obvious" exploit path is a deliberate dead end, and the real payload is hidden somewhere I didn't expect to look.

`old-not-reliable.tar.xz` unpacks to a full container rootfs for an image-ingest box (`media ingest // img-worker-04`). The relevant pieces:

- `/opt/imgsvc/bin/thumbnail-worker` — small stripped x86-64 ELF, parses a custom ARIM ("libarray") image format.
- `/etc/thumbnail-worker/worker.conf` — `allow_comments=true # legacy: CMT chunks assumed short.`
- `/opt/imgsvc/share/README.libarray` — `NOTE(2023): comment (CMT) chunks are assumed short; do not send >64B notes. TODO: ... add canary + bounds check.` (never done).
- `/var/log/thumbnail-worker.log` — processed `incident.arim`, logged a 288-byte CMT chunk, then worker crashed (SIGSEGV), core dumped to `/var/crash`.
- `/var/crash/thumbnail-worker.core` and `/var/spool/thumbnail-worker/incoming/incident.arim` — the smoking guns.

Reading the README and config practically hands you the bug before you even open a disassembler, which made me suspicious there was more going on than just "overflow a buffer, get a flag" — that's rarely the whole story in a 500-point challenge.

## The parser and the actual overflow

Reversing `parse_chunks` (`0x4012ed`): the ARIM header has a `chunk_count` and an `xor_key`, then chunks of `name[4] + len(u32) + data`. Each chunk's data is decoded with a tiny per-chunk keystream (`k = (i*31) ^ xor_key`, then `k = 13k+0x5b` each byte). Three recognized chunk names: `PAL` (palette), `PIX` (pixel data, just hashed/printed), and `CMT` (comment) — and the comment handler does:

```c
char buf[...];                                  // small fixed stack buffer
memcpy(buf, decoded_chunk_data, chunk_len);      // chunk_len only bounded by the *file*
printf("[libarray] comment: %.24s\n", buf);
```

`chunk_len` is never checked against `sizeof(buf)` — exactly the bug the README warned about. A `CMT` chunk bigger than ~64 bytes smashes the stack.

## Decoding incident.arim and chasing the ROP chain (the dead end)

Running the chunk-decode loop on `incident.arim` gives three chunks: `PAL` (96B), `PIX` (24416B), `CMT` (288B). The CMT payload is `"legacy export note\0"` + 101 bytes of `'A'` padding + a ROP chain built from `pop reg; ret` gadgets already present in the binary (`0x4011b6`–`0x4011c4`):

```text
pop rdi;ret -> 0x13370000   ; addr
pop rsi;ret -> 0x2000       ; length
pop rdx;ret -> 0x7          ; PROT_READ|WRITE|EXEC
pop rcx;ret -> 0x32         ; MAP_FIXED|MAP_PRIVATE|MAP_ANONYMOUS
pop r8;ret  -> -1           ; fd
pop r9;ret  -> 0            ; offset
call mmap@plt               ; map a fixed RWX page at 0x13370000

pop rdi;ret -> 0x13370000   ; dest
pop rsi;ret -> 0x434080     ; src
pop rdx;ret -> 0x400        ; 1024 bytes
call memcpy@plt
-> 0x13370000                ; "return" straight into the mapped page
```

This looked like the whole exploit: map a RWX page at a cute address, copy shellcode into it, jump there. I spent a while assuming this was the path to the flag and tried to figure out what shellcode would be sitting at `0x434080` — except that address, `0x404080 + 0x30000`, is way past the end of the worker's actual read buffer (only 24,836 bytes of `incident.arim` were ever read into a 262144-byte buffer starting at `0x404080`). That region is untouched BSS — all zero.

I confirmed this straight from the core dump: the mapped page at `0x13370000` in `thumbnail-worker.core` (`LOAD 0x0444d8 -> 0x13370000`, size `0x2000`, flags `RWE`) is entirely zero bytes. Executing all-zero memory decodes as a long run of `add BYTE PTR [rax],al` — effectively a two-byte-per-step NOP sled — until the CPU walks off the end of the mapped page and faults. That's precisely the logged crash: `segfault at 13372000 ip 0000000013372000`, and `0x13372000 == 0x13370000 + 0x2000` is exactly one byte past the mapping. So the ROP chain is real, the primitive (map RWX + copy + jump) is real, but whoever built this exploit miscalculated the source offset — it crashes instead of achieving anything. A genuine dead end, not a mistake on my part — the challenge's own title is the hint ("old and not reliable": both the legacy parser and this half-baked exploit for it).

## Where the real payload was hiding

Having ruled out the ROP chain as the route to the flag, I went back to the other two chunks. `PAL` decodes to a trivial `00 01 02 ... 1f` ramp — a decoy, no real palette data. `PIX` — supposedly "24416 bytes of 80×64 pixel data" (which doesn't even match `80*64` bytes) — starts with `55 48 89 e5`, i.e. `push rbp; mov rbp, rsp`. That's not pixel data, that's x86-64 machine code disguised as an image chunk.

Disassembling the whole thing: a hand-rolled AES-128 key-schedule + CTR decryptor built entirely out of AES-NI instructions (`aeskeygenassist`, `aesenc`, `aesenclast` — no libc calls for the crypto itself). It:

- loads a 16-byte key and 8-byte nonce from fixed offsets within itself, expands the AES-128 schedule;
- reads a 3-byte little-endian length, AES-CTR-decrypts that many bytes in place right after itself in the same chunk;
- calls `memfd_create("arim", 0)` — an anonymous, fileless fd;
- `write()`s the decrypted bytes into that memfd;
- calls `execveat(fd, "", NULL, NULL, AT_EMPTY_PATH)` — executes the decrypted payload straight from memory. Falls back to `exit(127)` on failure.

So the actual exploit chain has nothing to do with the broken ROP primitive — the "pixel data" chunk is itself a self-decrypting, fileless-execution dropper.

## Decrypting and running the second stage

Key, nonce, and a 3-byte length sit at fixed offsets from the start of the `PIX` chunk (`+0x3e0`, `+0x3f0`, `+0x400`; ciphertext at `+0x404`). AES-128-CTR with that key/nonce decrypts cleanly to a valid ELF (`\x7fELF`) — UPX-packed, statically linked.

`strings` on it (UPX's own stub isn't compressed) turns up:

```text
libarray vault // password:
wrong password
access granted // artifact written to %s
unp4ck_th3_c0r3        <- sitting right there in the clear
ARV1-IV!
```

I ran the recovered binary in its own fresh, empty, isolated directory (never run an unknown extracted binary from inside the directory you extracted it into) and fed it that password:

```console
$ echo unp4ck_th3_c0r3 | ./decrypted_payload.bin
libarray vault // password: access granted // artifact written to /tmp/.arv_<random>.jpg
```

It writes a JPEG — a meme image with the flag baked in as the caption text. tesseract OCR choked on the stylized meme font and produced nothing usable, so I just looked at the image directly to read it off:

```text
shellmates{m3mfd_3x3c_th3_l4st_f4ult_n3v3r_r4n}
```

## Chain summary

- Unbounded `memcpy` in the `CMT` chunk handler — the vulnerability the README/config both describe and nobody ever fixed.
- A ROP chain (mmap RWX page + memcpy + jump) that looks like the whole exploit, but copies from a miscalculated, zero-filled offset and crashes — a red herring confirmed directly from the core dump.
- The real payload is the `PIX` ("pixel") chunk: genuine x86-64 shellcode doing a hand-rolled AES-CTR decrypt, then `memfd_create` + `execveat` to run a second ELF entirely fileless.
- That second ELF is a UPX-packed, password-gated vault; the password is sitting in plaintext in its own strings, and running it drops the flag as an image caption.

## Solve script

```python
#!/usr/bin/env python3
"""OLD AND NOT RELIABLE solver.

Reconstructs the whole attack chain from the extracted filesystem image and
recovers the final artifact.

Usage:
    python3 solve.py <path-to-extracted-rootfs>

Produces:
    pix_shellcode.bin       - the "PIX" chunk (actually x86-64 shellcode)
    decrypted_payload.bin   - the UPX-packed ELF it AES-CTR-decrypts and execs
    artifact.jpg            - the file that ELF writes once given the right password

Run the decrypted ELF yourself (in an empty, isolated directory) to get the
final artifact:
    echo unp4ck_th3_c0r3 | ./decrypted_payload.bin
"""
import struct
import sys
from pathlib import Path

from Crypto.Cipher import AES

M32 = 0xFFFFFFFF


# ---------------------------------------------------------------------
# Stage 0: the xorshift-style keystream the worker's loader uses to
# decrypt each ARIM chunk's data region in place (see opt/imgsvc/bin/
# thumbnail-worker, loader at 0x400cd0 / parse_chunks at 0x4012ed).
# ---------------------------------------------------------------------
def chunk_keystream_decode(raw: bytes, i: int, header_key: int) -> bytes:
    k = (i * 31) ^ header_key
    out = bytearray(raw)
    for j in range(len(out)):
        out[j] ^= k & 0xFF
        k = (13 * k + 0x5B) & 0xFF
    return bytes(out)


def parse_arim(path: Path):
    d = path.read_bytes()
    assert d[:4] == b"ARIM"
    ver, width, height, count, key = struct.unpack_from("<HHHBB", d, 4)
    off = 12
    chunks = []
    for i in range(count):
        name = d[off:off + 4]
        (clen,) = struct.unpack_from("<I", d, off + 4)
        data_off = off + 8
        raw = d[data_off:data_off + clen]
        chunks.append((name, chunk_keystream_decode(raw, i, key)))
        off = data_off + clen
    return width, height, chunks


# ---------------------------------------------------------------------
# Stage 1: pull the AES-128-CTR blob out of the "PIX" chunk's shellcode
# and decrypt it. The loader (hand-rolled AES-NI) keeps everything at
# fixed offsets from its own base (the start of the PIX chunk):
#   key    @ base+0x3e0 (16 bytes)
#   nonce  @ base+0x3f0 (8 bytes, used as the first half of the CTR block)
#   length @ base+0x400 (3-byte little-endian)
#   ciphertext @ base+0x404
# ---------------------------------------------------------------------
def decrypt_embedded_elf(pix: bytes) -> bytes:
    key = pix[0x3e0:0x3e0 + 16]
    nonce = pix[0x3f0:0x3f0 + 8]
    length = pix[0x400] | (pix[0x401] << 8) | (pix[0x402] << 16)
    ct = pix[0x404:0x404 + length]

    cipher = AES.new(key, AES.MODE_ECB)
    pt = bytearray()
    blk = 0
    for off in range(0, length, 16):
        counter_block = nonce + blk.to_bytes(8, "big")
        ks = cipher.encrypt(counter_block)
        chunk = ct[off:off + 16]
        pt.extend(b ^ k for b, k in zip(chunk, ks))
        blk += 1
    return bytes(pt[:length])


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    incident = root / "var/spool/thumbnail-worker/incoming/incident.arim"
    width, height, chunks = parse_arim(incident)
    print(f"incident.arim: {width}x{height}, {len(chunks)} chunks")
    for name, data in chunks:
        print(f"  {name!r} len={len(data)}")

    pal, pix, cmt = (data for _, data in chunks)

    print("\nPIX chunk starts with", pix[:8].hex(), "-> not an image, it's code")
    print("(push rbp; mov rbp, rsp; push r13; push r12; push rbx ...)")
    Path("pix_shellcode.bin").write_bytes(pix)

    elf = decrypt_embedded_elf(pix)
    assert elf[:4] == b"\x7fELF"
    Path("decrypted_payload.bin").write_bytes(elf)
    Path("decrypted_payload.bin").chmod(0o755)
    print(f"\nDecrypted embedded ELF ({len(elf)} bytes) -> decrypted_payload.bin")
    print("It's UPX-packed and prompts: 'libarray vault // password: '")
    print("The password sits in cleartext in the UPX stub's own strings:")
    print("  unp4ck_th3_c0r3")
    print("\nRun it yourself, in its own empty directory, to get the artifact:")
    print("  mkdir -p /tmp/run_payload && cp decrypted_payload.bin /tmp/run_payload/")
    print("  cd /tmp/run_payload && echo unp4ck_th3_c0r3 | ./decrypted_payload.bin")
    print("It writes a JPEG to /tmp/.arv_<random>.jpg containing the flag:")
    print("  shellmates{m3mfd_3x3c_th3_l4st_f4ult_n3v3r_r4n}")


if __name__ == "__main__":
    main()

```

## Flag

```
shellmates{m3mfd_3x3c_th3_l4st_f4ult_n3v3r_r4n}
```
