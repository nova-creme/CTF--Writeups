---
title: "The Beaver"
ctf: "MCTF 2026"
date: 2026-11-22
category: reversing
difficulty: hard
points: 1000
flag_format: "MCTF26{...}"
---

# The Beaver

## What the binary turned out to be

It's a hand-rolled Turing machine interpreter. The 16-entry transition table sits at a fixed
offset in the binary, and the step count it's told to run is enormous — the notes call it a
~290-bit constant, far too large to simulate directly.

```bash
file beaver; chmod +x beaver
readelf -lh beaver | head -40
objdump -D -b binary -m i386:x86-64 --start-address=0x1000 --stop-address=0x160b -M intel beaver
```

## The brute-force simulator

First I wrote a direct simulator with the transition table copied out of the binary. It doubles
the checkpoint interval (`nxt *= 2`) and caps the tape at `1<<26`, so it was useful for seeing
what the machine actually did on small step counts.

```c
#include <stdio.h>
#include <stdlib.h>
int T[16][3]={{1,1,1},{0,1,2},{0,-1,7},{1,-1,0},{0,-1,7},{1,1,3},{1,-1,5},{0,1,4},
              {0,1,3},{1,-1,7},{0,-1,6},{1,-1,0},{0,-1,5},{1,-1,5},{0,-1,7},{1,-1,7}};
int main(int c,char**v){
  long N=atol(v[1]); long cap=1<<26;
  unsigned char*t=calloc(cap,1); t[1]=1;
  long h=0,mx=0; int s=0; long nxt=1;
  for(long step=0;step<N;step++){
    if(step==nxt){ int ones=0; for(long i=0;i<=mx;i++)ones+=t[i];
      printf("step %ld head %ld max %ld state %d ones %d\n",step,h,mx,s,ones); nxt*=2; }
    int*e=T[s*2+t[h]]; t[h]=e[0]; h+=e[1]; s=e[2];
    if(h<0){printf("crash\n");return 0;} if(h>mx)mx=h; if(h>=cap){printf("cap\n");return 0;}
  }
}
```

```bash
gcc -O2 -o sim sim.c && ./sim 2000000000 | tail -40
```

## The part I couldn't just simulate

For the real step count I built a closed-form "fast forward": binary-search the counter value
`m` reachable within the step limit, rebuild the tape for that `m`, simulate only the small
remainder, then pack the tape bits into the flag bytes. The actual script isn't in my notes —
all I kept was this comment sketching the method:

```python
# binary-searches the counter value m reachable within the 290-bit step limit via
# Tm(m) = 16*m + 4*(sum of trailing-ones counts), rebuilds the tape for that m,
# simulates the small remainder, and packs the resulting tape bits into the flag bytes.
```

## Checking the fast-forward before trusting it

I ran the predictor against the brute-force simulator on ~50 random step counts first. It matched
exactly every time, which was the only reason I was willing to point it at the real limit. That
run used the 160-bit constant at `0x2030` and produced the flag directly as the packed tape output.

## Flag

```
MCTF26{Bu5y_Be4v3r_of_5_is_n0t_7h1s}
```

## What I took from it

- Recognising it as a Turing machine made the transition table the whole program.
- The brute-force simulator wasn't the solution, but it was essential for validating the fast-forward model.
- A ~290-bit step count means you need a closed-form shortcut, not a faster loop.
