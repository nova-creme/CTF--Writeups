---
title: "Web recon challenge"
ctf: "MCTF 2026"
date: 2026-11-22
category: web (recon)
difficulty: —
flag_format: "MCTF26{...}"
---

# Web recon challenge

## Summary

Web recon challenge at `http://10.240.16.234/`.

## Solution

### Step 1: Attempt access

```bash
curl -v http://10.240.16.234/
```

Result: `< HTTP/1.1 403 Forbidden`, `< x-deny-reason: private_dest_ip`.

### Step 2: Status

The sandbox's egress proxy rejects private destinations outright — the page's HTML/response
(or a screenshot) is needed to continue.

## Flag

```
MCTF26{...}
```
