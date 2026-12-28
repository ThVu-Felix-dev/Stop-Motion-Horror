# DAD, LOOK

An 87 second vertical short, 1080x1920, 24 frames a second. A girl shows her father a drawing. He says "in a minute". Years later he writes to her.
The room stays in ink. Everything in colour happens inside her eye.

    pip install -r requirements.txt        (also needs ffmpeg and gcc)
    python make.py --draft                 half size, to check
    python make.py                         the film: out/DAD_LOOK.mp4

About 3 GB of memory for each process that draws.

| File | What it does |
|---|---|
| `dad.py` | the first 42 seconds |
| `ending.py` | the father alone, the messages, the last look |
| `eye.py` | the eye, the lashes and the tear |
| `scenery.py` | the sea sky, the theatre and the galaxy |
| `waves.c` | moving water and clouds |
| `world.py` | bends the three worlds into a ring around her |
| `props.py` | doorway, dolphins, carriages |
| `film.py` | the room, light, and the figures |
| `sound.py`, `score.py` | the piano, the orchestra, whale, applause, train |

Drawings of the room, the two people, the whale and the front of the train were made with Gemini. Everything else is drawn by the code.
Instruments: VSCO 2 CE and VCSL, both CC0. Close-ups sharpened with Real-ESRGAN.
