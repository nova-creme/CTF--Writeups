# SAFCTF — WINTER PAVILION — ICE FESTIVAL

- **Category:** Active Directory / Group Policy
- **Source:** reconstructed from `Documents/CTF-SOLNS.odt` (original solve notes)
- **Flag:** `safctf{8a97f3881e4828d37406ed0953ff9573}`

Rebuilt from `Documents/CTF-SOLNS.odt`. This was an Active Directory Group Policy challenge — the idea was to follow a chain of GPOs and permissions until I reached the privileged resource holding the flag.

## Following the policy chain

I started with an initial foothold and enumerated the domain Group Policy objects. The thing I had to avoid was stopping at the first GPO I could touch; the first writable/interesting policy was an entry point, not the goal. I picked out the one that was actually useful and then followed its linked policies through successive privileged configurations, step by step, until the chain landed on the final resource. The flag was there to read.

## Result

`safctf{8a97f3881e4828d37406ed0953ff9573}`

## What I took from it

- GPO-chain challenges reward following links and delegated permissions one hop at a time.
- The first writable policy is the entry point, not the finish line — keep tracing the links.
- Enumerate all the GPOs before committing to one; the interesting one isn't necessarily the first accessible one.
