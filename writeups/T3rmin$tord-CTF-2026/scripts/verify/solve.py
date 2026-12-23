#!/usr/bin/env python3
"""Decode the flag hidden in the t3rm26 'Verifier' binary."""
import sys

ENC_OFFSET = 0x3040  # enc at vaddr 0x404040; .data vaddr 0x404020 -> file offset 0x3020
ENC_LENGTH = 0x2E    # 46 bytes
KEY = b"m3r1d14n"    # key at vaddr 0x402008


def main() -> int:
    if len(sys.argv) != 2:
        print(f"usage: {sys.argv[0]} <path-to-verify>", file=sys.stderr)
        return 1

    with open(sys.argv[1], "rb") as f:
        data = f.read()

    enc = data[ENC_OFFSET:ENC_OFFSET + ENC_LENGTH]
    if len(enc) != ENC_LENGTH:
        print("error: binary is too short", file=sys.stderr)
        return 1

    flag = bytes(b ^ KEY[i % len(KEY)] for i, b in enumerate(enc))
    print(flag.decode())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
