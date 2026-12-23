# TheEscape — BSides Algiers 2026

**Category:** reverse / pygame
**Points:** 228
**Flag:** `shellmates{n0_r04dbl0ck_st0ps_th3_cr3w}`

---

## The trail

The challenge brief was pretty direct: "Hey, Rockey, I hope you know how to drive. The cops are on our tail. Get us to the dock before they catch us. Download the source and follow README.md to play."

The zip was a small pygame project: `game.py`, a `dock.map` ASCII level, and a README. My first instinct was to just drive the car to the dock — except `dock.map` has a wall of `#` blocking the only exit, with a gap 14px wide for a car that's 22px wide. You cannot win this game by playing it.

So the flag had to come from the source, not from driving well. Reading `game.py` turned up:

- a `CAMERAS` list of four `(milestone, hex_packet)` pairs;
- a `receive()` function that XORs each packet byte against a running "channel" value starting at `0x6d`, where the channel updates as `channel = (decoded_byte + milestone) & 0xFF` after every byte;
- the 16 bytes that fall out of that get used directly as an AES-GCM key, against a hardcoded nonce, ciphertext, and tag.

None of that depends on driving at all — it's all precomputed constants in the script. So instead of fighting the collision box, the whole thing is just "replay the key schedule, decrypt the blob":

```python
#!/usr/bin/env python3
from Crypto.Cipher import AES

CAMERAS = [(440,"f3a9734c"),(1180,"4f539024"),(1970,"2ddc4d70"),(2770,"e7480790")]
NONCE = bytes.fromhex("09d18e85ac819bb7d61b59ea")
MESSAGE = bytes.fromhex("22597ff779f847e7e3124e86de59f41242a5569b09ccebb970ead9a6885b2dc4a2a171cbb3edbb")
MAC = bytes.fromhex("ff41814158f595d082bb91be17d81616")

key, channel = bytearray(), 0x6d
for mile, packet in CAMERAS:
    for byte in bytes.fromhex(packet):
        value = byte ^ channel
        key.append(value)
        channel = (value + mile) & 255

print("key:", key.hex())
cipher = AES.new(bytes(key), AES.MODE_GCM, nonce=NONCE)
print(cipher.decrypt_and_verify(MESSAGE, MAC).decode())

```

Ran clean on the first try — the GCM tag verified, so there was no guessing involved:

```
key: 9effc430a7103cfcb5bb20a2b3cd98fa
shellmates{n0_r04dbl0ck_st0ps_th3_cr3w}
```

The short script above is `scripts/the-escape/solve.py`; `solve_full.py` in the same folder does the same thing while parsing the constants and `receive()` logic straight out of `game.py`.

(If you want to actually see the car reach the dock: open `dock.map`, replace every `#` with `.`, and the roadblock is gone.)

## Flag

```
shellmates{n0_r04dbl0ck_st0ps_th3_cr3w}
```
