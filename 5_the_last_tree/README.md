# THE LAST TREE

A vertical film of 52 seconds, 1080x1920, 24 frames a second. It ends in the dark it began in, so it can run forever.

    pip install -r requirements.txt        (also needs ffmpeg, gcc and libcairo2)
    python film.py 3,9.5,14 stills.jpg     single moments
    python make.py --draft                 the whole film, small
    python make.py                         the film: out/THE_LAST_TREE.mp4

| File | What it does |
|---|---|
| `film.py` | the shots, in order, with their cameras |
| `world.py`, `tree.c` | the tree, the sky, clouds, dying leaves, falling stars |
| `machines.py` | cranes, trucks, mixers, dozers, scaffolding, crowds, all in time lapse |
| `pen.py` | the man and the girl: a pencil line, drawn again eight times a second |
| `sound.py` | machines, real chainsaws, and a violin that is her voice |
| `soundkit.py`, `orchestra.py` | drums, mixing, instruments |


## Sources

Instruments: VSCO 2 CE and VCSL, both CC0. Chainsaws: freesound 118972 by esperri, 169127 by fkurz, 170338 by micadoe, all CC0, as cut for ESC-50.
