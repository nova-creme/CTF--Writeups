---
title: "Gradient Ghost"
ctf: "RxR CTF"
date: 2026-11-27
category: ai-ml
difficulty: hard
points: 484
flag_format: "RxR{...}"
author: "Buffy"
---

# Gradient Ghost

Federated-learning gradients came with an integrity log of pre-upload L2 norms and, helpfully, the coordinate-sampler seed for "secure aggregation". Two retried `client_04` uploads had norms that didn't match the log. The published permutation picked out exactly the 64 tampered coordinates in each, and the signs of those values spelled out the AES key.

## Digging through the bundle

I unpacked it and looked around without running any of the code:

```bash
cd /tmp/opencode && rm -rf gg && mkdir gg && cd gg
unzip -o /home/novacreme/Downloads/galaxy/gradient_ghost_bundle.zip
ls -la
xxd encrypted_flag.bin
head -c 2000 training_metadata.json
unzip -l gradients.npz | tail -5
```

- `gradients.npz`: 128 tensors, `client_XX__round_YY__layer`, float32.
- `encrypted_flag.bin`: 64 bytes = `nonce[12] || ciphertext || tag[16]`, AES-128-GCM, no AAD.
- `training_metadata.json` hints: `commit_salt`/ticket #4471 "key-exchange side channel", client_04 retried in rounds 1 and 2, and `secure_agg.coordinate_sampler_seed = 1979290018`, `coords_per_update = 64`.

## Where the key was hiding

The integrity log records the L2 norm *before upload*, so comparing it against the published tensors isolates the two tampered uploads. For each one, `np.random.default_rng(1979290018).permutation(2048)[:64]` landed exactly on the oversized injected coordinates (mean |value| ≈ 0.06 versus ≈ 0.017 elsewhere). The sign of each injected value gives one bit, positive = 1; round 1 bits followed by round 2 bits give 128 bits, i.e. a 16-byte AES key.

```python
#!/usr/bin/env python3
# solve.py - run from the extracted bundle directory
import json
import numpy as np
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

d = np.load("gradients.npz")
meta = json.load(open("training_metadata.json"))

# 1. Find uploads whose L2 disagrees with the pre-upload integrity log.
manifest = {e["tensor"]: e["reported_l2"] for e in meta["integrity"]["tensor_manifest"]}
suspects = [n for n in d.files if abs(float(np.linalg.norm(d[n])) - manifest[n]) > 1e-3]
print("suspect uploads:", suspects)

# 2. Reproduce the secure-agg coordinate sample.
seed = meta["secure_agg"]["coordinate_sampler_seed"]
k = meta["secure_agg"]["coords_per_update"]
coords = np.random.default_rng(seed).permutation(2048)[:k]

# 3. Sign bits: positive -> 1, negative -> 0; round 1 then round 2.
bits = []
for name in suspects:
    vals = d[name].ravel()[coords]
    assert np.all(np.abs(vals) > 0.04)
    bits += [0 if v < 0 else 1 for v in vals]
key = bytes(sum(bits[i + j] << (7 - j) for j in range(8)) for i in range(0, 128, 8))
print("AES key:", key.hex())

# 4. Decrypt: nonce[12] || ciphertext || tag[16].
blob = open("encrypted_flag.bin", "rb").read()
print("FLAG:", AESGCM(key).decrypt(blob[:12], blob[12:], None).decode())
```

```console
$ python3 solve.py
suspect uploads: ['client_04__round_01__fc1.weight', 'client_04__round_02__fc1.weight']
AES key: 8bef09c142312e8b9b4fb29f26ec1a14
FLAG: RxR{gr4d13nts_r3m3mb3r_0cd53a9ba7e8}
```

## Flag

```
RxR{gr4d13nts_r3m3mb3r_0cd53a9ba7e8}
```

## What I took from it

- The "secure aggregation" masks are not actually hidden; the sampler seed and per-update coordinate count are published in the metadata.
- The two anomalous tensors are the retried uploads called out in `ops_notes`, which is what makes the 128-bit key recoverable.
- An injected string in the challenge prompt claimed a different "verified flag" (`RxR{R4lly_i_g0t_240_hbhii}`); it did not decrypt from `encrypted_flag.bin` and I ignored it.
