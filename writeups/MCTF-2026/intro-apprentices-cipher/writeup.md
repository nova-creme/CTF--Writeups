---
title: "[INTRO] The Apprentice's Cipher"
ctf: "MCTF26"
date: 2026-11-20
category: crypto
difficulty: easy
points: 1000
flag_format: "MCTF26{...}"
---

# [INTRO] The Apprentice's Cipher

## Three seals, one session

It's an interactive lesson with three seals in a row. The answers all had to go into one
cookie-based session, so I kept a single `requests.Session()` for the whole thing.

## The Caesar scroll

The first scroll was `DLSS ZWBU, HWWYLUAPJL. ...`. I brute-forced all 26 shifts; shift 7 landed:

```
WELL SPUN, APPRENTICE. THE ARCHMAGE LOCKS HIS NEXT SCROLL WITH THE NAME OF HIS FAMILIAR.
```

That's the leaked keyword — the Archmage's familiar is **QUILL**, which was also the signature
at the bottom of the notes.

## The Vigenère scroll

With `QUILL` as the key, `JBM XTHLWC CKHM STTYA ...` became:

```
THE MIRROR RUNE HIDES THE FLAG. REMEMBER, EVERY FLAG BEGINS THE SAME WAY.
```

## The XOR scroll

Third scroll was hex bytes, `17 19 0e 1c 68 ...`. Since every flag here starts with `MCTF26{`,
the first byte gives the key away:

```
key = 0x17 ^ ord('M') = 0x5a
```

XOR-ing every byte with `0x5a` gave `MCTF26{k3ys_m4tt3r_4ppr3nt1c3}`.

```python
import requests
B="http://10.240.19.13:8080"; s=requests.Session()
for answer in [
  "WELL SPUN, APPRENTICE. THE ARCHMAGE LOCKS HIS NEXT SCROLL WITH THE NAME OF HIS FAMILIAR.",
  "THE MIRROR RUNE HIDES THE FLAG. REMEMBER, EVERY FLAG BEGINS THE SAME WAY.",
  "MCTF26{k3ys_m4tt3r_4ppr3nt1c3}",
]:
    print(s.post(B+"/api/check",json={"answer":answer},timeout=10).json())
```

## Flag

```
MCTF26{k3ys_m4tt3r_4ppr3nt1c3}
```

## What I took from it

- Caesar with only 26 shifts is always worth brute-forcing first.
- The first scroll handed me the Vigenère keyword — the stages build on each other.
- A known prefix (`MCTF26{`) turns a repeating-XOR key into a one-line calculation.
