---
title: "The Reaper's Automaton"
ctf: "RxR CTF"
date: 2026-11-27
category: reverse
difficulty: medium
points: 100
flag_format: "RxR{...}"
author: "Buffy"
---

# The Reaper's Automaton

The challenge handed me a PIE ELF — the page says "static", but it is dynamic. It reads a 40-char line and checks it. Anything but `RxR{` + 35 chars + `}` fails.

## Anti-debug and the key

The binary opens `/proc/self/status` and reads `TracerPid`, then installs a `SIGTRAP` handler and executes `int3`.

- No debugger: the handler runs, and the key stays `0x7c`.
- Debugger attached: the handler is skipped and the key changes (`0xa5`-based). The bytecode then decrypts to garbage.

So the key to use is `0x7c`, and you must not trust bytecode dumped under gdb.

## The bytecode

69 bytes at `0x2140` are XORed with a rolling key: `k = (k*0x6d + 0x3b) & 0xff`. A 14-opcode VM dispatches through the jump table at `0x20c0`.

The table's order is `MOVI, READ, XOR, ADD, ADDI, ROL, MOV, MULI, DEC, CHK, JNZ, END, NOP, SQ`. Opcode bytes are `0x11` + index.

Disassembled, the program is a 35-iteration loop:

```text
r1=90 r2=165 r3=35 r4=0
loop: r0=READ; r0^=r1; r5=r4*7+13; r0+=r5; r0=rol(r0,3); r7=r7^2+1 (junk)
      r0^=r2; CHK r0 == table[i]  (table @0x2100)
      r6=r1*27+r0+49; r1=r6; r2=r0; r4++; r3--; JNZ r3
END: success only if all 35 checks passed
```

## Inversion

Each step uses only the target byte `t = table[i]` and the running state (`r1`, `r2`), which is itself derived from earlier targets. So it inverts directly: `c = (ror(t^r2, 3) - (7i+13)) ^ r1`, then `r1 = r1*27+t+49`, `r2 = t`. No brute force is needed.

The binary accepts the result: "The grave accepts you."

## Solve script

```python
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

```

## Flag

```
RxR{vm_wh1sp3rs_fr0m_th3_cryp7_0f_byt3s}
```
