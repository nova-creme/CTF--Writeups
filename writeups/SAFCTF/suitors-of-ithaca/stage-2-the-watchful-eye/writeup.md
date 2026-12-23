# OSINT Chain Stage 2 — The Watchful Eye (150 pts)

**Flag:** `safctf{watchful_eye_b2}`

Stage 2, 150 points. This one was a metadata hunt on a photo from the `outis-k` profile I found in stage 1.

## Digging the original upload

On the photos page, only the "Usual spot" cafe photo had a "Download original upload" link — so that was clearly the one worth grabbing. I pulled the original and ran `exiftool` over it:

```bash
curl -s http://54.72.82.22:8098/agora/u/outis-k/photos
# → only "Usual spot" (cafe photo) had a "Download original upload" link

curl -s http://54.72.82.22:8098/agora/photo/cafe/original -o original_cafe.jpg
exiftool original_cafe.jpg
```

The `User Comment` field held the flag: `safctf{watchful_eye_b2}`. But the same dump also gave me `Serial Number: 6021743`, `GPS Latitude: 38 deg 30' 24.58" N`, and `GPS Longitude: 40 deg 29' 31.07" W` — and I made a note of those, because they were clearly breadcrumbs for later stages.

Before moving on I checked that the extracted flag was byte-exact, with no hidden characters sneaking into the comment:

```bash
exiftool -UserComment original_cafe.jpg
exiftool -b -UserComment original_cafe.jpg | xxd | head -20
```

## What I took from it

- The "download original" link is usually where the interesting EXIF lives; thumbnails get stripped.
- A flag in `User Comment` can sit next to genuinely useful leads — the camera serial and GPS both paid off later.
- Piping the comment through `xxd` is worth the ten seconds when a flag looks slightly off.
