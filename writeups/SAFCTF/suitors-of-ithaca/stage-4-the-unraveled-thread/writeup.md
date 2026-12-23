# OSINT Chain Stage 4 — The Unraveled Thread (300 pts)

**Flag:** `safctf{unraveled_thread_d4}`

Another 300-point stage. This one moved off the Agora profile and into a git repository that `outis-k` had linked from their code page.

## Finding what got deleted

The code page gave up a clone URL, and from there it was a git history problem:

```bash
curl -s http://54.72.82.22:8098/agora/u/outis-k/code
# → revealed: git clone http://54.72.82.22:8098/git/portfolio.git

git clone http://54.72.82.22:8098/git/portfolio.git
cd portfolio
git log --all --format="%an <%ae> - %s"
git log --all -p | grep -i -A3 -B3 "safctf\|name\|email\|real"
```

The `git log --all -p` diff was where it happened: a deleted commit with the message "oops, remove private notes" surfaced in the output, and its TODO list had the flag along with a bunch of other leads:

```
- [ ] Ithaca Systems portal: /admin/motd never got locked down. lol.
- [ ] stale contractor creds still work on ithaca-systems.example. lmao.
- [x] drop token for the note: safctf{unraveled_thread_d4}
- [ ] update my Argonaut headline before someone finds it
- [ ] sell the camera (body serial 6021743, check the box)
```

That checked-off item was the flag. The rest of the list was a roadmap — the Argonaut headline and the camera body serial 6021743 both turned out to matter down the chain.

## What I took from it

- A "oops, remove private notes" commit is an invitation to run `git log --all -p` and read the diff, not just the current tree.
- Deleted content stays in history; grepping the full patch log is the move.
- TODO lists leak more than flags — the leftover leads fed directly into the later stages.
