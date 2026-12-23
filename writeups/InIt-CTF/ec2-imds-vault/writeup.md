# InIt CTF — EC2 IMDS Vault

Forensics, cloud IR / key derivation. The artifact was
`~/Downloads/incident_ec2.zip`, containing `INCIDENT.txt`, `agent/vault.py`,
`agent/vault.bin` and an `artifacts/` folder of logs. The setup: an unauthorised
cron script at `/opt/agent/vault.py` on a web-tier EC2 instance, with the vault
key not stored on disk — it was derived at runtime from the instance's own
identity.

The flag:

```
InIt{imds_k3y3d_s3cr3t_v4ult}
```

I read `vault.py` and found the key derivation:

```python
key = sha256(("s4lt_" + instance_id).encode())   # AES-256-CBC, IV prepended
plain = AES.new(key, MODE_CBC, iv).decrypt(ct)
plain = plain[:-plain[-1]]                       # PKCS#7
```

So I needed the instance ID. The script fetched it from IMDS at
`169.254.169.254`, and the offline cache file `instance-id.cache` was missing —
which felt deliberate. I found the value in the boot logs instead:
`artifacts/cloud-init-output.log` prints it at boot:

```
instance-id: i-0a1b2c3d4e5f67890
```

From there decryption was just wiring the ID into the same formula, using the
first 16 bytes of `vault.bin` as the IV:

```python
import hashlib
from Crypto.Cipher import AES
iid = 'i-0a1b2c3d4e5f67890'
key = hashlib.sha256(('s4lt_' + iid).encode()).digest()
blob = open('vault.bin','rb').read()
pt = AES.new(key, AES.MODE_CBC, blob[:16]).decrypt(blob[16:])
pt = pt[:-pt[-1]]
# {"config_version": 2, "collected_region": "ap-south-1",
#  "operator_note": "InIt{imds_k3y3d_s3cr3t_v4ult}"}
```

The syslog and crontab lines tied the whole thing together:

```
02:14:07  SSH login from 203.0.113.44 (publickey, ubuntu)
02:15:51  sudo mkdir -p /opt/agent
02:16:03  vault loaded (version 2); cron */5 * * * * runs vault.py
```

## What I took from it

- A key "derived from instance identity" is only as secret as the logs that
  print that identity — cloud-init output is an IR goldmine.
- When the offline cache is missing, go looking at boot logs for the metadata
  that would've been in it.
- Corroborating syslog and crontab entries makes the timeline convincing, not
  just the decryption.
