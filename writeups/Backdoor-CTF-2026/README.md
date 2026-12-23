# Backdoor CTF 2026 (`flag{...}`)

Played on the Sunday of BSides weekend (19 Dec 2026). The prompt only gave the
flag format (`flag{50M3_L33t_5tr1nG}`), so I originally filed these under the
date — but the event was Backdoor CTF.

| # | Challenge | Category | Flag | Writeup | Scripts |
|---|-----------|----------|------|---------|---------|
| 1 | ChainVote | Crypto (RSA, secp256k1, HNP) | `flag{wh0_n33ds_st4k3_wh3n_y0u_c4n_f0rg3_th3_ch41n_v0t3}` | [`writeup-chainvote.md`](writeup-chainvote.md) | — |
| 2 | Chronicle | Pwn (scudo, UAF, SROP) | `flag{you_think_im_crazy_the_way_ive_been_cooking_this}` | [`writeup-chronicle.md`](writeup-chronicle.md) | — |
| 3 | Couch Potato | Misc (484 pts) | `flag{vanilla_sponge_cake_topped_with_whipped_cream_and_berries}` | [`writeup-couch-potato.md`](writeup-couch-potato.md) | [`scripts/couch-potato/`](scripts/couch-potato/) |

All three writeups keep the false starts in. The final solver files from the
first two sessions lived in `/tmp` and are gone, so the code shown in those
writeups is the part that could be recovered from notes and the session
transcript. The Couch Potato solver under `scripts/couch-potato/` is a
reconstruction stitched together from the session's scratch scripts rather than
a single file that was run end to end.
