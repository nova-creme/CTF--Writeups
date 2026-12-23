# OSINT Chain Stage 1 — Trail of Outis (100 pts)

**Flag:** `safctf{trail_of_outis_a1}`

Stage 1 of the OSINT chain, worth 100 points. The way in was a portal audit log, and the trick was reading the anomalies near the end of it instead of the noise at the top.

## Starting from the audit log

I opened `portal-audit.log` and skimmed to the end, where a single address kept showing up:

```bash
cat portal-audit.log
# Spotted the anomalous entries near the end:
#   203.0.113.58  curl/8.4.0  password spray 40 attempts
#   203.0.113.58  user=svc-steward  "stale contractor credential"
#   203.0.113.58  POST /admin/motd  x_contact="outis-k"
#       msg="The hall went dark at midnight. ... -- outis-k"

curl -s http://54.72.82.22:8098/agora/u/outis-k
# → Bio: "ex-security at Ithaca Systems", pinned post matching incident timing

curl -s http://54.72.82.22:8098/agora/u/outis-k/links
```

That `x_contact="outis-k"` in the `/admin/motd` POST was the thread to pull. The Agora profile for `outis-k` checked out — the bio said "ex-security at Ithaca Systems" and the pinned post matched the incident timing — and the Links page had a "Site verification" card with the flag labeled directly on it. Stage 1 done.

## What I took from it

- Read the tail of a log as carefully as the head; the anomalous entries were near the end.
- An odd field like `x_contact` can be a username that unlocks the next site.
- Cross-check the profile (bio, pinned post) before assuming the handle is the right one.
