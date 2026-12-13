# How the artwork was made

Nothing in this folder is needed to run, edit or publish the invitation, and it is not deployed.
It is here so the drawings can be changed later. Run everything from the project folder.
Needs Python 3 (numpy, scipy, opencv, numba, matplotlib), gcc, Node 22+ and Chrome.

| Result in `assets/` | How |
|---|---|
| `art.js`: the pen drawings, the ruby seeds and the two names | `python3 design/art/build_art.py assets/art.js` |
| `paper.webp` | `python3 design/gate/paper.py assets/paper.webp` |
| `ribbon.webp` | build `bake` (below), then `python3 design/gate/ribbon.py 20 700 assets/ribbon.webp` |
| `wall-*.webp`, `glow-*.webp`: the carved marble | see below, a few minutes on a fast computer |
| `gate-*.webp`, `og.jpg`: still pictures of the ruby | `node design/stills.mjs` |

The marble is a height map lit by a small path tracer:

```bash
gcc -O3 -march=native -ffast-math -fopenmp design/gate/bake.c -o design/gate/bake -lm
python3 design/gate/wall.py tall 1080 640 /tmp/tall && python3 design/gate/export.py tall assets 82 .74
python3 design/gate/wall.py wide 900 520 /tmp/wide && python3 design/gate/export.py wide assets 80 .74
```

The names are drawn in `art/kufic.py` (letters) and `art/names.py` (where they stand and how the vine climbs them).
