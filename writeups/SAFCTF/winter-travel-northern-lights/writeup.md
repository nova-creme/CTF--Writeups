# SAFCTF — WINTER TRAVEL — NORTHERN LIGHTS

- **Category:** Crypto / Web (AES-GCM key derivation)
- **Source:** reconstructed from `Documents/CTF-SOLNS.odt` (original solve notes)
- **Flag:** `safctf{3fd96340be891c629f7e3f3a42202743}`

Another from the `Documents/CTF-SOLNS.odt` notes. This one straddled Crypto and Web: I had to decrypt a receipt-protected payload, but the key wasn't something to crack — it was derived from material the web app was exposing.

## Deriving the key instead of attacking the cipher

I enumerated the web application and found the receipt/encrypted payload, along with its AES-GCM parameters: the nonce/IV, the ciphertext, and the authentication tag. All three were published. The obvious move would be to attack AES-GCM itself, but that's the wrong target — the weakness was in how the app generated the key from its own exposed data. So I traced that derivation path rather than the cipher, reconstructed the decryption operation, and the receipt opened up with the flag inside.

## Result

`safctf{3fd96340be891c629f7e3f3a42202743}`

## What I took from it

- When ciphertext, nonce/IV and tag are sitting next to apparently unrelated application data, look at the key derivation.
- The weakness is usually in how the key is made, not in AES-GCM itself.
- Trace the exposed data back to the key before spending time on the cipher.
