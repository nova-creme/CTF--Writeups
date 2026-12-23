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
