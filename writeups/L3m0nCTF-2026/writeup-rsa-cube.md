---
title: "RSA Cube"
ctf: "L3m0nCTF"
date: 2026-11-29
category: crypto
difficulty: hard
points: 500
flag_format: "L3m0n{...}"
author: "novacreme"
---

# RSA Cube

## The two ciphertexts

There were two RSA ciphertexts from a custom protocol. RSA1 encrypts, with `e = 3`, the plaintext `nice_cube_rooting:` followed by the top bits of a 400-bit prime `p1` — so an exact integer cube root of `c1` leaks the top 280 bits of `p1`. RSA2 builds `p2 = next_prime(xor_candidate(p1))`, a cyclic XOR with the key `L3M0N` followed by a prime step. That leaves 120 unknown low bits of `p2`, comfortably inside the Coppersmith bound.

## Taking the cube root

I unzipped the archive and parsed the two value files, then just took the integer cube root:

```bash
unzip -o RSA_Cube.zip -d rsa && cd rsa/dist

python3 - <<'PY'
import gmpy2
ns = {}
for fn in ('rsa1.txt', 'rsa2.txt'):
    for line in open(fn):
        k, v = line.split('=')
        ns[k.strip()] = int(v)
n1, e1, c1 = ns['n1'], ns['e1'], ns['c1']
r, exact = gmpy2.iroot(c1, 3)
msg = int(r).to_bytes((int(r).bit_length() + 7) // 8, 'big')
prefix = b'nice_cube_rooting:'
assert msg.startswith(prefix)
open('p1_hi.txt', 'w').write(str(int(msg[len(prefix):])))
PY
```

The cube root was exact and the message started with `nice_cube_rooting:`, so I had the top bits of `p1` without any lattice work.

## Coppersmith on the second modulus

With the top 280 bits of `p1` known, the top bits of `p2` are known as well — `p2 >> LEAK_SHIFT == xor_candidate(p1) >> LEAK_SHIFT`. I wrote `p2 = a + x` with the known prefix placed at bit offset `LEAK_SHIFT = 120`; the unknown `x < 2^120` is small enough for a Coppersmith lattice attack against `n2 = p2 * q2`.

## Decrypting the flag

Once `p2` fell out of the lattice, the rest was routine: `q2 = n2 // p2`, `d = e^-1 mod phi(n2)`, then decrypt `c2` to get the flag plaintext.

## The flag

```
L3m0n{67f8efa3160ed89e4eaf73dd1ea674bd}
```

## What I took from it

- A small exponent with no padding gave up the high bits of `p1` directly — an exact integer cube root, no fuss.
- The XOR-then-`next_prime` construction preserved those high bits, so the remaining 120 bits were a clean Coppersmith target.
- After the lattice step it was textbook RSA: `q2 = n2 // p2`, `d = e^-1 mod phi(n2)`, done.
