"""THE LAST TREE, twenty seconds that never end. Bars of 3 1/3 seconds:
1 the saw | 2, 3 up the trunk and through the clouds | 4 she sighs | 5 the sky lets go | 6 down with the stars, back to the saw
    python last_tree.py --render 0 40 out.mp4        frames 0 to 39
    python last_tree.py 0,5.5,12 [sheet.jpg]         stills side by side          Q=.4 draws small"""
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
# ---------------------------------------------------------------- where she sits, and how we get to her
GA = math.radians(196); GR, GY = 27., 262.; out = np.array([math.sin(GA), 0, -math.cos(GA)]); tan_ = np.array([math.cos(GA), 0, math.sin(GA)]); GIRL = out * GR + [0, GY, 0]; HEAD = GIRL + [0, 12.6, 0]
def polar(p): return math.degrees(math.atan2(p[0], -p[2])) % 360, math.hypot(p[0], p[2]), p[1]
ARR = GIRL + out * 17 + tan_ * 15 + [0, 1.5, 0]; a0, d0, y0 = polar(ARR); AR2 = GIRL + out * 14.5 + tan_ * 13 + [0, 3.2, 0]; a1, d1, y1 = polar(AR2)
def look(p, to): v = np.array(to) - p; ax = math.atan2(-p[0], -p[2]); return (math.degrees(math.atan2(v[0], v[2]) - ax) + 180) % 360 - 180, math.degrees(math.atan2(v[1], math.hypot(v[0], v[2])))
yo0, pi0 = look(ARR, GIRL + [0, 9.0, 0] - tan_ * 0); yo1, pi1 = look(AR2, GIRL + [0, 9.2, 0])
#      time   around  away  height  turn  tilt  lens
KEY = [(0.00, 0, 74, 2.2, 0, 41, 911), (2.3, 3, 69, 3.2, 0, 41.5, 911), (5.4, 62, 50, 66, 0, 47, 880), (8.0, 135, 44, 178, 0, 40, 900), (10.2, a0, d0, y0, yo0, pi0, 1130), (13.1, a1, d1, y1, yo1, pi1, 1230), (15.5, 236, 62, 232, 0, 41, 880), (17.8, 300, 66, 88, 0, 48, 860), (20.0, 360, 74, 2.2, 0, 41, 911)]
K_ = [(t - DUR, a - 360, *r) for t, a, *r in KEY[-4:-1]] + KEY + [(t + DUR, a + 360, *r) for t, a, *r in KEY[1:4]]; PATH = PchipInterpolator([k[0] for k in K_], np.array([k[1:] for k in K_]))
def camera(t):
    a, d, y, yo, pi, foc = PATH(t % DUR); s = ss(9.5, 11, t) * ss(13.6, 13, t); y = y + .10 * math.sin(TAU * t / 5) ; a = math.radians(a); p = np.array([math.sin(a) * d, y, -math.cos(a) * d]); yw = math.atan2(-p[0], -p[2]) + math.radians(yo + .25 * math.sin(TAU * t / 10)); e = math.radians(pi)
    if abs(t % DUR - 13.62) < .3 or t % DUR < 2.4: e += .0012 * math.sin(t * 61) * (3 if t > 10 else 1)
    fw = np.array([math.sin(yw) * math.cos(e), math.sin(e), math.cos(yw) * math.cos(e)]); r = np.array([math.cos(yw), 0, -math.sin(yw)]); u = np.cross(fw, r); return np.concatenate([p, r, u, fw, [foc * Q]]).astype(f32)
def pj(c, p): v = np.asarray(p, float) - c[:3]; z = v @ c[9:12]; zz = np.where(np.abs(z) < 1e-3, 1e-3, z); return np.stack([W / 2 + c[12] * (v @ c[3:6]) / zz, H / 2 - c[12] * (v @ c[6:9]) / zz, z], -1)
WAY = np.array([camera(t)[:3] for t in np.arange(0, DUR, .12)])
# ---------------------------------------------------------------- the tree, grown once and kept
def tree():
    if os.path.exists('build/tree.npz'): z = np.load('build/tree.npz'); return z['s'], z['tips']
    R = np.random.default_rng(4); seg = []; tips = []
    def near(p, r): return ((WAY - p) ** 2).sum(1).min() < r * r
    def shy(p, rad=0):                                                              # nothing grows across her face
        v = ARR - GIRL; k = np.clip((p - GIRL) @ v / (v @ v), 0, 1); return np.linalg.norm(p - (GIRL + [0, 6, 0] + v * k)) < (12 if rad < .9 else 24)
    def grow(p, dr, l, rad, lv, tries=14):
        k = 24 if lv == 0 else 9 if lv == 1 else 6
        for _ in range(tries):                                                # look where it would go first: no bough is ever cut short
            pts, ds, p2, d = [p], [], p, dr / np.linalg.norm(dr); bend = R.normal(0, 1, 3) * .05
            for i in range(k):
                d = d + R.normal(0, .17 * (6 / k) ** .7, 3) + bend + np.array([0, (.045 if lv else .02) * 6 / k, 0]); d /= np.linalg.norm(d); p2 = p2 + d * l / k
                if near(p2, 8 + rad) or shy(p2, rad): break
                pts.append(p2); ds.append(d)
            if len(ds) == k: break
            dr = dr + R.normal(0, .30, 3)
        else: return
        id_ = R.random() * 90
        for i in range(k):
            len_ = l * i / k; r1, r2 = rad * (1 - .72 * i / k), rad * (1 - .72 * (i + 1) / k); fl = 1.0 if lv == 0 else .5; r1, r2 = r1 * (1 + fl * math.exp(-len_ / (rad * 2.6))), r2 * (1 + fl * math.exp(-(len_ + l / k) / (rad * 2.6))); seg.append((*pts[i], *pts[i + 1], r1, r2, lv, id_ + len_))
            if lv < 5 and i >= k * .25 and R.random() < (.95 if lv < 3 else .8) * (6 / k if lv < 2 else 1) * (1.25 if lv < 2 else 1): v = np.cross(ds[i], R.normal(0, 1, 3)); v /= np.linalg.norm(v); grow(pts[i + 1], ds[i] * .62 + v * .78, l * R.uniform(.44, .64), r2 * .70, lv + 1, 5)
            if lv >= 3: tips.append(pts[i + 1])
    for i in range(24):
        h = 150 + (i / 23) ** .85 * 150 + R.uniform(-6, 6); a = i * 2.399 + .7; d = np.array([math.cos(a), .24 + .3 * i / 23, math.sin(a)]); grow(np.array([math.cos(a) * 5, h - 3, math.sin(a) * 5]), d, R.uniform(105, 150) * (1.12 - .3 * i / 23), 4.3 - 1.8 * i / 23, 0)
    # the bough she chose
    p = out * 5 + np.array([0, GY - 13, 0]); pts = [p, out * 13 + [0, GY - 6.2, 0], out * 20 + [0, GY - 2.9, 0], out * 27 - tan_ * .5 + [0, GY - 1.6, 0], out * 36 - tan_ * 3 + [0, GY - .6, 0], out * 47 - tan_ * 9 + [0, GY + 3, 0], out * 60 - tan_ * 17 + [0, GY + 9, 0]]
    u = np.linspace(0, 6, 43); g = PchipInterpolator(range(7), np.array(pts))(u); rr = np.interp(u, [0, 1, 3, 6], [4.2, 2.6, 1.55, .5])
    al = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(g, axis=0), axis=1))])
    for i in range(42): seg.append((*g[i], *g[i + 1], rr[i], rr[i + 1], 0, al[i]))
    for i in (26, 29, 31, 33, 35, 37, 39, 41):
        for sg in (-1, 1): v = tan_ * sg * R.uniform(.5, 1) + out * .7 + [0, R.uniform(-.1, .5), 0]; grow(g[i].copy(), v / np.linalg.norm(v), R.uniform(12, 22), rr[i] * .45, 3)
    s, tp = np.array(seg, f32), np.array(tips, f32); os.makedirs('build', exist_ok=True); np.savez(f'build/tmp{os.getpid()}.npz', s=s, tips=tp); os.replace(f'build/tmp{os.getpid()}.npz', 'build/tree.npz'); return s, tp
SEG, TIPS = tree(); R = np.random.default_rng(11)
LC = np.stack([C('ffdf9a'), C('9dffd9'), C('7fd2ff'), C('ff9fd0')]); KN = 6
LP = (np.repeat(TIPS, KN, 0) + R.normal(0, 3.4, (len(TIPS) * KN, 3))).astype(f32); LP = LP[R.permutation(len(LP))[:420000]]; hue = np.sin(LP[:, 0] * .03) + np.sin(LP[:, 2] * .035 + 1) + R.normal(0, .5, len(LP)); LCOL = LC[np.clip(((hue + 2.2) / 4.4 * 4).astype(int), 0, 3)]
LD = np.linalg.norm(LP - [0, 275, 0], axis=1); LA = (np.exp(-LD / 95) * R.gamma(.7, 1., len(LP))).astype(f32); LW = np.linalg.norm(LP - HEAD, axis=1); LH = R.random(len(LP)).astype(f32); LS = R.uniform(.10, .26, len(LP)).astype(f32)
N_ = 15000; sv = R.normal(0, 1, (N_, 3)); sv[:, 1] = np.abs(sv[:, 1]) * 1. - .12; sv /= np.linalg.norm(sv, axis=1)[:, None]; SA = np.clip(R.pareto(1.6, N_) * .10, 0, 5) * 3.2; SC = np.stack([C('bfe4ff'), C('ffe6bd'), C('ffffff'), C('ffb7d8')])[R.integers(0, 4, N_)]
def sky_tex():
    if os.path.exists('build/sky.npy'): return np.load('build/sky.npy')
    S = 1700; o = np.zeros((S, S, 4), f32); L.dome(S, P(o)); n, d, w, w2 = [o[..., i] for i in range(4)]; g = np.linspace(-1, 1, S); r = np.hypot(*np.meshgrid(g, g)); e = np.exp(-r * 1.15)
    i = np.zeros((S, S, 3), f32) + C('03060f'); i += (ss(.35, .75, n) * e * .95)[..., None] * C('1f7f9c') + (ss(.42, .78, w2) * e * 1.0)[..., None] * C('7a2f9a') + (ss(.40, .80, w) * np.exp(-r * 2.6) * .95)[..., None] * C('ff9a56') + (ss(.45, .85, d) ** 2 * e * .60)[..., None] * C('8fe6ff'); i *= (1 - .75 * ss(.5, .72, np.roll(n, 57, 0) * .5 + w2 * .5))[..., None]
    i = i.astype(f32); np.save(f'build/tmp{os.getpid()}.npy', i); os.replace(f'build/tmp{os.getpid()}.npy', 'build/sky.npy'); return i
SKY = sky_tex(); yy, xx = np.mgrid[0:H, 0:W].astype(f32)
def dirs(c): u, v = (xx - W / 2 + .5) / c[12], (H / 2 - yy - .5) / c[12]; n = 1 / np.sqrt(1 + u * u + v * v); return [(c[3 + k] * u + c[6 + k] * v + c[9 + k]) * n for k in range(3)]
# ---------------------------------------------------------------- people, machines, what they left behind
def sprite(w, h, fn): s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); fn(c); return np.frombuffer(s.get_data(), np.uint8).reshape(h, w, 4).astype(f32) / 255                       # b g r a, premultiplied
INK = (.10, .11, .13)
def digger(arm):
    def f(c):
        c.translate(150, 262); c.scale(2.3, 2.3); c.set_source_rgb(*INK); c.move_to(-34, -2); c.curve_to(-42, -2, -42, -15, -34, -15); c.line_to(30, -15); c.curve_to(38, -15, 38, -2, 30, -2); c.close_path(); c.fill(); c.rectangle(-8, -20, 14, 6); c.fill(); c.move_to(-34, -20); c.line_to(-36, -40); c.line_to(-8, -44); c.line_to(-8, -62); c.line_to(12, -62); c.line_to(18, -40); c.line_to(18, -20); c.close_path(); c.fill()
        c.set_source_rgb(.62, .50, .30); c.move_to(-3, -57); c.line_to(9, -57); c.line_to(13, -41); c.line_to(-3, -41); c.close_path(); c.fill(); c.set_source_rgb(*INK); c.set_line_width(1.6); c.move_to(4, -58); c.line_to(4, -40); c.stroke(); c.rectangle(-30, -52, 4, 10); c.fill()
        c.set_line_width(7.5); c.move_to(14, -34); c.line_to(38, -88 - arm); c.stroke(); c.set_line_width(6); c.move_to(38, -88 - arm); c.line_to(74, -64 - arm * .6); c.stroke(); c.set_line_width(2.6); c.move_to(20, -30); c.line_to(32, -66 - arm * .7); c.stroke(); c.move_to(40, -94 - arm); c.line_to(66, -76 - arm * .6); c.stroke(); c.set_line_width(4.5); c.move_to(74, -64 - arm * .6); c.line_to(80, -40 - arm * .5); c.stroke()
        c.move_to(70, -40 - arm * .5); c.line_to(92, -44 - arm * .5); c.curve_to(96, -30 - arm * .5, 86, -20 - arm * .5, 72, -24 - arm * .5); c.close_path(); c.fill()
    return sprite(420, 270, f)
def man(pose, k):
    def f(c):
        c.translate(50, 118); c.scale(1.18, 1.18); c.set_source_rgb(*INK); lean = (.16, .30, .05, .02)[pose] + .05 * k; hx, hy = 34 * 0 + 46 * math.sin(lean), -46 * math.cos(lean) - 2
        c.set_line_width(8.5); c.move_to(-9, -1); c.line_to(-5, -22); c.line_to(1, -42); c.stroke(); c.move_to(11, -1); c.line_to(8, -21); c.line_to(2, -42); c.stroke(); c.set_line_width(5); c.move_to(-9, -1); c.line_to(-3, -1); c.stroke(); c.move_to(11, -1); c.line_to(17, -1); c.stroke()
        c.save(); c.translate(1, -42); c.rotate(lean); c.move_to(-6.5, 2); c.line_to(-8.5, -25); c.curve_to(-6, -30, 6, -30, 8.5, -25); c.line_to(6.5, 2); c.close_path(); c.fill(); c.arc(1, -37, 6.2, 0, TAU); c.fill(); c.set_source_rgb(.34, .24, .10); c.arc(1, -39, 7.2, math.pi, TAU); c.fill(); c.rectangle(-7, -39.5, 18, 2.4); c.fill(); c.set_source_rgb(*INK); c.set_line_width(5.2)
        if pose == 0: r = -1.0 + 1.5 * k; ex, ey = 20 * math.cos(r), -24 + 20 * math.sin(r); c.move_to(4, -23); c.line_to(ex, ey); c.stroke(); c.set_line_width(2.4); c.move_to(ex - 8 * math.cos(r + 1), ey - 8 * math.sin(r + 1)); c.line_to(ex + 25 * math.cos(r - .7), ey + 25 * math.sin(r - .7)); c.stroke(); c.set_line_width(6); a, b = ex + 25 * math.cos(r - .7), ey + 25 * math.sin(r - .7); c.move_to(a, b); c.line_to(a + 6 * math.cos(r + .9), b + 6 * math.sin(r + .9)); c.stroke()
        elif pose == 1: c.move_to(3, -22); c.line_to(13, -12); c.line_to(21, -14 + 2 * k); c.stroke(); c.rectangle(15, -19 + 2 * k, 13, 9); c.fill(); c.rectangle(27, -16.5 + 2 * k, 24, 4); c.fill()
        elif pose == 2: c.move_to(-4, -23); c.line_to(-10, -8); c.stroke(); c.move_to(4, -23); c.line_to(18, -30 - 3 * k); c.stroke()
        else: c.move_to(-5, -23); c.line_to(-9, -6); c.stroke(); c.move_to(5, -23); c.line_to(9, -6); c.stroke()
        c.restore()
    return sprite(130, 130, f)
def stump(): return sprite(120, 60, lambda c: (c.set_source_rgb(.07, .075, .085), c.move_to(20, 58), c.curve_to(34, 50, 36, 34, 36, 20), c.line_to(84, 17), c.curve_to(84, 34, 88, 50, 102, 58), c.close_path(), c.fill(), c.set_source_rgb(.30, .22, .15), c.save(), c.translate(60, 18), c.scale(24, 5), c.arc(0, 0, 1, 0, TAU), c.restore(), c.fill()))
DIG = [digger(a) for a in np.linspace(-6, 16, 8)]; MEN = [[man(p, k / 5) for k in range(6)] for p in range(4)]; STUMP = stump()
MACH = [(-14.5, -41, 8.2, 1, .1), (15.5, -40, 8.2, -1, .6), (-23, -27, 8.5, 1, .35), (26, -26, 8.5, -1, .8), (-42, -22, 9., 1, .5), (40, -18, 9., -1, .2)]
g_ = np.random.default_rng(21); CREW = [(x, z, int(p), 1 if x < 0 else -1, g_.random()) for x, z, p in [(-9.5, -23, 0), (-6, -24.5, 1), (-2, -25, 0), (3, -24.6, 1), (7, -24, 0), (10.5, -22.5, 1), (-4, -29, 2), (5, -30, 3), (-19, -26, 0), (20, -25, 0), (-12, -33, 3), (12, -34, 2), (0, -37, 3), (-23, -41, 2), (25, -40, 3), (-7, -42, 1), (8, -45, 3), (-33, -30, 3), (35, -29, 2)]]
LOGS = [(math.sin(a) * r, -math.cos(a) * r, s) for a, r, s in zip(g_.uniform(0, TAU, 130), g_.uniform(52, 330, 130), g_.uniform(2.2, 5.5, 130)) if math.hypot(math.sin(a) * r, -math.cos(a) * r + 74) > 26]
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
    m = m[Y0 - iy:Y1 - iy, X0 - ix:X1 - ix]; a = m[..., 3:] * (Z[Y0:Y1, X0:X1] > z - (6 if pre else 1.5))[..., None]; col = (np.maximum(m[..., 2::-1], 0) / np.maximum(m[..., 3:], .01)) ** 2.2 * lit if not pre else m[..., 2::-1] / np.maximum(m[..., 3:], .01); f = math.exp(-z / 160) if fog else 1.; col = col * f + C('4a2c20') * .25 * (1 - f) * fog; img[Y0:Y1, X0:X1] = img[Y0:Y1, X0:X1] * (1 - a) + col * a; b = Z[Y0:Y1, X0:X1]; b[a[..., 0] > .5] = np.minimum(b[a[..., 0] > .5], z)
# ---------------------------------------------------------------- she is made of light
_g = cv2.imread('assets/girl.webp', -1).astype(f32) / 255; _g = cv2.resize(_g, None, fx=1.25, fy=1.25, interpolation=cv2.INTER_CUBIC).clip(0, 1); GH, GW = _g.shape[:2]; lum = _g[..., :3] @ np.array([.114, .587, .299], f32); ga = ss(.25, .9, _g[..., 3]).astype(f32)
hem = int(GH * .695); lum[hem:] = 0; ga[hem:] = 0; yel = np.clip(_g[..., 2] - _g[..., 0], 0, 1); isy = ss(.25, .5, yel); hairm = (ss(.36, .12, lum) * ss(.30, .27, np.linspace(0, 1, GH))[:, None]).astype(f32)
hairm = cv2.GaussianBlur(hairm, (0, 0), 3); tone = np.power(np.clip(lum + isy * .18, 0, 1), .8)[..., None]; skin = C('8a4a14') * .55 * (1 - tone) + C('fff2d6') * 1.02 * tone; dress = C('8a5220') * .5 * (1 - tone) + C('ffe6b8') * .92 * tone; GC = skin * (1 - isy[..., None]) + dress * isy[..., None]; hc = C('c8781e') * (.55 + 3.0 * np.clip(lum - .03, 0, 1)[..., None]) + C('ffe2a0') * (np.clip(lum - .18, 0, 1) * 2.2)[..., None]; hm = np.clip(hairm * 1.4, 0, 1)[..., None]; GC = (GC * (1 - hm) + hc * hm).astype(f32)
CW, CH_ = 1700, 2150; OX, OY = (CW - GW) // 2, 160; WID = 14.6 / (GH * .93)                                # canvas, and world units per pixel
def girl(t, wind, sigh):
    """her body from the drawing; the hair and the gown move"""
    ph = TAU * t / DUR; sw = lambda a, n: math.sin(ph * n + a); cx = CW / 2
    def back(c):
        for i in range(230):                                                  # hair, long, lifted by the air
            u = (i % 115) / 114; s = -1 if i < 115 else 1; r = np.random.default_rng(i); j = r.random(); l = 330 + 330 * j; x0, y0 = cx + s * (40 + 62 * u), OY + 70 + 150 * u; bx = wind * (160 + 640 * j)
            x1, y1 = x0 + s * 26 + bx * .25 + 14 * sw(j * 6, 5), y0 + l * .33; x2, y2 = x0 + s * (10 + 50 * j) + bx * .6 + 34 * sw(j * 6 + 1, 4), y0 + l * (.70 - .28 * abs(wind)); x3, y3 = x0 + s * (20 + 70 * j) + bx + 60 * sw(j * 6 + 2, 4), y0 + l * (1 - .62 * abs(wind)) + 20 * sw(j * 9, 6); rise = 210 * (r.random() - .35); x2, y2, x3, y3 = x2, y2 - rise * .4, x3 + 90 * (r.random() - .5), y3 - rise; k = .60 + .40 * r.random(); g = cairo.LinearGradient(x0, y0, x3, y3); g.add_color_stop_rgba(0, k, k * .70, k * .32, .9); g.add_color_stop_rgba(.55, k, k * (.78 + .1 * j), k * .48, .75); g.add_color_stop_rgba(1, k, k * .92, k * .72, 0); c.set_source(g); c.set_line_width(1.6 + 2.6 * r.random() ** 2); c.move_to(x0, y0); c.curve_to(x1, y1, x2, y2, x3, y3); c.stroke()
        top = OY + hem - 60; n = 26                                          # the gown, far past her feet
        for lay in range(2):
            k = 1 - lay * .24; g = cairo.LinearGradient(0, top, 0, top + 780 * k); g.add_color_stop_rgba(0, .97, .90 - .06 * lay, .74 - .08 * lay, 1 - .45 * lay); g.add_color_stop_rgba(.40, .98, .78, .48, .86 - .42 * lay); g.add_color_stop_rgba(.95, .72, .90, .66, 0); c.set_source(g); wl, wr = 182, 182; E = lambda u: (cx + (u - .5) * (700 - 150 * lay) + wind * 120 * k + 26 * sw(u * 7 + lay, 4), top + (740 + 90 * math.sin(u * 9 + lay * 2) + 22 * sw(u * 11, 5)) * k)
            c.move_to(cx - wl * .92, top); e = E(0); c.curve_to(cx - wl - 14, top + 190, e[0] + 60, e[1] - 260, *e); [c.line_to(*E(v)) for v in np.linspace(0, 1, 40)]; e = E(1); c.curve_to(e[0] - 60, e[1] - 260, cx + wr + 14, top + 190, cx + wr * .92, top); c.close_path(); c.fill()
        for i in range(n * 2): u = (i + .5) / (n * 2); e = (cx + (u - .5) * 600 + wind * 115 + 26 * sw(u * 7, 4), top + 640 + 50 * math.sin(u * 9)); x = cx + (u - .5) * 330; g = cairo.LinearGradient(0, top, 0, top + 640); a = .34 if i % 2 else .16; col = (.42, .20, .05) if i % 3 else (1, .95, .75); g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0); c.set_source(g); c.set_line_width(2.2 if i % 3 else 3.2); c.move_to(x, top + 20); c.curve_to(x + 6, top + 230, e[0] - (e[0] - x) * .25, e[1] - 230, *e); c.stroke()
    o = sprite(CW, CH_, back); a = o[..., 3:]; col = np.where(a > .003, o[..., 2::-1] / np.maximum(a, .003), 0) ** 2.0; o = np.dstack([col[..., ::-1] * a, a]).astype(f32)
    br = 1 + .012 * math.sin(TAU * t / 5) + .03 * sigh; M = np.array([[1, 0, OX], [0, br, OY + GH * .5 * (1 - br)]], f32); tilt = .035 * sigh + .010 * sw(0, 4); c_, s_ = math.cos(tilt), math.sin(tilt); px, py = cx, OY + GH * .55; R_ = np.array([[c_, -s_, px - c_ * px + s_ * py], [s_, c_, py - s_ * px - c_ * py], [0, 0, 1]], f32); M = (R_ @ np.vstack([M, [0, 0, 1]]))[:2]
    fc = cv2.warpAffine(np.dstack([GC[..., ::-1] * ga[..., None], ga]), M, (CW, CH_), flags=cv2.INTER_LINEAR); return o * (1 - fc[..., 3:]) + fc
# ---------------------------------------------------------------- what falls
f_ = np.random.default_rng(31); NF = 900; FB = np.concatenate([13.45 + f_.gamma(1.4, 1.3, 760) , np.repeat(np.arange(0, 12) * q, 12)[:140] + f_.uniform(0, .4, 140)]) % DUR; ang = f_.uniform(0, TAU, NF); rad = 9 + 115 * np.sqrt(f_.random(NF)); FX = np.stack([np.sin(ang) * rad, f_.uniform(190, 330, NF), -np.cos(ang) * rad], 1); FV = f_.uniform(38, 72, NF); FC = LC[f_.integers(0, 4, NF)]; FM = f_.gamma(1.2, .8, NF); FL = np.where(np.arange(NF) < 760, 6.2, 5.0)
SN = 1500; SB = f_.random(SN) * DUR; s0 = np.stack([f_.uniform(-11, 11, SN), np.full(SN, 3.3), -np.full(SN, 0.)], 1); s0[:, 2] = -(22.5 - np.abs(s0[:, 0]) * .25); sa = f_.uniform(.15, 2.9, SN); SV = np.stack([np.cos(sa) * f_.gamma(2.5, 3.2, SN), 3 + np.sin(sa) * f_.gamma(2.5, 4., SN), -f_.gamma(2.2, 3.4, SN)], 1); SL = f_.uniform(.35, 1.1, SN)
BN = 700; BB = 11.55 + f_.random(BN) ** .8 * 1.9; BV = -tan_ * 0 + (out * 1.0 + tan_ * .55)[None] * f_.uniform(2.5, 8, BN)[:, None] + f_.normal(0, .9, (BN, 3)); BP = f_.random(BN) * TAU
def streaks(c, a, b, Z, w, col):
    """a line of light between two places in the world"""
    A, E = pj(c, a), pj(c, b); ok = (A[:, 2] > 2) & (E[:, 2] > 2) & (E[:, 0] > -50) & (E[:, 0] < W + 50) & (E[:, 1] > -50) & (E[:, 1] < H + 200); A, E, w, col = A[ok], E[ok], np.broadcast_to(w, len(a))[ok], col[ok]; xi, yi = np.clip(E[:, 0].astype(int), 0, W - 1), np.clip(E[:, 1].astype(int), 0, H - 1); v = Z[yi, xi] > E[:, 2] - 1; ww = np.clip(w * c[12] / E[:, 2], .45 * 2 * Q, 5 * 2 * Q); dim = np.minimum(1, (w * c[12] / E[:, 2] / (.45 * 2 * Q))) ** .7
    s = np.concatenate([A[:, :2], E[:, :2], ww[:, None] * .35, ww[:, None], col * dim[:, None]], 1)[v].astype(f32); o = np.zeros((H, W, 3), f32); L.rays(W, H, len(s), P(s), P(o)) if len(s) else 0; return o
def shot(t):
    t = t % DUR; c = camera(t); beat = (t / q) % 1; saw = ss(13.3, 12.6, t) + ss(16.5, 18.5, t); hitv = math.exp(-beat * 5); quiet = ss(9.9, 10.6, t) * ss(13.4, 13.25, t); wave = t - 13.40
    crown = 1. - .45 * ss(1.5, 12.8, t) + (.80 - .35 * ss(14.5, 19.5, t)) * ss(13.28, 13.70, t); crown *= 1 - .10 * hitv * saw * (1 - quiet); gl = (1 - .55 * ss(11.2, 13.1, t)) if t < 13.38 else .45 + .85 * math.exp(-wave * 1.3) + .55 * ss(14, 18, t); fire = .82 + .18 * hitv + .06 * math.sin(t * 23 * TAU / 20 * 3)
    d = dirs(c); z = np.arccos(np.clip(d[1], -1, 1)) / (math.pi * .60); hh = np.sqrt(d[0] ** 2 + d[2] ** 2) + 1e-6; S = SKY.shape[0]; img = cv2.remap(SKY, ((d[0] / hh * z + 1) * S / 2 - .5).astype(f32), ((d[2] / hh * z + 1) * S / 2 - .5).astype(f32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    img = cv2.GaussianBlur(img, (0, 0), 2.2 * Q); img *= .34 + .24 * crown; hz = np.exp(-np.abs(d[1]) / .13)[..., None].astype(f32); up = float(ss(40, 150, c[1])); img = img * (1 - hz * .8) + hz * (C('5a2c1c') * .16 * (1 - up) + C('2c6b86') * .30 * up); hx, hy, hzz = pj(c, [0, 285, 0]); Z = np.full((H, W), 1e9, f32)
    o = np.zeros((H, W, 3), f32); sp = np.concatenate([c[:3] + sv * 5000, np.full((N_, 1), .35), SC * (SA * (.7 + .3 * np.sin(TAU * (t * 6 / DUR + SA * 7))))[:, None] * ss(-.02, .12, sv[:, 1])[:, None]], 1).astype(f32); L.lights(W, H, P(c), N_, P(sp), None, F(.62 * 2 * Q), F(1.6 * 2 * Q), P(o)); img += o * .9 + B(o, 1.6) * .6
    if hzz > 0: r = np.hypot(xx - hx, yy - hy) / (c[12] * .55) ; img += ((np.exp(-(r / .17) ** 2) * .9 + np.exp(-r * 4.2) * .50) * crown * min(1, 230 / max(hzz, 60)))[..., None] * C('ffe2a8')
    under = c[1] > 118
    def cloud(h, sc, seed, th, img):
        k = 2; a = TAU * t / DUR; cc = c.copy(); cc[12] /= k; w, h_ = W // k, H // k; b = np.zeros((h_, w, 4), f32); L.deck(w, h_, P(cc), F(h), F(sc), F(22 * math.cos(a)), F(22 * math.sin(a)), F(seed), P(b)); b = cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR); n, g, zz, rr = [b[..., i] for i in range(4)]; al = ss(.45, .66, n) * th * (zz > 0) * np.exp(-(np.maximum(zz, 0) / (900 if h > c[1] else 1500)) ** 2) * ss(4, 26, abs(h - c[1])) * ss(0, 5, Z - zz)
        near = np.exp(-rr / 75); lit = np.clip(.55 + g * 7, .12, 1.7)
        if h > c[1]: col = (C('16384e') * .50)[None, None] * lit[..., None] + (near * .62 * crown * lit)[..., None] * C('ffbf80') + (np.exp(-rr / 40) * .25 * (1 - up))[..., None] * C('ff8a48')
        else: col = (C('1d4c6c') * .55)[None, None] * lit[..., None] + (near * .55 * crown * lit)[..., None] * C('ffcf96') + (np.exp(-(rr - 60) ** 2 / 9000) * .10 * lit)[..., None] * C('b06ad0')
        al = np.clip(al, 0, 1)[..., None].astype(f32); return img * (1 - al) + col.astype(f32) * al
    G5 = np.array([t, crown, fire * (1 - up), saw * (.55 + .7 * hitv) * (1 - quiet), .8 + .5 * hitv * saw + (2.2 * math.exp(-wave * 1.1) if wave > 0 else 0), *HEAD, gl], f32); L.solid(W, H, P(c), P(G5), P(img), P(Z))
    if under: img = cloud(118, .010, 9., .92, cloud(60, .012, 4., .9, img))
    L.boughs(W, H, P(c), P(G5), len(SEG), P(SEG), P(img), P(Z))
    # leaves
    am = LA * crown * (.75 + .25 * np.sin(TAU * (t * 5 / DUR + LH))); 
    if wave > 0: fr = wave * 105; am = am * (1 + 4.5 * np.exp(-((LW - fr) / 13) ** 2) + .7 * (LW < fr) * math.exp(-wave * .8))
    mv = LP.copy(); mv[:, 0] += .25 * np.sin(TAU * (t * 4 / DUR + LH)); mv[:, 1] += .25 * np.cos(TAU * (t * 3 / DUR + LH)); s = np.concatenate([mv, LS[:, None], LCOL * (am * .80)[:, None]], 1).astype(f32); o = np.zeros((H, W, 3), f32); L.lights(W, H, P(c), len(s), P(s), P(Z), F(.60 * 2 * Q), F(4.5 * 2 * Q), P(o)); img += o + B(o, 1.) * 1.3 + B(o, 4) * .45 + B(o, 24) * .30
    if not under: img = cloud(60, .012, 4., .62, cloud(118, .010, 9., .66, img))
    # the ground crew
    if c[1] < 75:
        for x, z_, s in LOGS: stick(img, Z, c, STUMP, [x, 0, z_], s, 1, .35, .97, .8)
        for x, z_, s, fl, ph in sorted(MACH, key=lambda m: m[1], reverse=True): stick(img, Z, c, DIG[int((.5 - .5 * math.cos(TAU * (t * 3 / DUR + ph))) * 7.99)], [x, 0, z_], s, fl, .16, .97, .3)
        for x, z_, p, fl, ph in sorted(CREW, key=lambda m: m[1], reverse=True): k = (1 - abs(1 - 2 * ((t / q / (1 if p == 0 else .25 if p == 1 else 4) + (0 if p < 2 else ph)) % 1))) ** 1.5; stick(img, Z, c, MEN[p][int(k * 5.99)], [x, 0, z_], 2.45, fl, .14, .93, .3)
        o = np.zeros((H, W, 3), f32); bm = []
        for x, z_, s, fl, ph in MACH:
            a = pj(c, [x + fl * s * .10, s * .80, z_]); 
            if a[2] < 3: continue
            k = c[12] / a[2]; o += (np.exp(-((xx - a[0]) ** 2 + (yy - a[1]) ** 2) / (.42 * k) ** 2) * 3.4 + np.exp(-np.hypot(xx - a[0], yy - a[1]) / (1.5 * k)) * .30)[..., None] * C('fff0cf'); b = pj(c, [x * .25, 15 + 3 * ph, -20]); vx, vy = b[0] - a[0], b[1] - a[1]; l = math.hypot(vx, vy) + 1e-3; u, v = ((xx - a[0]) * vx + (yy - a[1]) * vy) / l, (-(xx - a[0]) * vy + (yy - a[1]) * vx) / l; o += (np.exp(-(v / (np.maximum(u, 0) * .13 + .3 * k)) ** 2) * np.exp(-np.maximum(u, 0) / (11 * k)) * ss(0, 1.2 * k, u) * .17)[..., None] * C('ffe9c4')
        img += o.astype(f32) * (1 - ss(40, 75, c[1]))
        ta = (t - SB) % 1.25; tt = np.minimum(ta, SL); li = (ta < SL) * (1 - ta / SL); pos = lambda u: s0 + SV * u[:, None] - np.array([0, 9., 0]) * (u ** 2)[:, None]; o = streaks(c, pos(np.maximum(tt - .045, 0)), pos(tt), np.where(Z > 40, 1e9, Z), .055, np.tile(C('ffb964'), (SN, 1)) * (li * 4.2 * (.4 + .9 * hitv) * saw * (1 - quiet))[:, None]); img += o + B(o, 1.5) * 1.5 + B(o, 9) * 1.2
    # stars coming down
    ta = (t - FB) % DUR; on = ta < FL; v0 = np.where(np.arange(NF) < 760, 1., .55); hp = FX.copy(); hp[:, 1] -= FV * v0 * ta * (1 - np.exp(-ta * 1.5)); tl = hp.copy(); tl[:, 1] += np.minimum(FV * v0 * .11, FV * ta * .5); env = ss(0, .4, ta) * ss(FL, FL - 1.2, ta) * on * (hp[:, 1] > -1)
    if on.any(): o = streaks(c, tl[on], hp[on], Z, .20, (FC * (FM * env * 2.6)[:, None])[on]); img += o + B(o, 2.2) * 1.0 + B(o, 12) * .9
    # her
    gz = pj(c, GIRL + [0, 7, 0]); wind = .62 + .12 * math.sin(TAU * t / 5) + (.55 * math.exp(-wave * .9) * ss(0, .25, wave) if wave > 0 else 0) + .14 * ss(11.3, 12.4, t) * (t < 13.4); sig = ss(11.2, 11.9, t) * ss(13.3, 12.2, t)
    if gz[2] > 3 and -300 < gz[0] < W + 300 and -300 < gz[1] < H + 300:
        k = c[12] / gz[2]; rr = np.hypot(xx - gz[0], yy - gz[1]) / (k * 14); vis = float(np.clip(Z[int(np.clip(gz[1], 0, H - 1)), int(np.clip(gz[0], 0, W - 1))] > gz[2] - 2.5, 0, 1)); img *= (1 - .55 * np.exp(-rr ** 2) * vis * ss(60, 20, gz[2]))[..., None].astype(f32); img += ((np.exp(-(rr / .55) ** 2) * .16 + np.exp(-rr * 1.9) * .30) * gl * vis)[..., None].astype(f32) * C('ffd48c')
        g = girl(t, wind, sig); hgt = CH_ * WID; foot = (OY + GH * .93) / CH_; b4 = img.copy(); g[..., :3] *= .46 + .44 * min(gl, 1.25); stick(img, Z, c, g, GIRL + [0, -.6, 0], hgt, 1, 1., foot, 0, True); df = np.maximum(img - b4, 0); img += B(df, 5) * .22 + B(df, 26) * .45
        ta = t - BB; on = (ta > 0) & (ta < 2.4); mouth = HEAD - [0, 1.0, 0]
        if on.any(): u = ta[on][:, None]; ph = BP[on]; p = mouth + BV[on] * (1 - np.exp(-u * .9)) * 1.5 + np.stack([np.sin(ph + u[:, 0] * 2.2), .5 * np.cos(ph * 2 + u[:, 0] * 1.7) + .9 * u[:, 0], np.cos(ph + u[:, 0] * 2)], 1) * .45 * u; s = np.concatenate([p, np.full((len(p), 1), .035), np.tile(C('ffe9bd'), (len(p), 1)) * (ss(0, .5, u[:, 0]) * ss(2.4, 1., u[:, 0]) * .42 * math.exp(-max(wave, 0) * 1.2))[:, None]], 1).astype(f32); o = np.zeros((H, W, 3), f32); L.lights(W, H, P(c), len(s), P(s), None, F(.8 * 2 * Q), F(3.5 * 2 * Q), P(o)); img += o + B(o, 2) * .8 + B(o, 13) * .5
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
    # speed
    v = (camera(t + .02)[:3] - camera(t - .02)[:3]) / .04; sp_ = abs(v[1]) * .5 / FPS; zx = pj(c, c[:3] + np.array([0, 1000., 0]))
    if sp_ > .25:
        amt = min(.020, sp_ / 130); ac = img.copy()
        for i in range(1, 6): z_ = 1 + amt * i / 5; ac += cv2.warpAffine(img, np.array([[z_, 0, zx[0] * (1 - z_)], [0, z_, zx[1] * (1 - z_)]], f32), (W, H), borderMode=cv2.BORDER_REPLICATE)
        img = ac / 6
    return grade(img, t)
VIG = (1 - .42 * ss(.55, 1.05, np.hypot((xx / Q - 540) / 700, (yy / Q - 900) / 1180)))[..., None].astype(f32)
def grade(im, t):
    im = im.astype(f32); b = np.minimum(np.maximum(im - .7, 0), 4); im = im + B(b, 6) * .18 + B(b, 40) * .20; im = np.maximum(im * VIG - .010, 0) * 1.12; lu = im.mean(2, keepdims=True); im = np.maximum(lu + (im - lu) * 1.24, 0); im = (im * (2.51 * im + .03)) / (im * (2.43 * im + .59) + .14); im = np.power(np.clip(im, 0, 1), 1 / 2.2)
    im = im + np.random.default_rng(int(round(t * FPS)) + 1).normal(0, .011, (H, W, 1)).astype(f32); return (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)
def text(im, t):
    """one line, at the start: it is all anybody needs to know"""
    a = float(ss(.25, .8, t) * ss(3.0, 2.4, t))
    if a <= 0: return im
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype('assets/ReenieBeanie.ttf', int(118 * Q)); m = Image.new('L', (W, H)); d = ImageDraw.Draw(m); [d.text((W / 2, y * Q), s, font=f, fill=255, anchor='mm') for y, s in ((900, 'Every star you see'), (1005, 'is one of her leaves'))]; m = np.asarray(m, f32) / 255; sh = cv2.GaussianBlur(m, (0, 0), 9 * Q) * .9; i = im.astype(f32); i = i * (1 - np.clip(sh * 1.3, 0, .8) * a)[..., None]; m = (m * a)[..., None]; return (i * (1 - m) + np.array([255, 246, 224], f32) * m).astype(np.uint8)
def main():
    if sys.argv[1] == '--render':
        a, b, o = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; tmp = o + '.tmp.mp4'; p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', tmp], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(text(shot(i / FPS), i / FPS).tobytes())
        p.stdin.close()
        if p.wait(): sys.exit('ffmpeg stopped')
        os.replace(tmp, o)
    else: s = [text(shot(float(x)), float(x)) for x in sys.argv[1].split(',')]; n = int(os.environ.get('COLS', 6)); s += [s[0] * 0] * (-len(s) % n); cv2.imwrite(sys.argv[2] if len(sys.argv) > 2 else '/tmp/lt.jpg', np.vstack([np.hstack(s[i:i + n]) for i in range(0, len(s), n)])[..., ::-1], [1, 92])
if __name__ == '__main__': main()
