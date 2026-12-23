---
title: "The Multi-Prime Seal"
ctf: "MCTF 2026"
date: 2026-11-20
category: crypto
difficulty: medium
points: N/A
flag_format: "MCTF26{...}"
---

# The Multi-Prime Seal

## What task.py was doing

`task.py` encrypts the flag with three related moduli: `n1 = a²·b²·c`, `n2 = a·c`, `n3 = b·a`,
all with `e = 65537`. That's a classic common-prime / RSA-reuse setup — the moduli share factors
instead of being independent.

```python
import os

from Crypto.Util.number import bytes_to_long, getPrime

a, b, c = [getPrime(512) for _ in range(3)]

n1 = a * a * b * b * c
n2 = a * c
n3 = b * a

flag = os.environ.get("FLAG", "flag{test_flag_for_testing}")

e = 0x10001
ct1 = pow(bytes_to_long(flag.encode()), e, n1)
ct2 = pow(bytes_to_long(b"Hello, my old chum, please check the message I sent you using the most secure key.".encode()), e, n2)
ct3 = pow(bytes_to_long(b"It is done, the witching hour will come soon enough..".encode()), e, n3)

print(f"{e = }")
print(f"{n1 = }")
print(f"{n2 = }")
print(f"{n3 = }")
print()
print(f"{ct1 = }")
print(f"{ct2 = }")
print(f"{ct3 = }")
```

## Getting the primes back

Because the moduli share primes, `gcd` operations expose the underlying factors; between them the
full factorization recovers `a`, `b` and `c`.

## Decrypting ct1

With the primes in hand I computed the totient of `n1`, `phi = a(a-1)·b(b-1)·(c-1)`, derived
`d = e⁻¹ mod phi(n1)`, and decrypted `ct1 = pow(m, e, n1)`:

```python
from Crypto.Util.number import long_to_bytes

d = pow(e, -1, (a * (a - 1)) * (b * (b - 1)) * (c - 1))   # e = 65537
m = pow(ct1, d, n1)
flag = long_to_bytes(m).decode()
```

## Flag

```
MCTF26{R0ll1ng_my_0wn_crypt0_t0t13ns_fru5tr4_5un7}
```

## What I took from it

- Reusing primes across RSA moduli is fatal: `gcd` is enough to start pulling them apart.
- The three ciphertexts weren't all needed — `ct1` under `n1` was the one carrying the flag.
- `n1` isn't a plain `p*q` modulus, so the totient has to account for the repeated factors.
