---
title: "SSH: The Secure Network"
ctf: "MCTF 2026"
date: 2026-11-20
category: pwn
difficulty: medium
points: N/A
flag_format: "MCTF26{...}"
---

# SSH: The Secure Network

## Getting onto the box

A fresh Martina CTF SSH server was stood up for this one: host `10.240.5.239`, user
`martins:p455w0rd!`. The task was to take the fresh server, work it, and recover the flag.

```bash
# SSH connection
ssh -o StrictHostKeyChecking=no martins:p455w0rd!@<host> <challengeprovided-service>

# netcat submission pattern used for the challenge services
printf '6 7 8 6 3 2\n' | nc -w 60 <host> <port>
```

## The part my notes don't cover

My notes for this one are thin: they say to carry out the server-side update/fix exercise and
read the flag it guards, but they don't spell out the individual steps. So that's honestly all I
can reconstruct here.

## Flag

```
MCTF26{Th1s_w45_supp0s3d_t0_b3_4_s3cure_n37w0rk}
```

## What I took from it

- The credentials were handed over (`martins:p455w0rd!`), so the work was on the server side.
- The flag text — "This was supposed to be a secure network" — is the whole joke of the challenge.
- Even a thin set of notes is enough to reconstruct what the target was: a fresh box to work over SSH.
