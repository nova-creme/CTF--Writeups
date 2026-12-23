---
title: "Three Locks"
ctf: "RxR CTF"
date: 2026-11-27
category: crypto
difficulty: medium
points: 100
flag_format: "RxR{...}"
author: "Buffy"
---

# Three Locks

The locks chain together: RSA gives P, P gives the curve, the curve's discrete log opens the vault, and the vault holds the cipher data.

## Lock 1: RSA with a bit-reversal leak

`leak = p ^ bitreverse(q)`, so bit `j` of `p` is tied to bit `511-j` of `q`. Guess the low `k` bits of `p` and `q`, then the leak gives their top `k` bits. Prune each branch with:

- `p·q ≡ n (mod 2^k)`, and
- the interval bound: the minimum product must be at most `n`, and the maximum at least `n`.

This gives a unique factorisation. The "plaintext" `c = P^e mod n` decrypts to the curve's field prime `P`.

## Lock 2: the singular curve

`A` and `B` are not given. Two points on `y² = x³+Ax+B` give two linear equations, so you can solve for `A` and then `B`. The discriminant `4A³+27B²` is 0 mod `P`, so the curve is singular. The hint "never learned to bend" fits.

A singular cubic has a double root `r = -3B/2A`. Shifting by `u = x-r` gives `y² = u²(u+3r)`. If `3r = s²` is a square (a split node, true here), then `(x,y) → (y+su)/(y-su)` is a group homomorphism into `GF(P)*`. The ECDLP becomes an ordinary DLP.

`P-1` is 2 × twelve primes of about 22 bits, which is the "smooth path". Pohlig-Hellman with baby-step giant-step on each prime and CRT recovers `D`. Check: `D·G = Q`. `D` is the key for `stream(sha256(str(D)))`, which unseals the JSON vault.

## Lock 3: Wyrm-128 is affine

The S-box satisfies `S[x^y] = S[x]^S[y]^S[0]`, so it is affine. The key XORs, shift rows, MixColumns (with xtime) and the rotate-by-3 "twist" are all linear over `GF(2)`. The whole 14-round cipher is therefore `E(x) = Mx ⊕ c`, which "never learned to bend".

The vault holds 160 known plaintext/ciphertext pairs. Differences against pair 0 are `E(x)^E(x0) = M(x^x0)`. Gaussian elimination over `GF(2)`, tracking the x-side, gives rank 128 and no inconsistencies. That inverts the map without ever recovering `k3`. Decrypt the flag blocks and strip the PKCS-style padding.

## Solve script

```python
#!/usr/bin/env python3
"""Three Locks (crypto) - stdlib only.  usage: solve.py output.txt"""
import re, sys, json, hashlib
from math import isqrt

txt = open(sys.argv[1]).read()
get = lambda k: eval(re.search(rf"^{k} = (.*)$", txt, re.M).group(1))
n, e, leak, c, G, Q = (get(k) for k in ("n", "e", "leak", "c", "G", "Q"))
sealed = bytes.fromhex(re.search(r"^sealed = (\w+)$", txt, re.M).group(1))

# ---- lock 1: leak = p ^ bitrev(q).  Branch on bits from both ends, prune with n mod 2^k and size bounds.
B = 512
lb = lambda i: (leak >> i) & 1
def factor():
    def dfs(k, plo, qlo, phi, qhi):
        if k == 256:
            p, q = (phi << 256) | plo, (qhi << 256) | qlo
            return (p, q) if p * q == n else None
        for pk in (0, 1):
            for qk in (0, 1):
                pl, ql = plo | pk << k, qlo | qk << k
                m = (1 << (k + 1)) - 1
                if (pl * ql) & m != n & m: continue
                ph, qh = (phi << 1) | (lb(B - 1 - k) ^ qk), (qhi << 1) | (lb(k) ^ pk)
                sh = B - k - 1
                pmin, qmin = ph << sh, qh << sh
                if pmin * qmin > n or (pmin | (1 << sh) - 1) * (qmin | (1 << sh) - 1) < n: continue
                if (r := dfs(k + 1, pl, ql, ph, qh)): return r
    return dfs(0, 0, 0, 0, 0)
p, q = factor()
P = pow(c, pow(e, -1, (p - 1) * (q - 1)), n)          # c = P^e  ->  P is the curve's field prime

# ---- lock 2: recover A,B from G,Q.  disc = 0 -> singular (node) -> DLP in GF(P)*, P-1 is smooth.
(x1, y1), (x2, y2) = G, Q
A = ((y1*y1 - x1**3) - (y2*y2 - x2**3)) * pow(x1 - x2, -1, P) % P
assert (4*A**3 + 27*pow((y1*y1 - x1**3 - A*x1) % P, 2, P)) % P == 0, "curve not singular"
Bc = (y1*y1 - x1**3 - A*x1) % P
r = -3 * Bc * pow(2*A, -1, P) % P                      # double root: y^2 = u^2 (u + 3r), u = x - r
s = pow(3*r % P, (P + 1) // 4, P); assert s*s % P == 3*r % P   # 3r is a QR (split node), P = 3 mod 4
phi = lambda T: (T[1] + s*(T[0] - r)) * pow(T[1] - s*(T[0] - r), -1, P) % P   # group hom -> GF(P)*
a, b = phi(G), phi(Q)

def small_factors(m, bound=5_000_000):
    fs, f = {}, 2
    while f < bound and f*f <= m:
        while m % f == 0: fs[f] = fs.get(f, 0) + 1; m //= f
        f += 1 if f == 2 else 2
    if m > 1: fs[m] = 1
    return fs
def bsgs(g, h, order):                                  # g^x = h, x < order
    m = isqrt(order) + 1
    tbl, cur = {}, 1
    for j in range(m): tbl.setdefault(cur, j); cur = cur * g % P
    f = pow(g, -m, P); cur = h
    for i in range(m + 1):
        if cur in tbl: return i * m + tbl[cur]
        cur = cur * f % P
def crt(rs):
    x, M = 0, 1
    for r_, m_ in rs:
        x += M * ((r_ - x) * pow(M, -1, m_) % m_); M *= m_
    return x % M
N = P - 1
rs = []
for pr, ex in small_factors(N).items():
    assert ex == 1                                      # all prime factors are ~22-bit and squarefree here
    rs.append((bsgs(pow(a, N // pr, P), pow(b, N // pr, P), pr), pr))
D = crt(rs)
assert pow(a, D, P) == b

# ---- lock 3: unseal vault, Wyrm-128 is affine over GF(2) -> solve from known pairs
key = hashlib.sha256(str(D).encode()).digest()
ks, ctr = b"", 0
while len(ks) < len(sealed): ks += hashlib.sha256(key + ctr.to_bytes(8, "big")).digest(); ctr += 1
vault = json.loads(bytes(x ^ y for x, y in zip(sealed, ks)))
toi = lambda h: int.from_bytes(bytes.fromhex(h), "big")
pairs = [(toi(m), toi(ct)) for m, ct in vault["known"]]
x0, y0 = pairs[0]; basis = {}
for x, y in pairs[1:]:                                  # E(x)^E(x0) = M(x^x0): gaussian elimination, tracking x-side
    dy, dx = y ^ y0, x ^ x0
    while dy:
        h = dy.bit_length() - 1
        if h in basis: dy ^= basis[h][0]; dx ^= basis[h][1]
        else: basis[h] = (dy, dx); break
assert len(basis) == 128
def dec(y):
    dd, x = y ^ y0, x0
    while dd: h = dd.bit_length() - 1; dd ^= basis[h][0]; x ^= basis[h][1]
    return x
ct = bytes.fromhex(vault["flag"])
pt = b"".join(dec(int.from_bytes(ct[i:i+16], "big")).to_bytes(16, "big") for i in range(0, len(ct), 16))
print(pt[:-pt[-1]].decode()) 

```

## Flag

```
RxR{n0d3s_4nd_m1rr0rs_unl0ck_th3_l1n34r_wyrm_v4ult}
```
