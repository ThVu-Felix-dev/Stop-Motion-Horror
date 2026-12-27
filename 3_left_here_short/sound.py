"""LEFT HERE, the score. One waltz in F. A gramophone plays it, something down there swallows it, and he gets it back.
python sound.py [long|short] out.wav"""
from soundkit import *; import soundkit as K, cuts
AT = {'dance': 0., 'omen': 4., 'ash': 5.5, 'cards': 9.5, 'hill': 11.9, 'wake': 15.3, 'statues': 23.9, 'arms': 31.9, 'found': 40.9, 'truth': 51.9, 'palm': 69.4, 'two': 78.9, 'again': 86.9}; END = 100.9; BAR = 1.5
TUNE = ((69, 1), (72, 1), (77, 1), (76, 2), (74, 1), (70, 1), (74, 1), (79, 1), (77, 2), (76, 1), (81, 1.5), (79, .5), (77, 1), (74, 2), (77, 1), (79, 1), (76, 1), (72, 1), (77, 3))
CH = ((41, 57, 60), (50, 57, 65), (43, 58, 62), (48, 58, 64), (45, 60, 65), (46, 58, 62), (48, 55, 58), (41, 57, 60))
def tune(inst, t, beat, v=.6, tr=0, i0=0, i1=99, bus_='soul', leg=1.05, till=1e9, **k):
    q = 0
    for i, (m, d) in enumerate(TUNE):
        if i0 <= i < i1 and t + q * beat < till: note(inst, m + tr, t + q * beat, d * beat * leg, v * (.86 + .16 * (m - 69) / 12), bus_, **k)
        if i >= i0: q += d
def gram(t, bars, first=0, till=1e9, v=1.):
    """The record: a piano that has been left in a cold room, a violin, a clarinet, dust."""
    b = BAR / 3
    for i in range(bars):
        if t + i * BAR >= till: break
        c = CH[(first + i) % 8]; note('steinway', c[0], t + i * BAR, b * 1.2, .62 * v, 'gram', 0, 0)
        for q in (1, 2):
            if t + (i + q / 3) * BAR < till: [note('steinway', m, t + (i + q / 3) * BAR, b * .7, .40 * v, 'gram', 0, 0) for m in c[1:]]
    st = 0; n0 = 0
    for i, (m, d) in enumerate(TUNE):
        if st >= first * 3: break
        st += d; n0 = i + 1
    tune('solo', t, b, .78 * v, 0, n0, 99, 'gram', till=till, w=0); tune('clar', t, b, .42 * v, 0, n0, 99, 'gram', till=till, w=0)
def dust(t0, t1, v=1.):
    n = int((t1 - t0) * SR); x = np.zeros(n); k = G.integers(0, n, int((t1 - t0) * 26)); x[k] = G.normal(0, 1, k.size) ** 3 * .16; x = bp(x, 700, 5200) * 5 + bp(G.normal(0, 1, n), 900, 4000) * .010
    for q in np.arange(0, t1 - t0, .77): i = int(q * SR); x[i:i + 300] += np.hanning(300)[:max(0, n - i)][:300] * .05 if i + 300 < n else 0
    put('fx', x * .55 * v, t0, 1, 0, .1)
def sub(t, d=1.1, f=37., v=1.):
    """The cold one, under the ribs. It shakes, and a second skin above it makes sure a phone can feel it too."""
    u = T(d); e = np.clip(u * 260, 0, 1) * np.exp(-u * 2.3) * np.clip((d - u) * 14, 0, 1); p = 2 * np.pi * np.cumsum(f * (1 + .5 * np.exp(-u * 16))) / SR; x = (np.sin(p) + .55 * np.sin(2 * p) + .42 * np.sin(3 * p + .5) + .22 * np.sin(5 * p)) * (.72 + .28 * np.sin(2 * np.pi * 9 * u)); put('drum', np.tanh(x * 1.7) * e * .95 * v, t, 1, 0, .2, .6)
def scratch(t, v=.5):
    u = T(.16); f = 1400 + 2600 * np.abs(np.sin(u * 30)); put('fx', bp(G.normal(0, 1, u.size), 900, 5000) * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-u * 9) * v, t, 1, .3, .2)
def cluster(t, d, ms, v=.6, inst='violinstr', shape='sfz', b='fx', f=.6, **k): [note(inst, m, t, d, v, b, .4, f, shape=shape, **k) for m in ms]
def choir(t, d, ms, v=.4, shape='arch', f=.8): [note('sopr' if m >= 70 else 'pipe', m, t, d, v, 'god', .4, f, shape=shape, a=.25, pan=.5 * (-1) ** i * .6) for i, m in enumerate(ms)]
def down(t, vow, st, v=1.):
    """It speaks the way a hill would: no bite, only weight. Not the Judge's voice; this one is sorry."""
    judge(t, [(c, st) for c in vow[:-1]] + [(vow[-1], st * 2.4)], .50 * v, 1.0, 0, 36.7)
    for m, g in ((29, .42), (36, .30), (41, .24)): note('cello' if m > 35 else 'bass', m, t, len(vow) * st + 1.2, g * v, 'god', .4, .6, a=.12)
def heart(t, v=.5): hit('low', t, v, -.05, .3, .15); hit('low', t + .17, v * .6, .05, .3, .1)
def score():
    # ---- the evening: a record, a clock, a woman turning
    a = AT['dance']; gram(a, 3, 0, 4.02); dust(a, 4.0, 1.); [tok(a + .5 + k, .10, -.3, 2300 if k % 2 else 1900) for k in range(4)]; [note('fm', m, a + .02, 3.6, .16, 'soul', .5, .4) for m in (53, 60, 69)]
    # ---- four blinks
    o = AT['omen']
    for k, (x, ms) in enumerate(((.0, (74, 75, 80)), (.38, (73, 74, 79)), (.76, (81, 82, 87)), (1.16, (69, 70, 75, 76)))): sub(o + x, .34 if k < 3 else 1.6, (37, 35, 41, 31)[k], (.9, 1., 1.05, 1.35)[k]); hit('low', o + x, .9, 0, .4, .4); hit('tight', o + x, .5, .3); cluster(o + x, .15 + .12 * (k == 3), ms, .62, f=.25); scratch(o + x + .17, .34)
    for x in (.22, .29, .58, .65, .72, .98, 1.05, 1.12): note('solo', 72, o + x, .06, .7, 'gram', 0, 0); note('steinway', 57, o + x, .06, .5, 'gram', 0, 0)
    boom(o + 1.16, .75); dust(o, 5.5, 1.3)
    # ---- the wind takes her note by note
    s = AT['ash']; wind(s + .2, 4.0, .15, 300, 2400, lambda x: np.sin(np.pi * np.clip(x, 0, 1)) ** .8); wind(s + .5, 3.4, .05, 2500, 7000, lambda x: np.sin(np.pi * x) ** 2)
    for i, (x, m) in enumerate(((.25, 69), (.75, 72), (1.25, 77), (1.95, 76), (2.75, 74), (3.55, 69))): note('kawai', m, s + x, 1.8, .52 - .05 * i, 'soul', .5, .5); note('glock', m + 12, s + x, 2., .22, 'soul', .5, .6) if i < 5 else None
    note('solo', 81, s + .6, 3.2, .46, 'soul', .5, .6, shape='dim', bend=-1.5); [note('violins', m, s + .8, 3., .26, 'soul', .5, .5, shape='dim', bend=-1) for m in (65, 69, 72)]; heart(s + 2.2, .34); heart(s + 3.2, .44); back('sopr', 77, s + 4.02, .9, .4)
    # ---- the house
    c = AT['cards']; [hit('mid', c + .28 + .11 * k, .35, .3 * (-1) ** k) for k in range(3)]; wind(c, 2.4, .12, 160, 1200); [note('cellotr', m, c + .2, 1.2, .5, 'fx', .4, .4, shape='cresc', bend=-3) for m in (43, 44)]; swing(c + 1.30, .9, .75); boom(c + 1.30, .95); boom(c + 1.48, .8); hit('low', c + 2.05, .5, 0, .4, .4)
    # ---- a hill, breathing
    h = AT['hill']
    for x, v in ((.6, .8), (3.0, .95)): hit('low', h + x, v, 0, .5, .8); sub(h + x, 1.3, 33, .55 * v); wind(h + x, 1.2, .10, 90, 700, lambda q: np.sin(np.pi * q))
    choir(h + .3, 3.2, (38, 45, 50), .40, 'cresc'); choir(h + 1.4, 2.0, (74, 75), .20, 'cresc'); thunder(h + 2.32, .8); [tok(h + x, .16, .4, 1500) for x in (1.2, 1.8, 2.4)]; hit('mid', h + 1.8, .4)
    # ---- it gets up
    w = AT['wake']
    for x, v in ((1.3, 1.15), (2.25, 1.25)): swing(w + x, .62, .8, -.4 if x < 2 else .4); boom(w + x, v); [note('horn', m, w + x, .8, .75, 'fx', .5, .7, shape='sfz') for m in (38, 44)]; thunder(w + x + .08, .5)
    choir(w, 2.6, (38, 44, 50), .36, 'cresc'); step = .235; k = 0; t = w + 2.72
    while t < w + 6.85:
        x = (t - w - 2.72) / 4.1; ac = k % 8 in (0, 3, 6); hit('low' if ac else 'mid' if k % 2 else 'hi', t, (.62 if ac else .32) + .32 * x, .4 * (-1) ** k, .35, .25 if ac else 0); tok(t + step / 2, .22 + .2 * x, -.4 * (-1) ** k, 1900); hit('tight', t + step / 2, .22 + .3 * x, .5 * (-1) ** k) if k > 7 else None; t += step; k += 1
    for i, m in enumerate((38, 39, 41, 42, 44, 45, 47, 48)): note('tuba', m, w + 2.75 + i * .27, .30, .8, 'fx', .4, .4); note('horn', m + 12, w + 2.75 + i * .27, .34, .7, 'fx', .5, .6, shape='sfz')
    boom(w + 2.75, .8); boom(w + 4.6, .95); swing(w + 5.35, .5, .8, 0); boom(w + 5.35, 1.35); cluster(w + 5.35, 1.7, (74, 75, 80, 81), .74, 'sopr', 'sfz', 'god', .9); cluster(w + 5.35, 1.5, (62, 63, 68, 74), .72, f=.5, bend=-2); [note('horn', m, w + 5.35, 1.5, .9, 'fx', .5, .7, shape='sfz') for m in (38, 44, 50)]; judge(w + 5.40, [('a', 1.25)], .75, .6, 0, 39)
    [note('sopr', m, w + x, d, .5, 'soul', .6, .9, a=.08) for x, m, d in ((6.95, 81, .5), (7.4, 84, .5), (7.85, 89, .9))]; heart(w + 7.2, .4); heart(w + 8.0, .4)
    # ---- the ones who never looked up: the waltz, walked, in the wrong mode
    q = AT['statues']; MIN = {69: 68, 76: 75, 74: 73, 81: 80}; 
    for k in range(4): hit('low', q + 2 * k, .85, 0, .5, .6); hit('mid', q + 2 * k + .5, .55, .2, .4, .3); hit('low', q + 2 * k + 1.25, .4, -.2); tok(q + 2 * k + 1., .28, .4, 1300); tok(q + 2 * k + 1.5, .24, -.4, 1600); hit('hi', q + 2 * k + 1.75, .34, .4) if k else None
    x = 0
    for m, d in TUNE[:12]: note('harp', MIN.get(m, m), q + .5 + x * .5, 1.8, .62, 'soul', .5, .4); note('kawai', MIN.get(m, m) - 12, q + .5 + x * .5, 1.4, .34, 'soul', .5, .4); x += d
    choir(q + .2, 4., (41, 48, 53), .34); choir(q + 4., 4.2, (37, 44, 53), .36, 'cresc'); [note('violins', m, q + 4., 4., .26, 'soul', .5, .6, shape='cresc') for m in (68, 73)]
    # ---- the hands
    r = AT['arms']; b = lambda t: .42 - .26 * (lambda v: v * v * (3 - 2 * v))(min(1, max(0, (t - 1) / 5.5))); p0 = -1; k = 0
    for t in np.arange(0, 8.3, 1 / 24):
        p = math.floor(t / b(t))
        if p != p0: x = t / 8.3; hit(('low', 'mid', 'hi', 'mid')[k % 4], r + t, .45 + .5 * x, .5 * (-1) ** k, .3, .15); hit('tight', r + t + b(t) / 2, .2 + .45 * x, -.5 * (-1) ** k); tok(r + t + b(t) / 2, .15 + .25 * x, .5 * (-1) ** k) if k % 2 else None; note('cellosp', (41, 41, 44, 41, 48, 41, 47, 46)[k % 8] + int(7 * x), r + t, .2, .45 + .45 * x, 'soul', .3, .1); note('violinssp', (65, 68, 72, 71)[k % 4] + int(7 * x), r + t, .15, .3 + .5 * x, 'soul', .3, .1) if t > 2.5 else None; k += 1
        p0 = p
    cluster(r + 3.2, 5.05, (62, 63, 68, 74), .52, shape='cresc', bend=7, f=.3); cluster(r + 5.6, 2.7, (79, 80, 85), .45, 'sopr', 'cresc', 'god', .5); boom(r + 6.8, .7); [swing(r + 5.8 + .35 * k, .3, .5, .5 * (-1) ** k) for k in range(6)]; boom(r + 8.28, .9)
    # ---- her
    f = AT['found']; wind(f, 9.5, .022, 300, 1000); [note('sopr', m, f + x, d, .42, 'soul', .6, .9, a=.15) for x, m, d in ((1.6, 69, .9), (2.4, 72, .9), (3.2, 77, 1.5))]; [note('cello', m, f + x, d, .62, 'soul', .5, .4, a=.12) for x, m, d in ((4.5, 57, .7), (5.1, 60, .7), (5.7, 65, 1.6))]; [note('viola', m, f + 4.4, 3.2, .3, 'soul', .5, .4) for m in (53, 60)]
    [heart(f + x, .28 + .05 * i) for i, x in enumerate((3.2, 4.2, 5.2, 6.1, 6.9, 7.6, 8.2, 8.7, 9.1, 9.4))]; cluster(f + 7.0, 2.58, (57, 58, 63, 69, 70), .6, shape='cresc', f=.4); cluster(f + 7.6, 1.98, (74, 75, 81), .5, 'sopr', 'cresc', 'god', .6); back('sopr', 86, f + 9.6, 1.0, .5); boom(f + 9.6, 1.5); sub(f + 9.6, .7, 33, 1.2); cluster(f + 9.6, .62, (69, 70, 75, 76, 81), .85, f=.2)
    # ---- nothing is lit. it says four things
    z = AT['truth']; down(z + 2.2, 'ueaaeoeA', .20); down(z + 6.4, 'aioA', .28, 1.05); down(z + 9.6, 'aioiauiA', .20, .95); down(z + 13.4, 'iiauaeoAe', .19, .8)
    for x, m in ((4.6, 69), (5.4, 72), (8.0, 77), (8.8, 76)): note('kawai', m, z + x, 2.6, .34, 'soul', .6, .6)
    [heart(z + x, .22) for x in (1.2, 5.9, 9.1)]; tune('cello', z + 10.6, .62, .50, -12, 0, 8, a=.14, till=z + 17); tune('kawai', z + 10.6, .62, .30, 0, 0, 8, till=z + 17)
    for i, ms in enumerate(((53, 60, 65), (50, 57, 65), (55, 58, 62), (48, 58, 64))): [note('viola' if m < 60 else 'violins', m, z + 10.6 + i * 1.86, 2.1, .20 + .05 * i, 'soul', .5, .5, a=.4) for m in ms]
    wind(z + 12.4, 4.4, .06, 1500, 6000, lambda x: np.sin(np.pi * x) ** 1.5); [note('glock', G.choice((77, 81, 84, 89)), z + 12.6 + .42 * i, 1.8, .16, 'soul', .6, .6) for i in range(9)]
    # ---- the hand that was open the whole time
    p = AT['palm']; swing(p + 2.15, 2.0, .45, 0); hit('low', p + 2.2, .9, 0, .5, .9); note('timp', 38, p + 2.2, 2.4, .6, 'drum', .5, .7); choir(p + .4, 3.4, (36, 43, 48), .34, 'cresc'); down(p + 2.9, 'iiiA', .30, 1.1); choir(p + 3.0, 3.6, (41, 48, 57, 72), .34)
    for i, m in enumerate((65, 69, 72, 77, 81, 84, 89)): note('folkharp', m, p + 5.0 + i * .085, 2.6, .55, 'soul', .5, .5)
    note('chime', 77, p + 5.02, 3., .6, 'soul', .6, .7); note('glock', 89, p + 5.02, 3., .5, 'soul', .6, .7); [note(I, m, p + 5.1, 4.4, .25, 'soul', .5, .5, a=.5) for I, m in (('cello', 41), ('viola', 57), ('violins', 65), ('violins', 72), ('bass', 29))]; [note('kawai', m, p + x, 2., .42, 'soul', .5, .5) for x, m in ((6.4, 69), (7.0, 72), (7.6, 77), (8.6, 76))]
    # ---- the two of them
    u = AT['two']; tune('solo', u + .2, .62, .52, 0, 0, 10, a=.08); tune('cello', u + .2 + .62 * 1.0, .62, .44, -12, 0, 8, a=.1)
    for i, ms in enumerate(((41, 57, 60), (50, 57, 65), (43, 58, 62), (48, 58, 64))): note('harp', ms[0], u + .2 + i * 1.86, 2.4, .6); [note('harp', m, u + .2 + i * 1.86 + .62 * (j + 1), 1.6, .38) for j, m in enumerate(ms[1:])]; [note('violins' if m > 58 else 'viola', m, u + .1 + i * 1.86, 2.0, .24 + .03 * i, 'soul', .5, .5, a=.3) for m in ms[1:]]
    # ---- the same evening
    e = AT['again']; gram(e + .1, 8, 0, e + 12.2); dust(e, e + 13.9, .9); b_ = BAR / 3
    tune('violins', e + .1 + 2 * BAR, b_, .68, 0, 5, 19, till=e + 10.6, w=.5, a=.06); tune('flute', e + .1 + 4 * BAR, b_, .46, 12, 10, 14, till=e + 10., w=.5)
    for i in range(2, 7): c_ = CH[i]; [note(I, m, e + .1 + i * BAR, BAR * 1.05, (.36, .52, .58, .52, .34)[i - 2], 'soul', .5, .4, a=.2) for I, m in (('cello', c_[0] + (12 if c_[0] < 43 else 0)), ('viola', c_[1]), ('viola', c_[2]), ('bass', c_[0] - 12 if c_[0] > 45 else c_[0]))]; note('harp', c_[0], e + .1 + i * BAR, 2, .5); [note('harp', m + 12, e + .1 + i * BAR + b_ * (j + 1), 1.4, .34) for j, m in enumerate(c_[1:])]
    note('chime', 81, e + 2.7, 3., .4, 'soul', .6, .7); [note('violins', m, e + 9.1, 3.2, .28, 'soul', .5, .6, shape='dim', a=.3) for m in (65, 69, 72)]; [note('kawai', m, e + x, 2.4, .42, 'soul', .5, .5) for x, m in ((12.1, 65), (12.1, 69), (12.12, 77))]; [tok(e + 10.4 + k, .10, -.3, 2300 if k % 2 else 1900) for k in range(4)]
HUSH = ((40.18, 40.92, .0, .02, .05), (51.18, 54.06, .0, .02, .03), (17.3, 17.48, .4, .08, .02), (50.32, 50.49, .1, .06, .01))
def make(kind, path):
    segs = [(AT[n] + a, AT[n] + b) for n, a, b in cuts.CUT[kind]]; d = K.setup(segs); score(); g = K.bus['gram']; n = len(g); t = np.arange(n) / SR; wow = t + .0011 * np.sin(2 * np.pi * .55 * t) + .00022 * np.sin(2 * np.pi * 6.3 * t)
    for i in (0, 1): x = np.interp(wow, t, g[:, i]); x = bp(x, 280, 3300); g[:, i] = np.tanh(x * 5.5) / 5.5 * 1.35
    m = g.mean(1); g[:] = np.stack([m * .92, m], 1); K.wet[:] += g * .30; y = mixdown(path, HUSH, tail=.25 if kind == 'long' else .12); a = 0; M = []
    for (nm, p, q) in cuts.CUT[kind]: M.append((nm, a, a + q - p)); a += q - p
    report(y, M); return d
if __name__ == '__main__':
    k = sys.argv[1] if len(sys.argv) > 1 else 'long'; make(k, sys.argv[2] if len(sys.argv) > 2 else f'{k}.wav')
    if os.environ.get('USED'): open(os.environ['USED'], 'w').write('\n'.join(sorted(O.USED)))
