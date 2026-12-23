# InIt CTF — Careless Twins (RSA shared prime)

This was a small download, `~/Downloads/careless.zip`, with just two files in it:
`encryption.py` and `output.txt`. The story was two syndicate servers bragging
about their "military-grade" 2048-bit RSA, with both public keys and one
encrypted message captured. The nudge in the description — "their custom prime
generator isn't as random as they think" — plus the name *Careless Twins* made
it pretty clear where to look.

The flag:

```
InIt{n3v3r_r3us3_pr1m3s_1n_rs4}
```

I went straight to `encryption.py`, and the smoking gun was sitting in plain
sight:

```python
def get_secure_prime():
    random.seed(1337)                      # "static entropy" — red herring
    base = random.getrandbits(1024)
    return getPrime(1024)                  # base never actually used

# Server A
p  = getPrime(1024); q1 = getPrime(1024); n1 = p * q1

# Server B — "They generated a new q, but reused the same session state for p!"
q2 = getPrime(1024); n2 = p * q2

m = bytes_to_long(flag)
c1 = pow(m, e, n1)
```

Both moduli share the prime `p`. Now, the seeded `random.seed(1337)` and that
unused `base` variable really want you to go off and try to predict the PRNG —
I'll admit that's where my head went first. But `base` never gets used. The only
thing that matters is that server B made a fresh `q` and reused the same `p` as
server A. So the "extra entropy" is a decoy; the real bug is just prime reuse.

That makes the whole thing a one-liner. GCD the two moduli and both keys fall:

```python
from math import gcd
p = gcd(n1, n2)            # 1024-bit hit — both keys fall instantly
q1 = n1 // p
d1 = pow(e, -1, (p-1)*(q1-1))
m = pow(c1, d1, n1)
# InIt{n3v3r_r3us3_pr1m3s_1n_rs4}
```

No 2048-bit factoring needed. One GCD and it's over.

## What I took from it

- Shared primes are fatal. Any two RSA moduli with a common factor die to
  `gcd(n1, n2)` — the batch-GCD attack that hit real-world keys back in 2012
  (Debian weak keys, Lenstra et al.).
- Key size isn't the whole story. Independent entropy per key matters more — a
  2048-bit modulus sharing a prime is weaker than a 512-bit one.
- Watch for the planted red herring: the hardcoded seed and the unused variable
  were there to send me down the PRNG path. The simpler answer was the right one.
