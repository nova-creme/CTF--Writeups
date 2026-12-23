# InIt CTF — Tanvoro Deleted Evidence

The artifact was `~/Downloads/evidence.img` — 12 MB, MBR, with a single NTFS
partition. Scenario: exfiltration from a developer workstation at 02:14 on a
Sunday, and the attacker deleted the files afterwards. The tagline stuck with
me: "Delete doesn't mean erased — it just means forgotten."

The flag:

```
InIt{d3l3t3d_but_n0t_g0n3}
```

I started by mapping the disk and listing the deleted entries. One entry stood
out, marked with the `*`:

```bash
mmls evidence.img                        # partition at sector 2048, volume "RECOVERY"
fls -r -p -o 2048 evidence.img           # one deleted entry marked '*':
#   -/r * 75-128-2: Users/j.morris/Documents/recovery_code.gz
icat -o 2048 evidence.img 75 > recovery_code.gz
zcat recovery_code.gz                    # VaVg{q3y3g3q_ohg_a0g_t0a3}
```

The recovered string came out as `VaVg{q3y3g3q_ohg_a0g_t0a3}`. That `VaVg` is
ROT13 of `InIt`, which told me the whole thing was ROT13 on letters with the
digits left alone. I confirmed it against the known prefix and decoded the rest:

| Cipher | Plain |
|--------|-------|
| `q3y3g3q` | `d3l3t3d` |
| `ohg` | `but` |
| `a0g` | `n0t` |
| `t0a3` | `g0n3` |

A few things in the image were decoys, which I checked and set aside: `todo.txt`
(a shopping list), `wifi_backup.txt` (base64 `bXktd2lmaS1wYXNzd29yZA==` →
`my-wifi-password`), and `report_q3.txt`. The real prize was the `rm`'d gzip — it
survived intact in unallocated space because MFT entry 75 still pointed at its
clusters.

## What I took from it

- Deleted doesn't mean gone on NTFS; if the MFT entry still points at the
  clusters, `icat` gets the file back cleanly.
- Check the obvious decoys first so you can rule them out, but don't let them
  eat the whole budget — the deleted entry was the whole game here.
- A known prefix (`InIt`) makes short ROT13/encoding checks trivial. `VaVg` →
  `InIt` was all the confirmation I needed.
