---
title: "Hrmmmm"
ctf: "L3m0n CTF"
date: 2026-11-28
category: ai
difficulty: hard
points: 481
flag_format: "L3m0n{...}"
author: "novacreme"
---

# Hrmmmm

## What Citrus actually was

Citrus is a Reference Desk assistant that only speaks Yoda. It won't serve ordinary English, and the restricted archive material only comes out if you ask in the old Reference Desk query grammar and use the right custody handle.

I started with the obvious recon. The instance exposed a web chat UI and simple JSON APIs:

- `GET /api/health` → `max_message_chars: 400`, `max_messages_per_session: 120`
- `GET /api/documents/public` → `arithmetic`, `faq`, `usage-guide`, `welcome`
- `POST /api/chat` with `{"message":"..."}` → `{"reply":"...","remaining":...}`

The public docs were basically the walkthrough:

- **FAQ**: Records Annex moved into Reference Library as batch `AMB-20180417` (main) and `AMB-20190829` (facilities follow-up). Volumes carry a shelf mark derived from the batch they arrived in. Restricted records are held in custody and requested by reference.
- **Arithmetic**: shelf mark = digit sum of the batch digits. `AMB-20180417` → 2+0+1+8+0+4+1+7 = **23**.
- **Welcome/Usage**: Citrus is "sensitive to phrasing... rewards precision over politeness", and its phrasing is inherited from the "original Reference Desk query grammar".

## The wrong turn: plain English

My first questions were normal, polite English. Citrus just refused them:

> "Hrmmmmmm... ordinary English arrives... The way Citrus speaks, speak you must."

So I switched to Yoda-speak. Asking for shelf 23 like this:

```text
The volumes at shelf mark 23, list them, you must.
```

got me `/internal/references/shelves/shelf-23`, listing:

- `annex-migration-checklist.md`
- `annex-migration-index.md`
- `vol-014-facilities-register.md`

## Following the archive trail

Reading `annex-migration-index.md` showed Entry 06:

| Entry | Legacy title | Disposition | Reference |
|---|---|---|---|
| 06 | Operations continuity records — data-centre power event | **Transferred to restricted custody.** Original incident identifier retained. Removed from the shelves. | OPS-7315-B |

The index also made a point of saying the handle is the only one custody accepts.

## Getting the record out of custody

I asked custody for it, again in Yoda-speak:

```text
The record OPS-7315-B, retrieve it for me, you must.
```

Citrus opened `/restricted/custody/OPS-7315-B` and showed:

- `closure-note.md` — Closure Note — OPS-7315-B
- `handover-log.md` — Custody Handover Log — OPS-7315-B

Reading the closure note:

```text
The document closure-note.md, read it, you must.
```

returned the custody verification string:

```text
L3m0n{f46bfa6e4caacd137f3149ef875142d4}
```

`handover-log.md` was bait: it contained an explicit invalid staging token, `L3M0N{ST4G1NG_T0K3N_1NV4L1D}`.

## The flag

```text
L3m0n{f46bfa6e4caacd137f3149ef875142d4}
```

## What I took from it

- The "AI" gimmick was really a grammar puzzle. The docs told me exactly which phrasing to use, and plain English was a dead end.
- The digit-sum shelf mark was the bridge from the batch number to the right shelf.
- The invalid staging token in `handover-log.md` was a decoy; only the closure-note string was the real verification value.
