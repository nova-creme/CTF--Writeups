# InIt CTF — Known Plaintext PRNG

Crypto, flag format `InIt{...}`. Two files: `encrypt.py` and `flag.enc`.

The flag:

```
InIt{kn0wn_pl41nt3xt_4tt4cks_4r3_c00l}
```

Reading `encrypt.py`, the important details were: the key starts as 4 random
bytes from `os.urandom(4)`, so the search space is only 2^32; the update is
`key = (key * 1103515245 + 12345) & 0xFFFFFFFF`, with fixed public constants;
and the last block is truncated rather than padded in the output, so the
ciphertext ends up the same length as the flag.

That last part matters. Because the flag format is known, I know the first
plaintext block is `InIt`. XOR is its own inverse, so `key0` is just the first
ciphertext block XOR `InIt`. Then I run the LCG forward and XOR each block with
the current key:

```python
d = open("flag.enc", "rb").read()
k = int.from_bytes(d[:4], "big") ^ int.from_bytes(b"InIt", "big")
out = b""
for i in range(0, len(d), 4):
    c = d[i:i+4]
    out += (int.from_bytes(c.ljust(4, b"\0"), "big") ^ k).to_bytes(4, "big")[:len(c)]
    k = (k * 1103515245 + 12345) & 0xFFFFFFFF
print(out.decode())
```

The `ljust(4, b"\0")` and the slice at the end handle that truncated last block
without padding it back into the plaintext.

## What I took from it

- A known plaintext prefix hands you the key stream's seed directly — no
  brute force over 2^32 needed.
- The LCG is linear and invertible anyway, so it was never a secure key
  generator, even without the known prefix.
- Checking how the final block is handled (truncated vs padded) saved me from
  chasing a decoding bug that wasn't one.
