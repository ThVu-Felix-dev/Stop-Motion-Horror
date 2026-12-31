"""The road they walk along, cut in ink: meadow and village, river and bridge, a street, a city, mountains, fog. Three long strips at three distances."""
import numpy as np, math, cv2, os, cairocffi as cairo
from clay import Q, W, H, f32
FR = 2000. * Q; TAU = 2 * math.pi
class Strip:
    def __init__(s, d, s0, s1, up, seed):
        s.d, s.s0, s.s1 = d, s0, s1; s.k = FR / d; s.w, s.h = int((s1 - s0) * s.k), int(up * s.k); s.base = int(s.h * .97); s.sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, s.w, s.h); s.c = cairo.Context(s.sf); s.c.set_line_cap(cairo.LINE_CAP_ROUND); s.r = np.random.default_rng(seed); s.u = Q * 1.0
    def X(s, z): return (s.s1 - z) * s.k                                       # we look at the road from the side: what lies ahead is on the left
    def Y(s, y): return s.base - y * s.k
    def pts(s, p): return [(s.X(a), s.Y(b)) for a, b in p]
    def path(s, p, close=True): [(s.c.move_to if i == 0 else s.c.line_to)(*q) for i, q in enumerate(p)]; s.c.close_path() if close else 0
    def fill(s, p, g, a=1.): s.path(p); s.c.set_source_rgba(g, g, g, a); s.c.fill()
    def line(s, p, w=1.6, g=0., jit=1.):
        n = max(2, int(sum(math.hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1]) for i in range(len(p) - 1)) / (14 * s.u))); q = np.array(p, float); t = np.linspace(0, len(q) - 1, max(n, len(q))); x = np.interp(t, np.arange(len(q)), q[:, 0]) + s.r.normal(0, .5 * jit * s.u, len(t)); y = np.interp(t, np.arange(len(q)), q[:, 1]) + s.r.normal(0, .5 * jit * s.u, len(t)); s.c.set_source_rgb(g, g, g); s.c.set_line_width(w * s.u); s.path(list(zip(x, y)), False); s.c.stroke()
    def hatch(s, p, ang, gap, w=1.3, broken=.15, g=0.):
        x0, y0, x1, y1 = min(a for a, _ in p), min(b for _, b in p), max(a for a, _ in p), max(b for _, b in p); s.c.save(); s.path(p); s.c.clip(); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; R = math.hypot(x1 - x0, y1 - y0) / 2; ca, sa = math.cos(ang), math.sin(ang); t = -R; s.c.set_source_rgb(g, g, g)
        while t < R:
            a, b = -R * s.r.uniform(.8, 1), R * s.r.uniform(.8, 1); s.c.set_line_width(w * s.u * s.r.uniform(.6, 1.4)); m = s.r.uniform(-.4, .4) * R if s.r.random() < broken else None
            for u0, u1 in ([(a, b)] if m is None else [(a, m), (m + 9 * s.u, b)]): s.c.move_to(cx + u0 * ca - t * sa, cy + u0 * sa + t * ca); s.c.curve_to(cx + u0 / 3 * ca - (t + s.r.normal(0, .8) * s.u) * sa, cy + u0 / 3 * sa + (t + s.r.normal(0, .8) * s.u) * ca, cx + u1 / 3 * ca - t * sa, cy + u1 / 3 * sa + t * ca, cx + u1 * ca - t * sa, cy + u1 * sa + t * ca); s.c.stroke()
            t += gap * s.u * s.r.uniform(.75, 1.25)
        s.c.restore()
    def box(s, z, w, h, g, y=0., hv=5., shade=.45):
        p = s.pts([(z - w / 2, y), (z - w / 2, y + h), (z + w / 2, y + h), (z + w / 2, y)]); s.fill(p, g); s.hatch(p, math.pi / 2, hv); q = s.pts([(z - w / 2, y), (z - w / 2, y + h), (z - w / 2 + w * shade, y + h), (z - w / 2 + w * shade, y)]); s.hatch(q, math.pi / 2 + .5, hv * .7, 1.6); s.line(p + p[:1], 2.4); return p
    def house(s, z, w, h, lit=False):
        s.box(z, w, h, .62); o = w * .12; t = h + w * s.r.uniform(.6, .95); rf = s.pts([(z - w / 2 - o, h * .96), (z + s.r.normal(0, w * .06), t), (z + w / 2 + o, h * .96)]); s.fill(rf, .30); s.hatch(rf, 1.1, 4, 2.); s.hatch(rf, -1.1, 6, 1.4); s.line(rf + rf[:1], 3)
        for q in (-.24, .24): s.win(z + q * w, h * .52, w * .16, h * .26)
        d = s.pts([(z - w * .07, 0), (z - w * .07, h * .42), (z + w * .07, h * .42), (z + w * .07, 0)]); s.fill(d, .06); s.box(z + w * .28, w * .11, w * .5, .4, y=h + w * .16)
    def win(s, z, y, w, h): p = s.pts([(z - w / 2, y), (z - w / 2, y + h), (z + w / 2, y + h), (z + w / 2, y)]); s.fill(p, .03); s.line(p + p[:1], 1.6, .75); s.line(s.pts([(z, y), (z, y + h)]), 1.2, .7); s.line(s.pts([(z - w / 2, y + h * .55), (z + w / 2, y + h * .55)]), 1.2, .7)
    def tower(s, z, w, h):
        g = s.r.uniform(.34, .56); s.box(z, w, h, g, hv=4.5, shade=.55); n, m = max(2, int(w / .55)), max(3, int(h / .8))
        for i in range(n):
            for j in range(m):
                if s.r.random() < .16: continue
                a, b = z - w / 2 + (i + .5) * w / n, (j + .35) * h / m; p = s.pts([(a - w / n * .27, b), (a - w / n * .27, b + h / m * .5), (a + w / n * .27, b + h / m * .5), (a + w / n * .27, b)]); s.fill(p, .02 if s.r.random() < .93 else .9)
        k = s.r.integers(0, 4)
        if k == 0: r = s.pts([(z - w / 2, h), (z, h + w * 1.7), (z + w / 2, h)]); s.fill(r, .12); s.hatch(r, 1.3, 4, 1.4, g=.5); s.line(r, 2.5); s.line(s.pts([(z, h + w * 1.7), (z, h + w * 2.5)]), 2.5)
        if k == 1: s.box(z, w * .6, h * .16, g, y=h); s.box(z, w * .3, h * .13, g, y=h * 1.16); s.line(s.pts([(z, h * 1.29), (z, h * 1.5)]), 3)
        if k == 2: [s.line(s.pts([(z + q * w, h), (z + q * w, h + s.r.uniform(.5, 2.4))]), 2.2) for q in (-.3, -.1, .2, .34)]
    def pole(s, z, h):
        s.line(s.pts([(z, 0), (z + s.r.normal(0, .06), h)]), 7, .05, .5); [s.line(s.pts([(z - a, h * y), (z + a, h * y)]), 4, .05) for y, a in ((.95, .55), (.86, .42))]; return [(z - .5, h * .96), (z + .5, h * .96), (z - .38, h * .87), (z + .38, h * .87)]
    def wires(s, A_, B_):
        for a, b in zip(A_, B_): t = np.linspace(0, 1, 16); s.line(s.pts([(a[0] * (1 - u) + b[0] * u, a[1] * (1 - u) + b[1] * u - .55 * 4 * u * (1 - u)) for u in t]), 1.8, .05, .3)
    def tree(s, z, h, leaf=0., lean=0., w0=None):
        def br(x, y, a, l, w, n):
            if n == 0 or w < .5: tips.append((x, y)); return
            m = 4; P = [(x, y)]
            for i in range(m): a2 = a + s.r.normal(0, .16); x += math.cos(a2) * l / m; y += math.sin(a2) * l / m; P.append((x, y))
            s.line(s.pts(P), w, .03, 1.4)
            for q in (-1, 1): br(x, y, a + q * s.r.uniform(.25, .75), l * s.r.uniform(.62, .82), w * .62, n - 1)
            if s.r.random() < .4: br(x, y, a + s.r.normal(0, .2), l * .8, w * .66, n - 1)
        tips = []; br(z, 0, math.pi / 2 + lean, h * .32, w0 or h * 3.6, 7)
        if leaf:
            for x, y in tips:
                for _ in range(int(5 * leaf)): a, b = x + s.r.normal(0, h * .045), y + s.r.normal(0, h * .035); q = s.pts([(a, b)])[0]; r = s.r.uniform(2.5, 6) * s.u; t0 = s.r.uniform(0, 6); s.c.set_source_rgb(*[s.r.choice([.05, .05, .75])] * 3); s.c.set_line_width(1.5 * s.u); s.c.arc(q[0], q[1], r, t0, t0 + 2.6); s.c.stroke()
    def ridge(s, a, b, h, g, rough=.55, peaks=None):
        n = 1 + 2 ** 9; y = np.zeros(n); st = n - 1; amp = 1.; y[0], y[-1] = s.r.uniform(.3, .6, 2)
        while st > 1:
            for i in range(st // 2, n, st): y[i] = (y[i - st // 2] + y[min(n - 1, i + st // 2)]) / 2 + s.r.normal(0, .33) * amp
            st //= 2; amp *= rough
        z = np.linspace(a, b, n); y = np.maximum(.06, y) * h * np.array([peaks(v) if peaks else 1. for v in z]); top = list(zip(z, y)); p = s.pts([(a, 0)] + top + [(b, 0)]); s.fill(p, g); s.c.save(); s.path(p); s.c.clip()
        for i in range(0, n, 1):                                               # every stroke falls down the slope it belongs to
            sl = y[min(n - 1, i + 4)] - y[max(0, i - 4)]; dark = sl > 0
            for _ in range(3 if dark else 1): l = s.r.uniform(.15, .75) * y[i] * (1 if dark else .55); x0 = z[i] + s.r.normal(0, (b - a) / n); d = (.42 if dark else -.42) * l; s.line(s.pts([(x0, y[i] * .985), (x0 - d * .5, y[i] - l * .5 + s.r.normal(0, .02) * h), (x0 - d * .8, y[i] - l)]), 2.0 if dark else 1.1, .04, .8)
        s.c.restore(); s.line(s.pts(top), 2.6)
    def grass(s, a, b, h, n):
        for _ in range(n): z = s.r.uniform(a, b); l = h * s.r.uniform(.4, 1.2); d = s.r.normal(-.12, .22) * l; s.line(s.pts([(z, -.02), (z + d * .3, l * .6), (z + d, l)]), s.r.uniform(1., 2.6), s.r.choice([.03, .03, .8]), .3)
    def bridge(s, a, b, h):
        n = 4; w = (b - a) / n; p = s.pts([(a - 1, 0), (a - 1, h * .75)] + [(a + (b - a) * u, h * (.75 + .35 * math.sin(math.pi * u))) for u in np.linspace(0, 1, 30)] + [(b + 1, h * .75), (b + 1, 0)]); s.fill(p, .58)
        for y in np.arange(.1, h * 1.2, .22): s.c.save(); s.path(p); s.c.clip(); s.line(s.pts([(a - 1, y), (b + 1, y)]), 1.3); [s.line(s.pts([(z, y), (z, y + .22)]), 1.2) for z in np.arange(a - 1 + (int(y / .22) % 2) * .25, b + 1, .5)]; s.c.restore()
        for i in range(n): c_ = a + (i + .5) * w; q = s.pts([(c_ - w * .38, -.1)] + [(c_ - w * .38 * math.cos(t), h * .62 * math.sin(t) + .05) for t in np.linspace(0, math.pi, 20)] + [(c_ + w * .38, -.1)]); s.fill(q, .04); s.line(q, 3); s.hatch(q, 0, 9, 1.2, g=.5)
        s.line(p, 3)
    def image(s): s.sf.flush(); a = np.frombuffer(s.sf.get_data(), np.uint8).reshape(s.h, s.sf.get_stride() // 4, 4)[:, :s.w]; return a[..., [0, 3]].copy()
def make(zone):
    """zone(d): where the seven parts of the road begin, for things d away"""
    f = f'build/land_{W}.npz'
    if os.path.exists(f): z = np.load(f); return [(z['a%d' % i], *z['m%d' % i]) for i in range(3)]
    os.makedirs('build', exist_ok=True); out = []
    # far away: mountains behind everything, and the skyline
    d = 95.; z = zone(d); S = Strip(d, z[0] - 40, z[-1] + 60, 46, 1); a, b = S.s0, S.s1; hi = lambda v: .34 + 1.0 * np.exp(-((v - (z[4] + z[5]) / 2 - 4) / 17) ** 2); S.ridge(a, b, 26, .60, peaks=hi); S.ridge(a, b, 15, .50, peaks=lambda v: .4 + .8 * np.exp(-((v - z[5]) / 20) ** 2))
    out.append(S)
    # the middle distance
    d = 30.; z = zone(d); S = Strip(d, z[0] - 14, z[-1] + 24, 21, 2); S.ridge(S.s0, z[2], 2.6, .60, rough=.45); S.ridge(z[4] - 2, S.s1, 9, .46, peaks=lambda v: .25 + .9 * float(np.clip((v - z[4]) / 6, 0, 1)))
    for x in np.arange(z[0] - 12, z[1] - 1, 3.4): S.house(x + S.r.normal(0, .5), S.r.uniform(1.8, 2.8), S.r.uniform(1.3, 1.9)); S.tree(x + 1.7, S.r.uniform(2.4, 4.4), 1.)
    S.bridge(z[1] + .6, z[2] - 1.5, 2.8); [S.tree(x, S.r.uniform(3, 5), .8) for x in (z[1], z[2] - .6)]
    for x in np.arange(z[2] - .5, z[3] + 1, 2.5): S.house(x + S.r.normal(0, .2), S.r.uniform(2.3, 2.8), S.r.uniform(2.6, 4.4))
    for x in np.arange(z[3] - .5, z[4] + 1.5, 2.2): S.tower(x + S.r.normal(0, .3), S.r.uniform(1.8, 3.0), S.r.uniform(6, 14.5))
    for x in np.arange(z[4] + 2, S.s1, 2.7): S.tree(x + S.r.normal(0, .6), S.r.uniform(3, 7), 0, S.r.normal(0, .12))
    S.grass(S.s0, z[1] - .5, .35, 900); out.append(S)
    # just behind them
    d = 18.; z = zone(d); S = Strip(d, z[0] - 9, z[-1] + 15, 9, 3); S.grass(S.s0, z[1], .5, 1500); S.grass(z[1], z[2], .4, 260); S.grass(z[4], S.s1, .35, 500)
    for x in np.arange(z[0] - 8, z[1], .8): S.line(S.pts([(x, 0), (x + S.r.normal(0, .05), .95)]), 5, .08); S.line(S.pts([(x, .7), (x + .8, .7)]), 3, .08); S.line(S.pts([(x, .4), (x + .8, .42)]), 3, .08)
    p = None
    for x in np.arange(z[2] - 1, z[4] + 1, 4.6): q = S.pole(x, 7.2); S.wires(p, q) if p else 0; p = q
    for x in np.arange(z[4] + 3, S.s1, 6.5): S.tree(x, S.r.uniform(4, 6.5), 0, S.r.normal(0, .15), 22)
    out.append(S); r = [(s.image(), s.d, s.s1, s.base) for s in out]; np.savez(f, **{'a%d' % i: v[0] for i, v in enumerate(r)}, **{'m%d' % i: np.array(v[1:]) for i, v in enumerate(r)}); return r
