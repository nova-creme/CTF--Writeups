---
title: "SnipSnip"
ctf: "L3m0nCTF"
date: 2026-11-29
category: forensics
difficulty: medium
points: 500
flag_format: "L3m0n{...}"
author: "novacreme"
---

# SnipSnip

## What was left in the PNG

`snip_original.png` is a screenshot that was cropped twice. The editor overwrote data in place instead of truncating the file — an aCropalypse-style mistake — so after the valid image ends there are leftover deflate remnants of the pre-crop images. That's where I went looking.

## Finding the old image ends

I searched the raw bytes for `IEND`:

```bash
python3 -c "import re; d=open('snip_original.png','rb').read(); print([m.start() for m in re.finditer(b'IEND', d)])"
# [135789, 861870, 2074572]
```

The first `IEND` at `135789` closes the valid PNG. The two later ones are leftover bytes from earlier revisions of the screenshot.

## Unzipping the leftovers

The chunks after the first `IEND` belong to superseded revisions. I recovered the chunk boundaries of the two leftovers and reinterpreted each one as a deflate stream, taking care to align the bit offset to the stream start — that alignment was the fiddly bit.

## Stitching the shards

Decoding the two leftover streams gave me the pre-crop images. Each revision had an active shard, and they read:

- Revision / active shard A: `L3m0n{31342dd6b4e3ebab`
- Revision / active shard B: `5e4ef4f436884823}`

Joining the two shards gives the full flag body.

## Assembling and verifying

I concatenated the two fragments — flag prefix + flag body + closing brace — and confirmed the assembled key-code against the ticket-booth binary.

## The flag

```
L3m0n{31342dd6b4e3ebab5e4ef4f436884823}
```

## What I took from it

- Cropping with an in-place overwrite leaves the old image behind. The giveaway here was a second and third `IEND` sitting after the valid one.
- The leftover chunks were still deflate streams; getting the bit offset aligned to each stream start was what made them decode.
- Two shards from two revisions were enough — I just had to keep the prefix and closing brace in the right places.
