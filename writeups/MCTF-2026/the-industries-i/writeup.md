---
title: "The Industries (I)"
ctf: "MCTF26"
date: 2026-11-20
category: web
difficulty: easy
points: 1000
flag_format: "MCTF26{...}"
---

# The Industries (I)

## The role cookie was just base64

The homepage handed out `Set-Cookie: role=Z3Vlc3Q=`, which is base64 for `guest`. There was no signature and no server-side secret — the comment in the navigation spelled out that admin API access still hung off that same link. So I replaced the value with `YWRtaW4=` (base64 of `admin`) and hit `/admin` again. It went from 403 to 200. That was the whole auth bypass.

## The flag was in two pieces

Once I was in, the flag wasn't sitting in one place. `/history` had it in an HTML comment:

```html
<!-- ... I'll just leave half of my password here ... MCTF26{w3Lc0m3_ -->
```

The other half was in `/admin`:

```html
<div class="flag">t0_Th3_Gu1ld}</div>
```

The comment even says "I'll just leave half of my password here" — cheeky, but it tells you exactly what to look for. Concatenate the two halves and you've got the flag.

## The flag

```
MCTF26{w3Lc0m3_t0_Th3_Gu1ld}
```

## What I took from it

- Decode cookies before assuming they're signed; `guest`/`admin` in plain base64 is an invitation.
- Read the HTML comments — half the flag was in one on `/history`, and the nav comment pointed at the role cookie.
- When a page says "half," go find the other half instead of staring at the first one.
