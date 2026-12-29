"""The people. A pencil and nothing else: every line gone over a few times, drawn again eight times a second.
A figure is a list of (points, width[, 'hard']); points are in its own units (a grown body is 100 tall, feet at 0, up is negative)."""
import numpy as np, math, cv2, cairocffi as cairo
from scipy.interpolate import CubicSpline
from world import W, H, Q, C, B, f32, xx, yy, ss, sprite, TAU
def sketch(paths, seed, k, x, y, n=5, wob=1.0, lean=0., grain=.30, bold=1.):
    """k: pixels per unit; (x, y): where its feet are, in the 1080 x 1920 frame"""
    r = np.random.default_rng(seed); ca, sa = math.cos(lean), math.sin(lean); wb = wob * (1.2 + .15 * k ** .8)
    def fn(c):
        c.scale(Q, Q)
        for pts, w, *hard in paths:
            p = np.array(pts, float) * k; p = np.stack([x + p[:, 0] * ca - p[:, 1] * sa, y + p[:, 0] * sa + p[:, 1] * ca], 1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1) + 1e-6)]; m = int(np.clip(s[-1] / 7, 6, 160)); u = np.linspace(0, s[-1], m); p = CubicSpline(s, p)(u) if len(p) > 2 and not hard else np.stack([np.interp(u, s, p[:, i]) for i in (0, 1)], 1); t = u / s[-1]; w = max(w * k, 1.5) * bold
            for _ in range(n + 3):
                kn = max(5, int(s[-1] / 90)); o = np.stack([np.interp(t, np.linspace(0, 1, kn), r.normal(0, wb, kn)) for _ in (0, 1)], 1); q = p + o; pr = np.interp(t, np.linspace(0, 1, 7), r.uniform(.40, 1, 7)); c.set_line_cap(cairo.LINE_CAP_ROUND)
                for i in range(m - 1): c.set_source_rgba(1, 1, 1, .72 * pr[i]); c.set_line_width(w * (.22 + .42 * pr[i])); c.move_to(*q[i]); c.line_to(*q[i + 1]); c.stroke()
    a = sprite(W, H, fn)[..., 3]; h, w_ = int(H / Q / 1.5), int(W / Q / 1.5); g = np.random.default_rng(seed + 9).normal(0, 1, (h, w_)).astype(f32); g = cv2.resize(cv2.GaussianBlur(g, (0, 0), .7), (W, H), interpolation=cv2.INTER_CUBIC); return np.clip(a * (1 - grain * .6 + grain * 1.7 * g), 0, 1)
def light(img, a, gl, x, y, r, col='fff3d4', shade=.55):
    """drawn with light: the air behind her darkens a little so that the line can shine"""
    d = np.hypot(xx / Q - x, yy / Q - y) / r; k = a[..., None] * C(col); img = img * (1 - shade * np.exp(-d * d))[..., None].astype(f32) + (np.exp(-(d / .8) ** 2) * .07 * gl)[..., None].astype(f32) * C('ffd48c'); return img * (1 - a[..., None] * .9) + (k * 1.35 + B(k, 3) * .35 + B(k, 14) * .8 + B(k, 50) * 1.3) * gl
def coal(img, a, x, y, r, warm=.16):
    """drawn with soot: he stands against a glow, or he would not be there at all"""
    d = np.hypot((xx / Q - x) / 1.1, yy / Q - y) / r; a = np.clip(a * 1.9, 0, 1); return (img + (np.exp(-d * d) * warm)[..., None].astype(f32) * C('ffc890')) * (1 - a[..., None] * .992) + a[..., None] * C('140806') * .02
def ov(x, y, rx, ry, a0=-1.7, turn=6.7, n=18, tilt=0.): return [(x + rx * math.cos(a0 + i / n * turn) * math.cos(tilt) - ry * math.sin(a0 + i / n * turn) * math.sin(tilt), y + rx * math.cos(a0 + i / n * turn) * math.sin(tilt) + ry * math.sin(a0 + i / n * turn) * math.cos(tilt)) for i in range(n + 1)]
def strands(hx, hy, r, T, n=11, long=46, drift=-1., lift=0., a0=-2.6, a1=.4, wd=.55):
    """her hair is never still"""
    o = []
    for j in range(n):
        f = j / (n - 1); a = a0 + (a1 - a0) * f; x, y = hx + r * math.cos(a), hy + r * math.sin(a); L = long * (.75 + .4 * math.sin(j * 2.1 + 1)); p = [(x, y)]
        for m in range(1, 6): v = m / 5; p.append((x + drift * L * v ** 1.4 * (.55 + .45 * math.sin(j * 1.3)) + 2.6 * v * math.sin(T * 1.9 + j * .8 + v * 4.2), y + L * v * (1 - lift) * .95 - L * v * lift * .9 + 1.6 * v * math.sin(T * 1.5 + j + v * 3)))
        o.append((p, wd))
    return o
def girl_behind(T, wn, hand):
    """her back to us, her ear and her palm against the tree. hand: where the bark is, in her units"""
    b = .5 * math.sin(T * 1.7); t = wn * 1.2 * math.sin(T * 60); hx, hy = 10 + t - 2 * wn, -84 + b + 1.5 * wn; f = [(ov(hx, hy, 8.6, 9.8, tilt=.22), 1.), ([(hx - 2.5, hy + 9), (4 + t * .5, -70 + b), (0, -56), (-1, -44)], 1.), ([(-6, -67 + b), (3, -70.5 + b), (11, -66 + b)], .9)]
    f += [([(11, -66 + b), (17, -60 + b), (hand[0] - 6, hand[1] + 5), (hand[0], hand[1])], .95)] + [([(hand[0] - .5, hand[1] + .5), (hand[0] + 1.2 + .3 * i, hand[1] - 5 + 2.6 * i)], .6) for i in range(4)]
    f += [([(-6, -67 + b), (-12, -56), (-7, -46), (2 - wn * 3, -52 - wn * 3)], .95)]
    f += [([(-6, -66 + b), (-7, -52), (-13, -34), (-20 + math.sin(T * 1.4) * 1.5, -15)], .8), ([(9, -65 + b), (7, -50), (12, -33), (16 + math.sin(T * 1.4 + 1) * 1.2, -14)], .8), ([(-20 + math.sin(T * 1.4) * 1.5, -15), (-10, -11), (-2, -16), (6, -11), (16 + math.sin(T * 1.4 + 1) * 1.2, -14)], .7), ([(-1, -44), (-5, -28), (-6, -15)], .4), ([(3, -46), (6, -30), (5, -14)], .4), ([(-6, -13), (-6.5, 0), (-9, 1)], .9), ([(5, -13), (5.5, 0), (3, 1)], .9)]
    return f + strands(hx, hy, 9, T, 15, 44, -.62, .02 + .05 * wn, -3.0, .9, .5)
def girl_front(T, up, sad, sigh, wn, hand, lid=0.):
    """to the hips. up: 0 looks down, 1 looks at the sky"""
    b = .45 * math.sin(T * 1.6) - 1.5 * sigh; t = wn * .8 * math.sin(T * 63); hx, hy = 1.5 + t + 2.5 * (1 - up), -84 + b + 2 * (1 - up); tl = .20 * (1 - up) - .16 * up; e = -4.6 * up + 2.4 * (1 - up); ca, sa = math.cos(tl), math.sin(tl)
    def h(x, y): return (hx + x * ca - y * sa, hy + x * sa + y * ca)
    f = [(ov(hx, hy, 8.4, 10.2, tilt=tl), .62), ([h(-2.2, 10), (-3.2, -69 + b)], .5), ([h(2.2, 10), (3.4, -69 + b)], .5), ([(-10, -65 + b), (-4, -69 + b), (0, -69.5 + b), (5, -69 + b), (11, -66 + b)], .62)]
    f += [([(11, -66 + b), (17, -57 + b), (hand[0] - 5, hand[1] + 6), hand], .62)] + [([(hand[0] - .4, hand[1] + .4), (hand[0] + 1.6, hand[1] - 5 + 2.4 * i)], .42) for i in range(4)]
    f += [([(-10, -65 + b), (-14, -54), (-13.5, -43), (-16.5, -34 + .5 * b)], .62), ([(-16.5, -34 + .5 * b), (-18, -31)], .42), ([(-16.3, -34 + .5 * b), (-15.6, -30.5)], .42), ([(-9, -64 + b), (-9, -50), (-13, -36), (-20, -18)], .48), ([(9, -64 + b), (8, -50), (13, -34), (19, -18)], .48), ([(-6, -67 + b), (0, -60 + b), (6, -67 + b)], .40), ([(-2, -44), (-4, -32), (-5, -18)], .28), ([(4, -45), (6, -32), (8, -18)], .28)]
    op = float(np.clip(1 - lid - .45 * (1 - up), .0, 1))
    for s in (-1, 1):
        x = 3.5 * s + .6; y = -.2 + e * .55; f += [([h(x - 1.7, y + .25 * (1 - op) + (.5 if s < 0 else -.1)), h(x, y - .9 * op + .5 * (1 - op)), h(x + 1.7, y + .25 * (1 - op) + (.5 if s > 0 else -.1))], .34)]
        if op > .2: f += [(ov(*h(x, y + .35 - .45 * up), .62, .85 * op, n=8), .36), ([h(x - 1.2, y + 1.3 * op), h(x + 1.2, y + 1.3 * op)], .16)]
        f += [([h(x - 2.0 * s, y - 3.5 - 1.0 * sad), h(x, y - 3.5), h(x + 2.0 * s, y - 2.6 + .3 * sad)], .30)]
        tr = (T * .33 + .3 * s) % 1.; f += [([h(x + .3, y + 1.6 + 6 * tr), h(x + .5 * s, y + 2.9 + 6 * tr)], .34)] if sad > .7 and tr < .9 else []
    m = 5.0 + e * .55; f += [([h(-.3, 1.6 + e * .5), h(.9, 2.6 + e * .5), h(.2, 2.9 + e * .5)], .22)]
    f += [(ov(*h(.5, m + .3), 1.0 + .3 * sigh, .5 + 1.0 * sigh, n=9), .26)] if sigh > .15 else [([h(-1.4, m + .55 * sad), h(.4, m - .1), h(2.2, m + .55 * sad)], .30)]
    return f + strands(hx, hy, 9.2, T, 10, 42, -.80, .05, -3.7, -2.5, .34) + strands(hx, hy, 9.4, T + 2, 5, 32, .06, .05, -.55, .25, .34) + [([h(-.5, -10.4), h(-5 - i * .9, -8.2 + i * .5), h(-8.3 - i * .5, -2 + i * 1.6)], .30) for i in range(4)] + [([h(-.5, -10.4), h(4.6 + i, -8.4 + i * .5), h(8.2 + i * .4, -2.5 + i * 1.5)], .30) for i in range(4)]
def girl_open(T, u):
    """arms wide, everything leaving her"""
    b = math.sin(T * 5) * .5; return [(ov(0, -88 + b, 8.6, 9.6), 1.4), ([(0, -78), (-1, -62), (0, -44)], 1.4), ([(0, -72), (-18, -80 - 4 * u), (-36, -96 - 6 * u)], 1.3), ([(0, -72), (18, -81 - 4 * u), (37, -97 - 6 * u)], 1.3), ([(-3, -68), (-7, -46), (-20, -14)], 1.1), ([(3, -68), (7, -46), (19, -14)], 1.1), ([(-20, -14), (-7, -9), (6, -14), (19, -14)], 1.), ([(-5, -12), (-6, 0)], 1.3), ([(5, -12), (6, 0)], 1.3)] + strands(0, -88, 9, T * 2.4, 11, 52, -.35, .92, -3.0, .0, .8)
def girl_fall(T):
    """on her back in the air, nothing held on to any more"""
    w = math.sin(T * 3); return [(ov(-40, -4 + w, 8.6, 9.4), 1.3), ([(-32, 0), (-16, 8), (2, 8), (12, 2)], 1.3), ([(-26, 3), (-32, -14), (-28 + w * 2, -34)], 1.2), ([(-22, 5), (-14, -12), (-16 - w * 2, -32)], 1.2), ([(12, 2), (26, -8), (36, -26 + w)], 1.2), ([(12, 2), (30, -1), (46, -14 - w)], 1.2), ([(-20, 6), (0, 15), (18, 10), (30, -12)], .9), ([(-14, 4), (6, -2), (24, -20)], .8)] + strands(-42, -4, 9, T * 2, 9, 40, .12, .95, -3.2, -.6, .7)
def man(T, heave, run=0.):
    """he looks at his work, and at nothing else. The saw is bigger than he is"""
    h = heave; j = math.sin(T * 97) * .5; x0, y0 = 3 + 4 * h, -100 + 3 * h; f = [(ov(x0 + 5, y0 + 2, 10.5, 11.5, tilt=.25), 3.0), ([(x0 + 2, y0 + 13), (-2 + 2 * h, -66), (-12, -42)], 3.4), ([(-12, -42), (-22, -20), (-34, 0), (-26, 0)], 3.4), ([(-12, -42), (8 + 2 * h, -26), (9, 0), (18, 0)], 3.4)]
    sx, sy = 26 + 6 * h, -58 + 2 * h + j * .4; f += [([(1 + 2 * h, -80), (12, -58), (sx + 2, sy + 1)], 2.9), ([(1 + 2 * h, -80), (18, -74), (sx + 12, sy - 14)], 2.9)]
    f += [([(x0 - 7, y0 - 5), (x0 - 5, y0 - 15), (x0 + 6, y0 - 20), (x0 + 17, y0 - 12), (x0 + 18, y0 - 1)], 3.0), ([(x0 - 10, y0 - 6), (x0 + 5, y0 - 4), (x0 + 25, y0 + 2)], 3.0)]
    return f + saw(sx, sy, 1., T)
def saw(x, y, s, T, n=15, wd=2.6):
    P = lambda *p: [(x + a * s, y + b * s) for a, b in p]; ph = (T * 23) % 1; f = [(P((0, -11), (31, -12), (33, 11), (0, 12), (0, -11)), wd * 1.15, 'h'), (P((3, -12), (12, -25), (25, -23), (28, -12)), wd, 'h'), (P((4, 3), (28, 2)), wd * .6, 'h'), (P((8, -5), (24, -6)), wd * .6, 'h'), (P((33, -6), (118, -7), (124, -1), (118, 6), (33, 7)), wd * 1.05, 'h')]
    return f + [(P((37 + (i + ph) * 5.6, -7), (39.5 + (i + ph) * 5.6, -11.5), (42 + (i + ph) * 5.6, -7)), wd * .62, 'h') for i in range(n - 1)] + [(P((41 + (i - ph) * 5.6, 7), (38.5 + (i - ph) * 5.6, 11), (36 + (i - ph) * 5.6, 7)), wd * .62, 'h') for i in range(1, n)]
def man_looks(T, up, palm):
    """close, from the side: head down over his open hand; then, once, up"""
    a = .62 * (1 - up) - .62 * up; nx, ny = 0., -62.; ca, sa = math.cos(a), math.sin(a)
    def h(x, y): return (nx + x * ca - y * sa, ny + x * sa + y * ca)
    return [([h(16 * math.cos(-1.7 + i / 18 * 6.6) + 4, -18 + 17 * math.sin(-1.7 + i / 18 * 6.6)) for i in range(19)], .95), ([(nx, ny), (-7, -40), (-12, 0)], 1.1), ([(-12, -52), (0, -55), (7, -50)], .8), ([(4, -48), (13, -26), (30, -20), (palm[0] - 9, palm[1] + 5)], 1.05), ([(palm[0] - 9, palm[1] + 5), (palm[0] - 3, palm[1] + 7), (palm[0] + 6, palm[1] + 4), (palm[0] + 12, palm[1] - 1)], .9), ([(palm[0] - 6, palm[1] + 4), (palm[0] - 5, palm[1] - 3)], .7), ([h(-14, -24), h(-13, -37), h(2, -43), h(17, -37), h(21, -25)], 1.), ([h(-17, -25), h(4, -26), h(34, -23)], 1.), ([h(13.4, -18.6), h(13.7, -15.6)], 1.25), ([h(19, -14), h(23, -11), h(19, -9.5)], .6), ([h(13, -5), h(17, -5.2 + 1.4 * (1 - up))], .7)]
