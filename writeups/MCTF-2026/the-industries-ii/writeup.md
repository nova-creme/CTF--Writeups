---
title: "The Industries (II)"
ctf: "MCTF26"
date: 2026-11-20
category: web
difficulty: easy
points: 1000
flag_format: "MCTF26{...}"
---

# The Industries (II)

## The forgeable cookie is gone

This is the rebuilt version of the first site. The plain base64 `role` cookie has been swapped for a proper Flask signed session and a login form, so the old `YWRtaW4=` trick doesn't apply anymore. Hitting `/admin` now just redirects me to `/login`, which POSTs `username` and `password` back to `/login`.

## The "psychic attack" is theatre

The pages inject a "Psychic Attack" popup with a random `setTimeout` delay of 3–6 seconds. I expected it to mess with the session or lock me out somehow, but it's pure client-side JavaScript. It never touches the server-side session, so at most it's an annoyance while I'm reading the page.

## What actually worked: `admin:admin`

I tried the default pair and it was accepted:

```
POST /login
username=admin&password=admin
```

That came back with a `302`, `Set-Cookie: session=...; HttpOnly; Path=/`, and a redirect to `/admin`. The authenticated page has the flag sitting in a div:

```html
<div class="flag">MCTF26{p5ycH1c_d3S7R0y3d}</div>
```

Less clever than the first one, but at least the cookie was signed this time.

## The flag

```
MCTF26{p5ycH1c_d3S7R0y3d}
```

## What I took from it

- Try the obvious credentials before building anything fancy; `admin:admin` was still live.
- Client-side popups are not an auth control — I ignored the "psychic" warning and nothing broke.
- Comparing this against part I is useful: the fix addressed the cookie, not the default password or the flag placement.
