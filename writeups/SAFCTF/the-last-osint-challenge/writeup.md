# SAFCTF — The Last OSINT Challenge

- **Category:** OSINT / data parsing
- **Source:** reconstructed from `Documents/CTF-SOLNS.odt` (original solve notes)
- **Flag:** `Final flag value not recorded (`safctf{test_flag_12345}` was only a formatting test)`

Another rebuild from `Documents/CTF-SOLNS.odt`. The goal here was to correlate maritime logs, isolate a geographic anomaly, and secure the final flag. The honest part, and the reason the "Flag" line above looks like that: I never preserved the real flag value. `safctf{test_flag_12345}` was only something I used to check the API submission formatting — it is not the answer — and I'm not presenting it as one.

## How I worked through it

I parsed `voyages.json` alongside `tide-station.csv`, then cross-referenced vessel identifiers with the tide-gauge metadata and the pier notes. The join keys were the boring-looking stuff — vessel IDs, station IDs, the notes on the piers — and lining those up is what isolated the geographic anomaly the challenge was asking for. That got me to the answer; only the write-down of the final value is missing.

## Result

`Final flag value not recorded (`safctf{test_flag_12345}` was only a formatting test)`

## What I took from it

- Structured-log correlation usually comes down to mundane join keys: vessel IDs, station IDs, pier notes.
- A test flag used to check submission formatting is not the flag — don't let it slip into the writeup as the result.
- If I truly isolate the anomaly, I should paste the real value into the notes before closing the session.
