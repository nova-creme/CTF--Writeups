# InIt CTF — Secure Notes (Android)

Forensics, mobile app data. The artifact was
`~/Downloads/securenotes_data.tar.gz`. Scenario: a "Secure Notes" app locked on
the device, with its data folder pulled cleanly. Goal: recover the hidden note.

The flag:

```
InIt{s3cur3_n0t3s_n0t_s0_s3cur3}
```

I unpacked the tar and went digging in the app's data:

```bash
tar xzf securenotes_data.tar.gz
# com.larkfield.securenotes/{shared_prefs,databases,files,cache} + logcat.txt
sqlite3 com.larkfield.securenotes/databases/notes.db "SELECT * FROM notes;"
```

Note #4 was called "Recovery Code" and had `is_locked=1` with a garbled body —
so at first glance it looked like the protected one. But the body bytes started
with the gzip magic `1F 8B`. That was the tell: the app "locks" notes by storing
the content as a gzip blob right in the TEXT field. No encryption, no key
anywhere on the device.

```python
import sqlite3, gzip
con = sqlite3.connect('notes.db')
blob = con.execute("SELECT body FROM notes WHERE _id=4").fetchone()[0]
print(gzip.decompress(blob).decode())
# InIt{s3cur3_n0t3s_n0t_s0_s3cur3}
```

The other interesting-looking bits were decoys: the `shared_prefs`
`last_backup_token` (base64 → `larkfield-session-not-the-flag`), note #3's Wi-Fi
password (`welcome2larkfield`), note #5's gym locker combo, and a 256-byte
`cache/image_cache.tmp` that was just random bytes with no magic.

I never even had to touch the device. The whole biometric/PIN "lock" was a gzip
header away from being bypassed.

## What I took from it

- When a "locked" field is garbled, check the first bytes for a magic header
  before assuming encryption — `1F 8B` gave this one away instantly.
- Note the decoys (`last_backup_token`, Wi-Fi password, gym combo) so you don't
  mistake a plausible-looking string for the flag.
- Pulled app data is often enough on its own; the device and its PIN were
  irrelevant here.
