# InIt CTF — The Troll's Ticket (Misc, 200)

Misc, 200 points. Flag:

```
InIt{j0urney_4cr0ss_1ndia}
```

Files given: `IRCTC_Tatkal_Hack.pdf` (actually a zip), `outer_wordlist.txt`, and
`README.txt`.

This was a multi-stage trail: four cities, each one a JPEG hiding the next
archive appended after its JPEG end marker, unlocked with a password drawn from
the previous stage's wordlist.

## Gate 0 — the "PDF"

`IRCTC_Tatkal_Hack.pdf` opened as a password-protected zip (`unzip -l` showed
README/wordlist/jpg entries). I cracked it with the 88k-word
`outer_wordlist.txt` using Python's `zipfile`:

```python
import zipfile
zf = zipfile.ZipFile("IRCTC_Tatkal_Hack.pdf")
for w in open("outer_wordlist.txt"):
    try:
        zf.read("README.txt", pwd=w.strip().encode())
        print(w)
        break
    except Exception:
        pass
```

That gave me `railwaystationroyaljourney`, and inside were `delhi.jpg` and
`delhi_wordlist.txt`.

## Delhi

`delhi.jpg` was a real, viewable JPEG, but it had a zip appended after its `FFD9`
end-of-image marker. Python's `zipfile` handles that transparently — it scans
backward from EOF for the end-of-central-directory record. Opening `delhi.jpg`
as a zip listed `delhi.txt`, `mumbai.jpg` and `mumbai_wordlist.txt`, all
ZipCrypto-encrypted. The 17-word `delhi_wordlist.txt` cracked it:
`cholebhature`.

## Mumbai

Same trick. `mumbai.jpg` had a zip appended containing `mumbai.txt`,
`chennai.jpg` and `chennai_wordlist.txt`. The 15-word `mumbai_wordlist.txt` gave
`vada_pav`.

## Chennai

`chennai.jpg` → appended zip with `chennai.txt` and `kolkata.jpg`. The 15-word
`chennai_wordlist.txt` gave `mylapore`.

## Kolkata — format switch

`kolkata.jpg` had data after its EOI too, but this time it was **not** a zip —
`file` identified it as a POSIX tar archive. Extracting with `tar -xf` gave
`kolkata.txt`, `final_list.txt`, and `golden_diamond_ticket_locked.pdf`. That's
the "old-fashioned format" the note had warned about.

## The final ticket

The PDF was encrypted with standard PDF password protection, not a zip this
time. I brute-forced it with `pikepdf` against the 20-word `final_list.txt` and
got `peacock`. The decrypted PDF was the e-ticket, with the flag printed right
in its text.

The whole password chain:

```
railwaystationroyaljourney → cholebhature → vada_pav → mylapore → peacock
```

## What I took from it

- The "file within a file" chain leaned on three append tricks: zip-after-EOF
  (most common), tar-after-EOF (less common, and it breaks tools that only look
  for zip signatures), and PDF owner/user-password encryption at the end.
- Every wordlist was tightly scoped at 15–20 words, so brute force was always
  fast; only the first gate had a big dictionary.
- Don't trust the extension — the "PDF" was a zip, and the last JPEG hid a tar.
