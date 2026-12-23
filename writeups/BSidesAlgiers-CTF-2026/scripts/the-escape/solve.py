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
