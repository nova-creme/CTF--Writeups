---
title: "The Langlyphs"
ctf: "MCTF 2026"
date: 2026-11-22
category: crypto
difficulty: medium
points: 1000
flag_format: "MCTF26{...}"
---

# The Langlyphs

## `pdftotext` lied to me

The PDF comes with a "lost language" story, but the text layer is a decoy. I ran the usual first pass, and the font list was the interesting part: alongside the normal fonts there's a custom embedded one called LangLyph, Identity-H encoded. So the text layer isn't where the message lives.

```bash
file langlyphs.pdf
pdfinfo langlyphs.pdf
pdffonts langlyphs.pdf
pdftotext -layout langlyphs.pdf -
qpdf --qdf --object-streams=disable langlyphs.pdf q.pdf
```

## The content stream and the font

I dumped the page content stream with pikepdf:

```python
import pikepdf
p = pikepdf.open('langlyphs.pdf')
pg = p.pages[0]
c = pg.Contents.read_bytes() if not isinstance(pg.Contents, pikepdf.Array) \
    else b''.join(x.read_bytes() for x in pg.Contents)
print(c.decode('latin1'))
```

Two things in there mattered. The decoy is invisible text (`3 Tr`, render mode 3) in Helvetica. The visible old-script line is 28 glyph IDs drawn in `/F1`: `1 2 3 ... D 10 11 12 10 ...`. And the font's ToUnicode map sends everything to spaces, so copy-paste is completely useless — that's why the text layer can say whatever it likes.

I extracted the embedded font as `LangLyph.ttf` and read its glyph order. The glyph *names*, not their Unicode mappings, spell the message.

## Glyph IDs to glyph names

```python
from fontTools.ttLib import TTFont
f = TTFont('LangLyph.ttf'); go = f.getGlyphOrder()
cids = [1,2,3,4,5,6,7,8,9,0xA,0xB,0xC,0xD,0xE,0xF,0xD,0x10,0x11,0x12,0x10,0x13,0x10,0x14,0x15,0x16,0x17,0x18,0x19]
m = {'two':'2','six':'6','braceleft':'{','braceright':'}','zero':'0','three':'3','one':'1','five':'5','underscore':'_'}
print(''.join(m.get(go[c], go[c]) for c in cids))
```

Result: `MCTF26{Kn0wl3dg3_1s_a_cur5e}`.

## One sanity check by eye

I rendered the page just to confirm the symbols really are an invented alphabet:

```bash
pdftoppm -r 200 -png langlyphs.pdf page
```

The repeats line up with the decoded text — `3` appears twice and `_` three times in the visible glyph sequence. Good enough for me.

## The flag

```
MCTF26{Kn0wl3dg3_1s_a_cur5e}
```

## What I took from it

- In a PDF the text layer can lie. Check the font's glyph order and the content stream, not just `pdftotext`.
- A ToUnicode map that outputs spaces is a deliberate wall; go after the glyph IDs instead.
- A visual render is a cheap way to confirm a glyph-ID decode isn't nonsense.
