"""A small recorded orchestra. Real instruments (VSCO 2 CE and VCSL, both CC0), played from code.
Each film has its own score in scores/<film>.py: its own tune, metre, key and band."""
import functools, json, math, os, subprocess
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
DIR = Path(os.environ.get("BANK") or Path(__file__).resolve().parent.parent / "assets" / "instruments")
BANK = json.loads((DIR / "bank.json").read_text())
for _q in BANK.values():
    for _r in _q: _r["m"] = 60 if _r["m"] is None else _r["m"]     # cymbals have no pitch
R = np.random.default_rng(5); USED = set()
#        gain  release  sustained  pan   hall
INST = dict(cello=(.50, .45, 1, -.25, .45), viola=(.42, .45, 1, .20, .45), violins=(.42, .45, 1, -.30, .50), solo=(.52, .35, 1, -.08, .50), bass=(.55, .5, 1, .30, .35),
            cellotr=(.42, .3, 1, -.25, .45), violinstr=(.36, .3, 1, -.30, .5), cellosp=(.75, .18, 0, -.2, .3), violinssp=(.62, .18, 0, .15, .35), cellopz=(.80, .5, 0, -.2, .35), violapz=(.75, .5, 0, .2, .4), basspz=(.95, .6, 0, .1, .3), solopz=(.65, .4, 0, -.1, .4),
            harp=(.80, 1.2, 0, .35, .5), steinway=(.85, .45, 0, 0, .35), piano=(.72, .4, 0, .05, .2), flute=(.42, .25, 1, .12, .5), clar=(.42, .2, 1, .18, .4), clarst=(.50, .2, 0, .18, .3), oboe=(.34, .2, 1, .1, .4), bsn=(.42, .25, 1, .25, .4), bsnst=(.60, .2, 0, .25, .3),
            tuba=(.75, .2, 0, -.15, .25), horn=(.42, .4, 1, -.35, .6), mute=(.34, .25, 1, .3, .4), xylo=(.50, .4, 0, -.25, .25), marimba=(.6, .5, 0, .2, .35), glock=(.34, 1.0, 0, -.15, .5), chime=(.42, 1.2, 0, .1, .6), tbell=(.5, 1.5, 0, 0, .6), glass=(.32, .8, 1, .2, .7), psalt=(.30, .5, 1, -.3, .6),
            organ=(.32, .3, 1, 0, .5), harpsi=(.50, .3, 0, .1, .3), timp=(.95, 1, 0, .1, .45), timproll=(.8, .3, 0, .1, .45), cym=(.5, .5, 0, .3, .5), tamb=(.35, .3, 0, .4, .25), anvil=(.45, .6, 0, .35, .35), brake=(.5, .6, 0, -.35, .35),
            guitar=(.80, .9, 0, -.12, .32), strum=(.62, .5, 0, .18, .22), sopr=(.34, .16, 1, .1, .5), tenrec=(.40, .2, 1, .1, .5), altrec=(.38, .2, 1, .1, .5), ocar=(.36, .2, 1, -.1, .5), harmo=(.38, .22, 1, .12, .42), sax=(.44, .25, 1, .08, .45), pipe=(.34, .6, 1, 0, .65),
            kawai=(.86, .55, 0, 0, .38), fm=(.70, .8, 0, 0, .5), kalimba=(.66, .6, 0, .1, .4), hchime=(.42, 1.6, 0, 0, .65), folkharp=(.80, 1.2, 0, .25, .45), cajon=(.55, .2, 0, 0, .18))

TRIM = dict(psalt=2.3, organ=2.4, glass=2.1, oboe=2.2, mute=2.2, chime=1.4, glock=1.0, harpsi=1.0, tuba=.62, cellosp=.72, violinssp=.85, cellopz=.70, violapz=.70, basspz=.74, solopz=.7, harp=.80, steinway=.74, piano=.72, xylo=.85)


@functools.lru_cache(400)
def wav(f):
    USED.add(f.split('@')[0])
    if "@" in f:                                    # "cello.ogg@start:end": a slice of one long file
        name, q = f.split("@"); i, j = map(int, q.split(":")); return wav(name)[i:j]
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(DIR / f), "-f", "f32le", "-ac", "2", "-ar", "44100", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2)


@functools.lru_cache(400)
def looped(f):
    """Stretch a held note: cross-fade its steady middle into itself."""
    x = wav(f); n = len(x)
    e = np.sqrt(np.convolve((x ** 2).mean(1), np.ones(4410) / 4410, "same")); on = np.nonzero(e > e.max() * .45)[0]
    a, b = on[0] + int(.35 * (on[-1] - on[0])), on[0] + int(.86 * (on[-1] - on[0])); c = min(int(.35 * 44100), (b - a) // 3)
    if b - a < 6000: return x
    k = np.linspace(0, 1, c)[:, None]
    seg = x[a:b].copy(); g = e[a:b].clip(1e-5)[:, None]; seg = seg * (g[0] / g)
    body = seg[c:].copy(); body[-c:] = body[-c:] * np.cos(k * np.pi / 2) + seg[:c] * np.sin(k * np.pi / 2)
    return np.concatenate([x[:a], seg[:c], *([body] * 6)])


def pick(inst, m, v):
    L = BANK[inst]
    near = min(abs(r["m"] - m) for r in L)
    c = [r for r in L if abs(r["m"] - m) <= near + .7]
    return min(c, key=lambda r: abs(r["v"] - (1 if v < .5 else 3)) + abs(r["m"] - m) * .1)


def note(inst, m, d, v=.6, a=None, bend=0.0, shape="arch", rel=None):
    """One note, stereo. bend: semitones slid by the end of the note."""
    g, rl, sus, _, _ = INST[inst]; rl = rel or rl; g *= TRIM.get(inst, 1.9 if sus else 1.0)
    r = pick(inst, m, v); n = int((d + rl) * SR); t = np.arange(n) / SR
    ratio = 2 ** ((m - r["m"]) / 12) * 44100 / SR
    if bend: pos = np.cumsum(ratio * 2 ** (bend * np.clip(t / d, 0, 1.2) ** 1.6 / 12))
    else: pos = np.arange(n) * ratio
    src = looped(r["f"]) if sus and pos[-1] > len(wav(r["f"])) * .9 else wav(r["f"])
    pos = pos[pos < len(src) - 2]; i = pos.astype(int); f = (pos - i)[:, None].astype(np.float32)
    x = src[i] * (1 - f) + src[i + 1] * f; n = len(x); t = t[:n]
    e = np.clip((d + rl - t) / rl, 0, 1) ** 1.6
    if sus:
        k = np.clip(t / d, 0, 1)
        e = e * {"arch": .72 + .28 * np.sin(np.pi * k ** .8), "cresc": .12 + .88 * k ** 1.8, "dim": 1 - .75 * k, "flat": 1 + 0 * k, "sfz": .35 + .65 * np.exp(-t * 3.2) + .5 * k ** 3}[shape]
        e = e * np.clip(t / (a if a is not None else .05), 0, 1)
    elif a: e = e * np.clip(t / a, 0, 1)
    return x * (e * g * v ** 1.35 * (.12 / max(r["rms"], .012 if not sus else .03)) * 1.9)[:, None]


