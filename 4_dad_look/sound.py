"""DAD, LOOK, for piano and one cello, and then for everybody. Sixteen bars, 72 to the minute.
It starts as a clock in a quiet room. When the camera goes through her eye, a whole orchestra is on the other side.   python sound2.py out.wav"""
import os; os.environ.setdefault('BANK', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build', 'instruments'))
from score import *; import score as S0
D_ = 26 * BAR; raw = lambda i, d, v: K.rawhit(i, d, v)
# chord: bass, middle, top, and what the harp may use
Eb, Bb, Cm, Ab, Fm = (39, (55, 58, 63), (63, 67, 70, 75, 79, 82)), (38, (53, 58, 62), (62, 65, 70, 74, 77, 82)), (36, (55, 60, 63), (60, 63, 67, 72, 75, 79)), (32, (56, 60, 63), (60, 63, 68, 72, 75, 80)), (41, (56, 60, 65), (60, 65, 68, 72, 77, 80))
Bb2, F_, C_, Dm, Bbf, C2 = (34, (53, 58, 62), (62, 65, 70, 74, 77, 82)), (41, (57, 60, 65), (60, 65, 69, 72, 77, 81)), (40, (55, 60, 64), (60, 64, 67, 72, 76, 79)), (38, (57, 62, 65), (62, 65, 69, 74, 77, 81)), (34, (58, 62, 65), (62, 65, 70, 74, 77, 82)), (36, (55, 60, 67), (60, 64, 67, 72, 76, 84))
BIG = [(7, 0, 2, Eb), (7, 2, 2, Bb), (8, 0, 2, Cm), (8, 2, 2, Ab), (9, 0, 2, Ab), (9, 2, 2, Eb), (10, 0, 2, Fm), (10, 2, 2, Bb2), (11, 0, 2, F_), (11, 2, 2, C_), (12, 0, 2, Dm), (12, 2, 1, Bbf), (12, 3, 1, C2)]
HERO = [(7, 0, 1.5, 70), (7, 1.5, .5, 75), (7, 2, 1.5, 79), (7, 3.5, .5, 77), (8, 0, 1.5, 75), (8, 1.5, .5, 79), (8, 2, 1, 84), (8, 3, 1, 82), (9, 0, 2, 80), (9, 2, 1, 79), (9, 3, 1, 75), (10, 0, 1.5, 77), (10, 1.5, .5, 80), (10, 2, 2, 82),
        (11, 0, 1.5, 72), (11, 1.5, .5, 77), (11, 2, 1.5, 81), (11, 3.5, .5, 79), (12, 0, 1, 77), (12, 1, 1, 81), (12, 2, 1, 86), (12, 3, 1, 84), (13, 0, 1.6, 89)]
LV = {7: .74, 8: .80, 9: .78, 10: .86, 11: .88, 12: 1.}
def quiet():
    """Piano, cello, clock."""
    seq = {1: 0, 2: 1, 3: 2, 4: 3, 5: 0, 6: 1}; T_ = {1: .40, 2: .34, 3: .36, 4: .36, 5: .42, 6: .50, 13: .30, 14: .34, 15: .38, 16: .40}; W_ = {1: .30, 2: .26, 3: .30, 4: .30, 5: .40, 6: .56, 13: .24, 14: .22, 15: .30, 16: .34}
    for b, i in seq.items():
        root, arp = CH[i]; v, w = T_[b], W_[b]
        for k, m in enumerate(arp):
            if b == 16 and k >= 4: m = (74, 70, 65, 70)[k - 4]
            if b == 13 and k < 3: continue
            note('kawai', m, at(b, k / 2) + G.uniform(-.004, .006), q * .95, v * (1.16 if k % 4 == 0 else .96 if k % 2 == 0 else .80) * G.uniform(.95, 1.05), 'soul', .38, .16)
        for k in (0, 2):
            if b == 13 and k == 0: continue
            note('kawai', 46 if b == 16 and k == 2 else root, at(b, k), q * 2.1, w * (1 if k == 0 else .82), 'soul', .3, .12)
    [tok(k * q, .050 if k % 2 else .066, -.35, 2300 if k % 2 else 1850) for k in range(104) if not 23 <= k < 51 and not 74 < k < 95]
    def c(b, m, bt, d, v, **k): note('cello', m, at(b, bt), d * q * 1.12, v, 'soul', .42, .32, a=k.pop('a', .12), **k)
    for b, v in ((3, .44), (4, .50), (5, .56)):
        for m, bt, d in TUNE[(b - 1) % 4]: c(b, m - 12, bt, d, v)
    c(1, 51, 0, 4, .24, a=.5); c(1, 58, 0, 4, .18, a=.6); c(2, 50, 0, 4, .22, a=.5)
def gather():
    """Bars 5 and 6: nobody is playing yet, but they have all picked up their instruments."""
    for b, cs, v0, v1 in ((5, (51, 58, 63), .10, .22), (6, (50, 58, 62, 65), .24, .62)):
        for m in cs: note('viola' if m < 62 else 'violins', m, at(b), BAR * 1.02, v1, 'soul', .4, .45, a=1.2, shape='cresc')
    for k in range(16): note('cellosp', 38 if k % 4 else 26 + 12, at(6, k / 4), q * .4, .14 + .32 * (k / 16) ** 1.4, 'soul', .3, .2)
    note('bass', 34, at(6), BAR, .46, 'soul', .3, .2, a=1., shape='cresc'); [note('horn', m, at(6, 2), q * 2, .40, 'soul', .45, .6, a=.6, shape='cresc') for m in (46, 53, 58)]
def symphony():
    for b, bt, d, (r, mid, hp) in BIG:
        v = LV[b]; t = at(b, bt); L = d * q
        note('bass', r if r < 40 else r - 12, t, L * 1.05, v * .80, 'soul', .3, .2, a=.05); note('cello', r + 12 if r < 38 else r, t, L * 1.05, v * .62, 'soul', .35, .3, a=.08); note('tuba', r if r >= 34 else r + 12, t, L * .98, v * .36, 'soul', .3, .4, a=.10); note('steinway', r - 12 if r > 33 else r, t, L, v * .60, 'soul', .3, .2)
        for i, m in enumerate(mid): note('viola' if i < 2 else 'violins', m, t, L * 1.10, v * .50, 'soul', .42, .42, a=.14); note('horn', m if m <= 62 else m - 12, t, L * 1.04, v * (.50, .46, .50)[i], 'soul', .45, .6, a=.10)
        for i, m in enumerate(mid): note('sopr', m + 12 + (12 if m < 58 else 0), t, L * 1.08, v * .26, 'soul', .5, .9, a=.35)
        n = int(d * 4)                                                                                          # the engine of it: bows bouncing, every sixteenth, never stopping
        for k in range(n): m = (mid[0] - 12, mid[1] - 12, mid[2] - 12, mid[1] - 12)[k % 4]; a_ = 1.2 if k % 4 == 0 else .92 if k % 2 == 0 else .72; note('cellosp', m if m > 35 else m + 12, t + k * q / 4 + G.uniform(-.003, .004), q * .32, v * .40 * a_, 'soul', .3, .22); note('violinssp', mid[(k + 1) % 3] + 12, t + k * q / 4 + G.uniform(-.003, .004), q * .28, v * .24 * a_, 'soul', .35, .3)
        if b < 11:
            ar = list(hp) + [m + 12 for m in hp[:2]]
            for k in range(n): u = k % 16; note('harp', ar[u % 8 if (u // 8) % 2 == 0 else 7 - u % 8], t + k * q / 4, q * .9, v * .30, 'soul', .45, .35)
    for b, bt, d, m in HERO:
        v = LV.get(b, .9); t = at(b, bt); L = d * q * 1.10
        note('violins', m if m <= 88 else m - 12, t, L, v * .74, 'soul', .42, .40, a=.05); note('solo', m, t, L, v * .40, 'soul', .4, .4, a=.06); note('violins', m - 12, t, L, v * .52, 'soul', .42, .40, a=.05); note('cello', m - 24, t, L, v * .56, 'soul', .4, .3, a=.05); note('mute', m - 12 if m > 74 else m, t, L, v * .34, 'soul', .4, .45, a=.05); note('horn', m - 24, t, L, v * .60, 'soul', .45, .55, a=.05)
        if m >= 74: note('flute', m, t, L, v * .26, 'soul', .4, .45, a=.06)
        if b in (7, 9, 11): note('glock', m + 12 if m + 12 < 92 else m, t, .8, v * .20, 'soul', .5, .5)
    for b in range(7, 13):                                                                                          # drums walk under everything
        v = LV[b]; [(hit('low', at(b, k), v * (.62 if k == 0 else .40), 0, .3, .3), note('timp', 0, at(b, k), 1.4, v * (.42 if k == 0 else .26), 'soul', .3, .4)) for k in (0, 2)]; [hit('mid', at(b, k), v * .22, .2, .3) for k in (1.5, 3, 3.5)]
    for t, v in ((at(7), .95), (at(9), .72), (at(11), .80), (at(13), .85)):                                      # each world opens on the first beat of a bar
        sub(t, 2.4, 36.7 if t < 30 else 43.65, 1.0 * v); boom(t, .80 * v); x = raw('cym', 2.6, .42 * v); put('fx', x, t, 1, 0, .4, .5); x = raw('cym', 1.9, .36 * v)[::-1]; put('fx', x * np.linspace(0, 1, len(x))[:, None] ** 1.6, t - len(x) / SR, 1, 0, .4, .5); x = raw('timproll', 1.9, .5 * v); n = min(len(x), int(1.9 * SR)); put('soul', x[:n] * np.linspace(.05, 1, n)[:, None] ** 1.6, t - n / SR, 1, 0, .35, .35)
    for m in (65, 69, 72, 77): note('violins', m, at(13), q * 2.2, .60, 'soul', .45, .7, a=.03, shape='dim'); note('sopr', m if m > 66 else m + 12, at(13), q * 2.4, .28, 'soul', .5, 1., a=.1, shape='dim')
    [note('horn', m, at(13), q * 2.2, .56, 'soul', .45, .8, a=.03, shape='dim') for m in (41, 53, 57, 60)]; note('bass', 29, at(13), q * 2, .7, 'soul', .3, .3, shape='dim')
def mumble():
    """He answers without opening his mouth very much."""
    for a, b, f0, F, v in ((3.95, 4.62, 104, (260, 900), .9), (4.86, 5.01, 112, (380, 1700), .7), (5.04, 5.15, 108, (560, 1200), .55), (5.18, 5.42, 106, (360, 1800), .85), (5.44, 5.64, 92, (420, 1500), .5)):
        d = b - a; u = T(d); f = f0 * (1 + .05 * np.sin(u * 9) - .10 * u / d); p = np.cumsum(f) / SR; s = 2 * (p % 1) - 1; x = sum(bp(s, F[i] * .82, F[i] * 1.2, 1) * (1., .42)[i] for i in (0, 1)) + lp(s, 240, 1) * .7; put('fx', x * np.clip(u * 22, 0, 1) * np.clip((d - u) * 16, 0, 1) * .22 * v, a, 1, .15, .14)
def dolphin(t, v=.1, up=1., pan=0.):
    d = .42; u = T(d); k = u / d; f = (5200 + 3600 * np.sin(np.pi * k * 1.4) * up) * (1 + .02 * np.sin(u * 160)); put('fx', np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * k) ** 1.2 * v * .30, t, 1, pan, .3, .5)
    for i in range(9): u = T(.012); put('fx', hp(G.normal(0, 1, u.size), 3500, 1) * np.exp(-u * 500) * v * .8, t + d + .05 + i * (.055 - .004 * i), 1, pan, .3, .3)
def surf():
    n = int(8.6 * SR); u = np.arange(n) / SR; e = np.clip(u / 2.2, 0, 1) ** 1.5 * np.clip((8.5 - u) / 1.3, 0, 1); w = G.normal(0, 1, (n, 2)); s = np.stack([bp(w[:, i], 140, 1100) * (.6 + .4 * np.sin(2 * np.pi * u / 2.9 + i)) * .060 + bp(w[:, i], 2200, 8000) * (.5 + .5 * np.sin(2 * np.pi * u / 2.9 - 1 + i)) ** 2 * .026 for i in (0, 1)], 1); put('fx', s * e[:, None], 18.6, 1, 0, .2, .15)
def cheer(t0, t1, v):
    """A thousand throats, each on its own note."""
    n = int((t1 - t0) * SR); o = np.zeros((n, 2)); g = np.random.default_rng(8)
    for i in range(70):
        d = g.uniform(.6, 1.5); m = int(d * SR); a = int(g.uniform(0, max(1, n - m))); u = np.arange(m) / SR; f = g.uniform(280, 720) * (1 + .22 * np.sin(np.pi * u / d) + .012 * np.sin(u * 34 + i)); p = np.cumsum(f) / SR; s = np.sin(2 * np.pi * p) + .5 * np.sin(4 * np.pi * p) + .3 * np.sin(6 * np.pi * p); s *= np.sin(np.pi * u / d) ** 1.3 * g.uniform(.3, 1); pa = g.random(); o[a:a + m, 0] += s[:n - a] * (1 - pa); o[a:a + m, 1] += s[:n - a] * pa
    o = np.stack([bp(o[:, i], 300, 2600) for i in (0, 1)], 1) * .012 * v; u = np.linspace(0, 1, n); put('fx', o * (np.clip(u * 4, 0, 1) * np.clip((1 - u) * 5, 0, 1))[:, None], t0, 1, 0, .4, .5)
def engine():
    """Four beats to the bar, like everything else: the train keeps time with the timpani."""
    for k in range(32):
        t = at(11) + k * q / 4; v = np.interp(t, (33.3, 34.4, 36.4, 38.2, 40.), (.18, .5, 1., .5, .12)) * (1.25 if k % 4 == 0 else .62 if k % 2 == 0 else .42); pan = np.interp(t, (33.6, 36., 38.), (.7, 0, -.7)); u = T(.17); put('fx', bp(G.normal(0, 1, u.size), 240, 3000) * np.exp(-u * 24) * np.clip(u * 160, 0, 1) * .34 * v, t, 1, pan, .25, .2)
        if k % 4 in (0, 1): u = T(.09); put('fx', (np.sin(2 * np.pi * 92 * u) + .5 * bp(G.normal(0, 1, u.size), 900, 3800)) * np.exp(-u * 60) * .20 * v, t + .06, 1, pan, .2, .1)
    n = int(6.2 * SR); u = np.arange(n) / SR; r = lp(G.normal(0, 1, n), 170) * .22 * np.exp(-((u - 2.8) / 1.5) ** 2); put('fx', np.stack([r, r], 1), 33.4, 1, 0, .1, .1); [note('pipe', m, t, d, v, 'fx', .5, .9, shape='arch') for t, d, v in ((33.72, .55, .26), (34.40, 1.35, .30)) for m in (65, 69, 72)]
def things():
    [tok(.30 + .115 * i, .10, .35, 900 + 90 * (i % 2)) for i in range(7)]; [wind(1.05 + .13 * i, .12, .035, 2200, 7000) for i in range(3)]; [click(t, .05) for t in (3.6, 4.7, 5.9, 6.5)]
    [wind(7.95 + .12 * i, .14, .030, 1800, 6500) for i in range(2)]; [tok(10.43 + .526 * i, .13 + .012 * i, -.1, 780 + 70 * (i % 2)) for i in range(5)]; wind(9.7, .8, .03, 150, 700)
    [note('glock', m, t, 1.4, v, 'soul', .6, .7) for m, t, v in ((87, 18.62, .12), (91, 18.95, .10), (94, 19.25, .08))]; [note('harp', m, 18.55 + i * .11, 1.4, .10 + .010 * i, 'soul', .5, .5) for i, m in enumerate((62, 65, 70, 74, 77, 82, 86, 89, 94)[:9])]
    back('cello', 50, at(7), 1.6, .4, 'soul', .4); wind(18.9, 1.1, .05, 200, 1800, lambda x: x ** 2.2); S0.whale(18.75, .22, .9, 1.7); S0.whale(20.75, 1.0, .72, 2.9); S0.whale(23.75, .80, .92, 2.3); S0.whale(25.2, .35, 1.2, 1.6)
    [dolphin(t, v, u, p) for t, v, u, p in ((21.55, .10, 1, -.5), (22.70, .08, .7, .5), (24.55, .10, 1.1, .3), (25.45, .07, .8, -.4))]; surf(); applause(26.75, 33.5, 1.1); applause(28.2, 33.4, .8); cheer(26.9, 33.3, 1.); cheer(29.8, 33.2, 1.); engine()
    wind(37., 3.0, .055, 250, 2600, lambda x: x ** 1.8); applause(38.3, 40.1, .5); S0.whale(38.2, .5, 1.1, 1.7)
    # out: everything goes back into one drop of water
    x = G.normal(0, 1, (int(.9 * SR), 2)); u = np.linspace(0, 1, len(x)); put('fx', np.stack([bp(x[:, i], 200, 1500) for i in (0, 1)], 1) * ((1 - u) ** 2 * .05)[:, None], 40.4, 1, 0, .4, .7); [note('glock', m, t, 1.6, v, 'soul', .6, .8) for m, t, v in ((94, 41.46, .10), (87, 41.72, .12))]
    for t, v in ((42.00, .24),): u = T(.16); f = 620 + 1500 * (u / .16) ** 1.7; put('fx', np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-u * 20) * v, t, 1, 0, .4, .6)
    wind(42.1, 1.2, .022, 400, 2400); [click(t, .06) for t in (42.5, 42.75, 43.1, 43.3)]
    [click(t, .06) for t in (43.6, 44.3, 45.2, 46.1, 46.9)]; click(47.6, .30)
def alone():
    """Mostly nothing. A clock, a room, and now and then one note on the piano, left to ring until it is gone."""
    for t, m, v in ((45.10, 39, .20), (45.95, 58, .17), (48.65, 67, .22), (50.30, 65, .18), (51.95, 63, .20), (53.60, 36, .20), (53.66, 55, .13), (55.20, 62, .19), (56.90, 63, .17), (59.70, 32, .19), (59.76, 60, .15), (62.70, 63, .18), (64.60, 60, .15), (65.40, 58, .14),
                    (70.60, 39, .24), (70.68, 55, .17), (70.76, 63, .20), (70.84, 67, .26), (72.60, 65, .16), (75.10, 34, .24), (75.16, 53, .17), (75.24, 62, .27), (76.60, 65, .20), (77.90, 70, .22), (79.70, 36, .20), (79.78, 60, .19), (81.60, 63, .18), (82.90, 67, .17), (84.20, 32, .17), (84.28, 63, .15), (85.50, 62, .10)):
        note('kawai', m, t, 5.2, v * (1.15 if 70.5 < t < 71 else 1.85), 'soul', .62, .85)
    [click(t, .16) for t in (60.2,)]; wind(59.5, .5, .016, 1800, 6000); wind(63.6, .9, .010, 900, 3000); beep(65.27, 698.5, .12, .020)
    r = np.random.default_rng(12); n = 21; d = np.ones(n); d[2] = 2.2; d[7] = 2.; d[11] = 3.6; d += r.uniform(-.35, .45, n)                      # the same rhythm as the letters on the screen
    [tok(66.3 + x, .045 + .012 * (i % 3 == 0), .05, 1500 + 160 * (i % 4)) for i, x in enumerate(np.cumsum(d) / d.sum() * 3.3)]
    wind(70.42, .40, .035, 900, 5200, lambda x: x ** .7); beep(70.47, 587.3, .14, .030); [tok(72.45 + .40 * i, .020, -.2, 1250) for i in range(2)]; beep(75.02, 698.5, .5, .055); beep(75.14, 932.3, .7, .045); click(80.75, .26)
def make2(path):
    K.setup([(0., D_), (0., D_)]); quiet(); gather(); symphony(); mumble(); things(); alone(); room = lp(G.normal(0, 1, K.N), 420) * .0016; K.bus['fx'] += room[:, None]
    for k in ('soul', 'fx'): K.bus[k][:] = warm(K.bus[k])
    n = int(round(D_ * SR)); y = mixdown(path, (), .88, tail=.004, drive=1.25)[-(n + int(.05 * SR)):][:n]; w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close(); return y
if __name__ == '__main__':
    y = make2(sys.argv[1]); report(y, [(f'bar {b}', at(b), at(b + 1)) for b in range(1, 27)]); print('seam', np.abs(y[0] - y[-1]).max().round(4))
