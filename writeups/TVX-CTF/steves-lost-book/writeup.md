# TVX CTF — Steve's Lost Book (Crypto)

**Prompt:** A page encoded by an Enderman "into a travel-safe alphabet". The challenge page says both `TVXCTF{...}` and `TVX{...}` are accepted.
**File:** `Steves_Lost_Book.txt`, containing `VFZYQ1RGe3N0ZXZlX2ZvdW5kX3RoZV9oaWRkZW5fY2hlc3R9`.
**Flag:** `TVXCTF{steve_found_the_hidden_chest}`

"Travel-safe alphabet" was the only hint I needed — that's Base64. One command:

```bash
echo 'VFZYQ1RGe3N0ZXZlX2ZvdW5kX3RoZV9oaWRkZW5fY2hlc3R9' | base64 -d; echo
```

It decodes straight to `TVXCTF{steve_found_the_hidden_chest}`, which the page accepts as-is (the `TVX{...}` variant would be fine too).

## What I took from it

- "Travel-safe alphabet" is just a fancy way of saying Base64.
- Decoding gave the flag directly; there was no second layer to chase.
