# The Card
* **Platform/Event:** Mārtiņa-CTF 2026
* **Category:** Forensics / stego (pixelated sign in image)
* **Difficulty:** Hard
* **Flag:** `MCTF26{...}` (pending / too uncertain to submit)

## Objective
The Card — 1000 pts (pixelated sign in an image).

## Reconnaissance & Methodology
1. Confirmed the sign text was pixelated in GIMP with a flat 5×5 pixel block mosaic
   filter (found via column/row difference scans — every block is a uniform color).
2. Checked the obvious side channels first:
   - Alpha channel: fully opaque, nothing hidden there.
   - No appended data after the PNG's IEND chunk.
   - LSBs of R/G/B: don't decode to readable text.
3. Best-effort (lossy) reading of the board:
   ```
   MCTF26{ IS SO FUN TO PLAY CAN'T...I LOVE MCTF...AND
   THIS MCTF26(AN***) CL*S...IS THE KEY INPUT IF IN THE
   MCTF26 WEBSITE FOR FREE POINTS!!!
   ```
   — too uncertain in the middle (likely the actual flag content) to submit.

## Solution & Exploitation
* Tried a Depix-style calibration: render the known word `MCTF26` in DejaVu Sans Bold /
  Liberation Sans Bold / FreeSans Bold at a range of sizes, pixelate the same way, and
  pattern-match against the target block colors. None reproduced the target convincingly,
  so the exact font is still unidentified.

## Status
* In progress / not yet solved — blocked on a less-compressed source image, or the exact
  font used, to run a real Depix pass instead of a guess.
