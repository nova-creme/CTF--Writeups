---
title: "Verifier"
ctf: "T3rmin$tord CTF 2026"
date: 2026-12-04
category: reverse
difficulty: easy
points: 100
flag_format: "t3rm26{...}"
author: "novacreme"
---

# Verifier

MeridianPay's old licence verifier. A small, not-stripped x86-64 ELF that takes
a licence key as `argv[1]` and only prints the flag once the key checks out.
The blurb said the flag was already sitting in the binary, just scrambled, and
that was pretty literal: it is 46 bytes of XORed data in `.data`.

## Strings and symbols

I started with the usual `file` and `strings`. The binary wasn't stripped, so
`check_licence` and `reveal` were right there in the symbol table, and the
visible strings gave away the interface:

```text
Licence valid. Flag: %s
MeridianPay licence verifier
Usage: %s <licence-key>
Invalid licence key.
```

No flag in the strings output. I tried running it with something on stdin:

```bash
./verify <<< "TEST"
# MeridianPay licence verifier
# Usage: ./verify <licence-key>
```

Right, `argv[1]`, not stdin. That was a quick dead end.

`main` is straightforward: it checks `argc == 2`, calls
`check_licence(argv[1])`, and only calls `reveal()` when that returns non-zero.
No surprise there.

I did waste a minute on objdump. I ran:

```bash
objdump -d -M intel --disassemble=check_licence --disassemble=reveal verify
```

and only got `check_licence`. Passing two `--disassemble` flags doesn't give you
both functions, so for a moment I thought `reveal` wasn't a real function or had
been folded into something else. Running `--disassemble=reveal` on its own
fixed that.

`check_licence` turned out to be a single `strcmp`. It loads the local symbol
`licence` at `0x402018`, which is the string `MP-LIC-7788-KE`:

```asm
401152: mov    rax,QWORD PTR [rbp-0x8]
401156: lea    rdx,[rip+0xebb]        # 402018 <licence>
40115d: mov    rsi,rdx
401160: mov    rdi,rax
401163: call   401050 <strcmp@plt>
```

So the gate is just `MP-LIC-7788-KE`. No transformation, no anti-debug.

`reveal` is the part that matters. It sets two values on the stack:
`0x2e` (46) and `8`. Then it loops 46 times, reading a byte from `enc` at
`0x404040`, reading a byte from `key` at `0x402008` using `i % 8`, XORing them,
and storing the result in a stack buffer. After the loop it writes a null byte
at `buffer[46]` and calls:

```asm
lea    rax,[rip+0xe22]        # 402027 <licence+0xf>
# "Licence valid. Flag: %s\n"
```

Dumping `.data` at `0x404040` showed the scrambled bytes:

```text
404040 1900005c 56074f16 5d412d00 176e5e1b
404050 58472d01 0657411d 0e070600 545f6b00
404060 5d472d02 0a524617 1d474301 0a4c
```

And `.rodata` at `0x402008` had the eight-byte key:

```text
402008 6d337231 6431346e        m3r1d14n
```

`m3r1d14n` — very Meridian. The loop's `% 8` matches the eight-character key
exactly. At this point the "scrambled" wording made sense; it was repeating-key
XOR, not real encryption.

I ran the binary with the recovered licence key to see what it printed:

```console
$ ./verify 'MP-LIC-7788-KE'
Licence valid. Flag: t3rm26{x0r_1s_ju5t_0bfusc4t10n_n0t_3ncrypt10n}
```

To make sure I wasn't just trusting the binary's own output, I decoded the 46
bytes straight from the file. The `.data` section starts at vaddr `0x404020`
and file offset `0x3020`, so `enc` at `0x404040` is file offset `0x3040`.
Reading `0x2e` bytes from there and XORing with `m3r1d14n` produced the same
46-character string. The dump's last line is only 14 bytes long, which adds up
to 46 exactly; there is no stored null terminator, `reveal` appends it.

The script I used is in `scripts/verify/solve.py` and takes the binary path as
its argument:

```python
#!/usr/bin/env python3
"""Decode the flag hidden in the t3rm26 'Verifier' binary."""
import sys

ENC_OFFSET = 0x3040  # enc at vaddr 0x404040; .data vaddr 0x404020 -> file offset 0x3020
ENC_LENGTH = 0x2E    # 46 bytes
KEY = b"m3r1d14n"    # key at vaddr 0x402008


def main() -> int:
    if len(sys.argv) != 2:
        print(f"usage: {sys.argv[0]} <path-to-verify>", file=sys.stderr)
        return 1

    with open(sys.argv[1], "rb") as f:
        data = f.read()

    enc = data[ENC_OFFSET:ENC_OFFSET + ENC_LENGTH]
    if len(enc) != ENC_LENGTH:
        print("error: binary is too short", file=sys.stderr)
        return 1

    flag = bytes(b ^ KEY[i % len(KEY)] for i, b in enumerate(enc))
    print(flag.decode())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

## What I took from it

- The "scrambled" hint was doing a lot of work here: a repeating 8-byte XOR key
  behind a hardcoded `strcmp` licence check is obfuscation, not encryption.
- The binary was not stripped, so the symbol names led straight to the check and
  to the reveal function.
- The stdin test only failed because the program expects `argv[1]`; the binary
  didn't need dynamic analysis after `reveal` was disassembled.

## Flag

```text
t3rm26{x0r_1s_ju5t_0bfusc4t10n_n0t_3ncrypt10n}
```
