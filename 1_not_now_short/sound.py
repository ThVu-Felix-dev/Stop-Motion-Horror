"""NOT NOW, the short: drums, one instrument for each soul, a voice that belongs to nobody. The full score is here; cuts.py decides which seconds of it are heard.
python sound.py short out.wav"""
from soundkit import *; import soundkit as K, cuts
DUR = dict(colossus=7, line=7, notnow=9, general=5.2, prisoner=5.2, doctor=6.6, faster=8.4, face=12, memory=3.6, test=10.6, hand=7, fall=3.6, again=9); A = {}; a = 0
for k, d in DUR.items(): A[k] = a; a += d
KIND = sys.argv[1] if len(sys.argv) > 1 else 'short'; CUT = cuts.CUT[KIND]; K.setup([(A[n] + p, A[n] + q) for n, p, q in CUT])
syl = lambda s, d: [(c, d) for c in s]
# ---------------------------------------------------------------- the souls speak
def speak(inst, ms, t, step, v=.6, dur=.85, **k):
    for i, m in enumerate(ms):
        if m: note(inst, m, t + i * step + G.uniform(-.012, .012), step * dur, v, **k)
def child(ms, t, step, v=.6): speak('glock', [m and m + 12 for m in ms], t, step, v * .75, 2.2, pan=-.3, w=.5); speak('tenrec', ms, t, step, v, .95, pan=-.3, w=.4)
SIR, SCARED, HOLD = [74], [77, None, 74, 72, 69], [69, 72, 74, 77, 74]; NOPE = [45, 39]
def nope(t, v=.8, step=.24): speak('bsnst', NOPE, t, step, v, 1.0, pan=.3); speak('bsnst', [m - 12 for m in NOPE], t, step, v * .8, 1.0, pan=.3); speak('bsn', NOPE, t, step, v * .8, .8, pan=.3)
def chains(t0, t1, v=.3, dens=5):
    for _ in range(int((t1 - t0) * dens)):
        t = G.uniform(t0, t1); f = G.uniform(900, 3400); u = T(.35); put('fx', (np.sin(2 * np.pi * f * u) + .7 * np.sin(2 * np.pi * f * 1.47 * u) + .5 * np.sin(2 * np.pi * f * 2.09 * u)) * np.exp(-u * G.uniform(14, 40)) * .05 * v * G.uniform(.3, 1), t, 1, G.uniform(-.7, .7), .6, .2)
def drop(t, d=1.7, v=.5):
    """Falling: strings let go of their note, air goes past."""
    for m in (74, 75, 68): note('violinstr', m, t, d, v * .55, 'fx', .4, .4, shape='dim', bend=-19)
    wind(t, d, .30 * v, 400, 3800, lambda x: np.clip(x * 9, 0, 1) * (1 - x) ** 1.4)
def ascend(t, d=2.2, v=.5):
    for j, m in enumerate((50, 57, 62, 66, 69, 74, 78)): note('viola' if m < 62 else 'violins', m, t + j * .07, d - j * .07, v * .7, 'soul', .5, .5, shape='cresc', a=.1)
    for j, m in enumerate((62, 69, 74, 78, 81, 86)): note('harp', m, t + j * .075, 1.6, v, 'soul', .5, .3)
    note('chime', 74, t, 2, v * .7, 'soul', .5, .6)
# ================================================================ the film
c = A['colossus']; swing(c + .25, .24, .8); boom(c + .25, 1.25); swing(c + 1.9, 1.3, .5); boom(c + .42, .8); [note('sopr', m, c + .3, 2.2, .5, 'fx', .5, .8, shape='dim') for m in (62, 63, 68)]; [note('horn', m, c + .3, 1.8, .7, 'fx', .5, .7, shape='sfz') for m in (38, 44)]
judge(c + 2.2, [('e', .30), ('i', .22), ('A', .36), ('e', .36), ('e', .75)], 1.0)
wind(0, 23, .035); B = .95
for k in range(2, 7): hit('low' if k % 2 == 0 else 'mid', c + k * B + .03, .42 + .04 * k, 0, .4, .3)
b = A['line']; WHO = (('tuba', (41, 46)), ('violins', (74, 81)), ('cello', (50, 53)), ('clar', (65, 70)), ('horn', (53, 58)), ('xylo', (72, 79)), ('harpsi', (60, 67)), ('psalt', (69, 65)))
for k in range(8):
    t = b + k * B
    if t > b + 6.9: break
    hit('low', t, .82, -.1, .4, .35); hit('mid', t + B * .5, .42, .2); tok(t + B * .25, .40, -.4); tok(t + B * .75, .5, .4, 2100)
    if k % 2: hit('hi', t + B * .625, .4, -.3); hit('hi', t + B * .875, .55, .3)
    if k > 3: hit('tight', t + B * .375, .35, .5); hit('tight', t + B * .125, .3, -.5)
    i, ms = WHO[k]; speak(i, ms, t + B * .25, B * .25, .62, 1.0)
n = A['notnow']
for k in range(9):
    if n + k * B < A['general'] - .2: hit('low', n + k * B, .40, 0, .4, .2); tok(n + (k + .5) * B, .22, .4)
bsn = lambda t, ms, st, v=.55: speak('bsn', ms, t, st, v, .7, pan=.3)
bsn(n + .3, [50, 50, 51, 53, 48], .22); child(SIR + [79], n + 1.5, .26, .75); nope(n + 2.3, .75); child(SCARED, n + 4.0, .20, .8); nope(n + 5.0, 1.0); hit('mid', n + 5.0, .5); hit('low', n + 5.24, .6); bsn(n + 6.9, [50, 50, 51, 53, 47], .24, .45); note('glass', 81, n + 6.4, 2.5, .22, 'soul', .5, .4)
def verdict(s, inst, ms, st, go, nxt, fall, v=1.0, t1=0.4):
    speak(inst, ms, s + t1, st, .78, .95, pan=0, w=.45); chains(s, s + go, .35, 7); k = 0; t = s + .1
    while t < s + go - .05: x = (t - s) / go; hit('low' if k % 4 == 0 else 'mid' if k % 2 == 0 else 'hi', t, .22 + .42 * x * x, .3 * (-1) ** k, .3); t += .30 - .17 * x; k += 1
    boom(s + go, v); swing(s + go, .6, .75); swing(s + 1.0, .95, .45, .3)
    if fall: drop(s + go + .05, 1.6, .62)
    else: ascend(s + go + .05, 2.1, .62)
    judge(s + nxt, [('e', .62)], .92, 0, .45)
g = A['general']; verdict(g, 'tuba', [41, 41, 46, 50, 48, 46], .30, 3.0, 4.0, True)
p = A['prisoner']; verdict(p, 'cello', [50, 53, 57, 56, 50], .42, 2.6, 4.2, False, .7)
d = A['doctor']; verdict(d, 'clar', [65, 70, 69, 65, 67, 70, 72], .19, 4.4, 5.5, True, 1.1, .5); judge(d + 2.9, [('u', .30), ('A', .38), ('e', .55)], 1.0)
f = A['faster']; CUTS = (('violapz', (62, 65, 69), 1.7, 0), ('violins', (81, 77, 74), 1.45, 1), ('xylo', (79, 74, 72), 1.2, 1), ('harpsi', (67, 63, 60), 1.0, 1), ('flute', (74, 81), .9, 0), ('horn', (58, 53), .8, 1), ('brake', (60, 60), .7, 1), ('fm', (84, 77), .65, 1)); q = f
for k, (i, ms, du, down) in enumerate(CUTS):
    st = (.2125, .18, .15, .125, .1125, .10, .0875, .08)[k]; m = max(1, round(du / st)); st = du / m
    for j in range(m): x = (q - f + j * st) / 8.4; hit(('low', 'hi', 'mid', 'tight')[j % 4], q + j * st, (.62 if j % 4 == 0 else .40) + .28 * x, .5 * (-1) ** j, .28); tok(q + (j + .5) * st, .20 + .30 * x, -.5 * (-1) ** j, 1900) if k < 6 else hit('tight', q + (j + .5) * st, .5, .6 * (-1) ** j)
    speak(i, ms, q + .02, du * .16, .8, 1.0, pan=.2 * (-1) ** k); go = q + du * .42; boom(go, .62 + .04 * k); swing(go, min(.3, du * .4), .5, .3 * (-1) ** k); (drop if down else ascend)(go + .03, max(.5, du * .8), .42)
    judge(go + .1, [('e', min(.42, du * .4))], .62 + .03 * k, .0, 0); q += du
e = A['face']; boom(e, 1.0); wind(e, 12, .022, 300, 900); bsn(e + .9, [50, 51, 48], .30, .5); bsn(e + 2.3, [50, 51, 50, 47], .27, .42)
for k, (x, v) in enumerate(((4.4, .30), (4.72, .20), (5.35, .36), (5.65, .24), (6.2, .42))): hit('low', e + x, v, 0, .3)
judge(e + 6.4, [('i', .34), ('u', .26), ('i', .52), ('A', .24), ('a', 1.1)], 1.18, 0, 1.1); bsn(e + 9.95, [46, 47], .30, .40); [note('glock', m, e + 10.5 + i * .5, 2, .42, 'soul', .6, .5) for i, m in enumerate((86, 81))]; [back('violinstr', m, A['memory'], .9, .5, 'fx') for m in (62, 63, 69)]
m = A['memory']
for k in range(3): boom(m + 1.2 * k, (.85, 1.05, 1.3)[k]); nope(m + 1.2 * k + .02, (.8, 1.0, 1.2)[k], .22); speak('brake', (60, 60), m + 1.2 * k, .22, .3 + .15 * k, 1.5); [note('violinstr', q + k, m + 1.2 * k, 1.05, .22 + .13 * k, 'fx', .4, .3, shape='dim') for q in (74, 75)]; back('sopr', 74, m + 1.2 * (k + 1), .4, .35, 'fx') if k < 2 else None
s = A['test']
for k, (i, away) in enumerate((('tuba', (46, 40)), ('clar', (62, 56)), ('cello', None))):
    u = s + 2.75 * k; child(HOLD, u + .15, .19, .8); [hit('mid' if j % 2 else 'low', u + .1 + j * .32, .20 + .06 * j, .3 * (-1) ** j) for j in range(6)]
    if away: speak(i, away, u + 1.3, .24, .85, 1.0); boom(u + 2.0, .95); swing(u + 2.0, .5, .6); drop(u + 2.03, .7, .6)
    else: speak('cello', (53, 57, 62), u + 1.25, .24, .85, 1.3, pan=.1); boom(u + 2.0, .6); ascend(u + 2.0, 2.3, .95); child((81, 86), u + 2.05, .25, .6)
judge(s + 8.6 - .5, [('A', .22), ('i', .42), ('A', .26), ('A', .22), ('e', .85)], .95)
h = A['hand']; bsn(h + .3, [50, 48, 47, 45], .32, .34); wind(h, 7, .016, 400, 1200)
judge(h + 3.6, [('i', .34), ('A', .28), ('o', .30), ('i', .26), ('e', .9)], .62, 1.0, 0)
for i, (x, q_) in enumerate(((1.9, 81), (2.35, 84), (2.8, 86), (3.35, 81), (5.3, 77), (5.75, 74), (6.25, 69))): note('glock', q_, h + x, 2.4, .34, 'soul', .7, .5)
L = A['fall']; t = L; st = .42; wind(L, 3.6, .42, 300, 4200, lambda x: x ** 1.6 * np.clip((1 - x) * 60, 0, 1)); hit('low', L, 1, 0, .4, .6); k = 0
while t < L + 3.52: x = (t - L) / 3.6; hit(('low', 'mid', 'hi', 'mid')[k % 4], t, .35 + .6 * x, .5 * (-1) ** k, .3); st = .42 - .36 * min(1, x * 1.15); t += st; k += 1
[note('violinstr', m, L + .3, 3.2, .52, 'fx', .4, .3, shape='cresc', bend=9) for m in (50, 56, 62, 63)]
z = A['again']; wind(z, 7, .03)
for k in range(6): hit('low', z + k * B, .5, 0, .4, .25); tok(z + (k + .5) * B, .28, .4)
child(SIR + [79, None, 77, 74, 69], z + 2.4, .21, .85); hit('mid', z + 5.4, .4); nope(z + 6.6, 1.15, .24); swing(z + 6.84, .22, .9); boom(z + 6.84, 1.45); thunder(z + 7.3, .5); thunder(z + 8.3, .5); [note('sopr', q, z + 6.9, 1.9, .5, 'fx', .5, .8, shape='dim') for q in (62, 63, 68)]
HUSH = ((A['colossus'] + 1.75, A['colossus'] + 2.18, .30, .12, .02), (A['face'] + 5.95, A['face'] + 6.38, .12, .12, .02), (A['fall'] + 3.40, A['fall'] + 3.6, .0, .03, .02), (A['again'] + 5.0, A['again'] + 6.58, .22, .3, .02))
y = mixdown(sys.argv[2] if len(sys.argv) > 2 else KIND + '.wav', HUSH); x_ = 0; M = []
for nm, p_, q_ in CUT: M.append((nm, x_, x_ + q_ - p_)); x_ += q_ - p_
report(y, M)
if os.environ.get('USED'): open(os.environ['USED'], 'w').write('\n'.join(sorted(O.USED)))
