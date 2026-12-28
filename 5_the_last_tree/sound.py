"""THE LAST TREE, for a saw and an orchestra. Six bars, 72 to the minute, D minor.
The saw is the drum. When she breathes out, nobody plays. Then everybody does.      python sound.py out.wav"""
import os; os.environ.setdefault('BANK', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build', 'instruments'))
from soundkit import *; import soundkit as K, wave, sys
BAR = 10 / 3; q = BAR / 4; D_ = 6 * BAR; at = lambda bar, beat=0.: (bar - 1) * BAR + beat * q
def N(i, m, t, d, v, **k): note(i, m, t, d, v, 'soul', k.pop('w', .4), k.pop('f', .4), **k)
def noise(t, d, v, lo, hi, sh=lambda x: np.sin(np.pi * x), pan=0., f=.2): n = G.normal(0, 1, (int(d * SR), 2)); u = np.linspace(0, 1, len(n)); put('fx', np.stack([bp(n[:, i], lo, hi) for i in (0, 1)], 1) * (sh(u) * v)[:, None], t, 1, pan, .3, f)
def sub(t, d=2.4, f=36.7, v=1.): u = T(d); e = np.clip(u * 200, 0, 1) * np.exp(-u * 1.5) * np.clip((d - u) * 6, 0, 1); p = 2 * np.pi * np.cumsum(f * (1 + .9 * np.exp(-u * 11))) / SR; put('drum', np.tanh((np.sin(p) + .5 * np.sin(2 * p) + .36 * np.sin(3 * p + .4) + .18 * np.sin(5 * p)) * 1.6) * e * v, t, 1, 0, .2, .5)
def saw(t, v, back_=False):
    """steel teeth going through something very old: a pull, and a shorter push"""
    d = q * (.40 if back_ else .52); u = T(d); k = u / d; teeth = (np.sin(2 * np.pi * np.cumsum(46 + 34 * np.sin(np.pi * k)) / SR) > 0) * .75 + .25; e = np.sin(np.pi * k) ** .7; x = bp(G.normal(0, 1, u.size), 700 if back_ else 420, 4200 if back_ else 2800) * teeth * e; r = np.sin(2 * np.pi * np.cumsum((330 if back_ else 262) * (1 + .10 * np.sin(np.pi * k))) / SR) * teeth * e * .20; put('fx', (x * .30 + r * .16) * v, t, 1, .22 if back_ else -.18, .3, .22)
# bass | middle | top, for the strings, the horns and the harp
Dm, Bb, F_, Gm, A_, C_, Bbh = (38, (57, 62, 65), (62, 65, 69, 74, 77, 81)), (34, (58, 62, 65), (62, 65, 70, 74, 77, 82)), (41, (57, 60, 65), (60, 65, 69, 72, 77, 81)), (31, (58, 62, 67), (62, 67, 70, 74, 79, 82)), (33, (57, 61, 64), (61, 64, 69, 73, 76, 81)), (36, (55, 60, 64), (60, 64, 67, 72, 76, 79)), (34, (58, 62, 65), (65, 70, 74, 77, 82, 86))
PLAY = [(1, 0, 4, Dm, .34), (2, 0, 2, Bb, .52), (2, 2, 2, F_, .60), (3, 0, 2, Gm, .74), (3, 2, 1.88, A_, .88), (5, 0, 2, Bbh, 1.), (5, 2, 1, F_, .96), (5, 3, 1, C_, .98), (6, 0, 2, Gm, .82), (6, 2, 2, A_, .60)]
TUNE = [(2, 0, 1.5, 74, .60), (2, 1.5, .5, 77, .60), (2, 2, 1.5, 81, .68), (2, 3.5, .5, 79, .68), (3, 0, 1.5, 82, .80), (3, 1.5, .5, 81, .80), (3, 2, 1, 85, .92), (3, 3, .86, 88, 1.), (5, 0, 1.5, 86, 1.), (5, 1.5, .5, 89, 1.), (5, 2, 1, 84, .96), (5, 3, .5, 81, .92), (5, 3.5, .5, 79, .92), (6, 0, 1.5, 82, .80), (6, 1.5, .5, 81, .74), (6, 2, 1, 79, .62), (6, 3, 1, 76, .50)]
def orchestra():
    for b, bt, d, (r, mid, hp_), v in PLAY:
        t = at(b, bt); L = d * q; cut = dict(rel=.10) if (b, bt) == (3, 2) else {}; big = v > .5
        N('bass', r if r >= 28 else r + 12, t, L * 1.03, v * .80, a=.05, w=.3, **cut); N('cello', r + 12 if r < 38 else r, t, L * 1.03, v * .62, a=.08, **cut)
        if big: N('tuba', r if r >= 34 else r + 12, t, L, v * .36, a=.10, **cut); N('steinway', r, t, L, v * .60, w=.3)
        for i, m in enumerate(mid):
            N('viola' if i < 2 else 'violins', m, t, L * 1.06, v * .48, a=.14 if big else .8, **cut)
            if big: N('horn', m if m <= 62 else m - 12, t, L * 1.02, v * (.52, .46, .50)[i], a=.10, w=.45, f=.6, **cut)
            if v > .7: N('sopr', m + 12 if m + 12 >= 69 else m + 24, t, L * 1.04, v * .27, a=.25, w=.5, f=.9, **cut)
        n = int(d * 4)
        for k in range(n):
            u = t + k * q / 4 + G.uniform(-.003, .004); ac = 1.2 if k % 4 == 0 else .92 if k % 2 == 0 else .72; m = (mid[0] - 12, mid[1] - 12, mid[2] - 12, mid[1] - 12)[k % 4]
            N('cellosp', m, u, q * .32, v * (.44 if big else .60) * ac, f=.22)
            if big: N('violinssp', mid[(k + 1) % 3] + 12, u, q * .28, v * .25 * ac, f=.3); ar = list(hp_) + [m_ + 12 for m_ in hp_[:2]]; j = k % 16; N('harp', ar[j % 8 if (j // 8) % 2 == 0 else 7 - j % 8], u, q * .9, v * .30, w=.45)
    for b, bt, d, m, v in TUNE:
        t = at(b, bt); L = d * q * 1.08; c = dict(rel=.10) if b == 3 and bt == 3 else {}
        N('violins', m if m <= 88 else m - 12, t, L, v * .72, a=.05, **c); N('violins', m - 12, t, L, v * .50, a=.05, **c); N('solo', m, t, L, v * .40, a=.06, **c); N('horn', m - 24, t, L, v * .58, a=.05, w=.45, f=.55, **c); N('cello', m - 24, t, L, v * .52, a=.05, **c)
        if v > .7: N('mute', m - 12, t, L, v * .36, a=.05, f=.45, **c); N('flute', m if m < 90 else m - 12, t, L, v * .26, a=.06, f=.45, **c)
def drums():
    for k in range(24):
        t = k * q; b = k // 4 + 1; v = {1: 1., 2: .85, 3: .60, 4: 0, 5: 0, 6: .35 if k % 4 < 2 else .8}[b]
        if v: saw(t + .02, v * .95); saw(t + q * .54, v * .62, True); hit('low', t, .62 * v, 0, .3, .3); tok(t, .10 * v, .1, 520)
    for b, v in ((2, .5), (3, .8), (5, 1.), (6, .6)):
        for bt, w in ((0, 1.), (1.5, .4), (2, .8), (3, .5), (3.5, .6)): hit('low' if bt in (0, 2) else 'mid', at(b, bt), v * w * .62, 0 if bt in (0, 2) else .2, .3, .3)
        for bt in (0, 2): N('timp', 0, at(b, bt), 1.4, v * .44)
    for t, v in ((at(3), .5), (at(5), 1.)):
        sub(t, 2.6, 43.65 if v < 1 else 29.1 * 2, v); boom(t, .85 * v); x = K.rawhit('cym', 2.8, .46 * v); put('fx', x, t, 1, 0, .4, .5)
    x = K.rawhit('timproll', 2.4, .55); n = min(len(x), int(1.6 * SR)); put('soul', x[:n] * np.linspace(.03, 1, n)[:, None] ** 1.5, at(4) - n / SR - .10, 1, 0, .35, .3)
    x = K.rawhit('cym', 1.4, .30)[::-1]; put('fx', x * np.linspace(0, 1, len(x))[:, None] ** 2.4, at(5) - len(x) / SR, 1, 0, .4, .4)
def breath():
    """ten seconds in, there is only her"""
    N('kawai', 69, at(4, .12), 3.4, .30, w=.6, f=.9); N('kawai', 65, at(4, 1.12), 3., .24, w=.6, f=.9); N('kawai', 38, at(4, .12), 3.4, .26, w=.5, f=.8); N('kawai', 62, at(4, 2.9), 2., .17, w=.6, f=.9); N('sopr', 81, at(4, 1.0), 2.1, .13, a=.7, w=.6, f=1.1)
    noise(10.95, .55, .020, 900, 5200, lambda x: x ** 1.4 * (1 - x) ** .3 * 1.4); noise(11.55, 1.75, .062, 380, 3000, lambda x: np.clip(x * 7, 0, 1) * (1 - x) ** 1.5); noise(12.0, 1.4, .030, 160, 900, lambda x: x ** 1.8, f=.5)
def stars():
    noise(0, 20., .006, 180, 900, lambda x: 1 + .5 * np.sin(2 * np.pi * x * 5)); noise(4.4, 1.9, .06, 220, 2200); noise(5.9, 1.9, .06, 220, 2600); noise(13.36, 2.4, .11, 250, 4200, lambda x: np.clip(x * 12, 0, 1) * (1 - x) ** 1.8, f=.5); noise(15.2, 4.6, .060, 200, 1900, lambda x: np.sin(np.pi * x) ** 1.4)
    S = [98, 94, 93, 89, 86, 84, 81, 77, 74]; g = np.random.default_rng(5)
    for i in range(46): t = 13.6 + g.gamma(1.5, 1.25); N(('glock', 'kawai', 'harp')[i % 3], (S[int(g.integers(0, 6))] if i % 3 else S[int(g.integers(1, 7))]) - (0 if i % 3 else 0), t if t < 19 else 14.2, 1.6, g.uniform(.05, .13) * (1.4 if i % 3 else 1), w=.7, f=.8)
    for i, m in enumerate(S): N('harp', m - 12, 17.0 + i * .13, 1.4, .20 - .012 * i, w=.5, f=.5)
    for k in range(12): t = k * q + .22; N('glock', S[int(g.integers(0, 4))], t, 1.2, .045, w=.7, f=.9) if k % 2 == 0 else 0
def warm(y): lo = np.stack([bp(y[:, i], 110, 320, 1) for i in (0, 1)], 1); hi = np.stack([hp(y[:, i], 6500, 1) for i in (0, 1)], 1); m = y.mean(1, keepdims=True); s = y - m; s = np.stack([hp(s[:, i], 220, 1) for i in (0, 1)], 1); return m + s * 1.28 + lo * .14 + hi * .22
def make(path):
    """played twice, and only the second time is kept: its beginning carries the echo of its end"""
    K.setup([(0., D_), (0., D_)]); orchestra(); drums(); breath(); stars()
    for k in ('soul', 'fx'): K.bus[k][:] = warm(K.bus[k])
    n = int(round(D_ * SR)); y = mixdown(path, (), .88, tail=.004, drive=1.25)[-(n + int(.05 * SR)):][:n]; k = int(.006 * SR); d = y[0] - y[-1]; y[-k:] += d / 2 * (np.linspace(0, 1, k) ** 2)[:, None]; y[:k] -= d / 2 * (np.linspace(1, 0, k) ** 2)[:, None]; w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close(); return y
if __name__ == '__main__':
    y = make(sys.argv[1]); r = [int(round(20 * np.log10(np.sqrt((y[int(i * SR / 2):int((i + 1) * SR / 2)] ** 2).mean()) + 1e-6))) for i in range(40)]; print('dB each half second:', *[r[i:i + 7] for i in range(0, 40, 7)]); print('seam', float(np.abs(y[0] - y[-1]).max().round(4)))
