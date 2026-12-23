# InIt CTF — Double-encoded string

Misc/crypto, flag format `InIt{...}`. All I got was one intercepted string:

`VmFWZ3tlMGdfZ3UzYV9vNjRfMWZfYTBnX2YzcGhlMWdsfQ==`

The flag:

```
InIt{r0t_th3n_b64_1s_n0t_s3cur1ty}
```

The `==` padding and the A-Z/a-z/0-9 character set screamed Base64, so I decoded
it first:

```
VaVg{e0g_gu3a_o64_1f_a0g_f3phe1gl}
```

Now the braces, underscores and digits were unchanged and only the letters were
scrambled, so it was some letter substitution. The `VaVg` at the front against
the known `InIt` prefix gave me the shift: V→I, a→n, V→I, g→t — that's 13, so
ROT13. Applying it to the whole string dropped out the flag.

```python
import base64, codecs
s = "VmFWZ3tlMGdfZ3UzYV9vNjRfMWZfYTBnX2YzcGhlMWdsfQ=="
print(codecs.decode(base64.b64decode(s).decode(), "rot13"))
```

Honestly CyberChef's Magic operation would've solved this in one click. I did it
by hand because the two layers were obvious once the Base64 came off.

## What I took from it

- Encodings aren't encryption, and stacking two keyless ones adds nothing.
- The `==` padding plus the alphabet is usually enough to spot Base64 on sight.
- A known flag prefix is a free oracle for figuring out a substitution shift.
