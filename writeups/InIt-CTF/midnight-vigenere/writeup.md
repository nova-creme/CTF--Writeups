# InIt CTF — The Midnight Key

Crypto, classical cipher. All I had was a forum post (text only):

Ciphertext: `UvLg{d1m3u3k3_i4a_q0g_bn3_4uli3z}`

The hint was "The key is the hour when everything goes quiet." Flag format
`InIt{...}`.

The flag:

```
InIt{v1g3n3r3_w4s_n0t_th3_4nsw3r}
```

Midnight points at the word `midnight`, so that's the Vigenère key — values
`12 8 3 13 8 6 7 19`, repeating across letters only. Digits and the `{`, `}`,
`_` characters pass through untouched, which is why the ciphertext kept the
flag's shape. Decryption is `P = C − K` per letter:

| Ciphertext | Key window | Plaintext |
|------------|------------|-----------|
| `UvLg` | `midn` | `InIt` |
| `d1m3u3k3` | `ightmi` | `v1g3n3r3` |
| `i4a` | `gh` | `w4s` |
| `q0g` | `dn` | `n0t` |
| `bn3` | `ig` | `th3` |
| `4uli3z` | `htmi` | `4nsw3r` |

I validated the key against the known plaintext prefix: `UvLg − midn = InIt`
matches the flag format exactly, 4 out of 4 letters, roughly 1/26⁴ odds of that
happening by chance. Good enough for me.

The flag's punchline is the cipher itself: *vigenere was not the answer* — well,
it was, but the joke is that a "key = hour" riddle resolves to Vigenère.

## What I took from it

- A riddle-style hint ("the hour when everything goes quiet") often maps to a
  literal word used as the key — here, `midnight`.
- Only advancing the key on letters (and skipping digits/punctuation) is a
  common classical-cipher convention; it preserves the flag's punctuation.
- Validating against `InIt` before decoding the whole thing saved me from
  second-guessing the key window.
