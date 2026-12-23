# OSINT Chain Stage 3 — Alcinous Hall's Window (300 pts)

**Flag:** `safctf{alcinous_window_c3}`

Stage 3 is 300 points, and it cashed in the GPS coordinates I pulled out of the cafe photo in stage 2.

## From coordinates to a building

I fed the latitude and longitude into the atlas reverse endpoint:

```bash
curl -s "http://54.72.82.22:8098/atlas/reverse?lat=38%2030%2024.58%20N&lon=40%2029%2031.07%20W"
# → confirmed cafe location on the map (Calypso's Rest Cafe) and
#   revealed the full map SVG, including a labeled POI: "Alcinous Hall - 41 Ithaca St"

curl -s http://54.72.82.22:8098/atlas/confirm
# → showed the confirm form (expects a "building" POST field)

curl -s -X POST http://54.72.82.22:8098/atlas/confirm \
  -d "building=Alcinous Hall"
```

That confirmed the cafe as Calypso's Rest Cafe, and the full map SVG it returned had a labeled POI: "Alcinous Hall - 41 Ithaca St". The confirm form wanted a `building` field, so I posted `Alcinous Hall` to it. It came back with `"Confirmed. The IR lead has verified the location."` and the flag right there.

## What I took from it

- Coordinates from EXIF are meant to be used — a reverse-geocode endpoint turned them into a named place.
- Don't just read the map response for the obvious answer; the SVG had an extra labeled POI that was the actual target.
- Read the form to learn its field name (`building`) before crafting the POST.
