---
title: "PwnIntro"
ctf: "MCTF 2026"
date: 2026-11-20
category: pwn
difficulty: easy
points: N/A
flag_format: "MCTF26{...}"
---

# PwnIntro

## What the binary was doing

The binary is `/home/novacreme/Downloads/galaxy/pwnintro`, built from `main.c`. It declares
`char buf[32]` but then reads `0x100` bytes into it with `read(STDIN, buf, 0x100)` (in the source,
`read(STDIN_FILENO, buf, 0x100);`). That's a straight stack overflow: send more than 32 bytes and
the overflow reaches the saved return address, where I can redirect execution to `cast_spell`.

```c
#include <stdio.h>
#include <unistd.h>

void cast_spell() {
    puts("MCTF26{FAKE_FLAG_FOR_TESTING}");
}

void read_input() {
    char buf[32];
    puts("Input your payload: ");
    read(STDIN_FILENO, buf, 0x100);
}

int main(void) {
    read_input();
    return 0;
}
```

## The fake flag in the source

One thing to watch: the local `cast_spell` prints `MCTF26{FAKE_FLAG_FOR_TESTING}`. That's a decoy
for local testing, not the real flag. The service prints the real one when execution lands in
`cast_spell`.

I didn't keep a separate exploit script for this one — the only code I have from it is the
challenge's `main.c` above.

## Flag

```
MCTF26{tH4t_was_4actU4lLy_v3rY_s1mpl3}
```

## What I took from it

- A 32-byte buffer with a `0x100`-byte `read` is about as direct an overflow as it gets.
- It was a plain stack overflow / ret2win-style overwrite — redirect to the existing function rather than doing anything clever.
- The flag baked into the local source was a decoy — the service had the real one.
