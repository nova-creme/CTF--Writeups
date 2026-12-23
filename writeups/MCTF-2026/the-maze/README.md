# The Maze (MCTF)

- **Category:** Web
- **Target:** `http://10.240.13.70:8000`
- **Flag:** `MCTF26{M4Z3_D3_R4ND0M}`

This one came with the source blueprint, `maze_layout.tar.gz`, for a PHP "infinite maze". I read through it, noticed the maze was generated from a seeded RNG, and then noticed there was a key file sitting under the static assets. On the live target that key file was just... fetchable.

## Reading the blueprint

Two things in the source mattered:

- `Dockerfile`: PHP built-in server on port 8000, app in `/app/nb_task1`.
- `router.php`: routes `/` to index; `.txt`/`.css`/trailing `/`/other paths to controllers that deterministically generate maze content from URI-seeded RNG.

The generator was backed by `assets/movie_scripts/noobai.db`, and there was a key file at `assets/movie_scripts/mctfkey.txt`. In the blueprint that key was redacted; on the live target it was the real thing.

## Just fetching the key

No maze-solving needed. I requested the asset directly:

```bash
curl -sS http://10.240.13.70:8000/assets/movie_scripts/mctfkey.txt
```

```text
MCTF MCTF26{M4Z3_D3_R4ND0M} MCTF
```

The flag is the bit in the middle: `MCTF26{M4Z3_D3_R4ND0M}`.

## What I took from it

- The "infinite maze" was a distraction; the seeded RNG just made each path look different.
- Static assets under `assets/movie_scripts/` were served as-is on the live deployment, including `mctfkey.txt`.
- Reading the source beat wandering the maze.
