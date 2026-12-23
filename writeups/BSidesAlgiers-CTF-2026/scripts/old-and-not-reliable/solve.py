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
