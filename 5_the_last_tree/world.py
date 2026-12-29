"""The world of THE LAST TREE: the trunk, the boughs, the sky it carries. world(S) draws one moment of it; film.py decides which."""
import numpy as np, cv2, ctypes, math, os, sys, subprocess
import cairocffi as cairo
from scipy.interpolate import PchipInterpolator
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D); Q = float(os.environ.get('Q', '1')); W, H = int(1080 * Q) // 2 * 2, int(1920 * Q) // 2 * 2; f32 = np.float32; FPS = 24; DUR = 20.; BAR = DUR / 6; q = BAR / 4; TAU = 2 * math.pi
if not os.path.exists('libtree.so'): subprocess.run('gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC tree.c -o libtree.so -lm', shell=True, check=True)
L = ctypes.CDLL('./libtree.so'); F = ctypes.c_float; P = lambda a: a.ctypes.data_as(ctypes.c_void_p)
C = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], f32) ** 2.2
def ss(a, b, x): x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def B(i, s):
    s *= 2 * Q
    if s < 5: return cv2.GaussianBlur(i, (0, 0), max(s, .3))
    k = max(2, int(s / 2.5)); a = cv2.resize(i, (max(2, W // k), max(2, H // k)), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(a, (0, 0), s / k), (W, H), interpolation=cv2.INTER_LINEAR)
# ---------------------------------------------------------------- where she stands: on a bough, against the trunk
GD = 84.; GA = math.radians(GD); out = np.array([math.sin(GA), 0, -math.cos(GA)]); tan_ = np.array([math.cos(GA), 0, math.sin(GA)]); UP = np.array([0, 1., 0]); GY = 150.; TALL = 3.4
def pj(c, p): v = np.asarray(p, float) - c[:3]; z = v @ c[9:12]; zz = np.where(np.abs(z) < 1e-3, 1e-3, z); return np.stack([W / 2 + c[12] * (v @ c[3:6]) / zz, H / 2 - c[12] * (v @ c[6:9]) / zz, z], -1)
def place(p, to, foc=911.):
    """a camera standing at p and looking at a point"""
    p = np.array(p, float); fw = np.array(to, float) - p; fw /= np.linalg.norm(fw); rt = np.cross([0, 1, 0], fw); rt /= np.linalg.norm(rt); return np.concatenate([p, rt, np.cross(fw, rt), fw, [foc * Q]]).astype(f32)
def ring(a, rr, y): a = math.radians(a); return np.array([math.sin(a) * rr, y, -math.cos(a) * rr])
# ---------------------------------------------------------------- the tree, grown once and kept
NY = 720; NST = 26
def rope():
    """where every strand runs: out of the ground, around the others, and away"""
    R = np.random.default_rng(17); y = np.arange(NY) * .5 - 2; T_ = np.zeros((NST, NY, 6), f32); top = []
    for i in range(NST):
        ring = 0 if i < 5 else 1 if i < 16 else 2; n = (5, 11, 10)[ring]; k = i - (0, 5, 16)[ring]; h = (R.uniform(250, 318), 150 + 135 * ((k * 7 % 11) / 10) ** .9, 128 + 120 * ((k * 3 % 10) / 9))[ring]
        ph = k / n * TAU + (.3, .0, .28)[ring] + ((.0085, .0105, -.0125)[ring]) * y + .20 * np.sin(y * .021 + i) + .10 * np.sin(y * .053 + i * 2.1); narrow = 1 - .34 * ss(20, 300, y); rho = ((4.2, 11.0, 13.6)[ring] * narrow + (1.2, 1.7, 3.0)[ring] * np.sin(y * .030 + i * 1.7) + .9 * np.sin(y * .071 + i * 2.9)) + (6, 24, 38)[ring] * np.exp(-np.maximum(y, 0) / (6.5, 9.5, 8.0)[ring]) * (1 + .35 * np.sin(i * 5.1)) + 11 * np.exp(-np.maximum(y, -1) / 34) * (ring > 0)
        s = ((5.6, 4.3, 2.2)[ring] * (1 - .30 * ss(0, 260, y)) + (1.6, 3.2, 1.8)[ring] * np.exp(-np.maximum(y, 0) / 26)) * (1 + .12 * np.sin(y * .09 + i * 3) + .07 * np.sin(y * .23 + i)); s = s * R.uniform(.66, 1.28); s = np.where(y > h, s * np.clip(1 - (y - h) / 9, 0, 1), s)
        fat = 1 + .34 * np.exp(-np.maximum(y, 0) / 130); rho = rho * fat; s = s * fat
        x, z = np.sin(ph) * rho, -np.cos(ph) * rho; lx, lz = np.gradient(x, .5), np.gradient(z, .5); T_[i] = np.stack([x, z, s, lx, lz, np.cumsum(np.sqrt(1 + lx ** 2 + lz ** 2)) * .5], 1); top.append((h, ph, ring))
    return T_, top
ROPE, LEAVE = rope(); L.strands(NST, NY, F(-2.), F(.5), P(np.ascontiguousarray(ROPE)))
def wall(az, y):
    """how far from the middle the bark is, that way and that high"""
    a = math.radians(az); u = np.array([math.sin(a), -math.cos(a)]); R = ROPE[:, int(np.clip((y + 2) / .5, 0, NY - 1))]; R = R[R[:, 2] > .02]; g = np.arange(120, 0, -.1); d = np.hypot(g[:, None] * u[0] - R[:, 0], g[:, None] * u[1] - R[:, 1]) - R[:, 2]; k = np.where(d.min(1) < 0)[0]; return float(g[k[0]]) if len(k) else 0.
RT = wall(GD, GY + 2); GIRL = out * (RT + 1.25) + UP * GY; HEAD = GIRL + UP * TALL * .88; PALM = out * wall(GD, GY + 2.6) + UP * (GY + 2.62)
# the close and the flying cameras; no bough may grow across their way
def mix(a, b, u): return np.asarray(a, float) * (1 - u) + np.asarray(b, float) * u
def env(y): return 14 + 75 * math.exp(-max(y, 0) / 9) + 18 * math.exp(-max(y, 0) / 40)
def cam_behind(u): s = float(ss(0, 4.6, u)); return place(GIRL + tan_ * (6.6 - 2.0 * s) + out * (1.7 - 1.0 * s) + UP * (5.6 - 1.5 * s), GIRL - tan_ * 2.6 + out * .15 + UP * (.9 - .5 * s), 1420)
def cam_face(u): s = float(ss(-.6, 6.6, u)); return place(GIRL + tan_ * (4.7 - 1.2 * s) + out * (.75 - .2 * s) + UP * (1.7 - .35 * s), GIRL + out * (.42 - .25 * s) + UP * (2.35 + .30 * s), 1700)
def cam_eyes(u): s = float(ss(-1.2, 6.8, u)); p = GIRL + out * (9 + 17 * s) + UP * (4 + 9 * s); h = -tan_ * .50 * (1 - s) - out * (.50 * s) - tan_ * .10; return place(p, p + h * 60 + UP * (62 + 30 * s), 860)
def cam_hand(u): s = float(ss(0, 3.4, u)); return place(PALM + tan_ * (2.3 - .5 * s) + out * (1.35 - .2 * s) + UP * (.25), PALM + out * .32 + UP * .02, 1500)
def cam_burst(u): s = float(ss(.1, 3.25, u)) ** 1.55; d = tan_ * .84 + out * .54; return place(GIRL + d * (6.2 + 510 * s) + UP * (1.2 + 36 * s - 172 * s ** 2.2), mix(GIRL + UP * 3.2 + out * .3, [0, 178, 0], min(1, s * 2.2)), 1000 + 420 * s)
def spark_at(u):
    f = min(1, max(0, u / 3.33)); y = 4 + (GY - 1) * (1 - (.25 * f + .75 * f ** 1.9)); a = GD - 90 * float(ss(-.15, 1.0, f)); return a, y
def cam_fall(u): a, y = spark_at(u); b = math.radians(a); p = np.array([math.sin(b), 0, -math.cos(b)]) * (env(y) + 5) + UP * y; a2 = math.radians(a + 16); k = 34 + 14 * float(ss(1.6, 3.3, u)); y2 = max(2.6, y + 13 - 11 * float(ss(1., 3.2, u))); return place(np.array([math.sin(a2), 0, -math.cos(a2)]) * (env(y) + 5 + k) + UP * y2, p + UP * (2 + 6 * float(ss(1.5, 3.3, u))), 980)
WAY = np.array([f(u)[:3] for f, n in ((cam_behind, 4.6), (cam_face, 6.7), (cam_eyes, 6.7), (cam_hand, 3.4), (cam_burst, 3.4), (cam_fall, 3.4)) for u in np.arange(0, n, .06)])
def tree():
    if os.path.exists('build/tree.npz'): z = np.load('build/tree.npz'); return z['s'], z['tips']
    R = np.random.default_rng(4); seg = []; tips = []; NK = (46, 26, 15, 9, 6, 5)
    def near(p, r): return ((WAY - p) ** 2).sum(1).min() < r * r
    def line(p, d, l, k, lv, lift, wand, aim=None, turn=0.):
        """a limb never kinks: its direction drifts, and the drift drifts"""
        P_ = [np.array(p, float)]; D_ = []; d = np.array(d, float); w = np.zeros(3)
        for i in range(k):
            u = i / k; w = w * .80 + R.normal(0, wand, 3) * .6; g = w.copy(); g[1] += lift * (1 - 1.3 * u)
            if aim is not None: g += aim * turn * math.exp(-((u - .16) / .16) ** 2)
            d = d + g / k * 6; d /= np.linalg.norm(d); P_.append(P_[-1] + d * l / k); D_.append(d.copy())
        return np.array(P_), np.array(D_)
    def lay(P_, r0, r1, lv, a0, pw=.8): k = len(P_) - 1; l = np.linalg.norm(np.diff(P_, axis=0), axis=1); s = np.r_[0, np.cumsum(l)]; u = s / s[-1]; rr = r0 + (r1 - r0) * u ** pw; [seg.append((*P_[i], *P_[i + 1], rr[i], rr[i + 1], lv, a0 + s[i])) for i in range(k)]; return rr
    def grow(p, d, l, rad, lv, aim=None, turn=0., tries=10):
        k = NK[lv]
        for _ in range(tries):
            P_, D_ = line(p, d, l, k, lv, (.10, .13, .10, .06, .03, .02)[lv], (.05, .09, .13, .17, .2, .2)[lv], aim, turn)
            if not any(near(q, 7 + rad * 1.4) for q in P_[1:]): break
            d = np.array(d) + R.normal(0, .25, 3); d /= np.linalg.norm(d)
        else: return
        rr = lay(P_, rad, rad * (.20 if lv < 2 else .3), lv, R.random() * 90)
        if lv >= 5: tips.extend(P_[1:]); return
        n = (11, 8, 6, 5, 3)[lv]; at = np.sort(R.uniform((.22, .16, .15, .15, .2)[lv], 1, n)); side = R.random() * TAU
        for u in at:
            i = min(k - 1, int(u * k)); side += 2.4; q = P_[i]; e = D_[i]; a = np.cross(e, [0, 1, .1]); a /= np.linalg.norm(a); b = np.cross(e, a); v = a * math.cos(side) + b * math.sin(side); v[1] *= .75; f = e * .72 + v * .70; grow(q, f / np.linalg.norm(f), l * R.uniform(.34, .56) * (1.15 - .45 * u), max(rr[i] * R.uniform(.50, .70), .05), lv + 1)
        if lv >= 3: tips.extend(P_[2:])
    for i, (h, ph, ring) in enumerate(LEAVE):                                   # a strand leaves the rope and becomes a bough
        k = int((h + 2) / .5) - 4; x, z, s, lx, lz, a = ROPE[i, k]; y = -2 + k * .5; d = np.array([lx, 1, lz]); d /= np.linalg.norm(d); o = np.array([math.sin(ph[k]), 0, -math.cos(ph[k])]); o = o + np.cross([0, 1, 0], o) * R.uniform(-.4, .4); grow((x, y, z), d, R.uniform(150, 205) * (1.18 - .42 * (h - 128) / 190) * (.80 if ring == 2 else 1.), s, 0 if ring < 2 else 1, o / np.linalg.norm(o) * np.array([1, 0, 1]) + np.array([0, -.22, 0]), R.uniform(.85, 1.25) * (1 - .45 * (h > 250)))
    P_, D_ = [], []; n_ = 184; l_ = np.linspace(0, 62, n_ + 1); P_ = np.stack([out * (RT - 5 + a) + tan_ * 1.6 * math.sin(a * .06) + UP * (GY - 1.14 + .10 * math.sin(a * .5) + .0035 * max(a - 9, 0) ** 1.9) for a in l_]); lay(P_, 1.25, .26, 0, 3., .9)     # the bough she stands on
    for j in range(28, n_, 12): e = P_[j] - P_[j - 1]; e /= np.linalg.norm(e); sd = tan_ * (-1 if j % 24 == 4 else 1) + UP * .55; f = e * .7 + sd * .7; WAY_ = 0; grow(P_[j], f / np.linalg.norm(f), R.uniform(16, 30), .42 * (1 - j / 240), 2)
    for i in range(NST):                                                      # and at the other end, a root
        x, z = ROPE[i, 5, :2]; s = ROPE[i, 5, 2]; o = np.array([x, 0, z]); r = np.linalg.norm(o); o /= r
        if o[2] < -.40: continue
        for b in range(2 if i > 4 else 1):
            q = np.array([x, .2, z]) - o * 3; d = o + np.cross([0, 1, 0], o) * R.normal(0, .35); L_ = R.uniform(60, 170); k = 40; P_, _ = line(q, d / np.linalg.norm(d), L_, k, 0, 0, .10); u = np.linspace(0, 1, k + 1); P_[:, 1] = .4 + 1.7 * np.sin(u * R.uniform(6, 13) + i) * (1 - u) * (.4 + .6 * R.random()) - u * 1.1; rr = lay(P_, s * (.95 - .3 * b), .25, 0, R.random() * 90, .6)
            for _ in range(4): j = R.integers(4, k - 4); d2 = P_[j + 1] - P_[j] + np.cross([0, 1, 0], P_[j + 1] - P_[j]) * R.choice([-1, 1]) * R.uniform(.6, 1.2); Q_, _ = line(P_[j], d2 / np.linalg.norm(d2), L_ * .38, 22, 1, 0, .16); v = np.linspace(0, 1, 23); Q_[:, 1] = P_[j][1] + (.2 + .7 * np.sin(v * 8 + i)) * (1 - v) * .8 - v * .9; lay(Q_, rr[j] * .55, .10, 1, R.random() * 90)
    s, tp = np.array(seg, f32), np.array(tips, f32); print('boughs', len(s), 'twig ends', len(tp)); os.makedirs('build', exist_ok=True); np.savez(f'build/tmp{os.getpid()}.npz', s=s, tips=tp); os.replace(f'build/tmp{os.getpid()}.npz', 'build/tree.npz'); return s, tp
SEG, TIPS = tree(); R = np.random.default_rng(11)
LC = np.stack([C('ffd27a'), C('ff9a5a'), C('ff7fb4'), C('b58cff'), C('62c8ff'), C('7dffd6')]); KN = 1
LP = (TIPS + R.normal(0, 1.6, TIPS.shape)).astype(f32); LP = LP[R.permutation(len(LP))[:1000000]]; hue = np.linalg.norm((LP - [0, 262, 0]) * [1, 1.15, 1], axis=1) / 44 - .35 + 1.0 * np.sin(LP[:, 0] * .024 + 1.4 * np.sin(LP[:, 1] * .02)) + .9 * np.sin(LP[:, 2] * .027 + 1) + R.normal(0, .55, len(LP)); LCOL = LC[np.clip(hue.astype(int), 0, 5)]
LD = np.linalg.norm(LP - [0, 275, 0], axis=1); LA = ((.26 + 1.5 * np.exp(-LD / 62)) * R.gamma(.55, 1.25, len(LP)) * (.25 + 1.3 * ss(.42, .60, .5 + .25 * np.sin(LP[:, 0] * .07 + 2 * np.sin(LP[:, 1] * .05)) + .25 * np.sin(LP[:, 2] * .075 + 2 * np.sin(LP[:, 0] * .04))))).astype(f32); LW = np.linalg.norm(LP - HEAD, axis=1); LH = R.random(len(LP)).astype(f32); LS = R.uniform(.10, .26, len(LP)).astype(f32)
N_ = 15000; sv = R.normal(0, 1, (N_, 3)); sv[:, 1] = np.abs(sv[:, 1]) * 1. - .12; sv /= np.linalg.norm(sv, axis=1)[:, None]; SA = np.clip(R.pareto(1.6, N_) * .10, 0, 5) * 3.2; SC = np.stack([C('bfe4ff'), C('ffe6bd'), C('ffffff'), C('ffb7d8')])[R.integers(0, 4, N_)]
SDIE = R.random(N_)
def sky_tex():
    if os.path.exists('build/sky.npy'): return np.load('build/sky.npy')
    w, h = 3000, 1500; o = np.zeros((h, w, 4), f32); L.sphere(w, h, P(o)); n, d, a, b = [o[..., i] for i in range(4)]; el = np.linspace(90, -90, h)[:, None]; up = ss(-5, 80, el); e = .45 + .75 * up
    i = np.zeros((h, w, 3), f32) + C('04060f'); i += (ss(.30, .72, n) * e)[..., None] * C('14507e') * .85; i += (ss(.46, .70, a) * ss(.35, .7, n) * e)[..., None] * C('7a2fae') * 1.0; i += (ss(.48, .70, b) * ss(.40, .72, n) * e)[..., None] * C('e0508a') * .62; i += (ss(.50, .72, 1 - a) * ss(.45, .75, n) * e)[..., None] * C('1fa8a8') * .60; i += (ss(.50, .82, d) ** 2 * ss(.4, .7, n) * e)[..., None] * C('ffcf96') * .55; i *= (1 - .88 * ss(.50, .66, np.roll(b, 211, 1) * .6 + (1 - n) * .4))[..., None]
    i += (np.exp(-((el - 6) / 13) ** 2) * (.35 + .9 * ss(.38, .66, n)))[..., None] * C('c8567a') * .20 + (np.exp(-((el - 1) / 6) ** 2))[..., None] * C('ff9a5a') * .16
    i = i.astype(f32); np.save(f'build/tmp{os.getpid()}.npy', i); os.replace(f'build/tmp{os.getpid()}.npy', 'build/sky.npy'); return i
SKY = sky_tex(); SKY_ = np.concatenate([SKY[:, -2:], SKY, SKY[:, :2]], 1); yy, xx = np.mgrid[0:H, 0:W].astype(f32)
def dirs(c): u, v = (xx - W / 2 + .5) / c[12], (H / 2 - yy - .5) / c[12]; n = 1 / np.sqrt(1 + u * u + v * v); return [(c[3 + k] * u + c[6 + k] * v + c[9 + k]) * n for k in range(3)]
# ---------------------------------------------------------------- people, machines, what they left behind
def sprite(w, h, fn): s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); fn(c); return np.frombuffer(s.get_data(), np.uint8).reshape(h, w, 4).astype(f32) / 255                       # b g r a, premultiplied
INK = (.10, .11, .13)
def ruin(kind, seed):
    g = np.random.default_rng(seed)
    def f(c):
        c.translate(200, 598); gr = cairo.LinearGradient(0, -480, 0, 0); gr.add_color_stop_rgb(0, .07, .06, .11); gr.add_color_stop_rgb(1, .26, .17, .24); c.set_source(gr); P2 = lambda *p: (c.move_to(*p[0]), [c.line_to(*q) for q in p[1:]], c.close_path(), c.fill())
        def tower(x, w, h, broke):
            t = [(x - w, 0), (x - w, -h)]
            if broke: n = 7; t += [(x - w + 2 * w * i / n, -h - g.uniform(-.10, .22) * h * (1 if i % 2 else .4)) for i in range(1, n)]
            else: t += [(x - w * 1.25, -h), (x - w * 1.25, -h - w * .5), (x - w * .8, -h - w * .5), (x, -h - w * g.uniform(4, 6)), (x + w * .8, -h - w * .5), (x + w * 1.25, -h - w * .5), (x + w * 1.25, -h)]
            P2(*t, (x + w, -h), (x + w, 0)); [P2((x + s * w, 0), (x + s * w * 1.7, 0), (x + s * w * 1.35, -h * .55), (x + s * w, -h * .62)) for s in (-1, 1)]; c.save(); c.set_operator(cairo.OPERATOR_DEST_OUT)
            for k in range(int(h / (w * 2.6))): y = -w * 1.6 - k * w * 2.6; c.move_to(x - w * .28, y); c.line_to(x - w * .28, y - w * .9); c.curve_to(x - w * .25, y - w * 1.4, x, y - w * 1.6, x, y - w * 1.7); c.curve_to(x, y - w * 1.6, x + w * .25, y - w * 1.4, x + w * .28, y - w * .9); c.line_to(x + w * .28, y); c.fill() if g.random() < .75 else c.new_path()
            c.restore()
        def arch(x0, x1, h, broke):
            m = (x0 + x1) / 2; w = (x1 - x0) * .11; c.set_line_width(w); c.move_to(x0, 0); c.line_to(x0, -h * .5); c.curve_to(x0, -h * .85, m - w, -h * .98, m, -h); c.stroke()
            if not broke: c.move_to(x1, 0); c.line_to(x1, -h * .5); c.curve_to(x1, -h * .85, m + w, -h * .98, m, -h); c.stroke()
            else: c.move_to(x1, 0); c.line_to(x1 + 2, -h * g.uniform(.3, .55)); c.stroke()
        if kind == 0: tower(-60, 26, 330, False); tower(50, 30, 400, True); tower(125, 14, 190, False); P2((-60, 0), (-60, -170), (-20, -215), (50, -180), (50, 0)); [arch(-150 + 44 * i, -106 + 44 * i, 90, i == 0) for i in range(2)]
        elif kind == 1: [arch(-170 + 68 * i, -102 + 68 * i, 150 + 12 * math.sin(i * 2), i in (1, 3)) for i in range(5)]; tower(-175, 13, 210, True)
        elif kind == 2: tower(0, 34, 470, True); tower(-70, 14, 230, False); tower(66, 12, 260, False)
        else: P2((-150, 0), (-120, -60), (-100, -48), (-60, -130), (-30, -110), (0, -230), (22, -160), (50, -175), (90, -70), (110, -80), (150, 0)); arch(-40, 30, 120, True)
    return sprite(400, 600, f)
def stump(seed):
    """what is left of a tree: torn bark, a pale cut, rings, the splinters of the hinge"""
    g = np.random.default_rng(seed)
    def fn(c):
        c.scale(3, 3); e = [0] * 2; l = np.r_[np.linspace(6 + g.uniform(-3, 3), 34, 9)]; ys = np.linspace(58, 19, 9); xl = 36 - 26 * np.exp(-(58 - ys) / 9) + g.normal(0, .6, 9); xr = 84 + 28 * np.exp(-(58 - ys) / 9) + g.normal(0, .6, 9)
        c.move_to(xl[0], 60); [c.line_to(a, b) for a, b in zip(xl, ys)]; [c.line_to(a, b) for a, b in zip(xr[::-1], ys[::-1])]; c.line_to(xr[0], 60); c.close_path(); k = cairo.LinearGradient(8, 0, 112, 0); k.add_color_stop_rgb(0, .30, .19, .22); k.add_color_stop_rgb(.25, .11, .085, .11); k.add_color_stop_rgb(.7, .08, .07, .10); k.add_color_stop_rgb(1, .20, .17, .30); c.set_source(k); c.fill()
        for q in np.linspace(.03, .97, 26):
            q = q + g.normal(0, .012); dk = g.random() < .62; c.set_source_rgba(*((.02, .015, .03) if dk else (.34, .26, .34)), g.uniform(.4, .95)); c.set_line_width(g.uniform(.5, 1.5) if dk else .45); n0 = g.integers(0, 3); n1 = g.integers(6, 9); [(c.move_to if m == n0 else c.line_to)(xl[m] + (xr[m] - xl[m]) * q + g.normal(0, .35), ys[m]) for m in range(n0, n1)]; c.stroke()
        c.save(); c.translate(60, 19); c.scale(24.5, 5.6); c.arc(0, 0, 1, 0, TAU); c.restore(); k = cairo.LinearGradient(0, 13, 0, 25); k.add_color_stop_rgb(0, .66, .50, .52); k.add_color_stop_rgb(1, .36, .25, .32); c.set_source(k); c.fill()
        for m in range(8): c.save(); c.translate(60 + m * .3, 19); c.scale(23 * (1 - m / 8.5), 5.2 * (1 - m / 8.5)); c.arc(0, 0, 1, 0, TAU); c.restore(); c.set_source_rgba(.22, .10, .10, .75); c.set_line_width(.45); c.stroke()
        c.set_source_rgb(.50, .36, .38); x0 = 42 + g.uniform(0, 26)
        for m in range(6): x = x0 + m * 2.2; c.move_to(x, 21); c.line_to(x + g.uniform(-.6, 1.6), 19 - g.uniform(3, 14)); c.line_to(x + 2.4, 21); c.close_path(); c.fill()
    return sprite(360, 180, fn)
STUMP = [stump(k) for k in range(7)]; RUIN = [ruin(k % 4, k) for k in range(8)]
g_ = np.random.default_rng(21)
CITY = [(sg * g_.uniform(70, 160) * (1 + abs(z + 40) / 190), z, g_.uniform(34, 84), int(g_.integers(0, 8)), g_.choice([-1, 1])) for sg, z in zip(np.tile([-1, 1], 34), g_.uniform(-300, 560, 68))]; CITY.sort(key=lambda k: -k[1])
LOGS = [(math.sin(a) * r, -math.cos(a) * r, s) for a, r, s in zip(g_.uniform(0, TAU, 1300), g_.uniform(104, 620, 1300), g_.uniform(2.2, 6., 1300)) if abs(math.sin(a) * r) > 9]
LOGS += [(x, z, s) for x, z, s in zip(g_.normal(0, 62, 2600), -g_.uniform(92, 700, 2600), g_.uniform(2.4, 6.4, 2600)) if abs(x) > 3.5 + s]; LOGS += [(x, z, s) for x, z, s in zip(g_.uniform(-17, 17, 900), -g_.uniform(150, 660, 900), g_.uniform(1.8, 4.2, 900)) if abs(x) > 2.6 + s]; LOGS += [(x, z, s) for x, z, s in zip(g_.uniform(-6.5, 6.5, 420), -g_.uniform(168, 660, 420), g_.uniform(1.2, 2.5, 420))]; LOGS.sort(key=lambda l: l[1]); LOGS = LOGS[::-1]
def stick(img, Z, c, sp, p, hgt, flip=1, lit=1., foot=1., fog=0., pre=False):
    """a flat figure, standing in the world at p; bottom centre on the ground"""
    x, y, z = pj(c, p)
    if z < 3: return
    h, w = sp.shape[:2]; k = hgt * c[12] / z / h
    if k * h < 1.2 or x < -w * k or x > W + w * k or y - h * k > H or y < 0: return
    m = sp[:, ::-1] if flip < 0 else sp; nw, nh = max(1, round(w * k)), max(1, round(h * k)); fx, fy = x - w * k / 2, y - h * k * foot; ix, iy = math.floor(fx), math.floor(fy); M = np.array([[k, 0, fx - ix + (k - 1) / 2], [0, k, fy - iy + (k - 1) / 2]], f32)
    if k < .5: j = max(1, int(1 / k / 1.2)); m = cv2.blur(m, (j, j))
    m = cv2.warpAffine(m, M, (nw + 2, nh + 2), flags=cv2.INTER_LINEAR); X0, Y0, X1, Y1 = max(0, ix), max(0, iy), min(W, ix + nw + 2), min(H, iy + nh + 2)
    if X0 >= X1 or Y0 >= Y1: return
    m = m[Y0 - iy:Y1 - iy, X0 - ix:X1 - ix]; a = m[..., 3:] * (Z[Y0:Y1, X0:X1] > z - (6 if pre else 1.5))[..., None]; col = (np.maximum(m[..., 2::-1], 0) / np.maximum(m[..., 3:], .01)) ** 2.2 * lit if not pre else m[..., 2::-1] / np.maximum(m[..., 3:], .01); f = math.exp(-z / 420) if fog > 1 else math.exp(-z / 160) if fog else 1.; col = col * f + (C('8a5a86') * .30 if fog > 1 else C('4a2c20') * .25) * (1 - f) * fog; img[Y0:Y1, X0:X1] = img[Y0:Y1, X0:X1] * (1 - a) + col * a; b = Z[Y0:Y1, X0:X1]; b[a[..., 0] > .5] = np.minimum(b[a[..., 0] > .5], z)
f_ = np.random.default_rng(31); NF = 900; FB = f_.gamma(1.4, 1.3, NF); ang = f_.uniform(0, TAU, NF); rad = 9 + 115 * np.sqrt(f_.random(NF)); FX = np.stack([np.sin(ang) * rad, f_.uniform(190, 330, NF), -np.cos(ang) * rad], 1); FV = f_.uniform(38, 72, NF); FC = LC[f_.integers(0, 4, NF)]; FM = f_.gamma(1.2, .8, NF); FL = np.where(np.arange(NF) < 760, 6.2, 5.0)
SN = 1500; SB = f_.random(SN) * DUR; s0 = np.stack([f_.uniform(-11, 11, SN), np.full(SN, 1.35), -np.full(SN, 0.)], 1); sz = [wall(a, 30) for a in range(-46, 47, 2)]; s0[:, 0] = f_.uniform(-24, 24, SN); s0[:, 1] = 30.; s0[:, 2] = -np.interp(np.degrees(np.arcsin(np.clip(s0[:, 0] / 29, -1, 1))), np.arange(-46, 47, 2), sz) * np.sqrt(1 - np.clip(s0[:, 0] / 29, -.8, .8) ** 2) - .5; sa = f_.uniform(.15, 2.9, SN); SV = np.stack([np.cos(sa) * f_.gamma(2.5, 3.2, SN), 3 + np.sin(sa) * f_.gamma(2.5, 4., SN), -f_.gamma(2.2, 3.4, SN)], 1); SL = f_.uniform(.35, 1.1, SN)
def streaks(c, a, b, Z, w, col):
    """a line of light between two places in the world"""
    A, E = pj(c, a), pj(c, b); ok = (A[:, 2] > 2) & (E[:, 2] > 2) & (E[:, 0] > -50) & (E[:, 0] < W + 50) & (E[:, 1] > -50) & (E[:, 1] < H + 200); A, E, w, col = A[ok], E[ok], np.broadcast_to(w, len(a))[ok], col[ok]; xi, yi = np.clip(E[:, 0].astype(int), 0, W - 1), np.clip(E[:, 1].astype(int), 0, H - 1); v = Z[yi, xi] > E[:, 2] - 1; ww = np.clip(w * c[12] / E[:, 2], .45 * 2 * Q, 2.5 * 2 * Q); dim = np.minimum(1, (w * c[12] / E[:, 2] / (.45 * 2 * Q))) ** .7
    s = np.concatenate([A[:, :2], E[:, :2], ww[:, None] * .35, ww[:, None], col * dim[:, None]], 1)[v].astype(f32); o = np.zeros((H, W, 3), f32); L.rays(W, H, len(s), P(s), P(o)) if len(s) else 0; return o
WET = 1.
# every light that leaves the crown at full speed slows down, stops, and is a star from then on
NB = 8200; b_ = np.random.default_rng(77); BL = 5.0; BT = np.floor(b_.random(NB) * 12) / 12 * .55 * BL + b_.random(NB) * .45 * BL; bk = b_.integers(0, len(LP), NB); BP = LP[bk].astype(float); BC = LCOL[bk] * .86 + .14 * C('fff0d0')
bd = BP - [0, 235, 0]; bd /= np.linalg.norm(bd, axis=1)[:, None]; bd = bd + b_.normal(0, .30, (NB, 3)) + [0, .30, 0]; bd /= np.linalg.norm(bd, axis=1)[:, None]; BR = 90 + 620 * b_.random(NB) ** 1.3; BE = BP + bd * BR[:, None]; BE[:, 1] = np.maximum(BE[:, 1], 70 + 60 * b_.random(NB)); BM = np.clip(b_.pareto(1.5, NB) * .35 + .25, 0, 3.2); BK = b_.uniform(2.2, 3.6, NB); BS = b_.normal(0, .55, NB) + .5
def birth_at(u):
    f = (1 - np.exp(-BK * u)) / (1 - np.exp(-BK * 2.4)); f = np.minimum(f, 1); p = BP + (BE - BP) * f[:, None]; a = BS * (f - 1) * np.exp(-u * .9); ca, sa = np.cos(a), np.sin(a); return np.stack([p[:, 0] * ca + p[:, 2] * sa, p[:, 1], p[:, 2] * ca - p[:, 0] * sa], 1)
def births(c, t, Z, k):
    u = (t - BT) % BL; dt = np.minimum(u, .085 + .05 * np.exp(-u * 2)); A, E = birth_at(u - dt), birth_at(u); fly = np.exp(-u * 1.15) * ss(0, .05, u); o = streaks(c, A, E, Z, .15, BC * (BM * fly * 4.6 * k)[:, None])
    A2 = birth_at(np.maximum(u - .34, 0)); o += streaks(c, A2, E, Z, .10, BC * (BM * fly * .9 * k)[:, None])
    born = ss(1.0, 1.7, u) * ss(BL, BL - 1.4, u) * (.75 + .25 * np.sin(u * 9 + BS * 40)) + 1.6 * np.exp(-((u - 1.5) / .16) ** 2); s = np.concatenate([E, np.full((NB, 1), .5), (C('eaf4ff') * .6 + BC * .4) * (BM * born * 1.5 * k)[:, None]], 1).astype(f32); q = np.zeros((H, W, 3), f32); L.lights(W, H, P(c), NB, P(s), P(Z), F(.85 * 2 * Q), F(2.2 * 2 * Q), P(q))
    e = pj(c, E); big = np.where((BM * born > 1.3) & (e[:, 2] > 5))[0]; x, y = e[big, 0], e[big, 1]; l = np.clip(BM * born, 0, 3.5)[big] * 9 * Q; g = np.zeros((H, W, 3), f32); cc = (BC * .5 + .5)[big] * .55 * k; zi = Z[np.clip(y.astype(int), 0, H - 1), np.clip(x.astype(int), 0, W - 1)] > e[big, 2]
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): v = np.stack([x + dx * l, y + dy * l, x, y, l * 0 + .25 * Q, l * 0 + .9 * Q, *cc.T], 1)[zi & (x > -90) & (x < W + 90) & (y > -90) & (y < H + 90)].astype(f32); L.rays(W, H, len(v), P(v), P(g)) if len(v) else 0
    return o + B(o, 1.6) * .7 + B(o, 8) * .34 + B(o, 30) * .16 + q + B(q, 2) * .9 + g
def world(c, t, vel=(0, 0, 0), crown=1., gl=0., fire=0., saw=0., cut=0., hitv=0., vein=.6, wave=-1., stars=1., sky=1., alive=None, dead=None, falls=None, her=False, drift=0., spin=0., dust=0., sparks=0., hazy=1., birth=0., storm=1., clock=None):
    """linear light (H, W, 3) and depth. alive: 0 to 1 for every leaf; dead: seconds since each one died; falls: when each star lets go"""
    d = dirs(c)
    if storm > 0:                                                              # the whole sky is being wound around her
        ax = np.array([0, 285, 0]) - c[:3]; ax /= np.linalg.norm(ax); co = d[0] * ax[0] + d[1] * ax[1] + d[2] * ax[2]; an = 1.7 * storm * np.exp(-np.arccos(np.clip(co, -1, 1)) / .30) + t * .01; ca, sa = np.cos(an), np.sin(an); cr = (ax[1] * d[2] - ax[2] * d[1], ax[2] * d[0] - ax[0] * d[2], ax[0] * d[1] - ax[1] * d[0]); d0 = d; d = [d[i] * ca + cr[i] * sa + ax[i] * co * (1 - ca) for i in range(3)]
    az = (np.arctan2(d[2], d[0]) / TAU + spin / TAU) % 1; el = np.arcsin(np.clip(d[1], -1, 1)); SH, SW = SKY.shape[:2]; img = cv2.remap(np.concatenate([SKY[:, -2:], SKY, SKY[:, :2]], 1) if False else SKY_, (az * SW + 1.5).astype(f32), ((.5 - el / math.pi) * SH - .5).astype(f32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    img = cv2.GaussianBlur(img, (0, 0), 1.0 * Q); img *= (.62 + .30 * crown) * sky; d = dirs(c); hz = np.exp(-np.abs(d[1]) / .13)[..., None].astype(f32); up = float(ss(40, 150, c[1])); img = img * (1 - hz * .8) + hz * (C('5a2c1c') * .16 * (1 - up) * fire + C('2c6b86') * (.30 * up + .16 * (1 - up)) * (.15 + .85 * sky)); hx, hy, hzz = pj(c, [0, 285, 0]); Z = np.full((H, W), 1e9, f32)
    o = np.zeros((H, W, 3), f32); sr = sv @ np.array([[math.cos(spin), 0, -math.sin(spin)], [0, 1, 0], [math.sin(spin), 0, math.cos(spin)]]); sp = np.concatenate([c[:3] + sr * 5000, np.full((N_, 1), .35), SC * (SA * (.7 + .3 * np.sin(TAU * (t * 6 / DUR + SA * 7))))[:, None] * ss(-.02, .12, sv[:, 1])[:, None] * (np.clip(stars * 1.6 - SDIE * .6, 0, 1))[:, None]], 1).astype(f32); L.lights(W, H, P(c), N_, P(sp), None, F(.62 * 2 * Q), F(1.6 * 2 * Q), P(o)); img += o * .9 + B(o, 1.6) * .6
    if hzz > 0: r = np.hypot(xx - hx, yy - hy) / (c[12] * .55) ; img += ((np.exp(-(r / .15) ** 2) * .55 + np.exp(-r * 3.4) * .42) * crown * min(1, 230 / max(hzz, 60)))[..., None] * C('ffe2a8')
    under = c[1] > 118
    def cloud(h, sc, seed, th, img):
        th = th * hazy
        k = 2; a = TAU * t / DUR; cc = c.copy(); cc[12] /= k; w, h_ = W // k, H // k; b = np.zeros((h_, w, 4), f32); L.deck(w, h_, P(cc), F(h), F(sc), F(22 * math.cos(a) + drift), F(22 * math.sin(a) + drift * .3), F(seed), P(b)); b = cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR); n, g, zz, rr = [b[..., i] for i in range(4)]; al = ss(.45, .66, n) * th * (zz > 0) * np.exp(-(np.maximum(zz, 0) / (900 if h > c[1] else 1500)) ** 2) * ss(4, 26, abs(h - c[1])) * ss(0, 5, Z - zz)
        near = np.exp(-rr / 75); lit = np.clip(.55 + g * 7, .12, 1.7)
        if h > c[1]: col = (C('16384e') * .50)[None, None] * lit[..., None] + (near * .62 * crown * lit)[..., None] * C('ffbf80') + (np.exp(-rr / 40) * .25 * (1 - up))[..., None] * C('ff8a48')
        else: col = (C('1d4c6c') * .55)[None, None] * lit[..., None] + (near * .55 * crown * lit)[..., None] * C('ffcf96') + (np.exp(-(rr - 60) ** 2 / 9000) * .10 * lit)[..., None] * C('b06ad0')
        al = np.clip(al, 0, 1)[..., None].astype(f32); return img * (1 - al) + (col * (.12 + .88 * sky)).astype(f32) * al
    G5 = np.array([t, crown, fire * (1 - up), saw * (.55 + .7 * hitv), vein + (2.2 * math.exp(-wave * 1.1) if wave > 0 else 0), *(HEAD + out * 1.2 + tan_ * 1.5), gl if her else 0, cut], f32); L.solid(W, H, P(c), P(G5), P(img), P(Z))
    a = np.clip(np.exp(-np.abs(d[1]) / .085) * .85, 0, 1) * ss(260, 1500, Z) * float(ss(14, 60, c[1])); img = img * (1 - a[..., None]) + a[..., None] * (C('6a5a96') * .26 + C('ff9a6a') * .05) * (.12 + .88 * sky); img = img.astype(f32)
    if under: img = cloud(118, .010, 9., .92, cloud(60, .012, 4., .9, img))
    L.boughs(W, H, P(c), P(G5), len(SEG), P(SEG), P(img), P(Z))
    # leaves
    LK = float(np.clip(np.linalg.norm(c[:3] - np.array([0, 240, 0])) / 210, .3, 1.) ** -1.0) if np.linalg.norm(c[:3] - np.array([0, 240, 0])) < 210 else float((210 / np.linalg.norm(c[:3] - np.array([0, 240, 0]))) ** .9)
    LK = min(LK, 1.5)
    am = LA * crown * (.75 + .25 * np.sin(TAU * (t * 5 / DUR + LH))); 
    if wave > 0: fr = wave * 105; am = am * (1 + 4.5 * np.exp(-((LW - fr) / 13) ** 2) + .7 * (LW < fr) * math.exp(-wave * .8))
    if alive is not None: am = am * alive
    mv = LP.copy(); mv[:, 0] += .25 * np.sin(TAU * (t * 4 / DUR + LH)); mv[:, 1] += .25 * np.cos(TAU * (t * 3 / DUR + LH)); s = np.concatenate([mv, LS[:, None], LCOL * (am * .95)[:, None]], 1).astype(f32); o = np.zeros((H, W, 3), f32); L.lights(W, H, P(c), len(s), P(s), P(Z), F(.60 * 2 * Q), F(4.5 * 2 * Q), P(o)); img += o * LK + (B(o, 1.) * 1.1 + B(o, 4) * .40 + B(o, 24) * .30) * LK
    if dead is not None:                                                       # what is left of a leaf: a black curl, coming down
        k = np.where((dead > 0) & (dead < 4))[0][::2]; a = dead[k]; p = LP[k].copy(); p[:, 1] -= 1.6 * a ** 1.7; p[:, 0] += .8 * np.sin(a * 2.2 + LH[k] * 40) * np.minimum(a, 1.5); z_ = (p - c[:3]) @ c[9:12]; v = z_ < 130; k, a, p = k[v], a[v], p[v]; e = (ss(0, .4, a) * ss(4, 2.2, a) * .9)[:, None]; ember = ss(.9, .1, a)[:, None] * e; o = np.zeros((H, W, 3), f32); L.lights(W, H, P(c), len(p), P(np.concatenate([p, LS[k][:, None] * 1.5, np.repeat(e, 3, 1)], 1).astype(f32)), P(Z), F(.7 * 2 * Q), F(9 * 2 * Q), P(o)); img *= np.exp(-o * 1.6); o = np.zeros((H, W, 3), f32); L.lights(W, H, P(c), len(p), P(np.concatenate([p, LS[k][:, None] * .8, ember * C('ff7a28') * 1.1], 1).astype(f32)), P(Z), F(.6 * 2 * Q), F(5 * 2 * Q), P(o)); img += o + B(o, 3) * .8
    if not under: img = cloud(60, .012, 4., .62, cloud(118, .010, 9., .66, img))
    if birth > 0: img = img + births(c, t if clock is None else clock, Z, birth)
    # the plain is drowned: it holds the sky upside down
    hp = pj(c, c[:3] + np.array([c[9], 0, c[11]]) / math.hypot(c[9], c[11]) * 9000)[1]
    if c[1] < 40 and hp < H - 8 and abs(c[4]) < .02:
        y0 = int(max(0, hp)); m = np.arange(y0, H); gy = (m - hp)[:, None]; tg = c[1] * c[12] / np.maximum(gy, .5); wx = (xx[m] - W / 2) / c[12] * tg + c[0]; wz = tg + c[2]; n1 = cv2.remap(SKY[200:1200, 200:1200].mean(2), (990 - np.abs((wx * 3.1 + 340) % 1980 - 990)).astype(f32), (990 - np.abs((wz * 3.1 + np.zeros_like(wx)) % 1980 - 990)).astype(f32), cv2.INTER_LINEAR); n1 = n1 / SKY[200:1200, 200:1200].mean() ; rp = (np.sin(wz * 1.9 + wx * .4 + t * 1.6) + np.sin(wz * 3.7 - wx * .9 - t * 2.1) * .6) * np.clip(6 / np.sqrt(tg), .15, 2.2) * Q * 2; sy = np.clip(2 * hp - m[:, None] + rp * 1.6, 0, H - 1); re = cv2.remap(img.astype(f32), np.clip(xx[m] + rp, 0, W - 1).astype(f32), np.broadcast_to(sy, wx.shape).astype(f32), cv2.INTER_LINEAR); wet = ss(.35, .85, n1 + .25) * (Z[m] > tg * .93) * (Z[m] < tg * 1.2 + 2); fr = np.clip(.38 + .5 * np.exp(-gy / (260 * Q)), 0, .9); a = (wet * fr)[..., None].astype(f32) * WET; img[m] = img[m] * (1 - a) + re * a * np.array([.86, .93, 1.05], f32)
    # dust with the light behind it: whatever stands in it is a black shape
    if dust > 0: b = pj(c, [0, 0, -30]); hy_ = b[1]; k = c[12] / b[2]; n = cv2.resize(SKY[200:200 + 700, 500:500 + 394].mean(2), (W, H), interpolation=cv2.INTER_CUBIC); n = n / n.max(); g = np.exp(-np.maximum(hy_ - yy, 0) / (9.5 * k)) * ss(9 * k, -2 * k, yy - hy_) * (.62 + .7 * n) * (.72 + .5 * np.exp(-((xx - b[0]) / (17 * k)) ** 2)) * dust; a = np.clip(g * .75, 0, .9)[..., None].astype(f32); img = img * (1 - a) + a * (C('d98a52') * .62 + C('ffd9a0') * .25)
    for x, z_, s, k, fl in [k_ for k_ in CITY if pj(c, [k_[0], 0, k_[1]])[2] > 170] if c[1] < 240 else []: stick(img, Z, c, RUIN[k], [x, 0, z_], s, fl, .55 * (.35 + .65 * sky), .99, 1.1 * sky)
    for x, z_, s in LOGS if c[1] < 240 else []: stick(img, Z, c, STUMP[int(abs(x) * 97) % 7], [x, 0, z_], s, 1 if x < 0 else -1, .70 * (.3 + .7 * sky), .97, .8 * hazy * sky)
    if sparks > 0:
        ta = (t - SB) % 1.25; tt = np.minimum(ta, SL); li = (ta < SL) * (1 - ta / SL); pos = lambda u: s0 + SV * u[:, None] - np.array([0, 9., 0]) * (u ** 2)[:, None]; o = streaks(c, pos(np.maximum(tt - .045, 0)), pos(tt), np.where(Z > 40, 1e9, Z), .055, np.tile(C('ffb964'), (SN, 1)) * (li * 4.2 * (.4 + .9 * hitv) * sparks)[:, None]); img += o + B(o, 1.5) * 1.5 + B(o, 9) * 1.2
    # stars coming down
    if falls is None: falls = np.full(NF, 1e9)
    ta = np.maximum(t - falls, -9.); on = (ta > 0) & (ta < FL); v0 = np.where(np.arange(NF) < 760, 1., .55); hp = FX.copy(); hp[:, 1] -= FV * v0 * ta * (1 - np.exp(-ta * 1.5)); tl = hp.copy(); tl[:, 1] += np.minimum(FV * v0 * .11, FV * ta * .5); env = ss(0, .4, ta) * ss(FL, FL - 1.2, ta) * on * (hp[:, 1] > -1)
    if on.any(): o = streaks(c, tl[on], hp[on], Z, .20, (FC * (FM * env * 2.6)[:, None])[on]); img += o + B(o, 2.2) * 1.0 + B(o, 12) * .9
    if wave > 0 and wave < 1.2: a = pj(c, HEAD); r = np.hypot(xx - a[0], yy - a[1]) / H; R_ = wave * 1.25; img += (np.exp(-((r - R_) / .035) ** 2) * .16 * math.exp(-wave * 3) + np.exp(-r * 6) * .22 * math.exp(-wave * 4.5))[..., None].astype(f32) * C('fff0d0')
    # through the clouds
    for h in (60, 118):
        k = math.exp(-((c[1] - h) / 9) ** 2) * .40
        if k > .01: n = cv2.resize(SKY[300:300 + 400, 300:300 + 225].mean(2), (W, H), interpolation=cv2.INTER_CUBIC); n = n / n.max(); a = np.clip(k * (.55 + .8 * n), 0, 1)[..., None]; img = img * (1 - a) + a * (C('35607a') * .42 + C('ffc48c') * .16 * crown)
    # light in the air, falling from the crown
    if hzz > 0:
        k = 4; s_ = cv2.resize(np.minimum(np.maximum(img - .5, 0), 3), (W // k, H // k), interpolation=cv2.INTER_AREA); ac = np.zeros_like(s_); cx_, cy_ = float(np.clip(hx, -W, 2 * W)) / k, float(np.clip(hy, -H, 2 * H)) / k
        for i in range(32): z_ = 1 + i * .05; ac += cv2.warpAffine(s_, np.array([[z_, 0, cx_ * (1 - z_)], [0, z_, cy_ * (1 - z_)]], f32), (W // k, H // k)) * .94 ** i
        img += cv2.resize(ac / 32, (W, H), interpolation=cv2.INTER_CUBIC) * .42
    # speed: everything runs away from the point we are heading for
    vel = np.array(vel, float); sp_ = np.linalg.norm(vel)
    if sp_ > 8:
        zx = pj(c, c[:3] + vel / sp_ * 5000); 
        if zx[2] < 0: zx = pj(c, c[:3] - vel / sp_ * 5000)
        amt = min(.075, sp_ / 3200); ac = img.copy(); n = int(8 + amt * 260)
        for i in range(1, n): z_ = 1 + amt * i / n; ac += cv2.warpAffine(img, np.array([[z_, 0, zx[0] * (1 - z_)], [0, z_, zx[1] * (1 - z_)]], f32), (W, H), borderMode=cv2.BORDER_REPLICATE)
        img = ac / n
    return img.astype(f32), Z
VIG = (1 - .42 * ss(.55, 1.05, np.hypot((xx / Q - 540) / 700, (yy / Q - 900) / 1180)))[..., None].astype(f32)
def grade(im, t):
    im = im.astype(f32); b = np.minimum(np.maximum(im - .7, 0), 4); im = im + B(b, 6) * .18 + B(b, 40) * .20; im = np.maximum(im * VIG - .010, 0) * 1.12; lu = im.mean(2, keepdims=True); im = np.maximum(lu + (im - lu) * 1.24, 0); im = (im * (2.51 * im + .03)) / (im * (2.43 * im + .59) + .14); im = np.power(np.clip(im, 0, 1), 1 / 2.2)
    im = im + np.random.default_rng(int(round(t * FPS)) + 1).normal(0, .011, (H, W, 1)).astype(f32); return (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)
