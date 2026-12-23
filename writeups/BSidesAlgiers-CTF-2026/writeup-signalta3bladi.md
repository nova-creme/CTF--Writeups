# SignalTa3Bladi — BSides Algiers 2026

**Category:** forensics / crypto
**Points:** 488
**Flag:** `shellmates{w4sl4_s34l3d_bu7_n07_s3cr37}`

---

## The trail

Some top-notch CTF participants managed to swipe t4k1's phone, and now they're coming for his flag. Good thing he's on Signal. Well... Signal ta3 bladi 🇩🇿. Prove him wrong.

This one was a full Android filesystem dump plus a screenshot, and it took several real wrong turns before the actual vulnerability came into focus.

First pass: just look around. The dump had a homegrown Signal clone ("Wasla" — `dz.wasla.messenger`) with:

- `shared_prefs/wasla_identity.xml` → a `vault_seed` field (64 hex chars — a 32-byte key sitting in cleartext on disk).
- `databases/wasla.db` → `contacts`, `conversations`, `messages` tables, each message row carrying a 12-byte nonce and an encrypted body.

Having `vault_seed` directly on disk looked like the whole game — "steal the phone, get the key, done" — except nothing in the app's Java/Kotlin code (`WaslaStoreModule`, decompiled with androguard) referenced AES or ChaCha directly. That's because the app is React Native: all the actual crypto lives inside `assets/index.android.bundle`, which turned out to be Hermes bytecode, not plain JS. `strings` on it mostly produced garbage (Hermes packs its string table without clean separators, so neighboring strings run together), but a few legible fragments stood out: `xchacha20poly1305`, `HKDF`, and critically a literal string `wasla::vault::v3::dz` — a domain separation tag, suggesting HKDF was involved and that the vault's actual decryption key is derived, not just the raw stored seed.

### Getting a Hermes decompiler

No jadx/apktool preinstalled, and the bundle's version header read 98 — a fairly recent Hermes bytecode version, so support wasn't a given. `pip install hbctool` worked for parsing but its decompiler is old. `pip install hermes-dec` turned out to be exactly the right tool and handled version 98 fine despite not being on its official support list: `hbc-decompiler index.android.bundle out.js` produced a large but very readable pseudo-JS dump.

### Finding the real KDF

Grepping that dump for `createVault`/`openVault` turned up the actual scheme:

```text
master_key = hkdf(sha256,
                   ikm  = hexToBytes(vault_seed),
                   salt = utf8Bytes("wasla::vault::v3::dz|" + LINK_CODE),
                   info = utf8Bytes("wasla-local-message-key"),
                   length = 32)
```

So the on-disk `vault_seed` alone is not enough — it's only half the key material. The other half is a `LINK_CODE`: a one-time "device link code" shown to the user exactly once at vault creation ("Wasla never stores it"), generated via `SecureRandom` (so not guessable/predictable — I checked the native `WaslaStoreModule.randomHex()` implementation specifically to rule out a weak-PRNG shortcut, and it's a proper `java.security.SecureRandom` call, dead end).

That meant the actual "vulnerability" wasn't in the crypto at all — it's that a human has to remember a 12-hex-character code, and humans leave traces. I grepped the whole filesystem dump for the link code's dash-grouped format (`[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}`); got a pile of false positives from GUID fragments in system XML files and nothing useful. Checked the Notes app database directly — plausible-looking entries ("demo token... sends it on Wasla, NOT sms") but nothing that was actually the code. Checked Chrome's saved screenshot (`Pictures/Screenshots/Screenshot_*.png`) — just the Wasla marketing landing page, not it either.

### The screenshot in the task switcher

The actual find was in Android's recent-tasks snapshots (`data/system_ce/0/snapshots/`) — the OS keeps a thumbnail of whatever an app's screen looked like the last time you left it, for the app-switcher UI. Cross-referencing `recent_tasks/*.xml` against `snapshots/*.jpg` by task ID showed task 11 was `dz.wasla.messenger/.InboxActivity`, and its snapshot was the vault-creation screen, link code and all, still sitting un-dismissed:

```text
DEVICE LINK CODE
2F46 DF90 5730
@t4k1 · vault v3
```

With that in hand, deriving the key and decrypting every row in `messages` was direct:

```python
#!/usr/bin/env python3
"""
Decrypt every message in Wasla's local vault from a filesystem dump.
Run from the folder that holds the extracted phone image (with ./data/...).
"""
import sqlite3
import xml.etree.ElementTree as ET
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305

IDENTITY = "data/user/0/dz.wasla.messenger/shared_prefs/wasla_identity.xml"
DB = "data/user/0/dz.wasla.messenger/databases/wasla.db"

# Recovered from the leftover "recent task" screenshot of Wasla's InboxActivity
# (data/system_ce/0/snapshots/11.jpg) -- the device link code, shown once at
# vault creation and otherwise "never stored".
LINK_CODE = "2F46DF905730"

vault_seed = next(
    el.text for el in ET.parse(IDENTITY).getroot() if el.get("name") == "vault_seed"
)

master_key = HKDF(
    algorithm=hashes.SHA256(),
    length=32,
    salt=f"wasla::vault::v3::dz|{LINK_CODE}".encode(),
    info=b"wasla-local-message-key",
).derive(bytes.fromhex(vault_seed))

aead = ChaCha20Poly1305(master_key)

con = sqlite3.connect(DB)
for conv, sender, sent_at, nonce, body in con.execute(
    "SELECT conversation_id, sender, sent_at, nonce, body FROM messages ORDER BY _id"
):
    # AAD binds each message to its conversation
    pt = aead.decrypt(nonce, body, conv.encode())
    print(f"[{conv}] {sender}: {pt.decode()}")

```

All 33 messages decrypted cleanly (GCM tags all verified — no trial and error needed once the key was right), and the flag was sitting in plain text in the `c_sleepwell` conversation, sent with an explicit "don't screenshot this" warning that aged poorly:

```
shellmates{w4sl4_s34l3d_bu7_n07_s3cr37}
```

## Flag

```
shellmates{w4sl4_s34l3d_bu7_n07_s3cr37}
```
