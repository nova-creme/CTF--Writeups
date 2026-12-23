# LastMission — BSides Algiers 2026

**Category:** reverse / Ghidra / UPX
**Points:** 247
**Flag:** `shellmates{th3_l4st_fr4m3_n3v3r_l13s}`

---

## The trail

One last job, Rockey. The crew made the ferry. Find the flag in the dockside photo. On an x86-64 Linux desktop, make the AppImage executable and launch it with `--appimage-extract`. Inside, the technician packed `usr/bin/LastMission` with stock UPX and kept the function names.

I extracted the AppImage (`./app --appimage-extract`) and got a `squashfs-root/` tree with a UPX-packed ELF, plus a mystery file `usr/bin/evidence.enc` sitting next to it — that second file turned out to matter more than the binary itself.

### Unpacking

No `upx` binary in the sandbox, so my first move was grabbing a prebuilt release straight from GitHub:

```bash
curl -sSfL -o upx.tar.xz https://github.com/upx/upx/releases/download/v5.0.2/upx-5.0.2-amd64_linux.tar.xz
tar -xf upx.tar.xz
./upx-5.0.2-amd64_linux/upx -d -o lm.bin squashfs-root/usr/bin/LastMission
```

That worked immediately — the challenge description wasn't lying about "kept the function names": `nm -C lm.bin` came back with readable symbols like `check_recovery_order` and `decrypt_frame` instead of a wall of `sub_1234`.

### Reading the logic

Disassembling just those two functions (`objdump -d --start-address=... --stop-address=...`) showed:

- `check_recovery_order` walks a small byte array (`recovery_tape`) as a linked list starting at node index 4 — each node is `(unused, action_byte, next_index)`, terminated by `0xFF`. The "action byte" values map to in-game inputs: camera buttons 1/2/3, light switch, rewind.
- `decrypt_frame` SHA-256-hashes the sequence of action bytes recovered from that walk, takes the first 16 bytes as an AES-128-GCM key, and expects a file starting with magic `D4F1`, then a 12-byte nonce, a 16-byte tag, and the ciphertext — which matches `evidence.enc` byte-for-byte.

So, same pattern as TheEscape: no need to actually launch the GUI and click through a sequence of buttons when the "correct sequence" and the "thing it unlocks" are both just sitting in the binary as data.

```python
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

```

That produced the reconstructed input sequence `2 R 3 L R 1` (then the "take photo" action), and the GCM tag verified on `evidence.enc`, which decrypted to an actual 1280×744 PNG of the ferry dock — with the flag written across the bottom of the photo in the caption area:

```
shellmates{th3_l4st_fr4m3_n3v3r_l13s}
```

(Note it's `l13s` — lowercase L, then the digit one.)

## Flag

```
shellmates{th3_l4st_fr4m3_n3v3r_l13s}
```
