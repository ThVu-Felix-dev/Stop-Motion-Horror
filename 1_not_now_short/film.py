"""NOT NOW. Everybody dead stands in one line. The line is the test."""
import sys, zipfile; from engine import *
from PIL import Image, ImageDraw, ImageFont
W = 1080; HAND, BOOK = D + '/fonts/ReenieBeanie.ttf', D + '/fonts/IMFeENrm28P.ttf'; CREAM, GOLD, INK = (243, 238, 226), (246, 196, 40), (13, 12, 11)
ez = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1.0, max(0.0, u))); E = lambda t, a, b: ez((t - a) / (b - a)); mix = lambda a, b, u: a + (b - a) * u
# ------------------------------------------------------------- people
LV = [880, 440, 220, 110, 55, 28]; _z = zipfile.ZipFile(D + '/assets/folk.zip'); folk = lambda n: cv2.cvtColor(cv2.imdecode(np.frombuffer(_z.read(n + '.webp'), np.uint8), -1), cv2.COLOR_BGRA2RGBA); NAMES = sorted({n[:-7] for n in _z.namelist() if n.endswith('_0.webp')}); POSES = 4; ID = {n: i * POSES for i, n in enumerate(NAMES)}; _at, _w, _h, _keep = [], [], [], []
for n in NAMES:
    for k in range(POSES):
        o = folk(f'{n}_{k}'); pre = o.astype(np.float32); pre[..., :3] *= pre[..., 3:] / 255
        for h in LV:
            q = pre if h == 880 else cv2.resize(pre, None, fx=h / 880, fy=h / 880, interpolation=cv2.INTER_AREA); al = q[..., 3:]; c = np.where(al > 1, q[..., :3] * 255 / np.maximum(al, 1), 200); q = np.ascontiguousarray(np.dstack([np.clip(c, 0, 255), al]).astype(np.uint8)); _keep.append(q); _at.append(q.ctypes.data_as(up)); _w.append(q.shape[1]); _h.append(q.shape[0])
AT = (up * len(_at))(*_at); AW = (C.c_int * len(_w))(*_w); AH = (C.c_int * len(_h))(*_h); LEV = (C.c_float * 6)(*LV)
def who(n, x, z, y=0.0, h=1.8, flip=1, dim=1.0, rot=0.0, t=0.0, seed=0, fps=8): return (n, x, y, z, h, flip, dim, rot, int(t * fps + seed * 1.7) % POSES)
def put(img, v, L_, shadow=1):
    if not L_: return img
    F = v.B[2]; L_ = sorted(L_, key=lambda p: -((np.array(p[1:4]) - v.cam) @ F)); a = np.float32([(x, y, z, h, f, ID[n] + k, d, r) for n, x, y, z, h, f, d, r, k in L_]); R = np.concatenate(v.B).astype(np.float32); c = v.cam.astype(np.float32)
    L.people(v.W, v.H, c.ctypes.data_as(fp), R.ctypes.data_as(fp), C.c_float(v.f), len(a), np.ascontiguousarray(a).ctypes.data_as(fp), AT, AW, AH, 6, LEV, img.ctypes.data_as(up), shadow); return img
ORDER = "general bride prisoner doctor fireman chef rich granny astronaut king soldier nurse worker".split()
def lanes(t, lanes_, z0, z1, step=1.7, shift=0.0, near=0.0):
    """The millions: whole lines seen from behind, walking to the scale."""
    o = []; r = np.random.default_rng(4)
    for li, x in enumerate(lanes_):
        n = int((z1 - z0) / step); w = r.integers(0, len(ORDER), n); j = r.normal(0, .12, (n, 2)); hh = r.normal(1.8, .09, n)
        for i in range(n):
            z = z0 + (i * step + shift) % (n * step); nm = ORDER[w[i]]; nm = nm + '_back' if nm != 'astronaut' else nm; o.append(who(nm, x + j[i, 0] + 2.2 * math.sin(z * .035 + li), z + j[i, 1], h=hh[i], t=t, seed=i + li * 7))
    return o
# ------------------------------------------------------------- words
_f = {}
def font(p, s): return _f.setdefault((p, s), ImageFont.truetype(p, s))
PLACE = {'Everyone gets weighed': (.5, .745, 104), 'Sir?': (.30, .33, 150), 'Not now': (.60, .24, 150), "Sir, I'm scared": (.42, .33, 128), 'Next': (.5, .70, 190), 'I worked hard\nI hurt no one': (.40, .70, 116), 'Did you see\nthe child?': (.5, .20, 160), 'What child?': (.32, .55, 140), 'Can you hold\nmy hand?': (.36, .27, 122), 'The line was the test': (.5, .50, 140), 'Where is he now?': (.5, .20, 116), 'He was only scared': (.5, .74, 124), "Sir? I'm scared": (.46, .25, 140)}
def say(img, s, x, y, size, col=CREAM, face=HAND, n=999, seed=0, edge=.10, anchor='m', shake=1.2, alpha=1.0, fixed=False):
    """Words for a phone: placed by hand in the part of the picture no button covers, broken in two when they are long."""
    H_, W_ = img.shape[:2]; K_ = W_ / 1080; k0 = size
    if s == 'I was a good man': return img                                     # the wide film says it; a short has no time for him
    if not fixed and s in PLACE: x, y, q = PLACE[s]; size = (230 if s == 'Not now' and k0 == 200 else q) * max(1., SCALE[0])
    else: x, y = x / 1920, y / 1080
    f = font(face, int(size * K_))
    if '\n' not in s and f.getlength(s) > W_ * .86: w = s.split(' '); c = min(range(1, len(w)), key=lambda i: abs(len(' '.join(w[:i])) - len(s) / 2)) if len(w) > 1 else 0; s = ' '.join(w[:c]) + '\n' + ' '.join(w[c:]) if c else s
    ls = s.split('\n'); m_ = max(f.getlength(l) for l in ls)
    if m_ > W_ * .88: size *= W_ * .88 / m_; f = font(face, int(size * K_))
    r = np.random.default_rng(seed); sz = size * K_; lh = sz * (.86 if face == HAND else 1.02); wd = max(f.getlength(l) for l in ls); X, Y = min(max(x * W_, wd / 2 + W_ * .05), W_ * .95 - wd / 2), y * H_ - (len(ls) - 1) * lh / 2; X0, X1, Y0, Y1 = max(0, int(X - wd / 2 - sz)), min(W_, int(X + wd / 2 + sz)), max(0, int(Y - sz)), min(H_, int(Y + lh * len(ls) + sz * .3)); m = Image.new('L', (X1 - X0, Y1 - Y0), 0); o = Image.new('L', m.size, 0); d, e = ImageDraw.Draw(m), ImageDraw.Draw(o); sw = max(1, int(sz * (.014 if face == HAND else .004)))
    for k, l in enumerate(ls):
        q = l[:max(0, n)]; n -= len(l)
        if q: p = (X - f.getlength(l) / 2 + r.normal(0, shake) * K_ - X0, Y + k * lh + r.normal(0, shake) * K_ - Y0); d.text(p, q, font=f, fill=255, anchor='lm', stroke_width=sw); e.text(p, q, font=f, fill=255, anchor='lm', stroke_width=int(sz * edge))
    b = cv2.GaussianBlur(np.asarray(o, np.float32), (0, 0), sz * .022)[..., None] / 255 * .96 * alpha; a = np.asarray(m, np.float32)[..., None] / 255 * alpha; bg = INK if sum(col) > 300 else CREAM; q = img[Y0:Y1, X0:X1].astype(np.float32); q = q * (1 - b) + np.float32(bg) * b; q = q * (1 - a) + np.float32(col) * a; img[Y0:Y1, X0:X1] = q.astype(np.uint8); return img
SCALE = [1.]
def human(img, s, x, y, t, t0, size=104, col=CREAM, t1=99, cps=17): return say(img, s, x, y, size, col, HAND, int((t - t0) * cps) + 1, int(t * 4)) if t0 <= t < t1 and not MUTE[0] else img
def god(img, s, x, y, t, t0, size=170, t1=99):
    """The judge does not write. The words are simply there, and the picture shudders."""
    if not t0 <= t < t1: return img
    u = t - t0; SCALE[0] = 1 + .10 * math.exp(-u * 7); say(img, s, x, y, size, CREAM, BOOK, 999, int(t * 12), .075, shake=1 + 9 * math.exp(-u * 5)); SCALE[0] = 1.; return img
def quake(t, hits, k=1.0): return sum(math.exp(-(t - h) * 5.5) * k for h in hits if t >= h)
def jolt(img, q, t):
    if q < .02: return img
    r = np.random.default_rng(int(t * 24)); M = np.float32([[1 + .02 * q, 0, (r.normal(0, 15) * q - .01 * q * 1080) * img.shape[1] / 1080], [0, 1 + .02 * q, (r.normal(0, 15) * q - .01 * q * 1920) * img.shape[1] / 1080]]); return cv2.warpAffine(img, M, (img.shape[1], img.shape[0]), borderMode=cv2.BORDER_REFLECT)
def negative(img): g = 255 - img; g = np.repeat(g.mean(-1, keepdims=True), 3, -1).astype(np.uint8); yel = (img[..., 0].astype(int) - img[..., 2] > 70); g[yel] = img[yel]; return g
def strike(img, t, hits, d=.085): return negative(img) if any(0 <= t - h < d for h in hits) else img
def glow(f, v, p, rad):
    q, k = v.at(p); y, x = np.ogrid[:f.shape[0] // 4, :f.shape[1] // 4]; g = np.exp(-(((x - q[0] / 4) ** 2 + (y - q[1] / 4) ** 2) / (rad * k / 4) ** 2 * 1.6)).astype(np.float32); g = (cv2.resize(g, (f.shape[1], f.shape[0]))[..., None] * np.float32([205, 199, 186])).astype(np.uint8); np.maximum(f, g, out=f)
MUTE = [0]
NEG = np.uint8([12 + (255 - i) * .90 for i in range(256)]); SHOTS = []
AIM = dict(colossus=(1.35, 0, .05), notnow=(1.1, 0, 0), general=(1., 0, 0), prisoner=(1., 0, 0), faster=(1., -.10, 0), face=(1., 0, 0), test=(1.15, 0, 0), hand=(1., 0, 0), fall=(1.35, 0, 0), again=(1.1, 0, 0))
def shot(name, dur):
    """AIM: zoom, yaw, pitch. Every scene was drawn wide first; these three numbers find its tall version."""
    def w(fn):
        def go(t, W):
            if name in AIM: FRAME.update(zip(('zoom', 'yaw', 'pitch'), AIM[name]))
            return fn(t, W)
        SHOTS.append((name, dur, go)); return go
    return w
# ------------------------------------------------------------- light
def flick(t, hits, k=4.2):
    """Lightning: it hits, and dies slowly. No strobing: three flashes a second is the most anybody should be shown."""
    return min(1.3, sum(a * math.exp(-(t - h) * k)  for h, a in hits if t >= h))
def world(v, t, hits=(), sc=1, amt=.95, dark=.42, li=1.1, orb=None, vig=.45, src=None, T0=0.0, sf=.9, spin=.0, **p):
    """The storm behind the judge is the lamp. A second light walks between the pillars and its shadows walk with it."""
    q = flick(t, hits); w = t + T0; x, y, z = orb or (125 * math.sin(w * .62), 135 + 60 * math.sin(w * .47), 75 + 55 * math.cos(w * .62)); kick = sum(a * .75 * (1 - math.exp(-(t - h) * 2.2)) for h, a in hits if t >= h)
    f = frame(v, w, sc=sc, LX=x, LY=y, LZ=z, LI=li + 1.9 * q, DARK=dark * max(0, 1 - .8 * q), SF=min(1, sf * q), SPIN=spin + kick, RISE=.6, **p); f = rays(f, v, src or (0, p.get('VY', .9), 1), amt * (1 + 1.1 * q), w); return grade(f, v, vig * max(.2, 1 - .6 * q))
JF = (0, 150, 150)
# ------------------------------------------------------------- the film
@shot('colossus', 7.0)
def _(t, W):
    e = E(t, 0, 7); a = 1 - E(t, .30, 1.9); H = ((.25, 1.1), (.42, .9), (2.2, .55), (2.72, .35), (3.44, .6)); v = View(W, (2.2 * math.sin(t * .35), 4.1 + .9 * e, -65 + 5 * e), -.02 * math.sin(t * .35), .385 - .05 * e, .035 * math.sin(t * .55 + .4), 97 - 15 * e)
    f = world(v, t, H, amt=1.25, dark=.55 - .1 * e, li=.55 + .7 * E(t, .3, 1.5), CLOUD=.7, HAZE=640, PILL=1.7, EYE=1.7, EX=-5.8, EY=2.5, EZ=-53.0 + .32 * t, TILT=.13 * math.sin(t * .8) * E(t, .3, 2), ROCK=.5 + .1 * t, ARM=a, FIST=.8 * a, LEAN=.12 * E(t, 1, 5)); f = shock(shock(f, v, JF, t - .25, 1.2), v, JF, t - 2.2, .5)
    st = E(t % .95, 0, .3) * .8 + int(t / .95) * .8; L_ = lanes(t, (-40, -30, -21, -13, -6.0, 6.5, 13.5, 22, 31, 42), -50, 110, 1.9, st) + [who('man_back', -5.3, -53.2 + .32 * t, y=2.5, t=t), who('child_back', -6.5, -53.4 + .32 * t, y=2.5, h=1.15, t=t, seed=2)] + lanes(t, (.6,), -50.8, 110, 1.75, st); hop = .35 * quake(t, (.25, 2.2))
    L_ = [(n, x, y + hop * (.5 + .5 * math.sin(i * 2.3)), z, h, fl, d, r, k) for i, (n, x, y, z, h, fl, d, r, k) in enumerate(L_)]; q = quake(t, (.25,), 1.8) + .35 * quake(t, (2.2, 2.72, 3.44)); return god(strike(jolt(put(f, v, L_), q, t), t, (.25, .42)), 'Everyone gets weighed', 1130, 985, t, 2.2, 118)
@shot('line', 7.0)
def _(t, W):
    b = .95; H = [(k * b, .42 + .1 * (k % 2)) for k in range(8)]; st = (int(t / b) + E(t % b, 0, .28)) * .55; v = View(W, (-9.3 + 2.35 * t, 1.5 + .25 * math.sin(t * .8), -61.2 + .15 * t), .16 - .045 * t, .155 + .012 * t, .02 * math.sin(t * .7), 68 + 1.2 * t); f = world(v, t, H, T0=8, amt=1.0, dark=.42, li=.9, HAZE=430, CLOUD=.5, ROCK=.8, TILT=.10 * math.sin(t * .9))
    seq = ORDER + ['man']; hop = .16 * quake(t, [k * b for k in range(8)], 1.0) if t > .01 else 0; L_ = []
    for i in range(-3, 24): nm = seq[i % len(seq)]; L_.append(who(nm, -10.4 + i * 1.62 + st, -53.4 + .15 * math.sin(i * 5), h=1.8, y=hop, t=t, seed=i))
    for z, d in ((-46, 1), (-37, 1), (-26, 1), (-12, 1), (6, 1)):
        for i in range(-22, 40): L_.append(who(seq[(i * 5 + int(z)) % len(seq)], i * 1.7 + st + z * .3, z, t=t, seed=i))
    return jolt(put(f, v, L_), .22 * quake(t, [k * b for k in range(8)]), t)
@shot('notnow', 9.0)
def _(t, W):
    b = .95; v = View(W, (.35 - .12 * math.sin(t * .3), 1.05, -58.25 + .075 * t), .02, .13, .006 * math.sin(t * .9), 60); f = world(v, t, [(2.3, .35), (5.0, .55), (5.24, .4)] + [(k * b, .13) for k in range(10)], T0=15, amt=.95, dark=.50, li=.9, HAZE=430, CLOUD=.5, ROCK=.8); st = (int(t / b) + E(t % b, 0, .28)) * .03
    tug = .05 * math.sin(t * 9) * (1.5 < t % 3 < 2.4); n = 'child_ask'; L_ = [who('granny', -2.9, -52.6, t=t, seed=3), who('doctor', 2.95, -52.7, t=t, seed=5), who('general', 4.9, -52.4, t=t, seed=1), who('bride', -4.7, -52.3, t=t, seed=1), who('man_look' if (2.3 < t < 3.6 or 5.0 < t < 6.3) else 'man', .95, -53.35, t=t, seed=2), who(n, -.22 + tug, -53.55, h=1.18, t=t)]
    for i in range(-14, 22): L_.append(who(ORDER[(i * 5) % 13], i * 1.7 + st * 6, -44, t=t, seed=i))
    put(f, v, L_); human(f, 'I was a good man', 1370, 150, t, .3, 78, t1=2.2); human(f, 'Sir?', 560, 300, t, 1.5, 120, GOLD, 3.0); human(f, 'Not now', 1370, 190, t, 2.3, 140, t1=3.6)
    human(f, "Sir, I'm scared", 520, 300, t, 4.0, 112, GOLD, 5.9); human(f, 'Not now', 1370, 190, t, 5.0, 150, t1=6.3); human(f, 'I was a good man', 1370, 150, t, 6.9, 78); return f
def weigh(t, W, side, name, fall, t_go, seed=0, cam=(0, 0), lean=1.0, dyaw=0, swoop=1, talk=()):
    """A pan the size of a square, a face without a face above it, one person."""
    s = side; g = max(0, t - t_go); y0 = 90; r_ = min(1, t / t_go); tr = (.05 + .16 * r_) * math.sin(t * 23) * (g == 0); y = y0 + tr - 34 * g * g if fall else y0 + tr + 4 * g + 26 * g * g; px, pz = 3.0 * s, 26.0; p = dict(DR=5.2, DX=px, DZ=pz, DY=y, PANL=-60, PANR=-60, SKYD=.0)
    if fall and g > .30:                                                    # from above: everyone who is still waiting, under his feet
        u = g - .30; yp = y0 + 1.2 - 7 * u - 15 * u * u; p.update(DY=yp - 2.6 - 16 * u); fy = y0 - 46; v = View(W, (px + s * .8, y0 + 6 - 1.5 * u, pz - 3.4), 0, -1.06, s * (.35 + .62 * u), 72 + 17 * min(2, u)); f = frame(v, t + 24 + seed * 3, FLOORY=fy, HAZE=900, LEAN=lean, **p); f = cv2.LUT(cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB), NEG); glow(f, v, np.array((px - .3 * s, yp, pz - .2)) + v.B[1] * .9, 1.35); L_ = [who(name, px - .3 * s, pz - .2, y=yp, t=t * 2, seed=seed, rot=3.0 * u * s + .5)]
        for q in range(-54, 60, 6):
            for i in range(34): L_.append(who(ORDER[(i * 5 + q) % 13], px + q, pz - 30 + i * 2.6, y=fy, h=2.6, t=t, seed=i))
        return v, grade(f, v, .55), L_, -g
    w = swoop * (1 - E(t, 0, 1.0)); o = .10 * math.sin(t * .7 + seed); arm = E(g, 0, .16) if fall else -.10 * E(g, 0, .5); lift = (0 if fall else 1.1) * min(1, g * 3)
    v = View(W, (px + s * (1.6 + 3 * cam[0]) + 5 * o + 3.5 * w * s, y0 + 1.25 + 5 * w + (0 if fall else (y - y0) * (1 - .30 * E(g, 1.2, 2.4))), pz - 8.6 + cam[1] - 9 * w + .25 * min(t, t_go)), -s * (.05 + dyaw + .22 * w) - .45 * o, .265 - .16 * w + .015 * r_ + .08 * E(g, .15, 1.2) * (not fall), .05 * s * math.sin(t * .9 + seed) + .10 * w * s, 80 + 8 * w + 6 * r_)
    f = world(v, t, ((t_go, 1.2),) + tuple((h, .5) for h in talk), T0=24 + seed * 3, amt=1.0 + .8 * lift, dark=.40 + .16 * r_ - .42 * lift, li=.9 + 1.0 * lift, orb=(150 * math.sin(t * 1.1 + seed * 2), 150, 60 + 60 * math.cos(t * 1.1 + seed * 2)), sf=.8, spin=.5 * lift * g, FLOORY=-999, HAZE=640, LEAN=lean + .10 * t + .12 * arm, CLOUD=.4, ARM=arm, FIST=.85 * max(0, arm), **p); f = shock(f, v, (0, 170, 170), g if g > 0 else -1, 1.1)
    return v, f, [who(name, px, pz - 1.4, y=y + .02, t=t * 1.6, seed=seed)], g
@shot('general', 5.2)
def _(t, W):
    v, f, p, g = weigh(t, W, 1, 'general', True, 3.0, 1, lean=.35); put(f, v, p, int(g >= 0)); f = strike(jolt(f, quake(t, (3.0,), 1.4) + .06 * min(1, t / 3) * (t < 3), t), t, (3.0,)); return god(f, 'Next', 1500, 900, t, 4.0, 190)
@shot('prisoner', 5.2)
def _(t, W):
    v, f, p, g = weigh(t, W, -1, 'prisoner', False, 2.6, 2, lean=.55); put(f, v, p, int(g >= 0)); return god(strike(jolt(f, .8 * quake(t, (2.6,)) + .06 * min(1, t / 3) * (t < 2.6), t), t, (2.6,)), 'Next', 480, 860, t, 4.2, 190)
@shot('doctor', 6.6)
def _(t, W):
    v, f, p, g = weigh(t, W, 1, 'doctor', True, 4.4, 3, (.5, .8), lean=.75, talk=(2.9, 3.2, 3.58)); put(f, v, p, int(g >= 0)); f = strike(jolt(f, quake(t, (4.4,), 1.5) + .3 * quake(t, (2.9, 3.2, 3.58)), t), t, (4.4,)); human(f, 'I saved a\nthousand lives', 470, 430, t, .5, 116, t1=2.7); f = god(f, 'You counted', 1370, 720, t, 2.9, 170, 4.4); return god(f, 'Next', 1450, 860, t, 5.5, 190)
CUTS = (('granny', -1, False, 1.7), ('bride', 1, True, 1.45), ('chef', -1, True, 1.2), ('rich', 1, True, 1.0), ('nurse', -1, False, .9), ('king', 1, True, .8), ('soldier', -1, True, .7), ('astronaut', 1, True, .65))
@shot('faster', sum(c[3] for c in CUTS))
def _(t, W):
    k = 0
    while k < len(CUTS) - 1 and t >= CUTS[k][3]: t -= CUTS[k][3]; k += 1
    n, s, fall, d = CUTS[k]; go = d * .42; v, f, p, g = weigh(t, W, s, n, fall, go, 4 + k, (.35 * (k % 3), .7 * (k % 2)), lean=.6 + .09 * k, dyaw=.03 * (k % 3), swoop=.45 * (1 - min(1, t / (go + .01))) if go else 0); put(f, v, p, int(g >= 0)); f = strike(jolt(f, quake(t, (go,), 1.3), t), t, (go,), .06); return god(f, 'Next', 960 + s * 470, 860, t, go + .1, 170)
@shot('face', 12.0)
def _(t, W):
    e = E(t, 0, 7.2); Q = (6.4, 6.74, 7.0, 7.52, 7.76); H = [(0, 1.1)] + [(h, .5) for h in Q[:4]] + [(7.76, .9)]; v = View(W, (1.6 - .16 * t, 132.4 + .5 * (1 - e), 19.8 + 3.6 * e), -.03 + .005 * t, .17 + .05 * e, .03 * math.sin(t * .5), 86 - 17 * e)
    f = world(v, t, H, T0=50, amt=1.15, dark=.62 - .18 * E(t, 6.3, 6.6) + .16 * E(t, 9, 10.5), li=.85, orb=(140 * math.sin(t * .55 + 1), 210, 90 + 90 * math.cos(t * .55 + 1)), vig=.6, FLOORY=-999, DEEP=1, EYE=2.6, EX=0, EY=131, EZ=29, LEAN=.80 + .10 * math.sin(t * .8) + .55 * E(t, 4.6, 6.5), HAZE=620, CLOUD=.4, SKYD=.05, PANL=-60, PANR=-60, ROCK=1.6, ARM=-.15 * E(t, 5, 6.5), FIST=.10 * math.sin(t)); f = shock(shock(f, v, JF, t - 6.4, .8), v, JF, t - 7.76, 1.1)
    h_ = v.cam + (np.array((0, 157.5, 112.)) - v.cam); put(f, v, [who('man_back', .1, 28.6, y=131.1, t=t * (1.5 if t > 5 else 1), seed=1)] + ([who('child_sit', 0, 112, y=157.5, h=9, dim=min(1, (t - 10.4) * .8), t=t)] if t > 10.4 else []), 0); f = jolt(f, quake(t, (0,), 1.0) + .5 * quake(t, Q), t)
    human(f, 'I worked hard\nI hurt no one', 420, 760, t, .7, 112, t1=4.4); f = god(f, 'Did you see\nthe child?', 960, 150, t, 6.4, 190, 9.6); return human(f, 'What child?', 420, 800, t, 9.9, 124)
@shot('memory', 3.6)
def _(t, W):
    k = min(2, int(t / 1.2)); u = t - 1.2 * k; MUTE[0] = 1; img = SHOTS[2][2]((2.8, 5.6, 6.0)[k] + .3 * u, W); MUTE[0] = 0; z = 1.25 + .16 * k + .10 * u + .25 * math.exp(-u * 9); cx, cy = ((.52, .56), (.50, .58), (.46, .64))[k]; h, w = img.shape[:2]; img = cv2.warpAffine(img, np.float32([[z, 0, w * .5 - cx * w * z], [0, z, h * .5 - cy * h * z]]), (w, h), borderMode=cv2.BORDER_REFLECT)
    img = negative(img); SCALE[0] = (1.2, 1.6, 2.2)[k]; human(img, 'Not now', 1, 1, u, -1, 1); SCALE[0] = 1.; return jolt(img, quake(u, (0,), 1.0 + .6 * k), t)
def ask(t, W, name, fall, seed):
    a = E(t, 1.25, 1.7); g = max(0, t - 2.0); o = 0 if fall else E(g, .2, 1.8); v = View(W, (.25, 1.05 + .15 * o, -58.2 - 1.3 * o), 0, .13 + .19 * o, 0, 60 + 26 * o); f = world(v, t, ((2.0, 1.1),), T0=seed * 5 + 60, amt=.9 + 1.0 * o, dark=.50 - .30 * o, li=.9 + .5 * o, HAZE=430, CLOUD=.5, ROCK=.8 + .5 * o, ARM=E(g, 0, .16) * fall, FIST=.8 * E(g, 0, .16) * fall); f = shock(f, v, (0, 60, 130), g if g > 0 else -1, .9); L_ = []
    if fall: L_ = [who('child_ask', -.45, -53.4, h=1.18, t=t), who(name, .75 + .55 * a, -53.3, y=-9 * g * g, flip=1 - 2 * (a > .5), t=t, seed=2)]
    else: y = 3.0 * g * g; L_ = [who('child_ask', -.42, -53.4, h=1.18, y=0, t=t), who('prisoner' if a < .5 else 'prisoner_kneel', .72 - .36 * a, -53.3, y=y, t=t, seed=2)]
    put(f, v, L_); return f, g
@shot('test', 10.6)
def _(t, W):
    k = min(2, int(t / 2.75)); u = t - 2.75 * k; n, fall = (('general', True), ('doctor', True), ('prisoner', False))[k]; f, g = ask(u, W, n, fall, k); f = strike(jolt(f, quake(u, (2.0,), 1.1), t), u, (2.0,), .07); human(f, 'Can you hold\nmy hand?', 500, 215, u, .15, 108, GOLD, 99 if t < 7.9 else 0, 26)
    return god(f, 'The line was the test', 960, 700, t, 8.1, 160)
@shot('hand', 7.0)
def _(t, W):
    x = -9 + 2.6 * t; v = View(W, (x, 15.6 - .55 * t, -26 + 1.3 * t), -math.atan2(x, 27), -.37 + .014 * t, .05 - .014 * t, 60); f = world(v, t, sc=2, T0=80, amt=1.5, dark=.36, li=.42, orb=(60 * math.sin(t * .4 - 1), 55, 45), src=(0, .5, 1), HALO=0, CURL=.13 + .05 * E(t, 1, 6), VY=.5, SKYD=.25, HAZE=900, vig=.5); put(f, v, [who('child_sit', .2, -1.5, y=5.0, h=3.6, t=t)]); human(f, 'Where is he now?', 960, 130, t, .3, 108, t1=2.6); return god(f, 'He was only scared', 960, 950, t, 3.6, 140)
@shot('fall', 3.6)
def _(t, W):
    H = [(.0, 1.0), (.42, .5), (.80, .5), (1.18, .5), (1.60, .6), (2.02, .7), (2.44, .8), (2.86, .9), (3.24, 1.1)]; y = 66 - 24 * t - 9 * t * t; v = View(W, (0, y, 20), .10 * math.sin(t * 1.7), .98 + .05 * math.sin(t * 2.3), .10 + .42 * t + .1 * t * t, 84 + 9 * t); f = world(v, t, H, T0=84, amt=1.5, dark=.45, li=1.2, FLOORY=-999, HAZE=700, LEAN=.7 + .2 * t, CLOUD=.5, ROCK=1.2, SKYD=.0, PANL=-60, PANR=-60, ARM=E(t, 0, 1.6), FIST=.3 * t); q = v.cam + v.B[2] * (3.4 + 1.1 * t) + v.B[0] * .3; glow(f, v, np.array((q[0], q[1] - .9, q[2])) + v.B[1] * .9, 1.3)
    return jolt(put(f, v, [who('man_up', q[0], q[2], y=q[1] - .9, t=t * 2, rot=.6 * math.sin(t * 2.6) + .5 * t)], 0), .15 + .10 * t, t)
@shot('again', 9.0)
def _(t, W):
    g = max(0, t - 6.84); o = E(t, 0, 6.8); q = E(g, 0, 1.2); v = View(W, (0, .62, -58.1 - .1 * o), 0, .44 + .01 * o, .012 * math.sin(t * 2) * (1 + 2 * q), 82 + 4 * o + 5 * q); H = [(k * .95, .2) for k in range(6)] + [(6.6, .5), (6.84, 1.35), (7.3, .8), (7.8, .7), (8.3, .8)]
    f = world(v, t, H, T0=90, amt=1.15 + .7 * q, dark=.50, li=.8, HAZE=430, CLOUD=.5, ROCK=.8 + .8 * q, LEAN=.75 * q, ARM=E(g, 0, .14), FIST=.85 * E(g, 0, .14)); f = shock(f, v, JF, g if g > 0 else -1, 1.4); a = t > 5.4; L_ = [who('general_back', -2.1, -55.2, t=t, seed=3), who('bride_back', 2.2, -55.0, t=t, seed=5), who('worker_back', -3.4, -54.2, t=t), who('king_back', 3.6, -54.4, t=t, seed=2), who('man_look' if a else 'man_back', .30, -56.35, t=t, seed=1)]
    put(f, v, L_); g_ = E(t, 1.4, 2.2); sl = folk(f'sleeve_{int(t * 8) % 4}').astype(np.float32); k_ = W / 1080 * .92; tug = 14 * math.sin(t * 10) * (2.2 < t < 4.6); M = np.float32([[1.05 * k_, 0, (-90 + tug - 300 * (1 - g_)) * k_], [0, 1.05 * k_, (800 + 600 * (1 - g_)) * k_]]); sl[..., :3] *= sl[..., 3:] / 255; sl = cv2.warpAffine(sl, M, (f.shape[1], f.shape[0]), flags=cv2.INTER_AREA if k_ < 1 else cv2.INTER_LINEAR); al = sl[..., 3:] / 255; f = np.clip(f * (1 - al) + sl[..., :3], 0, 255).astype(np.uint8); f = jolt(f, quake(t, (6.84,), 2.0) + .10 * q, t); f = strike(f, t, (6.84, 7.05)); human(f, "Sir? I'm scared", 470, 300, t, 2.4, 120, GOLD, 6.2); return human(f, 'Not now', 470, 330, t, 6.6, 200, cps=60)
_S = {s[0]: s[2] for s in SHOTS}
def pace(n): return 24 if n in ('colossus', 'fall', 'faster') else 12
def draw(n, t, W, H): return _S[n](t, W)
if __name__ == '__main__':
    import time; O = []; S = {s[0]: s[2] for s in SHOTS}
    for a in sys.argv[1:]:
        n, ts = a.split(':')
        for q in ts.split(','): t0 = time.time(); f = S[n](float(q), 540).copy(); cv2.putText(f, f'{n} {q} {time.time() - t0:.1f}s', (6, 14), 0, .42, (255, 90, 90), 1); O.append(f)
    while len(O) % 7: O.append(O[0] * 0)
    cv2.imwrite('/tmp/ns.jpg', np.vstack([np.hstack(O[i:i + 7]) for i in range(0, len(O), 7)])[:, :, ::-1], [1, 88])
