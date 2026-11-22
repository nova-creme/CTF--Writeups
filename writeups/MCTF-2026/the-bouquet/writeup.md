---
title: "The Bouquet"
ctf: "MCTF 2026"
date: 2026-11-22
category: crypto
difficulty: hard
points: 806
flag_format: "MCTF26{...}"
---

# The Bouquet

## Summary

The Bouquet — 806 pts (`martina-bouquet.bin`, 16 MiB). "Hidden... dark secret" flavor text.

## Solution

### Step 1: Inspect the volume header

```python
d = open('martina-bouquet.bin', 'rb').read()
print(bytes(b ^ 0x88 for b in d[:64]))
# b'salt of the bouquet\x00\x00...'
```

Rest of file measures entropy ≈ 7.99999 bits/byte (essentially random) and shows no
short-period repeating-XOR structure — consistent with real block-cipher encryption,
matching a TrueCrypt/VeraCrypt-style volume (random salt + encrypted header, with the
hidden-volume concept fitting the "hidden... dark secret" flavor text.

### Step 2: Attempt cryptsetup

```bash
apt-get install -y cryptsetup-bin
echo -n "MCTF26" | cryptsetup tcryptDump --veracrypt martina-bouquet.bin
```

Failed in this sandbox: "Required kernel crypto interface not available... algif_skcipher
kernel module" — the container has no kernel crypto API for cryptsetup to use.

### Step 3: Next steps

Implement the VeraCrypt KDF (PBKDF2) + AES-XTS header decrypt directly in Python instead of
relying on cryptsetup, try password `MCTF26` (and variants), and check for a hidden-volume
header later in the file.

## Flag

```
MCTF26{...}
```
