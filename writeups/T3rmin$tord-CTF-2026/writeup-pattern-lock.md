---
title: "Pattern Lock"
ctf: "T3rmin$tord CTF 2026"
date: 2026-12-04
category: forensics
difficulty: easy
points: 100
flag_format: "t3rm26{...}"
author: "novacreme"
---

# Pattern Lock

The phone extraction contains an Android `gesture.key`. Brute-forcing 4–9 dot permutations against its SHA-1 digest recovers the 7-dot lock pattern, and the SecureVault app reuses that same pattern as its password, so it opens the WinZip-AES `vault.zip`.

## Reading the extraction

```
data/system/gesture.key                       # 20-byte SHA-1 digest
data/system/locksettings.db                   # pattern lock settings
data/system/device_policies.xml               # active-password length="7"
.../com.securevault.app/shared_prefs/settings.xml
    unlock_mode    = reuse_device_pattern
    pattern_format = dots_1_to_9_row_major
    vault_file     = files/vault.zip
.../com.securevault.app/files/vault.zip       # WinZip AES ("AE" extra field)
```

`gesture.key` holds `60d775e8eeadcb505cc44c842d1fd765b8c4128d`. The policy length of 7 and `dots_1_to_9_row_major` constrain the search: 7 distinct dots out of 9, hashed as zero-based raw byte indices.

## Recovering the pattern

I enumerated the 7-dot permutations, SHA-1'd the zero-based byte sequence, and matched the digest:

```python
import hashlib, itertools

target = bytes.fromhex("60d775e8eeadcb505cc44c842d1fd765b8c4128d")

for seq in itertools.permutations(range(9), 7):
    if hashlib.sha1(bytes(seq)).digest() == target:
        # seq = (2, 4, 6, 7, 8, 5, 1)  -> dots are 1-indexed in the UI
        pattern = "".join(str(d + 1) for d in seq)
        print(pattern)
        break
```

This prints `3578962` — the lock-screen pattern, reused by SecureVault as the archive password.

## Unlocking the vault

```bash
7z x -p3578962 \
  phone_extract/sdcard/Android/data/com.securevault.app/files/vault.zip \
  -o/tmp/vault
cat /tmp/vault/flag.txt
```

The archive also contains a decoy `contacts_backup.vcf`; the flag is in `flag.txt`:

```text
t3rm26{p4tt3rn_l0ck5_4r3_ju5t_sh41_w1th_9_d0ts}
```

## What I took from it

- `device_policies.xml` told me the length was 7, which kept the search small.
- The vault reused the device pattern instead of generating its own secret — always check for key reuse.

## Flag

```text
t3rm26{p4tt3rn_l0ck5_4r3_ju5t_sh41_w1th_9_d0ts}
```
