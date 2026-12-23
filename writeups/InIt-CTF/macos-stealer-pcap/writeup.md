# InIt CTF — macOS Infostealer PCAP

Forensics, network / exfil reconstruction. The artifact was
`~/Downloads/capture.zip` → `capture.pcap` (77 KB). The story: a "cracked" app
from an unofficial mirror dropped an infostealer on a MacBook (user `mreid`,
host MARCUS-MBP), beaconing to a host posing as iCloud. Everything was tunneled
over plaintext HTTP, which made my job easier.

The flag:

```
InIt{k3ych4in_crumbs_l34k3d_0v3r_pl41n_http}
```

First I pinned down the C2. DNS showed `update.icloud-sync.cc` resolving to
`185.199.111.153`, and there were 116 HTTP POSTs to `/api/collect`. The traffic
to `example.com` and `www.apple.com` was decoy noise.

Each POST body was a JSON chunk with an ID and a base64 part:

```json
{"id": 35, "part": "HpBYkpGUWBQvIB7vFgEWyC/OrACJeuaFZJbkpC5i477EzsHJ"}
```

I exported the objects and reassembled the parts by their `id` order, then
base64-decoded and unzipped the result:

```bash
tshark -r capture.pcap --export-objects http,httpobjs
python3 - # join parts by "id" order → base64 → ZIP
unzip exfil.bin
```

The `exfil/` folder told the whole story:

| Item | Contents |
|------|----------|
| `system_profiler.txt` | macOS 15.2 (24C101), MacBookPro18,3 / M1 Pro, serial `C02G8140Q6L7`, MARCUS-MBP, user `mreid` |
| `Library/Keychains/keychain_dump.txt` | GitHub `mreid`/`hunter2!`, ProtonMail `m.reid`/`Tr0ub4dour&3`, iCloud recovery phrase, backup-key, Wi-Fi |
| `TCC.db` | privacy permissions DB |
| `com.apple.finder.plist`, `Safari/browsing_data.json` | prefs + history |

The bit that actually scored was inside `keychain_dump.txt`: a generic-password
item named `backup-key` holding a base64 string. Decoding it gave the flag.

```
SW5JdHtrM3ljaDRpbl9jcnVtYnNfbDM0azNkXzB2M3JfcGw0MW5faHR0cH0=
→ InIt{k3ych4in_crumbs_l34k3d_0v3r_pl41n_http}
```

There's a nice bit of irony in it — the stealer harvested all those credentials
and then shipped the operators' own secret right alongside them over plaintext
HTTP. Nobody vetted the stash in transit.

## What I took from it

- Reassembling exfil by a monotonically increasing `id` field is usually all the
  protocol reversing you need.
- Check every dumped item, including the "generic password" entries — the
  flag was tucked into `backup-key`, not the headline credentials.
- As IR follow-up: rotate the GitHub, ProtonMail and iCloud creds, and hunt for
  `update.icloud-sync.cc` at the egress firewall.
