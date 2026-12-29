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
    # her, and all of it far below. from here on every note is a violin
    for t in (BEHIND, FACE): site(t, t + (CHOP2 - BEHIND if t < 18 else 6.4), .85 if t < 18 else .50, True)
    cutsaw(BEHIND, 4.4, .085, '5-170338-A', .1, 1300, -.2); cutsaw(BEHIND + 3.3, 1.3, .10, '3-118972-A', 3.4, 1700, .1); cutsaw(FACE, 4.9, .045, '5-170338-A', .05, 1000, -.1); cutsaw(FACE + 1.2, 1., .05, '3-118972-A', 3.5, 1200)
    noise(BEHIND, 4.6, .016, 200, 1100); noise(FACE, 20., .012, 200, 1000, lambda x: .6 + .4 * np.sin(2 * np.pi * x * 4))
    for i in range(5): u = T(.5); [put('drum', np.sin(2 * np.pi * 52 * u * (1 - .1 * u)) * np.exp(-u * 13) * np.clip(u * 300, 0, 1) * g, BEHIND + .5 + i * .9 + s, 1, 0, .4, .5) for s, g in ((0, .34), (.22, .22))]                          # the heart in the trunk
    noise(FACE + 2.25, .6, .020, 900, 5200, lambda x: x ** 1.4 * (1 - x) ** .3 * 1.4); noise(FACE + 2.9, 1.8, .062, 380, 3000, lambda x: np.clip(x * 7, 0, 1) * (1 - x) ** 1.5)
    # one violin, low, that has something to say and cannot begin
    for b, bt, d, m, v in ((5, .15, 1.6, 57, .34), (5, 1.8, 1.1, 62, .40), (5, 3., 1.4, 65, .46), (6, .5, .9, 64, .50)): sing(b, bt, d, m, v)
    for b, bt, d, m, v in ((7, .0, 1.4, 69, .44), (7, 1.4, .6, 67, .42), (7, 2., 1.45, 65, .46), (7, 3.45, .55, 64, .40), (8, .0, 1.9, 62, .44), (8, 2., .95, 70, .50), (8, 3., 1.0, 69, .54)): sing(b, bt, d, m, v)
    pad(7, 0, 4, (57, 62, 65), .20, 1.2); pad(8, 0, 2, (58, 62, 67), .22, .8); pad(8, 2, 2, (57, 61, 64), .26, .8)
    # what she sees: eight violins, and they leave one after another
    for b, bt, d, ch, v in ((9, 0, 2, (58, 65, 70, 74, 77), .40), (9, 2, 2, (57, 65, 69, 72, 77), .38), (10, 0, 2, (62, 67, 70), .30), (10, 2, 1.9, (57,), .22)): pad(b, bt, d, ch, v, .5)
    for b, bt, d, m, v in ((9, 0, 1.4, 77, .62), (9, 1.4, .6, 79, .60), (9, 2, 1.4, 81, .66), (9, 3.4, .6, 79, .56), (10, 0, 1.4, 77, .52), (10, 1.4, .6, 74, .46), (10, 2, 1.9, 73, .42)): sing(b, bt, d, m, v, hall=.6); (sing(b, bt, d, m - 12, v * .5, hall=.6) if b == 9 else None)
    g = np.random.default_rng(8); [N('solopz', int(g.choice([74, 77, 81, 86, 89])), EYES + .2 + k * q / 2 + g.uniform(-.02, .02), .6, .20 * (1 - k / 14), w=.6, f=.8) for k in range(13) if g.random() > k / 15]
    for i in range(90): t = EYES + 1.4 + 5.0 * g.random() ** .8; noise(t, .05 + .07 * g.random(), .010 + .02 * g.random(), 2200, 8000, lambda x: (1 - x) ** 3, g.uniform(-.8, .8), .5)                      # leaves, going out
    # her hand: bows that shiver, and then climb
    for i, (m, v) in enumerate(((57, .30), (64, .28), (69, .26), (73, .24))):
        N('violinstr', m, HAND, 1.95, v * .8, a=.6, w=.4); N('violinstr', m + 12 if m < 70 else m, HAND + 1.9, 1.42, v * 2.3, a=1.0, rel=.05, w=.4)
    for k, m in enumerate((69, 71, 73, 74, 76, 77, 79, 81, 83, 85, 86, 88)): t = HAND + 2.12 + k * (1.2 / 12); N('violins', m if m <= 86 else m - 12, t, .16, .30 + .05 * k, a=.01); N('solo', m, t, .16, .34 + .05 * k, a=.01)
    x = K.rawhit('cym', 1.4, .22)[::-1]; put('fx', x * np.linspace(0, 1, len(x))[:, None] ** 2.4, BURST - len(x) / SR, 1, 0, .4, .4)
    # everything she has: the tune at last, whole, in every violin there is
    sub(BURST, 2.6, 58.2, .8); boom(BURST, .55); noise(BURST, 2.4, .08, 250, 4200, lambda x: np.clip(x * 12, 0, 1) * (1 - x) ** 1.8, f=.5); noise(FALL, 3.6, .06, 200, 1900, lambda x: np.sin(np.pi * x) ** 1.4)
    CH = [(12, 0, 2, (58, 65, 70, 74, 77), 1.), (12, 2, 1, (57, 65, 69, 72, 77), .98), (12, 3, 1, (60, 64, 67, 72, 76), 1.), (13, 0, 1, (57, 65, 69, 74, 77), 1.), (13, 1, 1, (58, 65, 70, 74), .92), (13, 2, 1, (55, 62, 67, 70, 76), .78), (13, 3, 1, (57, 61, 64, 69, 76), .60)]
    for b, bt, d, ch, v in CH:
        pad(b, bt, d, ch, v * .62, .05); [N('violinstr', m, at(b, bt), d * q * 1.02, v * .20, a=.05, w=.4) for m in ch[2:]]; ar = list(ch) + [m + 12 for m in ch[:3]]
        for j in range(int(d * 6)): i = j % (2 * len(ar) - 2); m = ar[i if i < len(ar) else 2 * len(ar) - 2 - i]; t = at(b, bt) + j * q / 6 + G.uniform(-.004, .004); N('violinssp', m, t, q * .24, v * (.40 if j % 3 == 0 else .28), f=.3)
    BIG = [(12, 0, 1.5, 86, 1.), (12, 1.5, .5, 89, 1.), (12, 2, 1., 88, .98), (12, 3, .5, 84, .94), (12, 3.5, .5, 88, 1.), (13, 0, .95, 93, 1.05), (13, .95, .55, 91, .98), (13, 1.5, .5, 89, .90), (13, 2, 1., 86, .80), (13, 3, .5, 85, .64), (13, 3.5, .5, 81, .54)]
    for b, bt, d, m, v in BIG: sing(b, bt, d, m, v * 1.05, hall=.55); sing(b, bt, d, m - 12, v * .85, hall=.55); [N('violins', k if k <= 86 else k - 12, at(b, bt) + G.uniform(-.012, .012), d * q * 1.08, v * a_, a=.04, w=.45, f=.5) for k, a_ in ((m, .80), (m - 12, .85), (m - 16 if (m - 16) % 12 in (0, 2, 4, 5, 7, 9, 10) else m - 15, .42))]
    for i in range(40): t = BURST + .2 + g.gamma(1.6, 1.4); N('solopz', int(g.choice([93, 89, 86, 84, 81, 77, 74])), min(t, STILL + .6), .8, g.uniform(.10, .24), w=.7, f=.8)
    # they switch it off. one violin is left, and it does not finish
    cutsaw(STILL - 1.5, 1.2, .05, '3-118972-B', 3.0, 1500); x = clip('3-118972-B')[int(2.6 * SR):int(4.9 * SR)]; put('fx', edge(lp(x, 2400), .1, 1.2) * np.linspace(1, 0, len(x)) ** 1.5 * .09, STILL - .5, 1, .1, .5, .8); noise(STILL, 5.6, .010, 180, 800)
    for b, bt, d, m, v in ((14, .8, 1.5, 69, .40), (14, 2.3, .7, 67, .36), (14, 3., 1.5, 65, .40), (15, .5, .8, 64, .34), (15, 1.3, 1.9, 62, .32)): sing(b, bt, d, m, v, hall=.6)
def sing(b, bt, d, m, v, hall=.45):
    """a violin alone: it leans into the note, and slides when the step is wide"""
    t = at(b, bt); L = d * q * 1.10; v = v * (.60 if b < 11 else .46 if b > 13 else 1.); N('solo', m, t, L, v, a=.05 + .10 * min(1, d / 2), w=hall, f=hall * 1.4)
    if d >= 1.: N('solo', m, t + .012, L, v * .35, a=.35, w=hall, f=hall * 1.5)
def pad(b, bt, d, ch, v, a):
    v = v * (.62 if b < 11 else 1.); [N('violins', m, at(b, bt) + G.uniform(0, .015), d * q * 1.06, v * (.9 if i else 1.), a=a, w=.45, f=.55) for i, m in enumerate(ch)]
def warm(y): lo = np.stack([bp(y[:, i], 110, 320, 1) for i in (0, 1)], 1); hi = np.stack([hp(y[:, i], 6500, 1) for i in (0, 1)], 1); m = y.mean(1, keepdims=True); s = y - m; s = np.stack([hp(s[:, i], 220, 1) for i in (0, 1)], 1); return m + s * 1.28 + lo * .14 + hi * .22
def make(path):
    K.setup([(0., D_)]); wind(); score()
    for k in ('soul', 'fx'): K.bus[k][:] = warm(K.bus[k])
    y = mixdown(path, ((8.62, 9.05, .30, .02, .25), (CHOP1 - .06, CHOP1 + .01, .0, .01, .01), (CHOP2 - .05, CHOP2 + .01, .0, .01, .01)), .88, tail=.5, drive=1.25)[:int(round(D_ * SR))]; w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close(); return y
if __name__ == '__main__':
    y = make(sys.argv[1]); r = [int(round(20 * np.log10(np.sqrt((y[int(i * SR):int((i + 1) * SR)] ** 2).mean()) + 1e-6))) for i in range(52)]; print('dB each second:', *[f'{i}:{r[i:i + 4]}' for i in range(0, 52, 4)])
