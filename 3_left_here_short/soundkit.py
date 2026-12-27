"""Drums, thunder, breath and a hall: everything here is built from numbers, except the orchestra."""
import os, sys, wave, math; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D]
if 'BANK' not in os.environ:
    import zipfile; os.environ['BANK'] = D + '/build/instruments'
    if not os.path.exists(os.environ['BANK'] + '/bank.json'): zipfile.ZipFile(D + '/assets/instruments.zip').extractall(os.environ['BANK'])
import numpy as np, orchestra as O
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; G = np.random.default_rng(7); bp = lambda x, a, b, n=2: sosfilt(butter(n, [a, b], 'bandpass', fs=SR, output='sos'), x); lp = lambda x, a, n=2: sosfilt(butter(n, a, 'lowpass', fs=SR, output='sos'), x); hp = lambda x, a, n=2: sosfilt(butter(n, a, 'highpass', fs=SR, output='sos'), x); T = lambda d: np.arange(int(d * SR)) / SR
bus = {}; wet = far = None; N = 0; SEG = []
def setup(segments, names=('drum', 'god', 'soul', 'fx', 'gram')):
    """segments: [(start, end)] in the time of the long film, in order. The same score plays any cut of it."""
    global N, wet, far; SEG.clear(); a = 0.
    for x, y in segments: SEG.append((x, y, a)); a += y - x
    N = int((a + .05) * SR); bus.clear(); bus.update({k: np.zeros((N, 2), np.float32) for k in names}); wet = np.zeros((N, 2), np.float32); far = np.zeros((N, 2), np.float32); return a
def where(t):
    """Long-film seconds to seconds in this cut, or None."""
    return next((n + t - a for a, b, n in SEG if a <= t < b), None)
def put(b, x, t, g=1.0, pan=0.0, w=.25, f=0.0):
    x = np.asarray(x, np.float32); x = np.stack([x, x], 1) if x.ndim == 1 else x; e = t + len(x) / SR; side = np.float32([min(1, 1 - pan), min(1, 1 + pan)]) * g
    for a, z, n in SEG:
        if a - .004 <= t < z: s, i = 0, int((n + t - a) * SR)                                     # begins inside this piece: rings a little past its end
        elif t < a and e > a + .35: s, i = int((a - t) * SR), int(n * SR)                         # was already sounding: fades in at the cut
        else: continue
        y = x[s:s + int((z - max(a, t) + (1.2 if z - a < 1e6 else 0)) * SR)]; i = max(0, i); y = y[:N - i].copy() if N > i else y[:0]
        if len(y) < 64: continue
        if s: k = min(len(y), int(.05 * SR)); y[:k] *= np.linspace(0, 1, k)[:, None]
        if len(y) < len(x) - s: k = min(len(y), int(1.1 * SR)); y[-k:] *= (np.linspace(1, 0, k) ** 1.5)[:, None]
        y *= side; bus[b][i:i + len(y)] += y; wet[i:i + len(y)] += y * w; far[i:i + len(y)] += y * f
# ---------------------------------------------------------------- drums
def skin(f0, d, bend=.9, k=6.0, slap=.5, drive=1.8):
    """A war drum: the skin starts sharp and drops, then the wood of the body answers."""
    t = T(d); fr = f0 * (1 + bend * np.exp(-t * 34)); ph = 2 * np.pi * np.cumsum(fr) / SR; x = np.sin(ph) * np.exp(-t * k) + .50 * np.sin(1.594 * ph + .4) * np.exp(-t * k * 1.7) + .34 * np.sin(2.136 * ph) * np.exp(-t * k * 2.3) + .22 * np.sin(2.65 * ph + 1) * np.exp(-t * k * 3)
    n = G.normal(0, 1, t.size); s = bp(n, 180, 900) * np.exp(-t * 30) * 2.7 + bp(n, 1400, 5200) * np.exp(-t * 70) * 2.4; return np.tanh((x + slap * s) * drive) / drive * np.clip(t * 900, 0, 1) * np.clip((d - t) * 12, 0, 1)
S_ = {k: [skin(f * G.uniform(.98, 1.02), d, b, q, s) for _ in range(3)] for k, (f, d, b, q, s) in dict(low=(56, 1.8, .9, 4.2, .7), mid=(84, 1.1, .8, 7, .8), hi=(138, .6, .6, 11, .9), tight=(212, .35, .4, 17, 1.0)).items()}
def hit(kind, t, v=1.0, pan=0.0, w=.35, f=0.0): put('drum', S_[kind][int(G.integers(3))] * v, max(0, t + G.uniform(-.004, .004)), 1, pan, w, f)
def tok(t, v=.5, pan=.3, f=1750):
    u = T(.12); put('drum', (np.sin(2 * np.pi * f * u) * np.exp(-u * 60) + .6 * np.sin(2 * np.pi * f * 1.52 * u) * np.exp(-u * 90)) * v * .5, t, 1, pan, .5)
def boom(t, v=1.0):
    """The one that empties the chest: three skins, a split of air, iron, and a hall that will not let it go."""
    put('drum', skin(41, 3.6, 1.6, 1.7, .9, 2.6) * v * 1.25, t, 1, 0, .25, .9); hit('low', t, v, -.2, .5, .8); hit('mid', t + .012, v * .8, .25, .5, .8); u = T(2.4); c = G.normal(0, 1, (u.size, 2)); put('drum', np.stack([bp(c[:, i], 90, 1600) for i in (0, 1)], 1) * (np.exp(-u * 4) * 1.05 * v)[:, None], t, 1, 0, .3, .9); note('timp', 38, t, 2.5, v * .9, 'drum', .5, .6); metal(t, v * .5); thunder(t + .015, v * .62)
def thunder(t, v=.5, d=3.4):
    """Light has a sound too: the sky tears first, then rolls away over the pillars."""
    u = T(d); o = []
    for c in (0, 1):
        n = G.normal(0, 1, u.size); cr = np.clip(lp(G.normal(0, 1, u.size), 38) * 9, 0, 1.6); tear = bp(n, 700, 5200) * cr * np.exp(-u * 7) * .9; rl = bp(n, 70, 420) * (np.exp(-u * 1.25) * np.clip(u * 9, 0, 1)) * (.45 + np.clip(lp(G.normal(0, 1, u.size), 5) * 22, 0, 1.4)) * 1.5; o.append(tear + rl)
    put('fx', np.stack(o, 1) * .34 * v * np.clip((d - u) * 3, 0, 1)[:, None], t, 1, 0, .25, .5)
def swing(t1, d=.55, v=.5, pan=-.3):
    """An arm the size of a street comes round and lands on t1."""
    u = T(d); k = u / d; n = G.normal(0, 1, u.size); x = biq(n, 160 + 900 * k ** 2, 1.6) * k ** 2.4 * np.clip((1 - k) * 30, 0, 1); put('fx', x * 1.1 * v, t1 - d, 1, pan, .3, .3)
def metal(t, v=.5):
    u = T(3.2); x = sum(np.sin(2 * np.pi * f * u + p) * np.exp(-u * k) for f, p, k in ((183, 0, 1.6), (291, 1, 1.9), (437, 2, 2.4), (613, .5, 3), (871, 3, 4), (1290, 1, 5.5))); put('fx', x * .05 * v, t, 1, .1, .5, .6)
def roll(t0, t1, v0, v1, step=.09, kinds=('mid', 'hi')):
    t = t0; k = 0
    while t < t1 - .02: x = (t - t0) / (t1 - t0); hit(kinds[k % len(kinds)], t, v0 + (v1 - v0) * x ** 1.5, .5 * (-1) ** k, .3); t += step; k += 1
def rawhit(inst, d, v):
    L_ = [r for r in O.BANK[inst] if inst != 'timp' or 'Timpani1' in r['src'] and '_v5' in r['src']] or O.BANK[inst]; r = L_[int(G.integers(len(L_)))]; x = O.wav(r['f']); p = np.arange(int(min(len(x) - 2, (d + .3) * 44100) * SR / 44100)) * 44100 / SR; i = p.astype(int); x = x[i] * (1 - (p - i))[:, None] + x[i + 1] * (p - i)[:, None]; return x * np.clip((len(x) - np.arange(len(x))) / 9000, 0, 1)[:, None] * O.INST[inst][0] * v * .18 / max(r['rms'], .02)
def note(inst, m, t, d, v=.6, b='soul', w=.35, f=0.0, pan=None, **k): x = O.note(inst, m, d, v, **k) if O.BANK[inst][0]['m'] is not None else rawhit(inst, d, v); put(b, x, t, 1, O.INST[inst][3] if pan is None else pan, w, f)
def back(inst, m, t1, d, v=.6, b='god', f=.5):
    """A sung note played backwards, sucked into the moment t1."""
    x = O.note(inst, m, d, v, shape='flat')[::-1]; put(b, x, t1 - len(x) / SR, 1, 0, .4, f)
# ---------------------------------------------------------------- a throat with no body
def biq(x, f, q):
    """Resonance that moves: a chain of short overlapping filters is plenty for a mouth this slow."""
    h = 2400; o = np.zeros(x.size); w = np.hanning(2 * h)
    for i in range(0, x.size, h):
        a0, a1 = max(0, i - h), min(x.size, i + h); c = f[min(i, x.size - 1)]; p0 = max(0, a0 - 2400); s = bp(x[p0:a1], c * (1 - .5 / q), c * (1 + .5 / q), 1)[a0 - p0:]; o[a0:a1] += s * w[a0 - (i - h): a0 - (i - h) + a1 - a0]
    return o
VOW = dict(e=(430, 1650), i=(320, 1900), a=(690, 1080), o=(440, 780), u=(330, 640), A=(560, 1250))
def judge(t, syl, v=1.0, soft=0.0, breath=.75, f0=43.65):
    """syl: (vowel, seconds). A throat with no body: fry at 43 Hz, a second throat a tritone off, and one whistling overtone that walks the same three steps every time."""
    d = sum(s for _, s in syl) + .55; u = T(d); n = u.size; F1, F2, env, P = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n); c = 0; L = len(syl)
    for k, (w, s) in enumerate(syl):
        i, j = int(c * SR), int((c + s) * SR) if k < L - 1 else n; q = np.arange(j - i) / SR; F1[i:j], F2[i:j] = VOW[w]; e = np.clip(q / .045, 0, 1) * (.35 + .65 * np.clip((s - q) / .10, 0, 1)); env[i:j] = e if k < L - 1 else np.clip(q / .045, 0, 1) * np.exp(-np.clip(q - s * .75, 0, 9) * 5.5); P[i:j] = (1.0, .944, 1.06, .89)[k % 4] if k < L - 1 else .84; c += s
    sm = lambda x, m=.05: np.convolve(np.pad(x, (int(m * SR) // 2,) * 2, 'edge'), np.ones(int(m * SR)) / int(m * SR), 'same')[int(m * SR) // 2: int(m * SR) // 2 + n]; F1, F2, P = sm(F1, .08), sm(F2, .08), sm(P, .09); jit = lp(G.normal(0, 1, n), 14); jit = jit / jit.std() * .012; out = 0
    for mul, g, lag in ((1.0, 1.0, 0), (1.414, .55, .02), (.5, .7, 0), (2.02, .30, .035)):
        ph = np.cumsum(f0 * mul * P * (1 + jit) * (1 - .06 * (1 - env))) / SR; saw = (ph % 1); pulse = np.exp(-saw * 9) - .11 + .25 * np.exp(-((ph * .5) % 1) * 14); pulse = np.roll(pulse, int(lag * SR)); out = out + g * pulse
    src = out + .30 * hp(G.normal(0, 1, n), 700) * (.4 + .6 * np.exp(-((np.cumsum(f0 * P) / SR) % 1) * 5)); m = lp(src, 170) * .55 + biq(src, F1, 3.2) * 2.0 + biq(src, F2, 5) * 1.6 + bp(src, 2300, 3100) * .30
    har = np.array([12, 11, 8.5]); wh = har[np.clip((u / d * 3).astype(int), 0, 2)].astype(float); wh = sm(wh, .12) * f0 * 2; whistle = np.sin(2 * np.pi * np.cumsum(wh * (1 + .004 * np.sin(2 * np.pi * 5.1 * u))) / SR) * .14 * env ** .5; m = np.tanh((m * env) * 1.5) * .62 + whistle * (1 - .5 * soft)
    st = np.stack([m, np.roll(m, int(.013 * SR))], 1); put('god', st, t, .80 * v, 0, .35, .75)
    for q, g in ((29, .5), (30, .36), (36, .30)): note('pipe', q, t, c + .25, g * v * (1 - .6 * soft), 'god', .3, .5, a=.03, shape='sfz', pan=0)
    if breath: [back('sopr', q, t + .02, breath, .34 * v, 'god', .7) for q in (68, 74)]; x = G.normal(0, 1, int(breath * SR)); r = np.linspace(0, 1, x.size) ** 3; put('god', bp(x, 500, 2600) * r * .20 * v, t - breath, 1, 0, .4, .5)
    if not soft: hit('low', t, .8 * v, 0, .4, .6); note('cym', 60, t, 1.6, .30 * v, 'god', .5, .4)
def wind(t0, d, v=.06, lo=260, hi=1100, shape=None):
    u = T(d); e = np.clip(np.minimum(u / .3, (d - u) / .12), 0, 1) if shape is None else shape(u / d); put('fx', np.stack([bp(G.normal(0, 1, u.size), lo, hi) for _ in (0, 1)], 1) * (e * v * (1 + .5 * np.sin(u * 1.7)))[:, None], t0, 1, 0, .2)
# ---------------------------------------------------------------- the room it all happens in, and the way out
def hall(d, k, lo, hi, seed): g = np.random.default_rng(seed); u = T(d); return [(lambda x: x / np.sqrt((x ** 2).sum()))(bp(g.normal(0, 1, u.size), lo, hi) * np.exp(-u * k) * (1 - np.exp(-np.clip(u - .02, 0, 9) * 50))) for _ in (0, 1)]
def comp(y, th, r):
    ev = np.abs(y).max(1); k = 240; q = ev[:len(ev) // k * k].reshape(-1, k).max(1); o = np.empty_like(q); s_ = 0
    for i, v in enumerate(q): s_ = v if v > s_ else s_ * .962 + v * .038; o[i] = s_
    g = np.where(o > th, (o / th) ** (1 / r - 1), 1.0); return y * np.interp(np.arange(len(y)), np.arange(len(g)) * k, g)[:, None]
def mixdown(path, hushes=(), peak=.84, end=.05, drive=1.45, tail=.03):
    """hushes: (from, to, level, fade in, fade out) in long-film seconds. A blow only counts after a silence."""
    H, V = hall(1.8, 3.6, 120, 6000, 1), hall(5.0, 1.15, 70, 3200, 2); y = sum(bus.values()) + np.stack([fftconvolve(wet[:, i], H[i])[:N] * .55 + fftconvolve(far[:, i], V[i])[:N] * .60 for i in (0, 1)], 1); tt = np.arange(N) / SR
    for a, b, lv, fi, fo in hushes:
        for x, z, n in SEG:
            p, q = max(a, x), min(b, z)
            if q - p > .05: e = np.clip(np.minimum((tt - (n + p - x)) / fi, ((n + q - x) - tt) / fo), 0, 1); y *= (1 - (1 - lv) * e)[:, None]
    y = np.stack([hp(y[:, i], 27) for i in (0, 1)], 1); y = y / np.percentile(np.abs(y), 99.5) * .5; y = comp(y, .27, 2.2); y = np.tanh(y * drive) / drive * 1.3; k = int(tail * SR); y[-k:] *= np.linspace(1, 0, k)[:, None]; y = y / np.abs(y).max() * peak
    w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close(); return y
def report(y, marks):
    """Loudness every half second, whole / above 250 Hz: the second number is what a phone can play."""
    db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-6); m = np.stack([hp(y[:, i], 250) for i in (0, 1)], 1)
    for k, a, b in marks: print(f'{k:9s}', ' '.join(f'{db(y[j:j + 24000]):4.0f}/{db(m[j:j + 24000]):.0f}' for j in range(int(a * SR), min(int(b * SR), len(y)) - 12000, 24000)))
