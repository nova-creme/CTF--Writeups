---
title: "All Your Base Are Belong To Us"
ctf: "MCTF 2026"
date: 2026-11-20
category: crypto
difficulty: easy
points: N/A
flag_format: "MCTF26{...}"
---

# All Your Base Are Belong To Us

## What the file actually was

Everything I needed was in `/home/novacreme/Downloads/galaxy/flag.txt`. I opened it expecting one
blob to decode and got one character per line instead. The first line isn't a base at all — it's
just a run of `1`s, and the length *is* the ASCII code: 77 of them, which gives `M`. Every line
after that, line `N`, is that character's ASCII value written in base `N` and converted back to
an integer. So line 2 is base 2, line 3 is base 3, and so on.

## Reading the lines back

Counting the ones for the first character took care of itself; `int(..., base)` did the rest.
The decoded characters are the inside of the flag — `MCTF26{` goes on the front and the closing
brace on the end.

**Run (`cat` + python):**

```bash
cat /home/novacreme/Downloads/galaxy/flag.txt
```

```python
with open("/home/novacreme/Downloads/galaxy/flag.txt") as f:
    lines = [line.strip() for line in f if line.strip()]

flag = [chr(len(lines[0]))]  # Line 1: unary count = 77 ('M')
for base in range(2, len(lines) + 1):
    flag.append(chr(int(lines[base - 1], base)))

print("".join(flag))
```

## Flag

```
MCTF26{v3Ry_b453D_t45k_w45Nt_1t}
```

## What I took from it

- Line 1 was unary, not another base — easy to miss if you assume every line follows the same rule.
- `int(s, base)` already does the base-N conversion, so there was nothing to hand-roll.
- The prefix and brace aren't in the file; they're just the wrapper around the decoded characters.
