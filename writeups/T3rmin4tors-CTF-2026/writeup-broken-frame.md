---
title: "Broken Frame"
ctf: "T3rmin4tors CTF 2026"
date: 2026-12-04
category: forensics
difficulty: easy
points: 100
flag_format: "t3rm26{...}"
author: "novacreme"
---

# Broken Frame

`snapshot.dat` is a PNG with its first four magic bytes zeroed and its `IHDR` chunk type corrupted to `IHDX`, with an AES-encrypted ZIP tacked on after `IEND`. Once I repaired the header, the recovered scan showed a note holding the password for that appended archive.

## First look at the bytes

Starting at the top of the file made the "forgotten" pieces obvious:

```
00000000: 0000 0000 0d0a 1a0a ...      # PNG signature, first 4 bytes zeroed
0000000c: 4948 4458 ("IHDX")           # should be "IHDR"
...
00003110: 504b 0304 ...                # ZIP appended after IEND
```

Apart from those two header pieces, it's a valid PNG, followed by a WinZip-AES `flag.txt`. The `tEXt` comment `scan 0042 - 02:16:51` and source `SCANNER-02` are just flavour.

## Repairing the PNG and reading the scan

I restored the signature, renamed the chunk to `IHDR`, recomputed the IHDR CRC, and split the appended ZIP off the tail:

```python
import struct, zlib, subprocess

data = open('snapshot.dat', 'rb').read()
png = bytearray(data[:data.find(b'PK\x03\x04')])

png[0:8] = b'\x89PNG\r\n\x1a\n'          # restore PNG magic
png[12:16] = b'IHDR'                     # fix chunk type
length = struct.unpack('>I', png[8:12])[0]
crc = zlib.crc32(bytes(png[12:12 + 4 + length])) & 0xffffffff
png[12 + 4 + length:12 + 8 + length] = struct.pack('>I', crc)

open('/tmp/scan.png', 'wb').write(png)
open('/tmp/inner.zip', 'wb').write(data[data.find(b'PK\x03\x04'):])
```

Then OCR the scan:

```bash
tesseract /tmp/scan.png /tmp/out
cat /tmp/out.txt
# Kestr3l-0942
```

The scan reads `Kestr3l-0942`; OCR may misread the final `l` as `1`.

## Unlocking the appended archive

With the password from the image, opening the ZIP is straightforward:

```bash
7z x -pKestr3l-0942 -o/tmp/vault /tmp/inner.zip
cat /tmp/vault/flag.txt
```

## What I took from it

- Compare the first bytes before assuming the download is corrupt — two fields were all that broke.
- The `tEXt` scan metadata was flavour; the password was in the image itself, not in the ZIP.

## Flag

```text
t3rm26{m4g1c_byt3s_4nd_h1dd3n_tr41l3rs}
```
