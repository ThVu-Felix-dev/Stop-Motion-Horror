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
| `people.py` | the worker and the girl, close |
| `sound.py` | machines and orchestra |
| `soundkit.py`, `orchestra.py` | drums, mixing, instruments |

## Drawings that replace the stand-ins

Put them in `assets/pictures`, ink on flat green, as png, jpg or webp. The film finds them by name:
`worker_arm`, `worker_back`, `worker_glove`, `girl_down`, `girl_sigh`, `girl_far` (the last three together), `girl_back`, `girl_hand`.

## Sources

Instruments: VSCO 2 CE and VCSL, both CC0. Chainsaws: freesound 118972 by esperri, 169127 by fkurz, 170338 by micadoe, all CC0, as cut for ESC-50.
`girl.webp` comes from a drawing made with Gemini for DAD, LOOK.
