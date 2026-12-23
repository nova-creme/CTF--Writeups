#!/usr/bin/env python3
"""Run from the folder that holds squashfs-root (after --appimage-extract)."""
import hashlib
from Crypto.Cipher import AES

# recovery_tape from the unpacked binary: a linked list starting at node 4
tape = bytes.fromhex("0411ff130630072000120520013003 12ff".replace(" ", ""))
node, order = 4, []
while node != 0xFF:
    order.append(tape[2 * node + 1])
    node = tape[2 * node + 2]

names = {0x11: "1", 0x12: "2", 0x13: "3", 0x20: "R", 0x30: "L"}
print("keys:", " ".join(names[b] for b in order), "then T")

blob = open("squashfs-root/usr/bin/evidence.enc", "rb").read()
assert blob[:4] == b"D4F1"
key = hashlib.sha256(bytes(order)).digest()[:16]
cipher = AES.new(key, AES.MODE_GCM, nonce=blob[4:16])
frame = cipher.decrypt_and_verify(blob[32:], blob[16:32])
open("recovered_frame.png", "wb").write(frame)
print("wrote recovered_frame.png", len(frame), "bytes")
