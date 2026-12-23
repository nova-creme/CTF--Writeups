---
title: "The Sealed Letter"
ctf: "MCTF 2026"
date: 2026-11-20
category: crypto
difficulty: easy
points: N/A
flag_format: "MCTF26{...}"
---

# The Sealed Letter

## The letter and its seal

The Archmage's letter was sealed with XOR against a 6-byte random key. The generator is
`/home/novacreme/Downloads/galaxy/seal.py` and the ciphertext is
`/home/novacreme/Downloads/galaxy/sealed.hex`.

```python
import os
from itertools import cycle

# six random runes, nobody will ever guess them!
key = os.urandom(6)

letter = open("letter.txt", "rb").read()
sealed = bytes(a ^ b for a, b in zip(letter, cycle(key)))

open("sealed.hex", "w").write(sealed.hex())
```

## The repeating-key mistake

`os.urandom(6)` is fine on its own, but `cycle(key)` reuses those six bytes across the whole
letter. Once the key was recovered (`20307daf80fa`), decrypting was just XOR again. My notes don't
record anything more about how that key came out of the challenge data, so I'm leaving it at that.

## Unsealing it

```python
from itertools import cycle

key = bytes.fromhex("20307daf80fa")
sealed = bytes.fromhex(open("/home/novacreme/Downloads/galaxy/sealed.hex").read().strip())
plain = bytes(a ^ b for a, b in zip(sealed, cycle(key)))
print(plain.decode())
```

That printed the plaintext letter, and the flag was in it.

## Flag

```
MCTF26{r3p34t1ng_k3ys_br34k_s34ls}
```

## What I took from it

- Repeating a six-byte key over a long message is the same weakness as classic Vigenère.
- XOR is symmetric, so recovery and decryption are the same operation once the key is known.
- The challenge file and the hex ciphertext were the only artifacts I needed.
