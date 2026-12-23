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
