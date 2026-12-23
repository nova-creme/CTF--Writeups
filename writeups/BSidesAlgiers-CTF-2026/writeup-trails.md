# Trails — BSides Algiers 2026

**Category:** crypto
**Points:** 500
**Flag:** `shellmates{49512127861f5e4d6f0e7d2012374532}`

---

## The trail

The challenge blurb was blunt: "x, y and z are gone, there is no way to find p and q now."

`dist.zip` contained just `chall.py` and a local `flag.txt`. Reading `chall.py`:

```python
g = 340282366920938463463374607431768211841
e = 65537
LOW, HIGH = 2**78, 2**80

def getPrime(label, x, y, z, bits=512):
    seed = int.from_bytes(sha256(f"{label}_{x}_{y}_{z}".encode()).digest(), "big")
    return nextprime(random.Random(seed).getrandbits(bits))

x, y, z = (secrets.randbelow(HIGH - LOW) + LOW for _ in range(3))

t = [
    (3 * x) % g,
    (3 * x**2 + 6 * y * z) % g,
    (3 * x**3 + 18 * x * y * z + 3 * y**3 + 3 * z**3) % g,
]

p = getPrime("p", x, y, z)
q = getPrime("q", x, y, z)
n = p * q
ct = pow(m, e, n)
```

`x`, `y`, `z` are three random ~79-bit numbers, thrown away immediately after seeding `p` and `q` via a Python-seeded PRNG. All we get is `g`, the three values in `t`, and the RSA public data. Running the script locally regenerates a fresh `output.txt` each time (new random `x,y,z`, same bundled `flag.txt`), so the actual target was reproducing this attack well enough to turn `(g, t, n, e, ct)` into the plaintext.

### Spotting the structure

The three expressions in `t` looked oddly asymmetric at first glance — only `x` appears alone in the first line, `y` and `z` always show up multiplied together or as cubes. That specific shape (1·x, with y,z only appearing symmetrically) is the signature of Lagrange resolvents used to solve cubics: if ω is a primitive cube root of unity and

```text
L0 = x + y + z
L1 = x + ωy + ω²z
L2 = x + ω²y + ωz
```

then the power sums ΣLᵢ, ΣLᵢ², ΣLᵢ³ collapse exactly to `3x`, `3x²+6yz`, and `3x³+18xyz+3y³+3z³` — because the ω cross-terms cancel out via 1+ω+ω²=0. I checked this numerically with actual complex cube roots of unity before trusting it:

```python
import cmath, random
w = cmath.exp(2j*cmath.pi/3)
x, y, z = random.uniform(1,10), random.uniform(1,10), random.uniform(1,10)
L0, L1, L2 = x+y+z, x+w*y+w**2*z, x+w**2*y+w*z
print(L0+L1+L2, 3*x)                                     # matched
print(L0**2+L1**2+L2**2, 3*x**2+6*y*z)                   # matched
print(L0**3+L1**3+L2**3, 3*x**3+18*x*y*z+3*y**3+3*z**3)  # matched
```

Good — so `t0`, `t1`, `t2` are literally the power sums of three unknowns `L0`, `L1`, `L2`, which means those three unknowns are the roots of a cubic whose coefficients come from `t0`, `t1`, `t2` via Newton's identities:

```text
e1 = t0
e2 = (e1² − t1) / 2
e3 = (t0³ − 3·t0·t1 + 2·t2) / 6
```

Factor `T³ − e1T² + e2T − e3` mod `g`, read off the three roots as `L0`, `L1`, `L2` (in some order), invert the 3-point DFT to get back `x`, `y`, `z`, and reseed `getPrime` with the recovered values. All of this needs to happen mod `g`, since that's the modulus the challenge actually reduces `t` by — and `g ≈ 2^128` while `x·y`-scale terms can reach `2^160`, so there is real wraparound happening in `t1`/`t2` that a naive "just subtract and divide" approach can't undo; going through the cubic sidesteps that entirely, since the identity holds exactly mod `g` by construction.

### First wrong turn: assuming ω lives in GF(g)

My first script just assumed a primitive cube root of unity exists mod `g` and tried to find it by solving `ω²+ω+1=0` — which only has solutions in `GF(g)` when `g ≡ 1 (mod 3)`. I checked that and it isn't:

```text
g mod 3        = 2
(g-1) mod 3    = 1     <- not divisible by 3
-3 is QR mod g = False
```

So no cube root of unity in the base field at all — the assert blew up immediately. That means ω, and with it `L1`/`L2` individually, only exist in the quadratic extension `GF(g²)`. `L0` (the fully symmetric, ω-free resolvent) is still an honest element of `GF(g)` though, so the cubic should factor as one linear factor × one irreducible quadratic rather than three linear factors — confirmed that's exactly what sympy reports (factor degrees: `[1, 2]`).

I implemented `GF(g²) = GF(g)[s]/(s²+3)` as plain `(a, b)` pairs (representing `a + b·s`), solved the quadratic factor for `L1`, `L2` inside that extension via the quadratic formula (using `sqrt_mod` on `disc / (-3)` in the base field, since the ratio of two non-residues is a residue), and then ran the inverse-DFT formulas for `y` and `z` — which should come out with zero "imaginary" (s-) component, since `y` and `z` are genuinely elements of `GF(g)`, not the extension. That zero-imaginary-part condition doubles as a built-in correctness check on the whole derivation.

### Second wrong turn, a dumber one: mixing up L0 and t0

The first run through the fixed `GF(g²)` version produced perfectly self-consistent-looking output — zero imaginary parts, `x`, `y`, `z` all nicely inside `[2^78, 2^80)` — and then `p*q != n` anyway for both label orderings. I spent a while re-verifying the Lagrange identity (it was fine) before spotting the actual bug: `x` was being computed as `L0 * inv(3)`, where `L0` is the individual rational root of the cubic (i.e. literally `x+y+z`) — but `x = (L0+L1+L2)/3` needs the sum of all three roots (`= e1 = t0`), not `L0` alone. `L0` on its own is `x+y+z`, not `3x`; conflating them is an easy trap once you've been staring at "L0" as a variable name for a while. Swapping that one line to use `t0 * inv(3)` directly (independent of the cubic, and already known from `t0` alone with no wraparound, since `3x < g`) fixed it immediately — `p*q == n` on the very next run.

### Final working solver

```python
#!/usr/bin/env python3
"""Trails -- recover (x, y, z) from the "trail" t = [t0, t1, t2], then factor n.
 
t0, t1, t2 turn out to be the power sums P1, P2, P3 of the three Lagrange
resolvents of (x, y, z):
 
    L0 = x + y + z
    L1 = x + w*y + w^2*z
    L2 = x + w^2*y + w*z        (w = a primitive cube root of unity)
 
    t0 = L0+L1+L2        = 3x
    t1 = L0^2+L1^2+L2^2  = 3x^2 + 6yz
    t2 = L0^3+L1^3+L2^3  = 3x^3 + 18xyz + 3y^3 + 3z^3
 
So L0,L1,L2 are the 3 roots of T^3 - e1 T^2 + e2 T - e3 (mod g), where
e1,e2,e3 follow from t0,t1,t2 via Newton's identities.
 
First attempt assumed w lives in GF(g) (i.e. g == 1 mod 3) -- it doesn't:
g == 2 (mod 3), so there's no primitive cube root of unity in GF(g) at all,
and -3 is a non-residue there too. That means w, and with it L1 and L2,
only exist in the quadratic extension GF(g^2) = GF(g)[s]/(s^2 + 3) -- the
cubic factors as one rational root (L0) times an irreducible quadratic
(holding L1, L2 as a conjugate pair). x, y and z themselves are still
honest elements of GF(g) though, so once L1, L2 are found in GF(g^2) and
plugged into the inverse-DFT formulas, the "s" part must cancel out --
a free correctness check on the whole approach.
"""
from sympy import isprime, symbols, Poly, GF, nextprime
from sympy.ntheory.residue_ntheory import sqrt_mod
from hashlib import sha256
import random
from Crypto.Util.number import long_to_bytes
 
g = 340282366920938463463374607431768211841
t0, t1, t2 = [2553506698979312457441471, 321548752604240777204065912168752589636, 186930464588898660518802484071639717700]
n = 48220225841837431836310708182699669486089781612538324999790029773891980405195658977092769693078219319747767968312898597491161995599659844583388745345050146227154159028203663928652591499482633751107889858138829763710431815525341323572981274861777771692215963576630668394388246630160035927877776502362261916863
e = 65537
ct = 15801884163271479265073934476008684055863590082093764103802986626947834431399596885919140228443326251617315880809348727778871629824516388815366640134646349599730571067599593116915985906079541355115663029220904067685571221446124100405337753290311127912978893318824256417723859594878567498302752943239408805478
 
assert isprime(g)
inv2, inv3, inv6 = pow(2, -1, g), pow(3, -1, g), pow(6, -1, g)
 
# ---- Newton's identities (n=3): p1=e1, p2=e1^2-2e2, p3=e1^3-3e1e2+3e3 ----
e1 = t0 % g
e2 = (e1 * e1 - t1) * inv2 % g
e3 = (t0**3 - 3 * t0 * t1 + 2 * t2) * inv6 % g
 
T = symbols('T')
poly = Poly(T**3 - e1 * T**2 + e2 * T - e3, T, domain=GF(g))
factors = poly.factor_list()[1]
print("factor degrees:", [f.degree() for f, _ in factors])
 
# Expect exactly one linear factor (-> L0) and one irreducible quadratic
# (-> L1, L2 living in GF(g^2)).
lin = [f for f, _ in factors if f.degree() == 1][0]
quad = [f for f, _ in factors if f.degree() == 2][0]
c0, c1 = lin.all_coeffs()                      # c0*T + c1
L0 = (-c1 * pow(int(c0), -1, g)) % g
qa, qb, qc = quad.all_coeffs()                 # qa*T^2+qb*T+qc, qa should be 1
qb, qc = (qb * pow(int(qa), -1, g)) % g, (qc * pow(int(qa), -1, g)) % g
print("L0 =", L0)
 
# ---- GF(g^2) = GF(g)[s]/(s^2+3), represented as (a, b) = a + b*s ----
def mul(u, v):
    a, b = u; c, d = v
    return ((a * c - 3 * b * d) % g, (a * d + b * c) % g)
 
def add(u, v):
    return ((u[0] + v[0]) % g, (u[1] + v[1]) % g)
 
def scal(k, u):
    return ((k * u[0]) % g, (k * u[1]) % g)
 
# quadratic formula for L1,L2 roots of T^2+qb*T+qc, inside GF(g^2)
disc = (qb * qb - 4 * qc) % g
assert not sqrt_mod(disc, g, all_roots=False), "expected disc to be a non-residue"
r = sqrt_mod((disc * pow(-3, -1, g)) % g, g, all_roots=False)   # sqrt(disc) = r*s
assert (r * r - disc * pow(-3, -1, g)) % g == 0
sqrt_disc = (0, r)
L1 = scal(inv2, add((((-qb) % g, 0)), sqrt_disc))
L2 = scal(inv2, add((((-qb) % g, 0)), scal(g - 1, sqrt_disc)))
 
# w = (-1+s... ) -- actually w^2+w+1=0 -> w=(-1+sqrt(-3))/2, sqrt(-3)=s itself here
w      = scal(inv2, (g - 1, 1))          # (-1 + s)/2
w2     = scal(inv2, (g - 1, g - 1))      # (-1 - s)/2
 
L0c = (L0, 0)
LOW, HIGH = 2**78, 2**80
 
def getPrime(label, x, y, z, bits=512):
    seed = int.from_bytes(sha256(f"{label}_{x}_{y}_{z}".encode()).digest(), "big")
    return nextprime(random.Random(seed).getrandbits(bits))
 
found = None
for (A, B) in [(L1, L2), (L2, L1)]:          # 2-way ambiguity: which root is "L1"
    yv = scal(inv3, add(add(L0c, mul(w2, A)), mul(w, B)))
    zv = scal(inv3, add(add(L0c, mul(w, A)), mul(w2, B)))
    x, y, z = (t0 * inv3) % g, yv[0], zv[0]   # x = (L0+L1+L2)/3 = t0/3, NOT L0/3!
    print(f"candidate: imag(y)={yv[1]} imag(z)={zv[1]} x={x} y={y} z={z} "
          f"in-range={LOW <= x < HIGH and LOW <= y < HIGH and LOW <= z < HIGH}")
    if yv[1] != 0 or zv[1] != 0:
        continue
    if not (LOW <= x < HIGH and LOW <= y < HIGH and LOW <= z < HIGH):
        continue
    p, q = getPrime("p", x, y, z), getPrime("q", x, y, z)
    print("  p*q==n?", p * q == n)
    if p * q == n:
        found = (x, y, z, p, q)
        break
 
assert found, "didn't reproduce n"
x, y, z, p, q = found
print(f"x={x}\ny={y}\nz={z}\np={p}\nq={q}")
 
d = pow(e, -1, (p - 1) * (q - 1))
m = pow(ct, d, n)
print("flag:", long_to_bytes(m).decode())

```

Ran clean and matched the bundled `flag.txt` exactly:

```
flag: shellmates{49512127861f5e4d6f0e7d2012374532}
```

## Flag

```
shellmates{49512127861f5e4d6f0e7d2012374532}
```
