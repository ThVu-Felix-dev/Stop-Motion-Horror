"""The swarm: black shapes only, but every one of them is a machine at work, and time runs many times too fast.
draw(cam, T, w, rise, look) returns how black each pixel is. w: the clock of the work (stops when they stop); rise: 0 to 1, how much of it has come out of the dust; look: heads up."""
import numpy as np, math, cairocffi as cairo
from world import W, H, Q, TAU, ss, pj, f32, wall
OFF = 66.                                                                      # the roots reach this much farther than the lanes were drawn for
WA = np.array([[max(wall(a + d, y) for d in (-6, 0, 6)) + 1.5 for y in range(8, 64, 4)] for a in range(-64, 65, 8)])
S = 1.45                                                                       # how big the vehicles are, against people
def E(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def poly(c, *p): c.move_to(*p[0]); [c.line_to(*a) for a in p[1:]]; c.close_path(); c.fill()
def hole(c, *p): c.save(); c.set_operator(cairo.OPERATOR_DEST_OUT); poly(c, *p); c.restore()
def line(c, w, *p): c.set_line_width(w); c.move_to(*p[0]); [c.line_to(*a) for a in p[1:]]; c.stroke()
def disc(c, x, y, r): c.arc(x, y, r, 0, TAU); c.fill()
def wheel(c, x, r, a):
    disc(c, x, r, r); c.save(); c.set_operator(cairo.OPERATOR_DEST_OUT); [disc(c, x + math.cos(a + i * TAU / 5) * r * .50, r + math.sin(a + i * TAU / 5) * r * .50, r * .15) for i in range(5)]; c.restore()
def cab(c, x, h=2.9, d=1.):
    """a truck's cab, facing +x; the glass is cut out, so the light behind shows through"""
    poly(c, (x, .7), (x + 1.95, .7), (x + 2.0, 1.55), (x + 1.65, 1.7), (x + 1.35, h), (x + .1, h), (x, h - .1)); hole(c, (x + .62, 1.72), (x + 1.46, 1.72), (x + 1.22, h - .22), (x + .62, h - .22)); hole(c, (x + .22, 1.75), (x + .5, 1.75), (x + .5, h - .22), (x + .22, h - .22)); line(c, .09, (x + 1.55, 1.75), (x + 1.9, 2.05)); line(c, .13, (x - .12, 1), (x - .12, h + .45))
def dumper(c, w, roll, tip=0.):
    line(c, .34, (-3.6, .95), (2.2, .95)); [wheel(c, x, .56, -roll) for x in (-2.9, -1.65, 2.6)]; cab(c, 1.45); c.save(); c.translate(-3.7, 1.15); c.rotate(tip); poly(c, (0, 0), (4.85, 0), (5.1, 1.75), (5.75, 2.0), (5.7, 2.12), (4.9, 1.95), (0, 1.55), (-.35, 1.3)); [hole(c, (x, .2), (x + .10, .2), (x + .10, 1.35), (x, 1.35)) for x in (.9, 1.9, 2.9, 3.9)]
    if tip < .3: c.move_to(.2, 1.5); [c.line_to(.2 + i * .47, 1.6 + .75 * math.sin(math.pi * i / 10) + .13 * math.sin(i * 2.3)) for i in range(11)]; c.fill()
    c.restore()
    if tip > .1: line(c, .15, (-.6, 1.0), (-3.7 + 3.1 * math.cos(tip), 1.15 + 3.1 * math.sin(tip)))
def mixer(c, w, roll):
    line(c, .34, (-3.6, .95), (2.2, .95)); [wheel(c, x, .56, -roll) for x in (-2.9, -1.65, 2.6)]; cab(c, 1.5); c.save(); c.translate(-1.25, 2.35); c.rotate(-.21 + math.pi)
    p = [(-2.35, .5), (-1.6, 1.18), (-.2, 1.34), (1.1, 1.0), (2.15, .52)]; c.move_to(*p[0]); c.curve_to(-1.9, 1.05, -1.2, 1.36, -.2, 1.34); c.curve_to(.7, 1.3, 1.4, .85, 2.3, .46); c.line_to(2.3, -.46); c.curve_to(1.4, -.85, .7, -1.3, -.2, -1.34); c.curve_to(-1.2, -1.36, -1.9, -1.05, -2.35, -.5); c.close_path(); c.fill_preserve(); c.clip(); c.set_operator(cairo.OPERATOR_DEST_OUT)
    for i in range(-4, 5): x = (i + (w * 2.4) % 1) * 1.0; c.set_line_width(.17); c.move_to(x - .5, -1.5); c.curve_to(x + .1, -.6, x + .1, .6, x + .5, 1.5); c.stroke()
    c.restore(); line(c, .16, (-3.5, 3.1), (-4.05, 2.0)); poly(c, (-3.95, 3.35), (-3.15, 3.35), (-3.35, 2.75), (-3.75, 2.75)); line(c, .14, (-3.2, 1), (-3.2, 2.6))
def logger(c, w, roll):
    line(c, .28, (-5.0, .95), (2.2, .95)); [wheel(c, x, .54, -roll) for x in (-4.3, -3.1, .3, 2.6)]; cab(c, 1.5); [line(c, .13, (x, .9), (x, 3.0)) for x in (-4.8, -2.4, .9)]
    for r_, n, y in ((0, 1, 1.45), (1, 1, 2.05), (2, 1, 2.62)): poly(c, (-5.3 + r_ * .2, y - .27), (1.1, y - .27), (1.15, y + .27), (-5.4 + r_ * .2, y + .27)); disc(c, -5.3 + r_ * .2, y, .29); hole(c, (-5.0, y + .29), (1.05, y + .29), (1.05, y + .33), (-5.0, y + .33))
def tracks(c, l, h, roll):
    c.set_line_width(h); c.move_to(-l, h / 2); c.line_to(l, h / 2); c.stroke(); c.save(); c.set_operator(cairo.OPERATOR_DEST_OUT); n = 5; [disc(c, -l + i * 2 * l / (n - 1), h / 2, h * .19) for i in range(n)]; c.restore()
    for i in range(12): x = -l + ((i + roll * 1.3) % 12) / 12 * 2 * l; poly(c, (x - .06, h), (x + .08, h), (x + .08, h + .09), (x - .06, h + .09)); poly(c, (x - .06, 0), (x + .08, 0), (x + .08, -.07), (x - .06, -.07))
def dozer(c, w, roll):
    tracks(c, 1.6, 1.0, roll); poly(c, (-1.9, 1.0), (1.9, 1.0), (1.95, 1.75), (.35, 1.95), (.2, 3.2), (-1.45, 3.2), (-1.6, 1.9), (-1.95, 1.8)); hole(c, (-1.25, 2.05), (-.05, 2.05), (-.1, 3.0), (-1.2, 3.0)); poly(c, (-1.65, 3.18), (.4, 3.18), (.4, 3.34), (-1.65, 3.34)); line(c, .15, (1.0, 1.8), (1.0, 2.9)); b = .22 * math.sin(w * 9); line(c, .22, (.4, .75), (2.7, .8 + b)); c.move_to(2.6, .05 + b); c.curve_to(2.85, .6 + b, 2.75, 1.2 + b, 3.05, 1.75 + b); c.line_to(2.75, 1.75 + b); c.curve_to(2.45, 1.2 + b, 2.45, .5 + b, 2.6, .05 + b); c.fill()
    for i in range(4): a = (w * 2.2 + i / 4) % 1; c.set_source_rgba(0, 0, 0, .34 * (1 - a)); disc(c, 1.0 - 1.4 * a, 3.0 + 2.2 * a, .16 + .5 * a)
    c.set_source_rgba(0, 0, 0, 1); [disc(c, 3.1 + .28 * i, .22, .30 - .03 * i) for i in range(4)]
def tractor(c, w, roll):
    wheel(c, -.9, 1.05, -roll * .6); wheel(c, 1.75, .56, -roll); poly(c, (-1.3, 1.2), (2.3, 1.2), (2.35, 1.95), (.35, 2.1), (.2, 3.25), (-1.35, 3.25)); hole(c, (-1.1, 2.15), (-.05, 2.15), (-.05, 3.05), (-1.1, 3.05)); line(c, .13, (1.5, 2.0), (1.5, 3.05)); line(c, .12, (-1.8, 1.0), (-3.4, .75)); poly(c, (-6.9, .8), (-3.2, .8), (-3.2, .95), (-6.9, .95)); wheel(c, -5.6, .48, -roll)
    for r_ in range(3): poly(c, (-6.8 + .15 * r_, 1.0 + .52 * r_), (-3.3 - .15 * r_, 1.0 + .52 * r_), (-3.3 - .15 * r_, 1.46 + .52 * r_), (-6.8 + .15 * r_, 1.46 + .52 * r_))
def digger(c, w, roll):
    """boom out, bite, swing, drop: once every 0.9 seconds"""
    tracks(c, 1.55, .95, roll); a = (w * 1.1) % 1; sw = math.cos(TAU * a); sw = math.copysign(max(abs(sw), .22), sw); poly(c, (-.7, .95), (.7, .95), (.6, 1.25), (-.6, 1.25)); c.save(); c.scale(sw, 1); poly(c, (-2.1, 1.25), (1.35, 1.25), (1.4, 3.05), (.2, 3.05), (.1, 2.15), (-2.1, 2.05)); hole(c, (.42, 1.95), (1.18, 1.95), (1.2, 2.88), (.42, 2.88))
    d = .5 - .5 * math.cos(TAU * 2 * a); e = (1.0 + 2.55 * math.cos(1.05 - .25 * d), 1.6 + 2.55 * math.sin(1.05 - .25 * d) + .5); f = (e[0] + 2.1 * math.cos(-.55 - .75 * d), e[1] + 2.1 * math.sin(-.55 - .75 * d)); line(c, .42, (.9, 1.6), (e[0] * .55, e[1] * .82), e); line(c, .15, (1.2, 1.4), (e[0] * .62, e[1] * .72)); line(c, .30, (e[0] - .25, e[1] + .15), f); line(c, .13, (e[0] * .6, e[1] * .92), (e[0] + .2, e[1] + .35)); g = -.9 - 1.3 * d; c.translate(*f); c.rotate(g); poly(c, (-.1, .2), (.95, .25), (1.15, -.35), (.75, -.75), (.05, -.6)); [line(c, .08, (1.0, -.05 - .16 * i), (1.3, -.1 - .16 * i)) for i in range(3)]; c.restore()
def person(c, k, look=0., carry=0):
    """k: which moment of a stride or a swing"""
    a = .55 * math.sin(k); line(c, .19, (-.42 * math.sin(a), .02), (0, .82), (.42 * math.sin(a), .02)); line(c, .34, (0, .85), (.05, 1.38)); disc(c, .07 - .08 * look, 1.70, .155); c.move_to(-.13 - .1 * look, 1.74 - .05 * look); c.curve_to(-.1, 1.98, .24, 1.98, .29 - .08 * look, 1.74 + .10 * look); c.close_path(); c.fill(); b = .9 * math.sin(k * 1.0 + 1)
    if carry == 1: line(c, .11, (.05, 1.35), (.42, 1.2)); line(c, .16, (-1.5, 1.52), (1.7, 1.56))
    elif carry == 2: line(c, .11, (.05, 1.35), (.4 * math.cos(b), 1.35 + .42 * math.sin(b)), (.75 * math.cos(b), 1.35 + .85 * math.sin(b))); line(c, .2, (.75 * math.cos(b) - .12, 1.42 + .85 * math.sin(b)), (.75 * math.cos(b) + .12, 1.28 + .85 * math.sin(b)))
    else: line(c, .10, (.05, 1.34), (.05 + .22 * math.sin(-a), 1.02), (.12 + .36 * math.sin(-a), .82)); line(c, .10, (.05, 1.34), (.05 + .22 * math.sin(a), 1.02), (.12 + .36 * math.sin(a), .82))
#        what     lane z  stops at  period  phase  dir  size
FLEET = [(dumper, -47, -7.5, 1.9, .10, 1, 1.), (mixer, -44, 7.0, 2.3, .55, -1, 1.), (logger, -40, -3.0, 1.55, .35, -1, 1.), (dumper, -36, 11.0, 1.7, .80, -1, .95), (tractor, -50.5, 4.5, 2.6, .25, 1, .80), (mixer, -35, -13.0, 2.1, .05, 1, .95)]
POSTS = [(digger, -39, -13.5, 1, 1.15), (digger, -37, 14.5, -1, 1.15), (dozer, -33, -5.5, 1, 1.0), (digger, -30, -21, 1, 1.0), (dozer, -31, 20, -1, 1.)]
CRANES = [(-17.5, -38, 43, 25, 1.35, 0.4), (19.5, -35, 54, 28, -1.1, 2.2), (-33, -14, 62, 30, .9, 4.), (36, -10, 48, 26, 1.2, 1.)]
g_ = np.random.default_rng(3); MEN = [(x, z, int(g_.integers(0, 3)), g_.random()) for x, z in zip(g_.uniform(-21, 21, 46), g_.uniform(-53, -27, 46))]
def shape(cam, T, w, rise, look, still):
    base = cam; cam = cam.copy(); cam[2] += OFF
    sf = cairo.ImageSurface(cairo.FORMAT_A8, W, H); c = cairo.Context(sf); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgba(0, 0, 0, 1)
    def l3(a, b, wd):
        P = pj(cam, np.array([a, b], float))
        if P[:, 2].min() < 2: return
        c.set_line_width(max(wd * cam[12] / P[:, 2].mean(), .7 * Q)); c.move_to(*P[0, :2]); c.line_to(*P[1, :2]); c.stroke()
    def at(x, z, s, fl, fn, a):
        p = pj(cam, [x, 0, z])
        if p[2] < 3 or a <= .01: return
        k = cam[12] / p[2] * s; c.push_group(); c.save(); c.translate(p[0], p[1]); c.scale(k * fl, -k); fn(c); c.restore(); c.pop_group_to_source(); c.paint_with_alpha(a); c.set_source_rgba(0, 0, 0, 1)
    # scaffolding, climbing the trunk while we watch
    top = 50 * E((rise - .12) / .88); A = np.radians(np.arange(-64, 65, 8)); R_ = lambda y, i: float(np.interp(max(y, 10), np.arange(8, 64, 4), WA[i])); far = cam; cam = base
    if top > 1:
        for i, a in enumerate(A):
            h = max(0, top - 5 * abs(math.sin(i * 1.7))); ys = np.arange(0, h, 3.2); p = [(math.sin(a) * R_(y, i), y, -math.cos(a) * R_(y, i)) for y in ys]
            for j in range(len(p) - 1): l3(p[j], p[j + 1], .17)
            if i < len(A) - 1:
                b = A[i + 1]; o = [(math.sin(b) * R_(y, i + 1), y, -math.cos(b) * R_(y, i + 1)) for y in ys]
                for j in range(1, len(p)): l3(p[j], o[j], .13 if j % 2 else .30); (l3(p[j - 1], o[j], .08) if (i + j) % 2 else l3(o[j - 1], p[j], .08))
    cam = far
    # tower cranes, built and then swinging
    for i, (x, z, h, l, sp, ph) in enumerate(CRANES):
        g = E((rise - .06 * i) / .5); hh = h * g
        if g < .03: continue
        b = 1.0; n = int(hh / 2.2)
        for j in range(n):
            y0, y1 = j * 2.2, (j + 1) * 2.2; l3((x - b, y0, z), (x - b, y1, z), .24); l3((x + b, y0, z), (x + b, y1, z), .24); l3((x - b, y0, z), (x + b, y1, z), .12); l3((x + b, y0, z), (x - b, y1, z), .12)
        if g < .75: continue
        th = ph + sp * w * 1.35 + .7 * math.sin(w * 2.1 + ph); u = np.array([math.cos(th), 0, math.sin(th)]); o = np.array([x, hh, z]); pk = o + [0, 5.5, 0]; m = 12
        l3(o - [0, 1.5, 0], pk, .5); l3(pk, o + u * l * .72 + [0, 1.4, 0], .12); l3(pk, o - u * 9 + [0, .8, 0], .12); l3(o - u * 10, o, .55); l3(o - u * 10 - [0, .2, 0], o - u * 7 - [0, .2, 0], 2.4); l3(o + u * 1.6 - [0, 1.0, 0], o + u * 1.7 + [0, .5, 0], 2.0)
        for j in range(m): a_, b_ = o + u * l * j / m, o + u * l * (j + 1) / m; up = np.array([0, 1.5 * (1 - .5 * j / m), 0]); l3(a_, b_, .22); l3(a_ + up, b_ + up, .18); l3(a_, b_ + up, .10); l3(a_ + up, b_, .10)
        tr = o + u * l * (.55 + .33 * math.sin(w * 2.7 + ph)); dr = hh * (.42 + .36 * math.sin(w * 3.3 + ph * 2)); e = tr - [0, dr, 0]; l3(tr, e, .10); s_ = np.array([-u[2], 0, u[0]]) * .6 + u * .8; [l3(e - s_ * 3.2 - [0, .8 + .7 * k, 0], e + s_ * 3.2 - [0, .8 + .7 * k, 0], .72) for k in range(2)]; l3(e, e - s_ * 2 - [0, .8, 0], .08); l3(e, e + s_ * 2 - [0, .8, 0], .08)
    # wheels
    for i, (fn, z, xs, per, ph, d, s) in sorted(enumerate(FLEET), key=lambda f: -f[1][1]):
        a = (w / per + ph) % 1; far_ = 36; tip = 0.
        if a < .30: x = xs - d * far_ * (1 - E(a / .30) ** .8);
        elif a < .62: x = xs; tip = .85 * E((a - .32) / .10) * E((.62 - a) / .10)
        else: x = xs + d * far_ * E((a - .62) / .38) ** 1.3
        roll = x * d / .56 / S / s; al = E((rise - .10 - .09 * i) / .18); at(x, z, S * s, d, (lambda c_: dumper(c_, w, roll, tip)) if fn is dumper else (lambda c_: fn(c_, w, roll)), al)
    for i, (fn, z, x, d, s) in enumerate(POSTS): m = 2.4 * math.sin(w * 5 + i * 2) if fn is dozer else .4 * math.sin(w * 2 + i); at(x + m, z, S * s, d, lambda c_: fn(c_, w + i * .37, m * 1.3), E((rise - .05 - .08 * i) / .2))
    for i, (x, z, kind, ph) in enumerate(MEN):
        n = math.floor(w * 9 + ph * 9); r = np.random.default_rng(i * 977 + n); at(x + (r.normal(0, 1.5) if kind < 2 else 0), z, 1.32, 1 if r.random() > .5 else -1, lambda c_: person(c_, (w * 26 + ph * 6) if not still else ph * 6, look, 0 if look > .3 else kind), E((rise - .15 - .4 * ph) / .15))
    st = sf.get_stride(); return np.frombuffer(sf.get_data(), np.uint8).reshape(H, st)[:, :W].astype(f32) / 255
def draw(cam, T, w, dw, rise, look=0.):
    """dw: how far the work moves in one frame; the shapes smear, the way they do when an hour goes by in a second"""
    if dw < 1e-4: return shape(cam, T, w, rise, look, True)
    n = 4; return sum(shape(cam, T, w - dw * .8 * i / n, rise, look, False) for i in range(n)) / n
