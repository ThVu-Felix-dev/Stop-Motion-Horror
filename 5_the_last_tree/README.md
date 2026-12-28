# THE LAST TREE (20 second sample)

A vertical loop, 1080x1920, 24 frames a second. Every star is one of her leaves, and somebody is sawing.

    pip install -r requirements.txt        (also needs ffmpeg, gcc and libcairo2)
    python make.py --draft                 small, to check
    python make.py                         the film: out/THE_LAST_TREE_20s.mp4

About 25 minutes on two cores.

| File | What it does |
|---|---|
| `last_tree.py` | camera, tree, sky, people, the girl |
| `tree.c` | bark, boughs, star leaves, clouds |
| `sound.py` | the saw and the orchestra |
| `soundkit.py`, `orchestra.py` | drums, mixing, instruments |

The girl's face and figure come from a drawing made with Gemini for DAD, LOOK. Everything else is drawn by the code.
Instruments: VSCO 2 CE and VCSL, both CC0.
