#!/usr/bin/env python3
"""The Reaper's Automaton (RE) - decrypt the VM bytecode, then invert the per-char check.
usage: solve.py <binary>"""
import sys
d = open(sys.argv[1], "rb").read()

# 1) bytecode: 0x45 bytes @0x2140, XOR with rolling key. key starts 0x7c (no debugger: TracerPid == 0)
key, code = 0x7C, []
for b in d[0x2140:0x2140 + 0x45]:
    code.append(b ^ key)
    key = (key * 0x6D + 0x3B) & 0xFF

# 2) the VM loop (35 iterations) is, per input char c at index i, with state r1=90, r2=165:
#      t = rol8((c ^ r1) + (7*i + 13), 3) ^ r2 ;  t must equal table[i]  (table @0x2100)
#      r1 = r1*27 + t + 49 ; r2 = t
table = d[0x2100:0x2100 + 0x23]
ror = lambda v, n: ((v >> n) | (v << (8 - n))) & 0xFF
r1, r2, out = 90, 165, bytearray()
for i, t in enumerate(table):
    out.append(((ror(t ^ r2, 3) - (7 * i + 13)) & 0xFF) ^ r1)
    r1, r2 = (r1 * 27 + t + 49) & 0xFF, t
print("RxR{" + out.decode() + "}")
