"""The music is a toy she keeps winding: a little waltz on a music box, and it turns only because she walks. Two notes for every step.
When she is slow it is slow, when she stops it stops in the middle of a bar. Under it, later, one cello. He rings for her with a shop bell."""
import os, sys, math, zipfile, numpy as np
if not os.environ.get('BANK'):
    os.environ['BANK'] = 'build/instruments'
    if not os.path.exists('build/instruments/bank.json'): zipfile.ZipFile('assets/instruments.zip').extractall('build/instruments')
import orchestra as O
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
import film as F
from clay import ss
SR = 48000; N = int(F.END * SR); r = np.random.default_rng(11); TAU = 2 * math.pi; dry, wet = np.zeros((N + SR * 6, 2)), np.zeros((N + SR * 6, 2))
def put(x, t, g=1., pan=0., hall=.25):
    if t < 0: return
    i = int(t * SR); x = np.asarray(x); x = x if x.ndim == 2 else np.stack([x * math.cos((pan + 1) * math.pi / 4), x * math.sin((pan + 1) * math.pi / 4)], 1) * 1.2; n = min(len(x), len(dry) - i)
    if n > 0: dry[i:i + n] += x[:n] * g; wet[i:i + n] += x[:n] * g * hall
band = lambda x, a, b, o=2: sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x); low = lambda x, f, o=2: sosfilt(butter(o, f, fs=SR, output='sos'), x); high = lambda x, f, o=2: sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def tine(m, v=1., worn=0.):
    """one tooth of the comb"""
    d = 2.6 * (1 - .35 * worn); t = np.arange(int(d * SR)) / SR; f = hz(m + worn * r.normal(0, .16)); o = np.zeros(len(t))
    for h, a, k in ((1, 1, 1.5), (2.0, .16, 2.6), (3.93, .20, 5.), (6.27, .30, 8.), (9.2, .13, 14.), (12.1, .05, 22.)): o += a * np.sin(TAU * f * h * t * (1 + .0006 * worn * np.sin(TAU * 5 * t)) + r.uniform(0, 6)) * np.exp(-t * k * (1 + m / 150)) if f * h < 15000 else 0
    n = int(.02 * SR); o[:n] += band(r.normal(0, 1, n), 1800, 7000) * np.linspace(1, 0, n) ** 2 * (.22 + .5 * worn); o[:48] *= np.linspace(0, 1, 48); return o * v * .29
def crack(k=1., big=0.):
    """a joint"""
    n = int(.16 * SR); o = np.zeros(n)
    for _ in range(r.integers(2, 5)): i = int(r.uniform(0, .05) * SR); m = int(.018 * SR); o[i:i + m] += band(r.normal(0, 1, m), 700 + 900 * r.random(), 3800) * np.exp(-np.arange(m) / (.0022 * SR)) * r.uniform(.4, 1)
    t = np.arange(n) / SR; return (o + big * np.sin(TAU * 210 * t) * np.exp(-t * 60)) * k
def thud(w): t = np.arange(int(.5 * SR)) / SR; return np.sin(TAU * (38 * t + 22 * (1 - np.exp(-t * 26)) / 26 * (1 + w))) * np.exp(-t * (15 - 6 * w)) * (.3 + .7 * w) + low(r.normal(0, 1, len(t)), 500) * np.exp(-t * 42) * .9
def stretch(d=1.1):
    """something growing where nothing should"""
    n = int(d * SR); t = np.arange(n) / SR; o = np.zeros(n + SR // 3)
    for a in np.sort(r.beta(1.4, 1.8, 26)) * d: c = crack(r.uniform(.3, 1.), .3); i = int(a * SR); o[i:i + len(c)] += c[:len(o) - i]
    p = np.cumsum(52 + 90 * (t / d) ** 1.5 + 14 * np.cumsum(r.normal(0, 1, n)) / math.sqrt(n)) / SR; o[:n] += band(np.sign(np.sin(TAU * p)) * np.clip(np.sin(TAU * p * .5), 0, 1), 260, 1700) * np.sin(math.pi * t / d) ** .7 * .55; return o
def bell(v=1.): t = np.arange(int(2.4 * SR)) / SR; o = sum(a * np.sin(TAU * f * t + i) * np.exp(-t * k) for i, (f, a, k) in enumerate(((2093, .6, 2.2), (2101, .4, 2.4), (5230, .34, 4.5), (8720, .16, 9)))); o[:240] += r.normal(0, .5, 240) * np.linspace(1, 0, 240); return o * v * .16
def roar(d):
    n = int(d * SR); t = np.arange(n) / SR; f = 88 + 16 * np.sin(TAU * 1.1 * t) + 9 * np.cumsum(r.normal(0, 1, n)) / math.sqrt(n) * 3; p = np.cumsum(f) / SR; s = (2 * (p % 1) - 1) + .55 * (2 * ((p * .5) % 1) - 1) + .35 * r.normal(0, 1, n); m = np.abs(np.sin(t * 5.5 * 1.0)) ; o = band(s, 380, 760) * (.4 + .6 * m) + .6 * band(s, 1000, 1700) * m + .7 * low(s, 220); return np.tanh(o * 1.7) * (.25 + .75 * np.abs(np.sin(t * 5.5))) * ss(0, .12, t) * ss(d, d - .35, t)
def sigh(d, v): n = int(d * SR); t = np.arange(n) / SR; x = r.normal(0, 1, n); return (band(x, 380, 1100) + .5 * band(x, 1700, 3200)) * np.sin(math.pi * np.clip(t / d, 0, 1)) ** 1.6 * v
# ------------------------------------------------ the waltz: (bass, two more notes, tune on 1, 2, 3)
BRIGHT = [(53, 60, 69, 77, 81, 84), (53, 60, 69, 84, 0, 81), (52, 60, 70, 82, 81, 79), (53, 60, 69, 81, 0, 0), (53, 60, 69, 77, 81, 84), (50, 62, 65, 86, 0, 84), (48, 64, 70, 82, 79, 76), (53, 60, 69, 77, 0, 0)]
DARK = [(50, 62, 65, 74, 77, 81), (50, 62, 65, 81, 0, 80), (50, 62, 65, 81, 77, 74), (45, 61, 64, 76, 0, 0), (50, 62, 65, 74, 77, 81), (46, 62, 67, 82, 0, 81), (45, 61, 67, 79, 76, 73), (50, 62, 65, 74, 0, 0)]
def tune(beat): b = int(beat) // 3; B = (BRIGHT + DARK)[b % 16] if b < 16 else DARK[b % 8]; return B, int(beat) % 3
def turn(a, b, at, wear, first=0):
    """the comb turns from film time a to b, as fast as she walks"""
    t = np.arange(a, b, 1 / 500); rate = np.array([2 * F.v_(at(x)) / F.stride(at(x)) for x in t]); q = first + np.cumsum(rate) / 500; last = math.floor(first - 1e-6)
    for i in range(len(t)):
        k = math.floor(q[i])
        if k > last or i == 0:
            last = k; B, s = tune(k); w = wear(at(t[i])); T = t[i] + r.normal(0, .004 + .02 * w); v = 1 - .28 * w
            if B[3 + s] and r.random() > .10 * w: put(tine(B[3 + s], v * (1.1 if s == 0 else .92), w), T, 1, .12, .34)
            for n_ in ([B[0]] if s == 0 else [B[1], B[2]]): put(tine(n_ + (12 if n_ < 52 else 0), .62 if s == 0 else .34, w), T, 1, -.18, .3)
worn = lambda t: float(np.interp(t, [0, 12, 24, 30, 35, 50], [0, .08, .30, .5, 1, 1]))
turn(0, F.HOOK - .20, lambda x: F.JUMP + x, lambda t: .35, 24); turn(F.HOOK - .12, 35.2, lambda x: x, worn); turn(47.3, 49.55, lambda x: x, lambda t: 1.15, 8 * 3 + 21)
for i in range(15): put(crack(.5 + .3 * (i % 2)), 54.35 + i * .098, .30, .1, .2)                         # and somebody winds it up again
# ------------------------------------------------ her steps
LIMB = [(.0, 0), (.5, 0), (.62, 0), (.12, 0), (.33, 14.6), (.83, 14.6), (.80, 19.9), (.30, 19.9)]
def steps(a, b, at):
    t = np.arange(a, b, .004); p = np.array([F.phase(at(x)) for x in t])
    for o, since in LIMB:
        k = np.floor(p + o + 1e-9)
        for i in np.where(np.diff(k) > 0)[0]:
            u = at(t[i])
            if u < since + .8 or abs(F.v_(u)) < .02: continue
            m = F.m_(u); w = .10 + .9 * m; put(thud(m * .9), t[i], .07 + .17 * w, -.1, .15); put(crack(1, .4), t[i] - .05, .04 + .19 * m, r.uniform(-.4, .4), .25)
steps(0, F.HOOK - .1, lambda x: F.JUMP + x); steps(F.HOOK, 50, lambda x: x)
for a in (4.75, 9.4, 14.3, 14.6, 19.9, 24.9): put(stretch(1.2), a - .05, .40, .0, .3)
for b, e, s, k in F.SAYS:                                                      # he rings, she comes
    if k in (1, 2, 3): put(bell(1.0 if k == 1 else 1.3), b, .55, .15, .3); [put(bell(1.1), b + .16 * j, .5, .15, .3) for j in range(1, k + 1)] if k > 1 else 0
put(bell(.8), 52.3, .42, .5, .7); put(bell(.8), 53.3, .34, .65, .9); put(bell(.8), 53.52, .32, .7, .9)
for t, d, v in ((30.2, .9, .10), (31.8, 1., .13), (33.2, 1.2, .17), (35.2, 1.7, .22), (37.0, 1.9, .20), (46.6, 1.7, .16), (50.2, 2.2, .14)): put(sigh(d, 1.), t, v, -.35, .3)
put(roar(4.1), 41.45, .30, .1, .35)
for i in range(10): put(thud(1.), 41.5 + i * math.pi / 9, .42, .1, .25)
put(thud(1.), 49.66, 1.25, -.1, .6); put(thud(1.), 49.80, .8, .1, .6); [put(crack(1, .5), 49.62 + r.uniform(0, .5), .55, r.uniform(-.4, .4), .4) for _ in range(14)]
# ------------------------------------------------ wind, more of it as the road empties
n = len(dry); t = np.arange(n) / SR; x = r.normal(0, 1, (n, 2)); w = np.stack([band(x[:, i], 170, 620) for i in (0, 1)], 1); g = np.interp(t, [0, 2.4, 3, 12, 30, 36, 41, 42, 45.6, 47, 51, 55, 56], [.5, .5, .18, .2, .5, .8, .8, .3, .3, .8, 1.1, .9, .5]) * (.75 + .25 * np.sin(TAU * t / 7)); dry += w * g[:, None] * .10
# ------------------------------------------------ one cello, for her
def bow(inst, m, a, d, v, g=1., bend=0.): x = O.note(inst, m, d, v, bend=bend); put(x if x.ndim == 2 else x, a, g, -.2, .55)
for m, a, d, v in ((50, 17.6, 5.2, .22), (46, 22.9, 4.8, .26), (43, 27.8, 4.4, .30), (45, 32.3, 4.4, .36)): bow('cello', m, a, d, v, .8)
for m, a, d, v in ((62, 35.6, 1.5, .40), (65, 37.1, 1.0, .45), (64, 38.1, .9, .42), (62, 39.0, 2.0, .38)): bow('cello', m, a, d, v, 1.25)
bow('cello', 38, 40.4, 5.6, .7, 1.1); bow('cello', 39, 41.4, 4.4, .75, .9)
for m, a, d, v in ((69, 46.3, 1.6, .42), (67, 47.9, .85, .42), (65, 48.75, .9, .40), (62, 49.95, 3.4, .50), (57, 50.0, 3.4, .34), (61, 53.2, 2.6, .30), (57, 53.2, 2.6, .24)): bow('cello', m, a, d, v, 1.35)
q = np.arange(int(1.8 * SR)) / SR; ir = np.stack([r.normal(0, 1, len(q)) * np.exp(-q * 3.6) for _ in (0, 1)], 1); ir = np.stack([band(ir[:, i], 180, 6000) for i in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); rev = np.stack([fftconvolve(wet[:, i], ir[:, i])[:n] for i in (0, 1)], 1); out = dry + rev * .75
out[:SR * 4] += out[N:N + SR * 4] * .8; out = out[:N]; out = np.stack([high(out[:, i], 28) for i in (0, 1)], 1); gain = 10 ** (float(os.environ.get('GAIN', 0)) / 20); out = np.tanh(out * gain * 1.15) * .86; p = sys.argv[1] if len(sys.argv) > 1 else 'build/sound.wav'; wavfile.write(p, SR, (out * 32767).astype(np.int16)); print('sound', np.abs(out).max())
