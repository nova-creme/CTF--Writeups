# SAFCTF — Prism Orchestra

- **Category:** Binary side-channel (ltrace)
- **Source:** reconstructed from `Documents/CTF-SOLNS.odt` (original solve notes)
- **Flag:** `safctf{MVRKQ2APHL7WPM78}`

This is another one pulled from my `Documents/CTF-SOLNS.odt` notes. It was a local binary side-channel problem: I needed to recover a 24-character receipt, and just running the binary with ordinary input failed an immediate length check. So guessing was out — I had to watch what it did inside.

## Breaking it open with ltrace

I used a Python driver around `ltrace` to instrument the binary and map out its internal permutation cipher. The lever was the `memcmp` call: by mutating input bytes one at a time and watching the comparison output, I could work out which input positions affected which compared bytes. Bit by bit that reconstructs the expected value — a classic comparison oracle, except here the transform was a deterministic permutation, so once a byte landed correctly it stayed correct.

With the exact 24-character receipt recovered, I submitted it to the challenge API and got the flag. No need to reverse the whole binary by hand; `ltrace` was enough given there was no source.

## Result

`safctf{MVRKQ2APHL7WPM78}`

## What I took from it

- When a length check blocks normal input, instrument the binary instead of brute-forcing the whole string.
- `memcmp` is a comparison oracle — mutating one byte at a time leaks which positions matter.
- A deterministic permutation makes byte-by-byte recovery reliable; `ltrace` is sufficient when source isn't available.
