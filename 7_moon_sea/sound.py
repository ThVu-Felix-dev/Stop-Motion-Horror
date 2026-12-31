"""A lantern is one small bell. The answer comes from below, two notes, very low. Then the whole orchestra leaves the water with it,
holds its breath at the top of the arch, falls, and what is left is the same small bell, now played by the stars."""
import os, sys, math, zipfile, numpy as np
if not os.environ.get("BANK"):
    os.environ["BANK"] = "build/instruments"
    if not os.path.exists("build/instruments/bank.json"): zipfile.ZipFile("assets/instruments.zip").extractall("build/instruments")
import orchestra as O
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000; END = 10.0; N = int(END * SR); r = np.random.default_rng(3); TAU = 2 * math.pi; dry, wet = np.zeros((N + SR * 5, 2)), np.zeros((N + SR * 5, 2))
def put(x, t, g=1., pan=None, hall=.35):
    x = np.asarray(x); x = x if x.ndim == 2 else np.stack([x, x], 1)
    if pan is not None: x = x * [math.cos((pan + 1) * math.pi / 4) * 1.3, math.sin((pan + 1) * math.pi / 4) * 1.3]
    i = int(max(0, t) * SR); n = min(len(x), len(dry) - i); dry[i:i + n] += x[:n] * g; wet[i:i + n] += x[:n] * g * hall
F = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output="sos"), x, axis=0)
ss = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
def p(inst, m, t, d, v, g=1., shape="arch", a=None, bend=0., hall=None): put(O.note(inst, m, d, v, a=a, shape=shape, bend=bend), t, g, O.INST[inst][3], hall if hall is not None else O.INST[inst][4] * 1.3)
# ---- water
T = np.arange(N + SR * 5) / SR; w = r.normal(0, 1, (len(T), 2)); lo = F(w, "band", [60, 420]); hi = F(r.normal(0, 1, (len(T), 2)), "band", [1400, 7000]); L = .5 + .5 * np.sin(TAU * T / 3.7 + np.array([[0], [1.1]])).T; dry += lo * (.045 + .05 * L) + hi * (.004 + .010 * L ** 3)
for _ in range(34): t0 = r.uniform(0, 10); n = int(.09 * SR); q = np.arange(n) / SR; f = r.uniform(500, 1500); put(np.sin(TAU * (f * q + 2600 * q * q)) * np.exp(-q * 45), t0, .022, r.uniform(-.7, .7), .5)        # drops against the boat
def rush(d, up, k): n = int(d * SR); q = np.arange(n) / SR; x = r.normal(0, 1, (n, 2)); e = ss(q, 0, up) * np.exp(-np.clip(q - up, 0, 99) * k); return (F(x, "band", [90, 900]) * 1.0 + F(x, "high", 1800) * .42) * e[:, None]
put(rush(2.6, .22, 1.7), 3.00, .36, -.45, .5); put(rush(1.6, .5, 1.6), 3.8, .12, -.2, .5); put(rush(2.2, .10, 2.4), 6.50, .34, .3, .5); put(rush(3.4, .16, 1.25), 7.25, 1.0, .35, .7); put(rush(3., 1.1, 1.3), 8.0, .16, 0, .4)
def boom(f, k, d=1.8): q = np.arange(int(d * SR)) / SR; return np.sin(TAU * (f * q + f * .9 * (1 - np.exp(-q * 14)) / 14)) * np.exp(-q * k)
put(boom(34, 2.6), 3.12, .55, 0, .4); put(boom(30, 1.9, 2.6), 7.28, 1.6, 0, .5)
# ---- the voice of it
def song(notes, d, br=1.):
    n = int(d * SR); q = np.arange(n) / SR; f = np.interp(q / d, *zip(*notes)); ph = np.cumsum(f * (1 + .008 * np.sin(TAU * 5.2 * q) * ss(q, .3, .8))) / SR; o = sum(a * np.sin(TAU * h * ph + h) for h, a in ((1, 1), (2, .55), (3, .28), (4, .16), (5, .09), (6.02, .05))); return o * ss(q, 0, .22) * ss(-q, -d, -d + .5) * (.8 + .2 * np.sin(TAU * 7 * q)) * br
put(song(((0, 92), (.35, 110), (.6, 147), (1, 139)), 1.7), .95, .16, -.1, 1.5); put(song(((0, 196), (.4, 294), (.75, 440), (1, 392)), 1.6), 4.35, .115, 0, 1.7); put(song(((0, 220), (.5, 165), (1, 98)), 1.3), 8.55, .06, .2, 2.4)
# ---- the lantern
p("chime", 86, .55, 2, .5, .75); p("harp", 74, .55, 2, .6); [p("harp", m, .95 + .21 * i, 1.6, .38 + .03 * i, .8) for i, m in enumerate((62, 69, 74, 76, 81, 78, 81, 86, 88, 93))]
# ---- strings: hush, rise, flight
for m, i in ((50, "cello"), (57, "viola"), (66, "violins"), (73, "violins")): p(i, m, 0, 3.2, .28, .75, "cresc", .8)
p("bass", 38, .9, 2.3, .4, .9, "cresc", .4); p("timproll", 38, 2.0, 1.2, .5, .7, "cresc")
for t0, d, B, ch in ((3.12, 1.05, 38, (50, 57, 62, 66)), (4.17, 1.05, 43, (50, 59, 62, 67)), (5.22, 1.45, 40, (52, 59, 64, 68)), (6.67, .70, 45, (52, 57, 61, 67))):
    p("bass", B, t0, d, .75, 1.0, "flat"); p("cello", B + 12, t0, d, .7, .9, "flat"); [p(i, m, t0, d, .6, .62, "flat", .06) for m, i in zip(ch, ("cello", "viola", "viola", "horn"))]
for m, t0, d in ((69, 3.12, .55), (74, 3.65, .52), (78, 4.17, .55), (81, 4.70, .52), (85, 5.22, 1.10), (83, 6.32, .36), (81, 6.67, .62)): p("violins", m, t0, d + .08, .85, 1.05, "flat", .04); p("violins", m - 12, t0, d + .08, .7, .6, "flat", .04); p("horn", m - 24 if m - 24 > 52 else m - 12, t0, d + .05, .75, .75, "flat", .05)
[p("harp", m, 3.14 + .066 * i, 1.2, .55, .55) for i, m in enumerate((50, 57, 62, 66, 69, 74, 78, 81, 86, 90, 93, 98))]; p("timp", 38, 3.12, 1.2, .9, 1.0); p("timp", 43, 4.17, 1, .55, .7); p("cym", 60, 5.2, 2, .4, .35); p("timproll", 45, 6.2, 1.05, .8, .8, "cresc")
# ---- it falls; the light goes up
p("timp", 38, 7.28, 2, 1., 1.7); p("cym", 60, 7.28, 2.6, .9, .7)
for m, i, v in ((38, "bass", .8), (50, "cello", .7), (57, "viola", .6), (62, "viola", .55), (66, "violins", .5), (69, "horn", .55)): p(i, m, 7.28, 3.0, v, .85, "dim", .05)
for i, m in enumerate((74, 78, 81, 86, 85, 90, 93, 98, 97, 102)): p("harp", m, 7.75 + .125 * i, 1.6, .5, .62); p("chime", m if m < 97 else m - 12, 7.81 + .125 * i, 1.5, .3, .28)
p("solo", 81, 7.9, .75, .5, .8, "flat", .12); p("solo", 85, 8.6, .55, .5, .8, "flat", .08); p("solo", 86, 9.1, 1.6, .55, .9, "arch", .08); p("violins", 90, 8.4, 2.2, .3, .6, "cresc", .5); p("chime", 86, 9.12, 2, .6, .85); p("harp", 98, 9.12, 2, .5, .7)
q = np.arange(int(2.6 * SR)) / SR; ir = F(r.normal(0, 1, (len(q), 2)) * np.exp(-q * 2.5)[:, None], "band", [160, 7000]); ir /= np.sqrt((ir ** 2).sum(0)); rev = np.stack([fftconvolve(wet[:, i], ir[:, i])[:len(wet)] for i in (0, 1)], 1); out = F((dry + rev * .8)[:N], "high", 26); tt = np.arange(N) / SR; out *= np.interp(tt, [0, 2.9, 3.1, 6.4, 7.2, 7.28, 8.2, 10], [1.25, 1.1, .82, .85, .72, 1.0, 1.1, 1.3])[:, None]; out *= (ss(tt, 0, .05) * (1 - .9 * ss(tt, 9.55, 10)))[:, None]; g = 10 ** (float(os.environ.get("GAIN", 0)) / 20); out = np.tanh(out * g * .50) * .88; f = sys.argv[1] if len(sys.argv) > 1 else "build/sound.wav"; os.makedirs(os.path.dirname(f) or ".", exist_ok=True); wavfile.write(f, SR, (out * 32767).astype(np.int16)); print("sound", np.abs(out).max())
