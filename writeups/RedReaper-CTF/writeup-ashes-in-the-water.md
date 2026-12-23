---
title: "Ashes in the Water"
ctf: "RxR CTF"
date: 2026-11-27
category: osint
difficulty: easy
points: 100
flag_format: "RxR{Town_FirstName_DDMMYYYY}"
author: "novacreme"
---

# Ashes in the Water

This one read more like a history question than an OSINT task. The description was a real 1892 New England vampire panic, and the flag format told me exactly what to dig up: the town, the brother's first name, and the precise exhumation date.

## Matching the story to a real case

The clues lined up too neatly with the **Mercy Brown vampire incident** (Exeter, Rhode Island, 1892) — one of the best-known New England vampire panic cases — for it to be anything else.

| Clue in Challenge | Historical Detail |
|---|---|
| "New England, 1892" | Exeter, Rhode Island, USA |
| "Consumption wiping out a farming family" | The Brown family and tuberculosis |
| "19-year-old girl buried in dead of winter" | **Mercy Lena Brown**, died January 1892 |
| "Still had blood in her heart" | Mercy was stored in an above-ground crypt over winter, preserving her body |
| "Cut the heart out, burned on a nearby rock" | The folk ritual performed on Mercy Brown |
| "Ashes stirred into water, given to the dying brother" | Administered to her brother **Edwin Brown** |

I searched for `New England 1892 consumption vampire exhumation heart burned ashes water brother` and the Mercy Brown case came straight up — Wikipedia, History.com, and a handful of vampire folklore databases.

## Pulling out the three pieces

Town: the event happened in **Exeter**, Rhode Island. The brother who drank the ashes was the only son, **Edwin** (Edwin Brown); he died two months later, on May 2, 1892. The date was the only bit that needed a second pass — I ran `Mercy Brown exhumation exact date March 1892` and got **March 17, 1892**, which is `17031892`.

```
Town     → Exeter
Name     → Edwin
Date     → 17031892  (March 17, 1892)
```

## Flag

```
RxR{Exeter_Edwin_17031892}
```

## What I took from it

- The flag format did half the work: it told me there were exactly three facts to find, so I stopped looking for anything clever.
- Two searches were enough — one to name the event, one to pin down the exhumation date.
- Technique-wise this was easy, but it pays to recognize a real historical case when you see one.
