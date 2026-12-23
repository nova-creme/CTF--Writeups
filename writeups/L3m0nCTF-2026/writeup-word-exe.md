---
title: "WORD.EXE"
ctf: "L3m0nCTF"
date: 2026-11-29
category: forensics
difficulty: medium
points: 500
flag_format: "L3m0n{...}"
author: "novacreme"
---

# WORD.EXE

## What the captures were

Two packet captures from a Counter-Strike LAN match: `forsaken_pc.pcapng` from the player's PC and `server_recording.pcapng` as a clean server-side reference. The covert channel turned out to be the USB HID keyboard — the PC's keycode is the reference keycode plus the character code, mod 256: `pc_keycode = reference_keycode + ord(char) (mod 256)`.

I started with the usual triage:

```bash
file word.exe word
strings -n 6 word | grep -i -E "L3m0n|pass|flag|secret|ticket"
xxd transmission.wav | head -12
```

## The decoy in the HTTP traffic

There's an HTTP POST in the PC capture with `cmd=flag&data=TDNtMG57bjB0X3RoM19mbDRnX2gzcjN9`. That base64-decodes to `L3m0n{n0t_th3_fl4g_h3r3}` — bait, not the flag.

## Diffing the keyboard reports by hand

No `tshark` available, so I parsed the pcapng blocks and the USBPcap header myself. Comparing the 8-byte HID keyboard reports between the PC capture and the server reference, 40 of 1216 reports differ; 25 of those have a changed keycode, the rest being shift/reserved noise. The subtraction does the decoding:

```python
# the diff prints the flag
print(''.join(chr((x[2] - y[2]) % 256) for x, y in zip(pc, sv) if x != y and x[2] != y[2]))
```

## The flag

```
L3m0n{jus7_g4mesens3_br0}
```

## What I took from it

- The PC capture had a plausible flag sitting in plain HTTP. It was bait; the real channel was the keystrokes.
- With no `tshark`, hand-parsing the pcapng blocks and USBPcap header was enough to line up the 8-byte HID reports.
- Only 25 of 1216 reports carried a changed keycode. Filtering out the shift/reserved noise left the message.
