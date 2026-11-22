---
title: "The Card"
ctf: "MCTF 2026"
date: 2026-11-22
category: forensics / stego (pixelated sign in image)
difficulty: hard
points: 1000
flag_format: "MCTF26{...}"
---

# The Card

## Summary

The Card — 1000 pts (pixelated sign in an image).

## Solution

### Step 1: Locate the hidden sign

The sign text was pixelated in GIMP with a flat 5×5 pixel block mosaic filter (found via
column/row difference scans — every block is a uniform color).

### Step 2: Check side channels

- Alpha channel: fully opaque, nothing hidden there.
- No appended data after the PNG's IEND chunk.
- LSBs of R/G/B: don't decode to readable text.

### Step 3: Best-effort read

Lossy reading of the board gave:

```
MCTF26{ IS SO FUN TO PLAY CAN'T...I LOVE MCTF...AND
THIS MCTF26(AN***) CL*S...IS THE KEY INPUT IF IN THE
MCTF26 WEBSITE FOR FREE POINTS!!!
```

Too uncertain in the middle (likely the actual flag content) to submit.

### Step 4: Depix-style calibration

Render the known word `MCTF26` in DejaVu Sans Bold / Liberation Sans Bold / FreeSans Bold
at a range of sizes, pixelate the same way, and pattern-match against the target block
colors. None reproduced the target convincingly, so the exact font is still unidentified.

## Flag

```
MCTF26{...}
```
