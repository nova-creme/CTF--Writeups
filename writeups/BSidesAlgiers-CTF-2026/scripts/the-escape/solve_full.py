#!/usr/bin/env python3
"""THEESCAPE solver.  Usage: python3 solve.py [path to TheEscape/game.py]

The getaway-car game radios 4 key bytes at each of 4 mileposts (cameras).
Reaching a milepost in game.py's Chase.update() triggers:

    fragment, self.channel = receive(packet, mile, self.channel)
    self.radio_key.extend(fragment)

receive() XORs each packet byte with a running "channel" byte and updates
the channel from the *output* byte plus the milepost — nothing here depends
on player input besides reaching the distance, so the 16-byte AES key can be
rebuilt without ever driving the car.
"""
import re
import sys
from Crypto.Cipher import AES


def load_constants(path):
    src = open(path).read()
    cameras = eval(re.search(r"CAMERAS = (\([\s\S]*?\n\))", src).group(1))
    nonce = bytes.fromhex(re.search(r'NONCE = bytes\.fromhex\("([0-9a-f]+)"\)', src).group(1))
    message = bytes.fromhex(re.search(r'MESSAGE = bytes\.fromhex\("([0-9a-f]+)"\)', src).group(1))
    mac = bytes.fromhex(re.search(r'MAC = bytes\.fromhex\("([0-9a-f]+)"\)', src).group(1))
    channel0 = int(re.search(r"self\.channel = (0x[0-9a-f]+)", src).group(1), 16)
    return cameras, nonce, message, mac, channel0


def receive(packet, milepost, channel):
    """Exact reimplementation of game.py's Chase.receive()."""
    fragment = bytearray()
    for byte in bytes.fromhex(packet):
        value = byte ^ channel
        fragment.append(value)
        channel = (value + milepost) & 255
    return fragment, channel


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "TheEscape/game.py"
    cameras, nonce, message, mac, channel = load_constants(path)

    key = bytearray()
    for mile, name, packet in cameras:
        fragment, channel = receive(packet, mile, channel)
        key.extend(fragment)

    cipher = AES.new(bytes(key), AES.MODE_GCM, nonce=nonce)
    flag = cipher.decrypt_and_verify(message, mac).decode()
    print("key:", bytes(key).hex())
    print(flag)


if __name__ == "__main__":
    main()
