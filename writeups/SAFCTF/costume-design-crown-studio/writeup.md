# SAFCTF — COSTUME DESIGN — CROWN STUDIO

- **Category:** Active Directory / AD CS
- **Source:** reconstructed from `Documents/CTF-SOLNS.odt` (original solve notes)
- **Flag:** `Flag recovered during the original solve; value not recorded`

I'm rebuilding this one from my old `Documents/CTF-SOLNS.odt` notes, so it's thinner than I'd like — in particular, I never recorded the flag value. The objective was to abuse an Active Directory Certificate Services enrollment path to authenticate as another user and get the flag out of that context.

## What I did

The approach was the usual AD CS enumeration: I went through the certificate authority, the certificate templates, and the enrollment permissions to see what I was allowed to request. The useful find was a template that let me supply the subject/UPN myself, so I requested a certificate for `archivist@orchard.test`. Authenticating with that issued certificate dropped me into the target user's context, and the flag was there to recover.

I want to be clear about the gap: the flag came out of that context during the original solve, but the exact value wasn't preserved in my notes. I'm not going to put a made-up string in its place.

## Result

`Flag recovered during the original solve; value not recorded`

## What I took from it

- For AD CS challenges I enumerate CAs, templates, enrollment rights, subject/UPN supply behavior, EKUs, and which certificates can actually authenticate.
- A template that lets you choose the subject/UPN is the whole prize — it turns enrollment into domain authentication as another identity.
- Keep the flag value in the notes, not just the fact that you found it.
