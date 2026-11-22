# The Bouquet
* **Platform/Event:** Mārtiņa-CTF 2026
* **Category:** Crypto (VeraCrypt hidden volume)
* **Difficulty:** Hard
* **Flag:** `MCTF26{...}` (pending)

## Objective
The Bouquet — 806 pts (`martina-bouquet.bin`, 16 MiB). "Hidden... dark secret" flavor.

## Reconnaissance & Methodology
1. First 64 bytes, XORed with 0x88, decode to the label salt of the bouquet followed
   by zero padding (raw bytes from offset 0x13 on are literal 0x88 repeated):
   ```python
   d = open('martina-bouquet.bin', 'rb').read()
   print(bytes(b ^ 0x88 for b in d[:64]))
   # b'salt of the bouquet\x00\x00...'
   ```
2. Rest of file measures entropy ≈ 7.99999 bits/byte (essentially random) and shows no
   short-period repeating-XOR structure — consistent with real block-cipher encryption,
   matching a TrueCrypt/VeraCrypt-style volume (random salt + encrypted header, with the
   hidden volume concept fitting the "hidden... dark secret" flavor text).

## Solution & Exploitation
* Tried the direct route:
  ```bash
  apt-get install -y cryptsetup-bin
  echo -n "MCTF26" | cryptsetup tcryptDump --veracrypt martina-bouquet.bin
  ```
  Failed in this sandbox: "Required kernel crypto interface not available... algif_skcipher
  kernel module" — the container has no kernel crypto API for cryptsetup to use.
* Next step: implement the VeraCrypt KDF (PBKDF2) + AES-XTS header decrypt directly in
  Python instead of relying on cryptsetup, try password `MCTF26` (and variants), and check
  for a hidden-volume header later in the file.

## Status
* In progress / not yet solved.
