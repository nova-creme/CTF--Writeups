# SAFCTF — Three Encores

- **Category:** Crypto / API submission
- **Source:** reconstructed from `Documents/CTF-SOLNS.odt` (original solve notes)
- **Flag:** `safctf{dadb56ae-eede-422e-87cb-744462cdfda0} (intermediate item — rejected by scoreboard)`

From my `Documents/CTF-SOLNS.odt` notes. The task was to decrypt a collection receipt and get it to the right validation endpoint — and the memorable part of this one is that I submitted the flag to the *wrong* place first.

## The flag the scoreboard wouldn't take

I decrypted the receipt and got a UUID-formatted flag: `safctf{dadb56ae-eede-422e-87cb-744462cdfda0}`. Naturally I pasted it into the main scoreboard, and the scoreboard rejected it because, as it turned out, it was only an intermediate item. That was a genuinely annoying few minutes — the decryption was correct and the form still said no.

The fix was to stop treating the scoreboard as the finish line: I submitted the same receipt payload directly to the challenge API's validation endpoint, and that completed the objective. Same ciphertext, different door.

## Result

`safctf{dadb56ae-eede-422e-87cb-744462cdfda0} (intermediate item — rejected by scoreboard)`

## What I took from it

- The scoreboard and the challenge's validation endpoint are not the same thing.
- An "intermediate-looking" flag can still be the right ciphertext — just not for the main submission form.
- If a correct-looking decrypt gets rejected, check where you're submitting before you re-check the crypto.
