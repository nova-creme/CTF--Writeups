# Web recon challenge — http://10.240.16.234/
* **Platform/Event:** Mārtiņa-CTF 2026
* **Category:** Web (recon)
* **Difficulty:** —
* **Flag:** `MCTF26{...}` (pending / blocked)

## Objective
Web recon challenge at `http://10.240.16.234/` (private RFC1918 address).

## Reconnaissance & Methodology
1. Tried to reach it directly:
   ```bash
   curl -v http://10.240.16.234/
   ```
   Result: `< HTTP/1.1 403 Forbidden`, `< x-deny-reason: private_dest_ip`.
2. Conclusion: the sandbox's egress proxy rejects private destinations outright — the
   page HTML/response (or a screenshot) is needed to continue.

## Status
* In progress / blocked — need the page's HTML/response (or a screenshot) pasted in to
  continue.
