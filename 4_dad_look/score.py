"""DAD, LOOK, the score. A piano that ticks like the clock in the room, a cello that says what nobody says. Twelve bars, 72 to the minute, E flat.
The last bar leans on B flat, so the film can begin again without anyone hearing the seam.   python sound.py dad out.wav"""
from soundkit import *; import soundkit as K, wave
BAR = 10 / 3; q = BAR / 4; at = lambda bar, beat=0.: (bar - 1) * BAR + beat * q
CH = [(39, (63, 70, 67, 70, 75, 70, 67, 70)), (38, (62, 70, 65, 70, 74, 70, 65, 70)), (36, (63, 72, 67, 72, 75, 72, 67, 72)), (44, (63, 72, 68, 72, 75, 72, 68, 72))]
#        1    2    3    4    5    6    7    8    9    10   11   12
TICK = (.40, .56, .60, .42, .62, .68, .38, .56, .60, .34, .38, .40)
DEEP = (.30, .80, .72, .34, .74, .80, .30, .64, .70, .22, .30, .34)
TUNE = {0: ((67, 0, 1.5), (70, 1.5, .5), (75, 2, 2)), 1: ((74, 0, 1.5), (72, 1.5, .5), (70, 2, 2)), 2: ((72, 0, 1), (75, 1, 1), (79, 2, 1.5), (77, 3.5, .5)), 3: ((75, 0, 3), (74, 3, 1))}
def sing(bar, v, tr=-12, leg=1.12, inst='cello', **k):
    for m, b, d in TUNE[(bar - 1) % 4]: note(inst, m + tr, at(bar, b) + G.uniform(-.008, .012), d * q * leg, v * (.90 + .12 * (m > 73)), 'soul', .42, .30, a=.05, **k)
def piano():
    for b in range(1, 13):
        root, arp = CH[(b - 1) % 4]; v, w = TICK[b - 1], DEEP[b - 1]
        for i, m in enumerate(arp):
            if b == 12 and i >= 4: m = (74, 70, 65, 70)[i - 4]
            note('kawai', m, at(b, i / 2) + G.uniform(-.004, .006), q * .95, v * (1.16 if i % 4 == 0 else .96 if i % 2 == 0 else .80) * G.uniform(.95, 1.05), 'soul', .38, .16)
        for i in (0, 2):
            r = 46 if b == 12 and i == 2 else root; note('kawai', r, at(b, i), q * 2.1, w * (1 if i == 0 else .82), 'soul', .3, .12)
            if w > .5: note('steinway', r - 12 if r - 12 >= 24 else r, at(b, i), q * 2.0, w * .62, 'soul', .3, .12)
        if b in (5, 6): [note('kawai', m + 12, at(b, t0), d * q * 1.2, v * .62, 'soul', .5, .4) for m, t0, d in TUNE[(b - 1) % 4]]           # the tune in bells, so it stays in the ear
        if b == 12: [note('kawai', m, at(b, t0) + .02, q * 2, .30, 'soul', .55, .5) for m, t0 in ((79, 0), (82, 1.5), (87, 2), (86, 3.5))]     # and one last time, very small
        if b in (3, 6, 9): note('kawai', arp[4] + 12, at(b, 0), q * 3, v * .55, 'soul', .5, .4)
def sub(t, d=2.2, f=36.7, v=1.):
    u = T(d); e = np.clip(u * 200, 0, 1) * np.exp(-u * 1.5) * np.clip((d - u) * 6, 0, 1); p = 2 * np.pi * np.cumsum(f * (1 + .9 * np.exp(-u * 11))) / SR; x = np.sin(p) + .5 * np.sin(2 * p) + .36 * np.sin(3 * p + .4) + .18 * np.sin(5 * p); put('drum', np.tanh(x * 1.6) * e * v, t, 1, 0, .2, .5)
def wind(t, d, v, lo, hi, sh=lambda x: np.sin(np.pi * x)): n = G.normal(0, 1, (int(d * SR), 2)); u = np.linspace(0, 1, len(n)); put('fx', np.stack([bp(n[:, i], lo, hi) for i in (0, 1)], 1) * (sh(u) * v)[:, None], t, 1, 0, .2, .2)
def whale(t, v=.5, up=1., d=2.0):
    """Something enormous, glad to be alive."""
    u = T(d); k = u / d; f = 118 * up * (1 + .75 * np.sin(np.pi * k) ** 2 + .10 * np.sin(2 * np.pi * 3.1 * u) * k); p = 2 * np.pi * np.cumsum(f) / SR; x = sum(np.sin(h * p + h) / h ** 1.1 for h in (1, 2, 3, 4, 6)); put('fx', x * np.sin(np.pi * k) ** .7 * .16 * v, t, 1, .15, .5, 1.)
def applause(t0, t1, v=.5):
    d = t1 - t0; n = int(d * SR); o = np.zeros((n, 2)); u = np.linspace(0, 1, n)
    for c in (0, 1): k = np.zeros(n); i = G.integers(0, n, int(d * 420)); k[i] = G.uniform(.3, 1, i.size) * np.sign(G.normal(0, 1, i.size)); b = np.exp(-T(.03) * 190) * G.normal(0, 1, len(T(.03))); o[:, c] = bp(fftconvolve(k, b)[:n], 600, 5200)
    put('fx', o * (np.clip(u * 7, 0, 1) * np.clip((1 - u) * 2.6, 0, 1) * .085 * v)[:, None], t0, 1, 0, .3, .5)
def puff(t, v): u = T(.24); put('fx', bp(G.normal(0, 1, u.size), 180, 2200) * np.exp(-u * 15) * np.clip(u * 90, 0, 1) * v * .30, t, 1, .3, .25, .25)
def beep(t, f, d=.32, v=.12): u = T(d); put('fx', (np.sin(2 * np.pi * f * u) + .4 * np.sin(2 * np.pi * f * 1.26 * u)) * np.clip(u * 90, 0, 1) * np.clip((d - u) * 40, 0, 1) * v, t, 1, 0, .25)
def click(t, v=.3): u = T(.05); put('fx', bp(G.normal(0, 1, u.size), 900, 6000) * np.exp(-u * 140) * v, t, 1, .1, .3)
def score():
    piano(); [tok(k * q, .050 if k % 2 else .066, -.35, 2300 if k % 2 else 1850) for k in range(48)]                       # the clock never stops, not once
    for b in range(1, 13):                                                                                             # a heart under it, felt more than heard
        v = (.10, .46, .40, .14, .42, .46, .12, .38, .42, .10, .12, .14)[b - 1]; hit('low', at(b), v, 0, .25, .12); hit('low', at(b, 2), v * .72, 0, .25, .12)
        if v > .3: hit('mid', at(b, 1.5), v * .42, .2, .25); hit('mid', at(b, 3), v * .5, -.2, .25); hit('mid', at(b, 3.5), v * .36, .25, .25)
    # 1. small feet, a sheet of paper
    [tok(.30 + .115 * i, .10, .35, 900 + 90 * (i % 2)) for i in range(7)]; [wind(1.05 + .13 * i, .12, .035, 2200, 7000) for i in range(3)]; note('cello', 51, 0, BAR * 1.05, .26, 'soul', .4, .3, a=.5); note('cello', 58, 0, BAR * 1.05, .20, 'soul', .4, .3, a=.6)
    # 2. the roof goes: the one deep blow
    t = at(2); back('cello', 50, t, 1.1, .5, 'soul', .4); swing(t, .45, .55, 0); boom(t, 1.05); sub(t, 2.6, 36.7, 1.15); thunder(t + .05, .45); whale(t + .85, .85, 1., 2.2); [note('cello', m, t + .05, BAR * 1.05, v, 'soul', .42, .35, a=.35) for m, v in ((38, .55), (50, .5), (57, .42), (65, .42))]
    # 3. she rides it
    sing(3, .80); sing(3, .50, -24); wind(at(3), 2.7, .040, 250, 1600); whale(7.35, 1.0, .74, 2.3); thunder(5.60, .16, 2.4); thunder(7.62, .20, 2.4); swing(at(4) - .02, .85, .42, .1)
    # 4. ten years old
    sing(4, .54); [tok(at(4) + .30 + .13 * i, .09, -.3, 820 + 80 * (i % 2)) for i in range(7)]
    # 5, 6. a thousand people stand up
    hit('low', at(5), .75, 0, .4, .5); sub(at(5), 1.4, 38.9, .42); sing(5, .86, 0); sing(5, .58, -12); sing(6, .92, 0); sing(6, .62, -12); applause(at(5) + .5, at(7) - .1, .85); [note('cello', m, at(5 + i), BAR * 1.05, .34, 'soul', .42, .3, a=.25) for i, ms in enumerate(((39, 46), (38, 46))) for m in ms]
    # 7. she almost says it
    note('cello', 60, at(7, .1), q * 1.5, .34, 'soul', .45, .35, a=.12); note('cello', 63, at(7, 1.2), q * 1.1, .30, 'soul', .45, .4, a=.12, shape='dim'); note('cello', 48, at(7), BAR * 1.05, .24, 'soul', .4, .3, a=.5); click(at(8) - .34, .34)
    # 8, 9. the wall is gone, and there is a train
    sub(at(8), 1.5, 34.6, .55); hit('low', at(8), .7, 0, .4, .5); sing(8, .74); sing(8, .52, -24); sing(9, .78); sing(9, .46, -24); wind(at(8) - .3, 6.6, .034, 200, 1300)
    [tok(23.52 + .335 * k, .11 * .88 ** k, -.3, 760 + 60 * (k % 2)) for k in range(4)]; [note('pipe', m, 25.12, 1.3, .20, 'fx', .5, .9, shape='arch') for m in (68, 72, 75)]
    tt, dt, k = 25.75, .58, 0
    while tt < 30.2: puff(tt, .62 * max(.05, 1 - (tt - 25.75) / 4.9) ** 1.2 * (1.2 if k % 4 == 0 else .75)); tt += dt; dt = max(.17, dt * .90); k += 1
    # 10. the screen goes dark. the piano does not stop: it only sounds as if the room got bigger
    click(at(10) + .30, .30); note('cello', 50, at(10), BAR * 1.1, .24, 'soul', .5, .5, a=.6); note('cello', 57, at(10, 1), BAR * .8, .20, 'soul', .5, .5, a=.6)
    # 11. it is ringing
    beep(at(11) + .28, 622.3, .34, .070); beep(at(11) + .95, 622.3, .34, .060); sing(11, .62); sing(11, .30, -24); wind(at(11) + .1, .22, .03, 2000, 7000)
    # 12. in a minute
    for m, b, d in ((63, 0, 2.0), (62, 2, 1.9)): note('cello', m, at(12, b), d * q * 1.1, .56, 'soul', .45, .35, a=.14)
    note('cello', 44, at(12), q * 2.1, .26, 'soul', .4, .3, a=.3); note('cello', 46, at(12, 2), q * 2.1, .26, 'soul', .4, .3, a=.2); [beep(at(12) + 2.58 + .30 * i, 466.2, .16, .045) for i in range(2)]
PAD = [(58, 63, 67), (58, 62, 65), (60, 63, 67), (60, 63, 68)]
def orchestra():
    """The piano and the cello tell it. Whenever the world opens, everybody else comes in; when it closes, they are gone again, as if they had never been there."""
    P = {2: .56, 3: .70, 4: .16, 5: .60, 6: .78, 7: .12, 8: .54, 9: .72, 11: .16, 12: .22}
    for b, v in P.items():
        c = PAD[(b - 1) % 4]; full = v > .5; last = b in (3, 6, 9)
        if b == 12: c = (58, 62, 65)
        for i, m in enumerate(c): note('viola' if i == 0 else 'violins', m, at(b) - (.0 if full else .04), BAR * (1.10 if not last else .96), v * (.62, .56, .52)[i], 'soul', .40, .42, a=.30 if full else .7, shape='cresc' if b in (2, 5, 8) else 'arch')
        if full:
            r = CH[(b - 1) % 4][0]; note('bass', r - 12 if r > 42 else r, at(b), BAR * 1.04, v * .72, 'soul', .3, .2, a=.10); [note('horn', m, at(b), BAR * 1.02, v * .46, 'soul', .45, .6, a=.35, shape='cresc' if not last else 'arch') for m in (c[0] - 12, c[2] - 12)]
            up = 0 if b < 8 else 0; sing(b, v * .74, up, inst='violins')
            if b in (3, 6, 9): sing(b, v * .42, 12, inst='solo'); [note('sopr', m, at(b, .5), BAR * .78, v * .34, 'soul', .5, .9, a=.45, shape='arch') for m in (75, 79)]
            A = CH[(b - 1) % 4][1]; ar = sorted(set(A)); ar = ar + [m + 12 for m in ar]
            for k in range(16): u = k % 8; n = ar[min(u, len(ar) - 1)] if (k // 8) % 2 == 0 else ar[max(0, len(ar) - 1 - u)]; note('harp', n, at(b, k / 4) + G.uniform(-.004, .006), q * .9, v * .36 * (1.2 if k % 4 == 0 else .85), 'soul', .45, .35)
    for b, v in ((2, .30), (3, .20), (5, .42), (6, .30), (8, .34), (9, .26)): back('horn', 46, at(b), 1.0, v * .5, 'soul', .5); hit('low', at(b), v, 0, .4, .5)
    for b, v in ((2, .30), (5, .34), (8, .24)): x = K.rawhit('cym', 1.5, v)[::-1]; put('fx', x * np.linspace(0, 1, len(x))[:, None] ** 1.5, at(b) - len(x) / SR, 1, 0, .4, .5)
    # the storm itself
    n = G.normal(0, 1, (int(6.8 * SR), 2)); u = np.arange(len(n)) / SR; e = np.clip(u / .25, 0, 1) * np.clip((6.62 - u) / .22, 0, 1); lo = np.stack([bp(n[:, i], 160, 900) for i in (0, 1)], 1) * (.045 * (1 + .6 * np.sin(2 * np.pi * u / 3.1 - 1)))[:, None]; hi = np.stack([bp(n[:, i], 2500, 9000) for i in (0, 1)], 1) * .014; put('fx', (lo + hi) * e[:, None], at(2) + .05, 1, 0, .15, .1)
def warm(y):
    """Wood under the strings, air above them, and a little more width than the room really has."""
    lo = np.stack([bp(y[:, i], 110, 320, 1) for i in (0, 1)], 1); hi = np.stack([hp(y[:, i], 6500, 1) for i in (0, 1)], 1); m = y.mean(1, keepdims=True); s = y - m; s = np.stack([hp(s[:, i], 220, 1) for i in (0, 1)], 1); return m + s * 1.28 + lo * .14 + hi * .22
def make(path):
    """Played twice, and only the second time is kept: its first second carries the echo of its last."""
    K.setup([(0., 40.), (0., 40.)]); score(); orchestra(); room = lp(G.normal(0, 1, K.N), 420) * .0016; K.bus['fx'] += room[:, None]
    for k in ('soul', 'fx'): K.bus[k][:] = warm(K.bus[k])
    y = mixdown(path, (), .86, tail=.004, drive=1.35)[-(40 * SR + int(.05 * SR)):][:40 * SR]; w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close(); return y
