#!/usr/bin/env python3
import hashlib, itertools

target = bytes.fromhex("60d775e8eeadcb505cc44c842d1fd765b8c4128d")

for seq in itertools.permutations(range(9), 7):
    if hashlib.sha1(bytes(seq)).digest() == target:
        # seq = (2, 4, 6, 7, 8, 5, 1)  -> dots are 1-indexed in the UI
        pattern = "".join(str(d + 1) for d in seq)
        print(pattern)
        break
