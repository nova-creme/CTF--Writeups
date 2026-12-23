---
title: "Gadget's Crackme"
ctf: "L3m0nCTF"
date: 2026-11-29
category: reverse
difficulty: easy
points: 125
flag_format: "L3m0n{...}"
author: "novacreme"
---

# Gadget's Crackme

## What the binary was asking for

`gadgets_crackme` is a non-stripped x86-64 ELF, which made this one pleasant — I could go straight to the symbols instead of hunting for the check routine by hand. It prompts with `[Gadget's Workshop] Insert the key-code:` and wants a 39-character code.

I ran the usual triage:

```bash
file gadgets_crackme
nm gadgets_crackme | grep -i lock
objdump -d -M intel --no-show-raw-insn --disassemble=check gadgets_crackme
```

`nm` gave me a `check` symbol, so I disassembled it. It calls `strlen` and insists on exactly `0x27` bytes, then walks the whole buffer. The comparison is just a fixed table XORed with one byte:

```c
if (input[i] != (lock[i] ^ 0x05))
    return 0;   /* *BZZT* Wrong key-code. */
```

## Pulling the lock table out

The table is a local buffer in the `.data` section at virtual address `0x404060`, file offset `0x3060`, holding 39 bytes. I read them straight out of the file and XORed them:

```bash
python3 - <<'PY'
d = open('gadgets_crackme', 'rb').read()
lock = d[0x3060:0x3060 + 0x27]
print(''.join(chr(b ^ 0x05) for b in lock))
PY
```

The decoded string started with `L3m0n{`, which confirmed both the key (`0x05`) and the offset.

## Checking the answer

I fed the decoded string back into the binary:

```bash
echo 'L3m0n{ab2434bb9a56f5a72e6975e42cc3314c}' | ./gadgets_crackme
```

And it said:

```text
*click* The lock opens. That key-code is the flag!
```

## The flag

```
L3m0n{ab2434bb9a56f5a72e6975e42cc3314c}
```

## What I took from it

- A non-stripped symbol table is a gift; `nm ... | grep -i lock` pointed right at the comparison routine.
- A single-byte XOR against a static table is only as secret as the table — once I found it in `.data`, the check had no teeth.
- I ran the recovered key back through the binary on principle, and the `*click*` line was the proof I hadn't misread an offset.
