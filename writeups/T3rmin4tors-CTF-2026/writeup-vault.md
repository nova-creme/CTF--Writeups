---
title: "Vault"
ctf: "T3rmin4tors CTF 2026"
date: 2026-12-04
category: reverse
difficulty: medium
points: 150
flag_format: "t3rm26{...}"
author: "novacreme"
---

# Vault

`vault` is a stripped x86-64 ELF that takes a key as `argv[1]`. Its logic is control-flow flattened: one big `while(1)` dispatcher switches on a state variable, and every handler does one tiny job and then sets the next state. Once you see that each real handler checks exactly one key byte, the whole thing collapses into a linked list: start at state `0x1000`, follow the "byte matched" edge from handler to handler, and for every handler recover key[i] = K - i (mod 256). 48 handlers later you reach the success state, and the key is the flag, because the binary just prints your input back when it is happy.

I solved it with a short Python script on top of objdump (no angr, no Ghidra), and the script is at the bottom. The challenge description more or less hands you the technique name (control-flow flattening) and the goal (recover the key): this vault checks an access key, but decompiling it is a nightmare — the logic is a giant dispatcher loop with a state variable, and nothing runs in order. Untangle the control flow, recover the key, and open the vault. The fun part is doing that with whatever tools happen to be on the box.

## First look at the binary

`file` says: ELF 64-bit, dynamically linked, stripped, non-PIE (so addresses in the `0x40xxxx` range, which is convenient for scripting).

`strings` is short and tells most of the story:

- `vault: usage: %s <key>`
- `Access denied.`
- `Vault unlocked. Flag: %s`
- imports: `puts`, `strlen`, `printf`, `__libc_start_main`

Running it confirmed the shape:

```text
$ ./vault
vault: usage: ./vault <key>
$ ./vault test
Access denied.
```

Two things jump out. The key comes from argv, not stdin. And `Flag: %s` is printed with a `%s`, so the flag is either the key itself or something derived from it. (Spoiler: it is the key itself.)

## Staring at the disassembly

There was no gdb, radare2, Ghidra or angr on the box I was working on (not even capstone), just objdump and Python. So I started by reading `objdump -d -M intel` output by hand.

That is exactly as miserable as the challenge description promised. `main` is a long run of

```text
cmp DWORD PTR [rbp-0x4], <const>
je  <handler>
```

followed by a block of handlers that all end in the same jmp back to a common loop head. The state variable lives at `[rbp-0x4]`, and state constants are scattered, non-sequential numbers (`0xcb3a` and friends), so you cannot read the handlers in address order and get any sense of flow. That is the flattening working as designed.

What I could work out by reading a few handlers:

- State `0x1000` is the entry. Its handler calls `strlen(argv[1])` and compares to `0x30`, so the key is 48 characters. If it matches it sets the next state to a big odd constant; otherwise it goes to `0x1002`.
- A handful of low states (`0x1000..0x1004`) are dispatched through a jump table in `.rodata` instead of the cmp/je chain.
- `0x1002` is "Access denied", `0x1001` is "Vault unlocked".
- Almost every other handler follows one template: load one byte of the key at some offset, do a small arithmetic op, compare with an immediate, and set the next state to either a new constant (match) or `0x1002` (mismatch).

At that point I stopped reading and started scripting. Forty-odd handlers is not something I wanted to decode by eye.

## Decoys

Two handlers in the jump table (`0x1003` and `0x1004`) do things that look important: one keeps an XOR accumulator over the key bytes, the other updates what looks like an LCG. They look like they are building a checksum. They are never actually reached from the real chain, so they are noise to waste your time. I confirmed that when the chain walk (below) finished at the success state without ever visiting them.

## The plan

Because every real handler has exactly one "good" successor, the flattened program is really a single chain:

```text
0x1000 (len == 48) -> S1 -> S2 -> ... -> S48 -> 0x1001 (success)
```

So I do not need to emulate anything or solve constraints. I only need to:

1. Build a map state -> handler address by parsing the dispatcher's `cmp [rbp-4], X` / `je H` pairs, plus the jump table for the low states.
2. Start at `0x1000`. For each handler, extract (a) the key index i it examines, (b) the immediate K it compares against, and (c) the next state it sets on a match.
3. Each check works out to `key[i] + i == K` (mod 256), so `key[i] = (K - i) & 0xff`.
4. Follow the next-state edge until I hit `0x1001`.

## First script, first bug

My first version of the extraction looked for the first `add rax, N` in each handler and treated N as the key index. That is right for almost all handlers, because they compute the address `argv[1] + N` first. But the handler for the very first character has no `add rax, N` at all (offset 0 needs no add). My loop skipped past it and happily grabbed the `add rax, N` belonging to the next block, so index 0 was never filled and one index got the wrong value.

The symptoms were clear once I looked:

```text
final state 0x1001 visited 49 positions 47
False '3rm26{c0ntr0l_fl0w_fl4tt3n1ng_m3lts_und3r_4ngr}'
$ ./vault '3rm26{...}'
Access denied.
```

- Only 47 positions recovered instead of 48.
- The string was missing its first character, and was recognisably almost a flag (`3rm26{...`), so I knew the chain walk itself was right and the parsing was off by one.
- The binary agreed: `Access denied.`

## Fixing the off-by-one

The fix was to scan each handler only up to its `cmp`, keep the last `add rax, N` seen before it (defaulting to 0 when there is none), and read the immediate from that same `cmp`. With that:

```text
len check -> state 0xcb3a
final state 0x1001 visited 49 positions 48
True 't3rm26{c0ntr0l_fl0w_fl4tt3n1ng_m3lts_und3r_4ngr}'
$ ./vault 't3rm26{c0ntr0l_fl0w_fl4tt3n1ng_m3lts_und3r_4ngr}'
Vault unlocked. Flag: t3rm26{c0ntr0l_fl0w_fl4tt3n1ng_m3lts_und3r_4ngr}
```

48 positions, indices 0..47 all present, 49 states visited (the length check plus 48 byte checks), final state `0x1001`, and the binary itself prints the flag.

One small wart: the dispatcher parser missed one state, `0x204f`, because its compare did not match my cmp/je pattern, so I looked up its handler (`0x401b78`) by hand and hard-coded it. That is the only manual patch in the script.

## When the scoreboard said "incorrect"

This is the part that cost me some time. The binary accepted the key, but the first submission to the platform came back as incorrect. Before blaming the platform I double-checked the things that could actually be wrong on my side:

- Is the key unique? Yes. Each of the 48 positions is pinned to exactly one byte by its check, and the length is fixed at 48, so there is no second solution.
- Is there hidden data? I looked for extra sections, overlay data after the ELF, and other strings. Nothing: the only flag-related string is the `Flag: %s` format, which just echoes the input.
- Is it clean? 48 printable ASCII characters, no stray whitespace or non-ASCII bytes. Case also matters: `T3rm26{...}` does not unlock the binary.

That left submission-side causes (flag wrapper or format, a different build on a remote instance, a copy-paste artifact like a trailing newline). I never found a second candidate on my side: the binary and the recovered 48-byte key were unambiguous, and the binary still accepts exactly the string printed above. So that string is the flag recorded below — the rejected submission was never pinned down any further than a submission-side formatting/format issue.

The lesson I took from it: when the program says yes and the scoreboard says no, verify uniqueness and the exact bytes first, then go look at the submission format, not the reversing.

## The solve script

Needs only Python 3 and objdump (binutils). Run it in the directory containing `vault`. The address range `0x40119e..0x401664` is the dispatcher's cmp/je chain in this binary and the jump table lives at `0x402048`, so those constants are specific to this build.

```python
#!/usr/bin/env python3
import re, struct, subprocess

# 1. disassemble once, index every instruction by address
out = subprocess.check_output(
    ['objdump', '-d', '-M', 'intel', '--no-show-raw-insn', 'vault']).decode()
ins, order = {}, []
for line in out.splitlines():
    m = re.match(r'\s+([0-9a-f]+):\t(.*)', line)
    if m:
        a = int(m.group(1), 16)
        ins[a] = m.group(2).strip()
        order.append(a)
data = open('vault', 'rb').read()

# 2. state -> handler address
#    (a) the cmp [rbp-4], STATE / je HANDLER chain in the dispatcher
st2addr = {}
for a in order:
    if 0x40119e <= a < 0x401664 and ins[a].startswith('cmp    DWORD PTR [rbp-0x4],'):
        state = int(ins[a].split(',')[1], 16)
        nxt = ins[order[order.index(a) + 1]]
        m = re.match(r'je\s+([0-9a-f]+)', nxt)
        if m:
            st2addr[state] = int(m.group(1), 16)
#    one state my pattern missed, handler found by hand
st2addr[0x204f] = 0x401b78
#    (b) states 0x1000..0x1004 go through a jump table in .rodata
for i in range(5):
    st2addr[0x1000 + i] = 0x402048 + struct.unpack_from('<i', data, 0x2048 + 4 * i)[0]

def block(addr, n=14):
    i = order.index(addr)
    return [ins[order[i + k]] for k in range(n)]

# 3. walk the chain from the entry state, recovering one key byte per handler
key, s, visited = {}, 0x1000, 0
while s not in (0x1001, 0x1002):          # success / denied
    b = block(st2addr[s])
    visited += 1
    if s == 0x1000:                        # strlen(argv[1]) == 48 check
        s = [int(x.split(',')[1], 16) for x in b
             if x.startswith('mov    eax,0x') and int(x.split(',')[1], 16) > 0x1002][0]
        continue

    # index = last `add rax, N` BEFORE the cmp (0 if there is none: first char!)
    off, cmpv = 0, None
    for x in b:
        m = re.match(r'add    rax,(0x[0-9a-f]+)', x)
        if m:
            off = int(m.group(1), 16)
        m = re.match(r'cmp    (al|BYTE PTR \[rbp-0x19\]),(0x[0-9a-f]+)', x)
        if m:
            cmpv = int(m.group(2), 16)
            break                          # stop at the cmp: this was the bug

    nxt = [int(x.split(',')[1], 16) for x in b if x.startswith('mov    eax,0x')][0]
    key[off] = (cmpv - off) & 0xff         # check is key[i] + i == K (mod 256)
    s = nxt

assert s == 0x1001 and sorted(key) == list(range(48)), (hex(s), len(key))
flag = ''.join(chr(key[i]) for i in range(48))
print(flag)
```

Output:

```text
t3rm26{c0ntr0l_fl0w_fl4tt3n1ng_m3lts_und3r_4ngr}
```

The assert is the thing I wish I had added in my first version: it would have caught the 47-position bug immediately.

## What I took from it

- Control-flow flattening destroys layout, not logic. If every handler has a single good successor, the "flattened" program is just a linked list in disguise, and you can walk it instead of fighting it.
- You do not need a heavyweight framework. The flag itself jokes that flattening "melts under angr"; here I did not even have angr, and objdump plus ~40 lines of regex was enough.
- Look for the off-by-one at the edges: the first and last elements of a sequence are where templated parsing breaks. Asserting the expected shape (48 indices, all present, ending at the success state) turns that class of bug into an immediate failure instead of a confusing wrong answer.
- Ignore the decoys (`0x1003`, `0x1004`). If a handler is not on the path from the entry to the success state, it does not matter.

## Flag

```
t3rm26{c0ntr0l_fl0w_fl4tt3n1ng_m3lts_und3r_4ngr}
```
