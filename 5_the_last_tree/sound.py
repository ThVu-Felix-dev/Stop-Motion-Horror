"""THE LAST TREE, for machines and orchestra, 72 to the minute, D minor.    python sound.py out.wav
The chainsaws are real ones, recorded by people who gave them away (see README). They are near when we are with him and far when we are with her."""
import os; D0 = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault('BANK', os.path.join(D0, 'build', 'instruments'))
from soundkit import *; import soundkit as K, wave, sys
from scipy.signal import resample_poly
BAR = 10 / 3; q = BAR / 4; D_ = 2 + 15 * BAR; at = lambda b, bt=0.: 2 + (b - 1) * BAR + bt * q; CHOP1, CHOP2, STOP, BEHIND, FACE, EYES, HAND, BURST, FALL, STILL = 13.25, 19.92, at(3), at(5), at(7), at(9), at(11), at(12), at(13), at(14)
def N(i, m, t, d, v, **k): note(i, m, t, d, v, 'soul', k.pop('w', .4), k.pop('f', .4), **k)
def noise(t, d, v, lo, hi, sh=lambda x: np.sin(np.pi * x), pan=0., f=.2): n = G.normal(0, 1, (int(d * SR), 2)); u = np.linspace(0, 1, len(n)); put('fx', np.stack([bp(n[:, i], lo, hi) for i in (0, 1)], 1) * (sh(u) * v)[:, None], t, 1, pan, .3, f)
def sub(t, d=2.4, f=36.7, v=1.): u = T(d); e = np.clip(u * 200, 0, 1) * np.exp(-u * 1.5) * np.clip((d - u) * 6, 0, 1); p = 2 * np.pi * np.cumsum(f * (1 + .9 * np.exp(-u * 11))) / SR; put('drum', np.tanh((np.sin(p) + .5 * np.sin(2 * p) + .36 * np.sin(3 * p + .4) + .18 * np.sin(5 * p)) * 1.6) * e * v, t, 1, 0, .2, .5)
_c = {}
def clip(n):
    if n not in _c: w = wave.open(os.path.join(D0, 'assets', n + '.wav')); a = np.frombuffer(w.readframes(10 ** 8), np.int16).astype(np.float32) / 32768; g = np.gcd(SR, w.getframerate()); a = resample_poly(a, SR // g, w.getframerate() // g); _c[n] = a / np.sqrt((a ** 2).mean())
    return _c[n]
def edge(x, a=.01, b=.03): x = x.copy(); i, j = int(a * SR), int(b * SR); x[:i] *= np.linspace(0, 1, i); x[-j:] *= np.linspace(1, 0, j); return x
def cutsaw(t, d, v, name, off, far=False, pan=0.):
    x = clip(name)[int(off * SR):][:int(d * SR)]
    if far: x = lp(x, 1500 if far is True else far); put('fx', edge(x, .06, .3) * v, t, 1, pan, .9, 1.3)
    else: x = np.tanh(x * 1.1); put('fx', np.stack([edge(x), edge(np.roll(x, int(.0006 * SR)))], 1) * v, t, 1, pan, .10, .03)
def wind():
    """we are heading somewhere, faster and faster; then we are there"""
    d = STOP - 2.9; n = int(d * SR); u = np.linspace(0, 1, n); e = u ** 2.6 * np.clip((1 - u) * 30, 0, 1); o = np.zeros((n, 2)); w = G.normal(0, 1, (n, 2))
    for c in (0, 1):
        lo, mid, hi_ = bp(w[:, c], 120, 500), bp(w[:, c], 600, 2200), bp(w[:, c], 2500, 9000); o[:, c] = lo * .55 + mid * (.25 + .7 * u) + hi_ * u ** 2 * .7
    b = 2 * np.pi * np.cumsum(520 + 950 * u ** 1.6 + 60 * np.sin(u * 40) + 34 * np.sin(u * 97)) / SR; howl = (np.sin(b) + .4 * np.sin(b * 1.503)) * (.5 + .5 * np.sin(u * 31) ** 2) * .05; put('fx', (o * .34 + howl[:, None]) * e[:, None], 2.9, 1, 0, .2, .2)
    for i in range(9): t = 5.2 + 3.2 * (i / 9) ** .62; noise(t, .34 - .018 * i, .05 + .012 * i, 500, 5200, lambda x: np.sin(np.pi * x) ** 2, (-.7, .7)[i % 2])       # stumps going by
    noise(0, 2., .004, 120, 500); noise(8.55, .9, .22, 90, 1200, lambda x: (1 - x) ** 3)
def clang(t, v, f, pan): u = T(.5); put('fx', sum(np.sin(2 * np.pi * f * r * u) * np.exp(-u * (9 + 6 * i)) / (i + 1.4) for i, r in enumerate((1, 2.76, 5.4, 8.9))) * v, t, 1, pan, .5, .5)
def site(t0, t1, v, far=False):
    """hammers, reversing trucks, engines: a drum kit the size of a town"""
    k = 0; t = t0; s = .16 if far else 1.
    while t < t1 - .02:
        a = v * (.45 + .55 * (t - t0) / (t1 - t0)) * s; i = k % 16
        if i in (0, 6, 8, 14): hit('low', t, .60 * a, 0, .3, .3 if not far else 1.)
        if i in (4, 12): hit('mid', t, .52 * a, .2, .3, .3); clang(t, .11 * a, 392, .3)
        if i in (2, 3, 7, 10, 11, 15): clang(t, (.05 if i % 2 else .075) * a, (784, 622, 932)[i % 3], (-.5, .5, .1)[k % 3])
        tok(t, .07 * a * (1.4 if i % 4 == 0 else .8), .2, 640); t += q / 4; k += 1
    if not far:
        n = int((t1 - t0) * SR); u = np.arange(n) / SR; m = bp(G.normal(0, 1, n), 50, 320) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 27 * u))) ; e = np.clip(u / 1.2, 0, 1) * np.clip((n / SR - u) * 20, 0, 1); put('fx', m * e * .12 * v, t0, 1, -.1, .2, .1)
        for j in range(int((t1 - t0 - 1.5) / .42)): b = T(.17); put('fx', edge(np.sin(2 * np.pi * 1175 * b)) * .018 * v, t0 + 1.5 + j * .42, 1, .55, .5, .4)
Dm, Bb, F_, Gm, A_, C_, Bbh = (38, (57, 62, 65), (62, 65, 69, 74, 77, 81)), (34, (58, 62, 65), (62, 65, 70, 74, 77, 82)), (41, (57, 60, 65), (60, 65, 69, 72, 77, 81)), (31, (58, 62, 67), (62, 67, 70, 74, 79, 82)), (33, (57, 61, 64), (61, 64, 69, 73, 76, 81)), (36, (55, 60, 64), (60, 64, 67, 72, 76, 79)), (34, (58, 62, 65), (65, 70, 74, 77, 82, 86))
def band(b, bt, d, ch, v, inst='all', cut=False):
    r, mid, hp_ = ch; t = at(b, bt); L = d * q; k = dict(rel=.10) if cut else {}; on = lambda n: inst == 'all' or n in inst
    if on('bass'): N('bass', r if r >= 28 else r + 12, t, L * 1.03, v * .80, a=.05, w=.3, **k); N('tuba', r if r >= 34 else r + 12, t, L, v * .36, a=.10, **k); N('steinway', r, t, L, v * .55, w=.3)
    if on('cello'): N('cello', r + 12 if r < 38 else r, t, L * 1.03, v * .62, a=.08, **k)
    for i, m in enumerate(mid):
        if on('strings'): N('viola' if i < 2 else 'violins', m, t, L * 1.06, v * .48, a=.14, **k)
        if on('horn'): N('horn', m if m <= 62 else m - 12, t, L * 1.02, v * .50, a=.10, w=.45, f=.6, **k)
        if on('sopr') and v > .5: N('sopr', m + 12 if m + 12 >= 69 else m + 24, t, L * 1.04, v * .27, a=.25, w=.5, f=.9, **k)
    for j in range(int(d * 4)):
        u = t + j * q / 4 + G.uniform(-.003, .004); ac = 1.2 if j % 4 == 0 else .92 if j % 2 == 0 else .72
        if on('pulse'): N('cellosp', (mid[0] - 12, mid[1] - 12, mid[2] - 12, mid[1] - 12)[j % 4], u, q * .32, v * .46 * ac, f=.22); N('violinssp', mid[(j + 1) % 3] + 12, u, q * .28, v * .25 * ac, f=.3)
        if on('harp'): ar = list(hp_) + [m_ + 12 for m_ in hp_[:2]]; i = j % 16; N('harp', ar[i % 8 if (i // 8) % 2 == 0 else 7 - i % 8], u, q * .9, v * .30, w=.45)
def tune(L_):
    for b, bt, d, m, v in L_:
        t = at(b, bt); L = d * q * 1.08; N('violins', m if m <= 88 else m - 12, t, L, v * .72, a=.05); N('violins', m - 12, t, L, v * .50, a=.05); N('solo', m, t, L, v * .40, a=.06); N('horn', m - 24, t, L, v * .58, a=.05, w=.45, f=.55); N('cello', m - 24, t, L, v * .52, a=.05); N('mute', m - 12, t, L, v * .36, a=.05, f=.45); N('flute', m if m < 90 else m - 12, t, L, v * .26, a=.06, f=.45)
def piano(b, bt, m, v, d=3.2): N('kawai', m, at(b, bt), d, v, w=.6, f=.9)
def score():
    # the blow: short, low, everywhere
    sub(2, 1.7, 29.1, 1.5); boom(2, 1.25); hit('low', 2, 1., 0, .5, .8); [N(i, m, 2, .85, v, a=.012, rel=.35, w=.5, f=.9) for i, m, v in (('bass', 38, 1.), ('bass', 29, 1.), ('tuba', 38, .9), ('horn', 50, .62), ('horn', 57, .5), ('cello', 38, .8), ('steinway', 26, 1.), ('mute', 62, .3))]
    N('bass', 38, 3.3, 5.3, .30, a=1.5); N('cello', 45, 4.6, 4.0, .34, a=1.6); N('viola', 53, 6., 2.6, .40, a=1.4); N('violins', 69, 6.9, 1.75, .42, a=1.2)
    for i in range(14): t = 4.4 + 4.15 * (i / 14) ** .60; hit('low' if i % 2 == 0 else 'mid', t, .10 + .045 * i, 0, .3, .4)
    sub(STOP, 2.2, 43.65, .8); boom(STOP, .6)
    # the machines
    site(STOP + .4, CHOP1, .95); [N('cellosp', (38, 38, 45, 38, 41, 38, 40, 38)[j % 8], STOP + .4 + j * q / 4, q * .3, .30 + .010 * j, f=.2) for j in range(20)]; band(4, 0, 1.45, Dm, .62, ('bass', 'horn', 'pulse'), True); N('mute', 74, 11.3, 1.9, .34, a=1.2, rel=.08); N('horn', 57, 10.3, 2.9, .44, a=1.6, rel=.08)
    # him
    for t, n, o, v in ((CHOP1, '3-118972-A', .42, .52), (CHOP2, '3-118972-B', .02, .56)): cutsaw(t, BEHIND - CHOP1, v, n, o); cutsaw(t, BEHIND - CHOP1, v * .55, '4-169127-B', .1 if t < 15 else 1.4, pan=.1); boom(t, .7); sub(t, 1.4, 38.9, .7); noise(t + .35, 1.6, .10, 2500, 9000, lambda x: .5 + .5 * np.sin(x * 60) ** 2)
    # her, and all of it far below
    for t in (BEHIND, FACE): site(t, t + (CHOP2 - BEHIND if t < 18 else 6.4), .85 if t < 18 else .50, True)
    cutsaw(BEHIND, 4.4, .085, '5-170338-A', .1, 1300, -.2); cutsaw(BEHIND + 3.3, 1.3, .10, '3-118972-A', 3.4, 1700, .1); cutsaw(FACE, 4.9, .045, '5-170338-A', .05, 1000, -.1); cutsaw(FACE + 1.2, 1., .05, '3-118972-A', 3.5, 1200)
    noise(BEHIND, 4.6, .016, 200, 1100); noise(FACE, 20., .012, 200, 1000, lambda x: .6 + .4 * np.sin(2 * np.pi * x * 4)); [N(i, m, at(5), 4.5, v, a=1.2, rel=.12) for i, m, v in (('viola', 62, .26), ('violins', 69, .26), ('cello', 50, .26))]
    for i in range(5): u = T(.5); [put('drum', np.sin(2 * np.pi * 52 * u * (1 - .1 * u)) * np.exp(-u * 13) * np.clip(u * 300, 0, 1) * g, BEHIND + .5 + i * .9 + s, 1, 0, .4, .5) for s, g in ((0, .34), (.22, .22))]                          # the heart in the trunk
    [piano(*n) for n in ((7, .1, 74, .30), (7, .1, 50, .24), (7, 1.5, 72, .24), (7, 2.5, 69, .27), (8, 0, 70, .28), (8, 0, 46, .22), (8, 2, 69, .22), (8, 3, 65, .22))]
    noise(FACE + 2.25, .6, .020, 900, 5200, lambda x: x ** 1.4 * (1 - x) ** .3 * 1.4); noise(FACE + 2.9, 1.8, .062, 380, 3000, lambda x: np.clip(x * 7, 0, 1) * (1 - x) ** 1.5); N('violins', 74, FACE + 4.4, 2.4, .26, a=1.4); N('viola', 65, FACE + 4.4, 2.4, .24, a=1.4)
    # what she sees: a full sky, and an orchestra that loses its players
    band(9, 0, 2, Bb, .54, ('bass', 'cello', 'strings', 'horn', 'harp', 'sopr')); band(9, 2, 2, F_, .52, ('cello', 'strings', 'horn', 'harp')); band(10, 0, 2, Gm, .46, ('cello', 'strings', 'harp')); N('viola', 57, at(10, 2), 1.7, .28, a=.2); N('cello', 45, at(10, 2), 1.7, .28, a=.2)
    for b, bt, d, m, v in ((9, 0, 1.5, 77, .5), (9, 1.5, .5, 79, .48), (9, 2, 1.5, 81, .5), (9, 3.5, .5, 79, .44), (10, 0, 1.5, 77, .42), (10, 1.5, .5, 74, .38), (10, 2, 1.9, 73, .34)): N('solo', m, at(b, bt), d * q * 1.1, v, a=.08, w=.5, f=.7); (N('flute', m, at(b, bt), d * q, v * .5, a=.06, w=.5, f=.6) if b == 9 else None)
    g = np.random.default_rng(8)
    for i in range(70): t = EYES + 1.4 + 5.0 * g.random() ** .8; noise(t, .05 + .07 * g.random(), .010 + .02 * g.random(), 2200, 8000, lambda x: (1 - x) ** 3, g.uniform(-.8, .8), .5)                      # leaves, going out
    # her hand
    piano(11, .05, 62, .26); piano(11, 1.05, 61, .22, 2.); hit('low', HAND + 1.95, .5, 0, .5, .9); N('sopr', 81, HAND + 1.9, 1.5, .24, a=1., w=.5, f=1.); [N(i, m, HAND + 1.95, 1.36, v, a=1.2, rel=.06) for i, m, v in (('violins', 81, .7), ('violins', 73, .6), ('horn', 57, .7), ('cello', 45, .7), ('bass', 33, .7), ('mute', 69, .5))]
    x = K.rawhit('timproll', 2.4, .60); n = min(len(x), int(1.4 * SR)); put('soul', x[:n] * np.linspace(.03, 1, n)[:, None] ** 1.5, BURST - n / SR, 1, 0, .35, .3); x = K.rawhit('cym', 1.4, .34)[::-1]; put('fx', x * np.linspace(0, 1, len(x))[:, None] ** 2.4, BURST - len(x) / SR, 1, 0, .4, .4)
    # everything she has
    sub(BURST, 3., 58.2, 1.); boom(BURST, 1.); put('fx', K.rawhit('cym', 2.8, .50), BURST, 1, 0, .4, .5); band(12, 0, 2, Bbh, 1.); band(12, 2, 1, F_, .96); band(12, 3, 1, C_, .98); band(13, 0, 2, Gm, .84); band(13, 2, 2, A_, .56, ('bass', 'cello', 'strings', 'harp'))
    tune([(12, 0, 1.5, 86, 1.), (12, 1.5, .5, 89, 1.), (12, 2, 1, 84, .96), (12, 3, .5, 81, .92), (12, 3.5, .5, 79, .92), (13, 0, 1.5, 82, .80), (13, 1.5, .5, 81, .70), (13, 2, 1, 79, .52), (13, 3, 1, 76, .36)])
    for b, v in ((12, 1.), (13, .6)):
        for bt, w in ((0, 1.), (1.5, .4), (2, .8), (3, .5), (3.5, .6)): hit('low' if bt in (0, 2) else 'mid', at(b, bt), v * w * .62 * (1 if b == 12 else 1 - bt * .2), 0, .3, .3)
        for bt in (0, 2): N('timp', 0, at(b, bt), 1.4, v * .44)
    noise(BURST, 2.4, .11, 250, 4200, lambda x: np.clip(x * 12, 0, 1) * (1 - x) ** 1.8, f=.5); noise(FALL, 3.6, .07, 200, 1900, lambda x: np.sin(np.pi * x) ** 1.4); S = [98, 94, 93, 89, 86, 84, 81, 77, 74]
    for i in range(56): t = BURST + .2 + g.gamma(1.6, 1.5); N(('glock', 'kawai', 'harp')[i % 3], S[int(g.integers(0, 7))], min(t, STILL + 1.2), 1.6, g.uniform(.05, .13) * (1.4 if i % 3 else 1), w=.7, f=.8)
    # they switch it off. nobody says anything
    cutsaw(STILL - 1.5, 1.2, .05, '3-118972-B', 3.0, 1500); x = clip('3-118972-B')[int(2.6 * SR):int(4.9 * SR)]; put('fx', edge(lp(x, 2400), .1, 1.2) * np.linspace(1, 0, len(x)) ** 1.5 * .09, STILL - .5, 1, .1, .5, .8); noise(STILL, 5.6, .010, 180, 800)
    [piano(*n) for n in ((14, .9, 74, .27, 4.), (14, .9, 50, .20, 4.), (14, 2.2, 72, .21), (14, 3.2, 69, .22), (15, .6, 65, .22, 4.), (15, 1.9, 62, .20, 4.), (15, 1.9, 38, .20, 4.))]; N('solo', 74, at(14, 2.2), 2.6, .13, a=1.1, w=.6, f=.9); N('glock', 86, 50.18, 1.6, .09, w=.7, f=1.)
def warm(y): lo = np.stack([bp(y[:, i], 110, 320, 1) for i in (0, 1)], 1); hi = np.stack([hp(y[:, i], 6500, 1) for i in (0, 1)], 1); m = y.mean(1, keepdims=True); s = y - m; s = np.stack([hp(s[:, i], 220, 1) for i in (0, 1)], 1); return m + s * 1.28 + lo * .14 + hi * .22
def make(path):
    K.setup([(0., D_)]); wind(); score()
    for k in ('soul', 'fx'): K.bus[k][:] = warm(K.bus[k])
    y = mixdown(path, ((8.62, 9.05, .30, .02, .25), (CHOP1 - .06, CHOP1 + .01, .0, .01, .01), (CHOP2 - .05, CHOP2 + .01, .0, .01, .01)), .88, tail=.5, drive=1.25)[:int(round(D_ * SR))]; w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close(); return y
if __name__ == '__main__':
    y = make(sys.argv[1]); r = [int(round(20 * np.log10(np.sqrt((y[int(i * SR):int((i + 1) * SR)] ** 2).mean()) + 1e-6))) for i in range(52)]; print('dB each second:', *[f'{i}:{r[i:i + 4]}' for i in range(0, 52, 4)])
