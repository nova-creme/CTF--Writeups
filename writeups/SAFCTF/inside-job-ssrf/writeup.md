# SAFCTF — Inside Job (SSRF) — "Orbit Dispatch"

- **Category:** Web
- **Vulnerability:** Server-Side Request Forgery (SSRF) with blocklist bypass

A Web challenge, SSRF with a blocklist in the way. There was a "URL to fetch" field that made the server issue an HTTP request on my behalf and hand back the response — headers, status, and a body preview. That's basically an invitation to poke around inside the network, if I could get past the filter.

## Hitting the wall first

My baseline was `https://example.com`, which worked fine, and then the obvious internal addresses:

```
https://example.com
http://127.0.0.1/
http://localhost/
http://127.0.0.1:80/
```

Every one of the internal ones came back `{"error": "url blocked by policy"}`. So there was definitely a blocklist, and from the behavior it looked string-based — it was matching the address text, not the connection target. That's useful information: a string filter can usually be spelled a different way.

## The bypass that worked

I tried alternate representations of loopback:

```
http://0.0.0.0/
http://127.1/
http://0x7f.0x0.0x0.0x1/
http://127.0.0.1.nip.io/   (blocked — filter also resolves/checks DNS-based tricks)
```

The `nip.io` trick got blocked — the filter was doing some DNS resolution/checking too — but `0.0.0.0`, `127.1`, and `0x7f.0x0.0x0.0x1` all sailed through. They reached a real (failed) connection attempt:

```json
{"error": "fetch error: HTTPConnectionPool(host='0.0.0.0', port=80): Max retries exceeded ... Connection refused"}
```

Connection refused on port 80 is still a win here — it means the fetch actually happened from inside. I stuck with `0.0.0.0` since it was the simplest one that worked.

## Scanning ports through the fetcher

Since the server was really connecting, I used the same bypass to scan a few internal ports:

```
http://0.0.0.0:5000/
http://0.0.0.0:8000/
http://0.0.0.0:9000/
```

Port 8000 was a Flask/Werkzeug app — it returned a full HTML homepage. Port 9000 was a bare Python `BaseHTTPServer`, and on `/` it returned `{"status_code": 404, "preview": "Not found"}` — which told me it had real routes defined rather than being a dead endpoint. Port 9000 was the interesting one.

## Guessing the path

One guess was all it took on that service:

```
http://0.0.0.0:9000/flag
```

The flag came straight back in the response preview. No auth, no trick — it was just sitting on an unauthenticated internal service that nobody expected to be reachable from the outside.

## The flag

```
safctf{9f3a458f3a26e6372b5b5467e3e51edf}
```

## What went wrong on their side

The blocklist checked for specific hostname strings and never accounted for the other ways to write a loopback address. That let me scan internal ports through the fetcher and then reach a service that assumed it was safe because it was "internal."

## What I took from it

- A blocklist that matches literal strings is already half-defeated; try `0.0.0.0`, short loopbacks, and hex forms before giving up.
- A connection-refused error is still a successful SSRF — it proves the server tried to connect from its own network position.
- DNS-based tricks (`nip.io`) may be filtered even when numeric tricks aren't; test both.
- Once you have a real internal fetch, a three-port scan and one path guess can end the challenge.
