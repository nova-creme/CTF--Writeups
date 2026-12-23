---
title: "The Fortune Teller (I)"
ctf: "MCTF 2026"
date: 2026-11-20
category: reverse
difficulty: medium
points: 1000
flag_format: "MCTF26{...}"
---

# The Fortune Teller (I)

## A gate that was never going to open

I took the binary apart and followed `main`, which calls `gen1` through `gen4`. The interesting problem wasn't any of the generators — it was the global `worthy` at `0x40403c`. It lives in `.bss`, and nothing in the program ever writes to it. It's just zero, forever.

Inside `gen3`, the check at `0x40159a` is `jne 0x4015a2`. Since `worthy == 0` the jump gets taken into the "not worthy" branch, which calls `exit(1)`. So the decryption routine that would produce the fortune is sitting there, fully reachable in principle, and the program refuses to run it because of a flag that can never be set. At that point it's not a puzzle about the check anymore, it's just a one-byte patch.

## The patch, plus shutting `sleep()` up

Flip the conditional at file offset `0x15a2` from `jne` to `jmp`, then preload a stub `sleep()` so `gen4` stops dragging its feet and prints right away:

```bash
# 0x75 = jne, 0xeb = jmp at file offset 0x15a2
printf '\xeb' | dd of=fortuneteller_patched bs=1 seek=$((0x15a2)) conv=notrunc

cat > nosleep.c <<'EOF'
int sleep(unsigned int s) { return 0; }
EOF
gcc -shared -fPIC -o nosleep.so nosleep.c

LD_PRELOAD=./nosleep.so ./fortuneteller_patched
```

That prints the flag. The flag text itself is a little smug about how simple it was — fair, I suppose.

## The flag

```
MCTF26{tH4t_w4s_4actU4lLy_v3rY_s1mpl3}
```

## What I took from it

- Check whether a gate's condition is ever actually writable before trying to satisfy it.
- A never-written `.bss` global is a patch target, not an input.
- Stubbing a sleeping function with `LD_PRELOAD` is a quick way to stop waiting on a binary that's clearly done computing.
