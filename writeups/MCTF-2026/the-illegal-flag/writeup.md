---
title: "The Illegal Flag"
ctf: "MCTF 2026"
date: 2026-11-22
category: crypto
difficulty: hard
points: 1000
flag_format: "MCTF26{...}"
---

# The Illegal Flag

## One huge number and no key anywhere

The "ciphertext" is a single enormous decimal integer. With this filed under crypto my first instinct was RSA — go find `n`, find `e`, factor something. But there was no modulus, no exponent, no second blob. Just one number. That's when I thought to check whether it was a file wearing a decimal disguise rather than a cipher at all.

## Turning it back into bytes

```python
s = open('illegal_flag').read().strip()
n = int(s)
print(len(s), n.bit_length())              # 3788 12583
b = n.to_bytes((n.bit_length() + 7) // 8, 'big')
print(b[:16].hex())                        # 7f454c46...  = ELF magic
open('flag.elf', 'wb').write(b)
```

`3788` digits, `12583` bits, and the first bytes are `7f454c46...` — ELF magic. So the integer was just the raw bytes of an executable, written out in base 10 — the flag wasn't a string in the binary, it's decoded from the executable's own data section.

## Reading the ELF instead of running it

```bash
file flag.elf
readelf -h flag.elf
readelf -lS flag.elf
```

It's a small static x86-64 binary. I disassembled the code region rather than executing it, and looked straight at the data it was working with:

```bash
objdump -D -b binary -m i386:x86-64 --start-address=0x120 --stop-address=0x16c flag.elf
xxd -s 0x180 -l 0x25 flag.elf
```

The code XORs each of the `0x25` bytes at file offset `0x180` with `0x5a`, writes them to stdout, prints a newline and exits. So I just did the same thing statically:

```python
python3 -c "d=open('flag.elf','rb').read()[0x180:0x180+0x25]; print(bytes(b^0x5a for b in d).decode())"
```

Out comes the flag. I never had to run the downloaded program at all, which felt like the right call for a binary that showed up as a number.

## The flag

```
MCTF26{Y0u_w0uld_n07_d0wnl04d_a_fl4g}
```

## What I took from it

- A blob with no key or parameters might be a file in disguise — `to_bytes`, then `file`, before I reach for RSA.
- `ELF magic` in the first bytes settles the question immediately.
- Static disassembly beat executing an untrusted binary here, and was less work.
