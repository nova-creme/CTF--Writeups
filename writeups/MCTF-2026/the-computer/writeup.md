---
title: "[INTRO] The Computer"
ctf: "MCTF 2026"
date: 2026-11-20
category: web
difficulty: easy
points: 1000
flag_format: "MCTF26{...}"
---

# [INTRO] The Computer

## I went looking for the trick and there wasn't one

I opened this expecting the usual intro setup — a form to submit, maybe a cookie to mess with, at least an endpoint to poke. The page just walks through how the web challenges work and then says the completion flag right in the middle of the text. No form, no cookie, no endpoint. I scrolled through the whole thing once more out of habit before I accepted that the flag being in the description *is* the challenge.

So the only thing I actually did was copy it out and run it through a one-liner so I had a clean value to paste:

```python
flag = "MCTF26{m4k3_1t_gr33n}"
print(flag)
```

Straight into CTFd after that, and it marked solved. That's the whole thing, honestly.

## The flag

```
MCTF26{m4k3_1t_gr33n}
```

## What I took from it

- When the description hands you the flag, believe it — I nearly talked myself into hunting for a hidden route that doesn't exist.
- A decent reminder to read the description before I start poking at anything.
- An "intro" tag is worth trusting sometimes.
