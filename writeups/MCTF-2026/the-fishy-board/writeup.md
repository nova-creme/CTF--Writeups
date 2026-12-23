---
title: "The Fishy Board"
ctf: "MCTF 2026"
date: 2026-11-21
category: forensics
difficulty: medium
points: 937
flag_format: "MCTF26{...}"
---

# The Fishy Board

## The page is a chess UI, but the interesting part is hidden

The service was up at `http://10.240.3.242:8000` (the transport alias in the brief was `ahaz://fishy-board`, port 8000). First thing I did was pull the root:

```bash
curl -s -m 10 http://10.240.3.242:8000/
```

That gave me the wizard-chess front end. The actual flag-bearing piece isn't linked anywhere obvious — it's a hidden `/ai` endpoint sitting behind the UI, and that oracle is where the whole challenge lives.

## How a move is packed

Each move is a 16-bit little-endian value:

```
bits 0-3   source file   (fx + 1)
bits 4-7   source rank   (fy + 1)
bits 8-11  target file   (tx + 1)
bits 12-15 target rank   (ty + 1)
```

The list goes out base64-encoded:

```bash
curl -s -m 10 "http://10.240.3.242:8000/ai?moves=<BASE64_MOVES>&turn=0"
```

I probed with eight moves whose target files are `a`–`h` (sources can be whatever). For each requested `turn`, the endpoint returns a small integer — one octal digit of the hidden data.

## Pulling the octal stream out

Three leaked digits make one ASCII character in octal. Sixty turns cover the whole 20-character flag and then the pattern starts over, so there's no need to go further.

```python
import base64, struct, requests

BASE = "http://10.240.3.242:8000/ai"

def probe():
    # 8 moves: source (a,1), targets a..h on rank 1
    packed = b"".join(
        struct.pack("<H", 1 | (1 << 4) | ((i + 1) << 8) | (1 << 12))
        for i in range(8)
    )
    return base64.b64encode(packed).decode()

moves = probe()
digits = [
    int(requests.get(BASE, params={"moves": moves, "turn": t}, timeout=8).text.strip())
    for t in range(60)
]
flag = "".join(
    chr(int("".join(map(str, digits[i:i + 3])), 8))
    for i in range(0, len(digits), 3)
)
print(flag)
```

The first few triples fall out as `1,1,5 → 0o115 → 'M'`, `1,0,3 → 0o103 → 'C'`, `1,2,4 → 0o124 → 'T'`, and it keeps going from there.

I submitted it through `POST /api/v1/challenges/attempt` for challenge 17; CTFd came back `{"status": "correct"}`.

## The flag

```
MCTF26{S0M3_CH3K3R5}
```

## What I took from it

- The visible UI was the disguise; the hidden `/ai` endpoint was the oracle.
- When a server returns a single small integer, check whether it's a base-N digit before assuming it's a boolean.
- Eight probe moves with distinct target files were enough to pull one digit per turn — no need to fully reconstruct the game logic.
