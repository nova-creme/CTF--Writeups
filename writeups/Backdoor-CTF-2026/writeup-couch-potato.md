# Couch Potato — Backdoor CTF 2026

**Category:** Misc · **Points:** 484
**Flag:** `flag{vanilla_sponge_cake_topped_with_whipped_cream_and_berries}`

You get public.zip with three files: living_room.sr (a sigrok capture of an IR receiver and HDMI-CEC), remote_codes.txt (the TV manual's remote codes) and teletext.t42 (a raw Teletext capture). Grandpa pressed buttons on a remote while Teletext was on screen, and you have to work out which page, and which subpage, he was looking at.

The script at the end is stitched together from the scratch scripts I actually ran. I haven't run it as one file, so treat it as a clean reconstruction.

## Decoding the remote (IR)

living_room.sr is a zip of raw logic samples at 100 kHz, 2 channels (IR, CEC), 120 s long. The IR channel is already demodulated, so it's just edges. The half-bit is about 89 samples, which is 889 µs, so this is RC-5 (14 bits: 2 start, toggle, 5 address, 6 command).

My first decode mostly worked. Pressing a key sends a burst of repeat frames with the same toggle bit, so I collapsed repeats by toggle bit. Key timeline (addr/cmd from the decoder, names from remote_codes.txt):

| t (s) | Key |
|---|---|
| 3.0 / 5.2 | VOL+ |
| 8.0 | PROG+ |
| 10.4 | digit 0 |
| 12.0 | TEXT |
| 13.0 | GREEN |
| 14.1 | 5 |
| 15.3 | "5" with system address 5 |
| 16.0 | 5 |
| 17.2 | 2 |
| 19.0 | RED |
| 31.5 / 37.5 / 45.5 / 46.5 | HOLD / REVEAL / REVEAL / HOLD |
| 50.0, 55.0 | SIZE, SIZE |
| 73.0 / 79.0 / 87.0 / 88.0 | HOLD / REVEAL / REVEAL / HOLD |
| 100.0 | VOL- |

Trap #1: the frame at 15.3 s has a different system address, so it's another remote's "5" and must be ignored. Without that, you type 5-5-5-2. Ignoring it gives 5, 5, 2 → page 552.

## Reading the Teletext

teletext.t42 is 42-byte packets: 2 Hamming 8/4 address bytes, then 40 bytes of odd-parity data. I parsed it into pages and checked for parity or Hamming errors. There were none, so there's nothing hidden in the parity bits. (I did think about that, because of the "hidden bit" wording.)

Services found:

- Decimal pages: 100–106, 200, 300, 470, 552, 555, 600
- Five hex pages: 3C9, 4F0, 5A1, 6B2, 7E1, each with 24 rotating subpages

The page-100 header clock runs 21:04:00 → 21:07:26 at a constant 4 headers per second. There are no discontinuities and no ad-break marker in the Teletext itself.

Fastext links (row 27). My first decode of the magazine bits was wrong. It gave nonsense like 700 for an "Index" link. The fix was that M2/M3 are bits 2–3 of the S4 nibble, not 1–2. After the fix:

- Page 552 (a quiz) has red → 7E1, green → 5A1, yellow → 6B2, cyan → 4F0.
- Page 100's green "Extra" → 3C9. Page 555's red "Lucky" → 3C9 too.

So TEXT → GREEN → 3C9 (a detour), then 552 → RED → 7E1.

Decoy #1: page 555 has a concealed flag{coffee_velvet_muffin} right there on a normal page. It's too easy and it's wrong.

## The hex pages

The hex pages use block-graphics characters to draw 3-row-tall text. I wrote a sixel renderer, mapping each 2×3 cell to bits 1, 2, 4, 8, 16 and 64, and read the result as ASCII art. Tesseract on the upscaled bitmaps was a decent first pass but noisy (flagivanilla, _LoFrFed). For the final strings I read the ASCII art directly.

Each subpage shows three 12-character lines, and every subpage is either:

- a head like flag{vanilla_sponge_cake_topped,
- a tail like _with_whipped_cream_and_berries}, or
- empty ("no answer on this page").

So one flag needs two subpages, a head plus a tail. That matches the two HOLD/REVEAL sequences. But there are about 120 subpages, so most head/tail pairs make a plausible-looking dessert flag, and the timing has to pick the right pair.

## Syncing the capture with the Teletext clock

This was the hard part. I spent a while on dead ends:

Guess 1: assume logic t=0 is the start of the t42 (21:04:00). That gives two heads (sub 19 and sub 1), which is impossible.

Rabbit hole: I decoded the CEC channel (Set OSD String messages #1 21:05:00, #2 PGCRC8 …, #3 HIDDEN ROW, plus extra variants) and tried to make "PGCRC8" mean something. I ran CRC-8 over strings, page bytes, page IDs and several polynomials. Nothing ever matched, and I'm not sure what the hint actually refers to.

What cracked it was decoding the CEC ACK bits. In CEC, the ACK bit after the last byte is pulled low by a receiver that accepts the frame. Most OSD messages were NACKed (nobody acknowledged them), and only a few were accepted:

- #1 21:05:00 at capture time 20.0 s: ACKed
- #2 PGCRC8 07: ACKed
- #3 HIDDEN ROW: ACKed
- The extras (21:05:47, PGCRC8 12, 21:04:29): NACKed, so they're decoys

That ACKed 21:05:00 at t=20 s gives the sync: teletext seconds from start = logic t + 40 s.

Trap #2: using the NACKed 21:05:47 instead (offset 26) also yields a head + tail pair, i.e. a different, perfectly valid-looking flag. The ACK bit is what separates real from fake. Other offsets gave head+head or tail+head pairs.

## Which subpages were frozen

With the offset, the HOLD presses land at:

- 31.5 s → teletext 71.5 s → 7E1 was on subpage 1
- 73.0 s → teletext 113 s → 7E1 was on subpage 6

I checked the packet positions: sub 1 is on air from about packet 2606 to 2873, and sub 6 from 4153 to 4412. Both HOLDs sit well inside those windows, and the answer didn't change for offsets of 39 to 41 s. So the frozen subpages are:

- Hold #1 (revealed): flag{vanilla / _sponge_cake / _topped
- Hold #2 (revealed): _with_whippe / d_cream_and_ / berries}

Together: flag{vanilla_sponge_cake_topped_with_whipped_cream_and_berries}

## Loose ends I couldn't tie off

- I never worked out what "PGCRC8 07" is a checksum of.
- PROG+ is at 8.0 s on IR but its forwarded CEC key is at 9.0 s, while GREEN and RED forward within 60 ms. I don't know why.
- I didn't pin down the ad-break window precisely. I just treated both reveal sequences as part of it, because only a head plus a tail forms a flag.
- The platform accepted this flag; there was nothing offline I could check against.

## Solve script

```python
#!/usr/bin/env python3
# couch potato solve (reconstruction). Needs: numpy. Run next to public.zip contents.
import zipfile, re, numpy as np

# ---------- 1. sigrok capture -> two channels @100kHz ----------
z = zipfile.ZipFile("living_room.sr")
raw = b"".join(z.read(n) for n in sorted(n for n in z.namelist() if n.startswith("logic-1-")))
d = np.frombuffer(raw, dtype=np.uint8)
ir, cec = d & 1, (d >> 1) & 1
FS = 100_000

# ---------- 2. RC-5 decode (IR is demodulated: idle high) ----------
def edges(s): return np.flatnonzero(np.diff(s.astype(np.int8))) + 1
T = 177.78
idx = edges(ir)
keys, i = [], 0
while i < len(idx):
    t0 = idx[i]
    bits = [1 - int(ir[int(round(t0 + k*T + T/4))]) for k in range(14)]
    tog, addr = bits[2], int("".join(map(str, bits[3:8])), 2)
    cmd = int("".join(map(str, bits[8:14])), 2) + 64 * (1 - bits[1])
    keys.append((t0 / FS, addr, cmd, tog))
    j = i
    while j < len(idx) and idx[j] < t0 + 14*T + 0.6*T: j += 1
    i = j
# collapse auto-repeats (same toggle+cmd close together) into presses
presses, last = [], None
for t, a, c, tg in keys:
    if last and (a, c, tg) == last[1:] and t - last[0] < 0.3: last = (t, a, c, tg); continue
    presses.append((t, a, c)); last = (t, a, c, tg)
HOLD = 41  # from remote_codes.txt (teletext keys use system address 2)
holds = [t for t, a, c in presses if a == 2 and c == HOLD][0::2]   # "hold on" presses
print("HOLD-on presses at", holds)          # ~31.5 and ~73.0

# ---------- 3. CEC decode with ACK bits ----------
ce = edges(cec); lv = cec[ce]
frames, k = [], 0
while k < len(ce) - 1:
    if lv[k] == 0: frames.append((ce[k], ce[k+1] - ce[k])); k += 2
    else: k += 1
msgs, cur = [], None
for t, low in frames:
    if 330 < low < 420:                      # start bit
        if cur: msgs.append(cur)
        cur = [t]
    elif cur is not None:
        cur.append(0 if low > 105 else 1)
if cur: msgs.append(cur)
osd = []
for m in msgs:
    b = m[1:]
    by = [(int("".join(map(str, b[x:x+8])), 2), b[x+8], b[x+9]) for x in range(0, len(b)-9, 10)]
    if len(by) > 3 and by[1][0] == 0x64:                    # Set OSD String
        text = bytes(x[0] for x in by[3:]).decode(errors="replace")
        acked = by[-1][2] == 0                              # ACK bit low = receiver accepted
        osd.append((m[0] / FS, text, acked))
for o in osd: print("OSD", o)
t_ref, txt, _ = next(o for o in osd if o[2] and re.match(r"#1 \d\d:\d\d:\d\d", o[1]))
hh, mm, ss = map(int, txt[3:].split(":"))

# ---------- 4. Teletext (.t42) ----------
data = open("teletext.t42", "rb").read()
def ham(b): return ((b>>1)&1) | (((b>>3)&1)<<1) | (((b>>5)&1)<<2) | (((b>>7)&1)<<3)
pages, curp, hdr = [], {}, []
for n in range(len(data)//42):
    p = data[n*42:(n+1)*42]; a, b = ham(p[0]), ham(p[1])
    mag, row = (a & 7) or 8, (a >> 3) | (b << 1)
    if row == 0:
        pg = dict(start=n, page=f"{mag}{ham(p[3]):X}{ham(p[2]):X}",
                  sub=int(f"{ham(p[7])&3:X}{ham(p[6]):X}{ham(p[5])&7:X}{ham(p[4]):X}", 16), rows={})
        txt0 = bytes(x & 0x7f for x in p[10:]).decode(errors="replace")
        m = re.search(r"(\d\d):(\d\d)/(\d\d)", txt0)
        pg["clock"] = int(m[1])*3600 + int(m[2])*60 + int(m[3])
        pages.append(pg); curp[mag] = pg
    elif mag in curp:
        curp[mag]["rows"].setdefault(row, p)
clock0 = pages[0]["clock"]
first_pkt = {}
for pg in pages: first_pkt.setdefault(pg["clock"] - clock0, pg["start"])

def pkt_at(sec):
    lo = int(sec); hi = lo + 1 if (lo + 1) in first_pkt else lo
    return first_pkt[lo] + (first_pkt[hi] - first_pkt[lo]) * (sec - lo)

# logic time -> teletext seconds since stream start
offset = (hh*3600 + mm*60 + ss) - clock0 - t_ref        # ~ +40 s
print("offset", round(offset, 1))

# ---------- 5. navigation (decoded Fastext): TEXT, GREEN(->3C9 decoy), 5-5-2, RED -> 7E1 ----------
PAGE = "7E1"

def sixel_lines(pg):
    out = []
    for r0 in (6, 9, 12):
        lines = ["", "", ""]
        for k in range(3):
            row = pg["rows"][r0 + k][2:]
            s, gfx = "", False
            for ch in row:
                c = ch & 0x7f
                if c < 32:
                    gfx = 0x11 <= c <= 0x17 or (gfx and c >= 8)
                    s += "  "; continue
                if gfx and (0x20 <= c < 0x40 or 0x60 <= c < 0x80):
                    q = lambda m: "#" if c & m else "."
                    s += [q(1)+q(2), q(4)+q(8), q(16)+q(64)][k]
                else: s += "  "
            lines[k] = s
        out.append(lines)
    return out

for t in holds:
    P = pkt_at(t + offset)
    cands = [pg for pg in pages if pg["page"] == PAGE and pg["start"] <= P]
    pg = cands[-1]                                        # subpage on air when HOLD was hit
    print(f"\nHOLD @ {t:.1f}s -> teletext {t+offset:.1f}s -> {PAGE} sub {pg['sub']:04X}")
    for block in sixel_lines(pg):
        print("\n".join(block).replace(".", " ").replace("#", "█")); print()
# Read the three 12-char lines of each frozen subpage, concatenate head+tail, lowercase.
# -> flag{vanilla_sponge_cake_topped_with_whipped_cream_and_berries}
```

The script ends by printing the frozen subpages as block-letter ASCII art. I read those by eye (the last step above) to get the text, so there's no OCR step in it.

## Flag

```
flag{vanilla_sponge_cake_topped_with_whipped_cream_and_berries}
```
