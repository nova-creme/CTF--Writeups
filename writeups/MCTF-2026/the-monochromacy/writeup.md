---
title: "The Monochromacy"
ctf: "MCTF 2026"
date: 2026-11-22
category: crypto
difficulty: medium
points: 1000
flag_format: "MCTF26{...}"
---

# The Monochromacy

## What the challenge actually was

Sorting 1,681 one-pixel PNGs by their Maya Long Count creation time and watching a QR code appear.

1,681 one-pixel PNGs (41 × 41) whose Creation Time metadata is a Maya Long Count date. Sorting
by date reassembles a QR code.

## Extract and inspect the tiles

```bash
unzip -l granular.zip
unzip -o -q granular.zip
ls *.png | wc -l                # 1681  (= 41 x 41)
xxd $(ls *.png | head -1)       # 1x1 grayscale, tEXt "Creation Time" = 9.17.0.5.14
```

```python
import glob
from PIL import Image
rows = []
for f in glob.glob('*.png'):
    im = Image.open(f)
    rows.append((f, im.info['Creation Time'], im.getpixel((0, 0))))
```

## Sort by Maya Long Count date

```python
def days(s):
    b, k, t, u, n = [int(x) for x in s.split('.')]
    return b*144000 + k*7200 + t*360 + u*20 + n

rows.sort(key=lambda r: days(r[1]))
```

The result is exactly 1,681 consecutive days, so the order is unambiguous.

## Reassemble the QR code and decode

```python
N = 41
img = Image.new('L', (N, N))
for i, r in enumerate(rows):
    img.putpixel((i % N, i // N), r[2])
img = img.resize((N*12, N*12), Image.NEAREST)
big = Image.new('L', (img.width + 200, img.height + 200), 255)
big.paste(img, (100, 100)); big.save('qr_big.png')

import cv2
val, _, _ = cv2.QRCodeDetector().detectAndDecode(cv2.imread('qr_big.png'))
print(val)   # MCTF26{4nc13nt_5ymb0ls_4nc13nt_m3th0d5}
```

## What I took from it

- Metadata was the actual puzzle here, not the pixels.
- Once the tiles were in date order the QR detector did the rest — no guessing needed.

## Flag

```
MCTF26{4nc13nt_5ymb0ls_4nc13nt_m3th0d5}
```
