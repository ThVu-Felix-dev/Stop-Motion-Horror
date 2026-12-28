"""The two people in it, close. Each one is a drawing in assets/pictures if there is one there (worker_arm, worker_back, worker_glove, girl_down, girl_sigh, girl_far,
girl_back, girl_hand; ink on flat green), and until then a stand-in, modelled as a relief and shaded with a pen.
Every function gives (colour, cover) over the whole frame, in linear light."""
import numpy as np, cv2, math, os, functools, cairocffi as cairo
from world import W, H, Q, TAU, ss, C, f32, sprite, lum as GL, ga as GA_, GH, GW, hem
def picture(name):
    for e in ('webp', 'png', 'jpg', 'jpeg'):
        p = f'assets/pictures/{name}.{e}'
        if os.path.exists(p):
            i = cv2.imread(p, -1).astype(f32) / 255; k = 1500 / i.shape[0]; i = cv2.resize(i, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC).clip(0, 1)
            if i.shape[2] == 4 and i[..., 3].min() < .5: a = i[..., 3]
            else: a = 1 - ss(.10, .38, i[..., 1] - np.maximum(i[..., 0], i[..., 2]))
            return np.minimum(i[..., 0], i[..., 2]).astype(f32) * .5 + np.minimum(i[..., :3].min(2), 1).astype(f32) * .5, cv2.erode(a.astype(f32), np.ones((3, 3)))
w_, h_ = 540, 960; Y, X = np.mgrid[0:h_, 0:w_].astype(f32) * 2
def relief(parts, soft=26., veins=()):
    """parts: limbs (x0, y0, x1, y1, r0, r1, z), swelling out of the paper and into each other. Gives height, cover, normals."""
    acc = np.full((h_, w_), -200., f32)
    for x0, y0, x1, y1, r0, r1, z in parts:
        dx, dy = x1 - x0, y1 - y0; t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy + 1e-3), 0, 1); r = r0 + (r1 - r0) * t; d2 = (X - x0 - dx * t) ** 2 + (Y - y0 - dy * t) ** 2; h = np.where(d2 < r * r, np.sqrt(np.maximum(r * r - d2, 0)), -(np.sqrt(d2) - r) * 3) + z; k = np.clip(.5 + .5 * (h - acc) / soft, 0, 1); acc = acc * (1 - k) + h * k + soft * k * (1 - k)
    a = ss(-3, 2, acc - min(p[6] for p in parts)); 
    for v in veins:
        v = np.array(v, float)
        for p, n in zip(v[:-1], v[1:]): d = n - p; t = np.clip(((X - p[0]) * d[0] + (Y - p[1]) * d[1]) / (d @ d), 0, 1); acc += 7 * np.exp(-((X - p[0] - d[0] * t) ** 2 + (Y - p[1] - d[1] * t) ** 2) / 46)
    acc = cv2.GaussianBlur(acc, (0, 0), 1.2); gx, gy = cv2.Sobel(acc, 5, 1, 0, scale=1 / 16), cv2.Sobel(acc, 5, 0, 1, scale=1 / 16); n = 1 / np.sqrt(gx * gx + gy * gy + 1); return acc, a.astype(f32), np.stack([-gx * n, -gy * n, n], -1).astype(f32)
def pen(tone, n, dens=1.):
    """hatching that follows the form: the darker, the more lines cross"""
    a = X * .82 + Y * .57 + 34 * n[..., 0]; b = X * -.5 + Y * .87 + 34 * n[..., 1]; l1, l2 = .5 + .5 * np.sin(a * TAU / 9 * dens), .5 + .5 * np.sin(b * TAU / 9 * dens); k = ss(.62, .10, tone); return np.clip(1 - ss(.55, .95, l1 + (k - .5) * .9) * k * .85, 0, 1) * np.clip(1 - ss(.75, 1.05, l2 + (k - .75) * 1.0) * k * .8, 0, 1)
def lit(n, d, amb=.25): d = np.array(d, float); d /= np.linalg.norm(d); return np.clip((n * d.astype(f32)).sum(-1), 0, 1) * (1 - amb) + amb
def full(a): return cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)
def cairo_(fn): o = sprite(w_ * 2, h_ * 2, lambda c: fn(c)); return cv2.resize(o, (W, H), interpolation=cv2.INTER_AREA)
def move(a, dx=0., dy=0., rot=0., cx=540, cy=960, z=1.): m = cv2.getRotationMatrix2D((cx * Q, cy * Q), rot, z); m[:, 2] += (dx * Q, dy * Q); return cv2.warpAffine(a, m, (W, H), flags=cv2.INTER_LINEAR)
def fit(p, x, y, h, flip=False):
    """a picture onto the frame: its centre at x, y and h tall (1080 x 1920)"""
    k = h * Q / p[0].shape[0]; M = np.array([[k, 0, x * Q - p[0].shape[1] * k / 2], [0, k, y * Q - h * Q / 2]], f32); q = [i[:, ::-1] if flip else i for i in p]; return [cv2.warpAffine(i, M, (W, H), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR) for i in q]
# ---------------------------------------------------------------- he
def limb(*p): return list(p)
@functools.lru_cache(None)
def _arm():
    p = picture('worker_arm')
    if p: return ('pic', *fit(p, 470, 1010, 1080))
    far = relief([(-80, 1430, 210, 1400, 175, 150, 0), (210, 1400, 420, 1250, 130, 84, 10), (120, 1330, 260, 1330, 95, 80, 60), (420, 1250, 500, 1190, 88, 80, 25)], 30, [[(20, 1330), (110, 1370), (190, 1340), (300, 1330), (380, 1260)]])
    near = relief([(-120, 800, 130, 880, 215, 190, 0), (60, 760, 270, 900, 150, 105, 95), (-40, 960, 210, 1010, 130, 110, 60), (270, 960, 390, 985, 150, 158, 30), (330, 920, 520, 960, 105, 70, 95), (320, 1050, 520, 1010, 92, 64, 70), (390, 985, 640, 985, 140, 84, 25)], 24, [[(20, 700), (90, 770), (150, 760), (250, 850), (330, 860), (420, 930), (560, 940)], [(150, 760), (180, 850), (270, 920)], [(330, 860), (400, 1010), (500, 1000), (590, 1010)], [(40, 980), (160, 970), (260, 1040), (380, 1070)]])
    glove = relief([(600, 985, 700, 980, 104, 104, 30), (560, 985, 590, 985, 112, 116, 34)] + [(690, 905 + 50 * i, 770, 925 + 46 * i, 33, 31, 78) for i in range(4)] + [(650, 900, 740, 865, 38, 30, 90)], 12); return ('rel', far, near, glove)
def tones(rel, L_, flick, hide=0.):
    """a black shape with fire on its edge: only where the muscle turns toward the light does the pen show it"""
    h, a, n = rel; t = lit(n, (.92, -.18, .34), 0) ** 1.7; back = np.clip(-n[..., 0] * .8 - n[..., 1] * .5, 0, 1) ** 2 * .10; i = pen(t * 1.1, n); return full((i * back).astype(f32))[..., None] * C('8fc8e8') * .8 + full((i * t * (1 - hide * .4)).astype(f32))[..., None] * C('ffb050') * 1.05 * flick * L_ + .002, full(a)
def over(dst, src): (a, b), (c, d) = dst, src; d3 = d[..., None]; return a * (1 - d3) + c * d3, b * (1 - d) + d
def chain(c, x0, y0, l, hh, T):
    """a bar and a chain that really runs"""
    c.set_source_rgb(.62, .62, .64); c.move_to(x0, y0 - hh); c.line_to(x0 + l, y0 - hh); c.arc(x0 + l, y0, hh, -math.pi / 2, math.pi / 2); c.line_to(x0, y0 + hh); c.close_path(); c.fill(); c.set_source_rgb(.10, .10, .11); c.set_line_width(3); c.move_to(x0, y0); c.line_to(x0 + l * .9, y0); c.stroke(); per = 2 * l + math.pi * hh; n = int(per / 27)
    for i in range(n):
        s = ((i + T * 17.3) % n) / n * per
        if s < l: x, y, a = x0 + s, y0 - hh, 0
        elif s < l + math.pi * hh: a = (s - l) / hh; x, y = x0 + l + hh * math.sin(a), y0 - hh * math.cos(a)
        else: x, y, a = x0 + l - (s - l - math.pi * hh), y0 + hh, math.pi
        c.save(); c.translate(x, y); c.rotate(a); c.set_source_rgb(.12, .12, .13); c.rectangle(-12, -5, 24, 9); c.fill(); c.set_source_rgb(.8, .8, .8); c.move_to(-8, -5); c.line_to(6, -15); c.line_to(9, -5); c.close_path(); c.fill(); c.restore()
def saw_body(c, T):
    c.set_line_join(cairo.LINE_JOIN_ROUND); chain(c, 800, 1075, 420, 36, T); g = cairo.LinearGradient(0, 960, 0, 1190); g.add_color_stop_rgb(0, .42, .42, .44); g.add_color_stop_rgb(1, .10, .10, .12); c.set_source(g); c.move_to(520, 1010); c.curve_to(560, 960, 760, 950, 830, 985); c.line_to(850, 1150); c.curve_to(760, 1190, 560, 1190, 500, 1160); c.close_path(); c.fill()
    c.set_source_rgb(.05, .05, .06); [(c.rectangle(560 + 26 * i, 1080, 13, 80), c.fill()) for i in range(8)]; c.set_line_width(9); c.move_to(500, 1160); c.curve_to(420, 1190, 390, 1260, 470, 1275); c.curve_to(520, 1280, 560, 1230, 560, 1180); c.stroke(); c.set_line_width(26); c.set_source_rgb(.16, .16, .18); c.move_to(560, 1000); c.curve_to(580, 880, 760, 880, 800, 1000); c.stroke(); c.set_source_rgb(.55, .55, .56); c.arc(800, 1095, 34, 0, TAU); c.fill(); c.set_source_rgb(.08, .08, .09); c.arc(800, 1095, 12, 0, TAU); c.fill()
def arm(T, flick):
    a = _arm(); j = lambda s: 5.5 * math.sin(T * s) + 3 * math.sin(T * s * 1.7 + 1); dx, dy = j(173) + 34 * ss(0, 1, math.sin(T * 4)), j(211)
    if a[0] == 'pic': t, k = a[1:]; g = np.linspace(.35, 1.25, W, dtype=f32)[None, :, None]; r = (t[..., None] ** 1.6) * (C('c9c4bd') * .32 + C('ffb760') * .75 * flick * g); return move(r * 1., dx, dy), move(k, dx, dy)
    o = cairo_(lambda c: saw_body(c, T)); al = o[..., 3]; s = (o[..., 2::-1] ** 2.0) * (C('9fb4c4') * .06 + C('ffb050') * .62 * flick * np.linspace(.1, 1.7, W, dtype=f32)[None, :, None]); r = over(over(over(tones(a[1], .55, flick, .8), (s, al)), tones(a[2], 1., flick)), tones(a[3], 1., flick)); return move(r[0], dx, dy), move(r[1], dx, dy)
@functools.lru_cache(None)
def _back():
    p = picture('worker_back')
    if p: return ('pic', *fit(p, 400, 1230, 1180))
    legs = relief([(330, 1330, 250, 1560, 112, 78, 0), (250, 1560, 215, 1790, 70, 52, 0), (470, 1330, 560, 1540, 112, 80, 0), (560, 1540, 610, 1790, 70, 52, 0), (345, 1290, 460, 1290, 112, 112, 0), (180, 1800, 235, 1805, 38, 46, 10), (590, 1805, 680, 1808, 46, 34, 10)], 16)
    bod = relief([(400, 1080, 400, 1200, 150, 128, 0), (250, 900, 340, 1120, 150, 100, 20), (560, 900, 465, 1120, 150, 100, 20), (300, 800, 500, 800, 120, 120, 40), (190, 800, 205, 830, 130, 128, 45), (610, 800, 600, 830, 130, 128, 45), (330, 735, 395, 670, 82, 74, 45), (480, 735, 415, 670, 82, 74, 45)], 18, [[(230, 720), (280, 790), (260, 880), (310, 960)], [(570, 720), (540, 800), (560, 890)], [(360, 680), (350, 760)]])
    arms = relief([(630, 860, 740, 1010, 118, 100, 0), (690, 880, 760, 980, 80, 70, 45), (740, 1020, 830, 1030, 92, 66, 10), (175, 870, 210, 1050, 112, 92, 0), (215, 1060, 330, 1130, 84, 66, 0)], 20, [[(640, 790), (700, 870), (720, 960), (800, 1000)], [(150, 800), (170, 930), (220, 1020)]]); head = relief([(405, 590, 405, 640, 62, 66, 60)], 8); return ('rel', legs, bod, arms, head)
def man(T, flick, heave):
    a = _back(); dx, dy = 3 * math.sin(T * 190) + 16 * heave, 3 * math.sin(T * 230)
    if a[0] == 'pic': t, k = a[1:]; g = np.linspace(.15, 1.5, W, dtype=f32)[None, :, None]; return move((t[..., None] ** 1.6) * (C('c9c4bd') * .26 + C('ffb760') * .85 * flick * g), dx, dy, -1.2 * heave, 400, 1800), move(k, dx, dy, -1.2 * heave, 400, 1800)
    def gear(c):
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(.55, .52, .46); c.move_to(335, 585); c.curve_to(330, 500, 480, 500, 475, 585); c.close_path(); c.fill(); c.set_line_width(12); c.set_source_rgb(.40, .38, .34); c.move_to(326, 588); c.line_to(484, 588); c.stroke(); c.set_line_width(5); c.set_source_rgb(.2, .19, .17); c.move_to(405, 522); c.line_to(405, 582); c.stroke(); c.set_source_rgb(.12, .12, .13); [(c.save(), c.translate(x, 618), c.scale(16, 28), c.arc(0, 0, 1, 0, TAU), c.restore(), c.fill()) for x in (342, 468)]
    def vest(c):
        c.set_source_rgba(.10, .10, .11, .86); c.move_to(300, 725); c.curve_to(255, 830, 290, 1010, 268, 1230); c.line_to(540, 1230); c.curve_to(520, 1010, 555, 830, 510, 725); c.curve_to(470, 800, 340, 800, 300, 725); c.fill(); c.set_source_rgba(.86, .84, .78, .95); c.set_line_width(26)
        for y in (960, 1130): c.move_to(281, y); c.curve_to(340, y + 26, 470, y + 26, 529, y); c.stroke()
        c.set_line_width(20); c.move_to(325, 780); c.line_to(318, 960); c.stroke(); c.move_to(486, 780); c.line_to(494, 960); c.stroke(); c.set_source_rgba(.10, .10, .11, .9); [(c.move_to(268 + 34 * i, 1228), c.line_to(282 + 34 * i, 1262 + 14 * (i % 3)), c.line_to(300 + 34 * i, 1228), c.fill()) for i in range(8)]
    def tool(c): c.translate(330, 40); c.scale(.62, .95); c.translate(120, 0); chain(c, 800, 1075, 360, 30, T); c.set_source_rgb(.20, .20, .22); c.rectangle(610, 1000, 210, 160); c.fill(); c.set_line_width(24); c.move_to(640, 1000); c.curve_to(660, 900, 780, 900, 800, 1000); c.stroke()
    lay_ = lambda fn, g0=.35: (lambda o: ((o[..., 2::-1] ** 1.8) * (C('9fb4c4') * .05 + C('ffb050') * .62 * flick * np.linspace(.0, 1.6, W, dtype=f32)[None, :, None]), o[..., 3]))(cairo_(fn))
    r = over(over(over(over(over(tones(a[2], .8, flick, .3), lay_(tool)), tones(a[1], .55, flick, .8)), lay_(vest)), tones(a[3], 1., flick)), tones(a[4], .8, flick)); r = over(r, lay_(gear)); R = -1.4 * heave; return move(r[0], dx, dy, R, 400, 1800), move(r[1], dx, dy, R, 400, 1800)
@functools.lru_cache(None)
def _glove():
    p = picture('worker_glove')
    if p: return ('pic', *fit(p, 540, 1420, 1100))
    return ('rel', relief([(540, 1980, 540, 1640, 200, 190, 0), (440, 1560, 640, 1560, 150, 150, 0), (370, 1500, 300, 1270, 62, 54, 10), (300, 1270, 335, 1180, 52, 46, 40), (480, 1450, 450, 1160, 64, 54, 10), (450, 1160, 475, 1070, 52, 46, 45), (600, 1450, 610, 1165, 64, 54, 10), (610, 1165, 600, 1075, 52, 46, 45), (705, 1500, 755, 1250, 58, 48, 10), (755, 1250, 735, 1170, 46, 42, 40), (690, 1700, 870, 1560, 82, 62, 10), (870, 1560, 900, 1470, 58, 48, 30)], 18, [[(420, 1530), (520, 1590), (650, 1540)], [(430, 1640), (520, 1700), (560, 1800)]]))
def glove(T, x, y, power):
    """only the spark lights it"""
    a = _glove(); r = np.hypot(np.mgrid[0:H, 0:W][1] / Q - x, np.mgrid[0:H, 0:W][0] / Q - y).astype(f32); g = (np.exp(-r / 230) * power)[..., None]
    if a[0] == 'pic': return (a[1][..., None] ** 1.5) * (C('ffc777') * g * 1.6 + .002), a[2]
    h, k, n = a[1]; dx, dy = x - X, y - Y; l = 1 / np.sqrt(dx * dx + dy * dy + 120 ** 2); t = np.clip((n[..., 0] * dx + n[..., 1] * dy + n[..., 2] * 120) * l, 0, 1); i = pen(t, n) * (.12 + .9 * t); return full(i.astype(f32))[..., None] * C('ffc777') * g * 1.6 + full((i * .004).astype(f32))[..., None], full(k)
# ---------------------------------------------------------------- she
def glowing(t, gl): t = np.clip(t, 0, 1)[..., None]; return (C('8a4a14') * .42 * (1 - t) + C('ffefd2') * .86 * t) * gl
def strands(c, n, fn, w=(1.4, 3.4), dark=0.):
    for i in range(n):
        r = np.random.default_rng(i); p = fn(i / n, r); k = (.45 + .55 * r.random()) * (1 - dark); g = cairo.LinearGradient(*p[0], *p[3]); g.add_color_stop_rgba(0, k, k * .74, k * .38, .95); g.add_color_stop_rgba(.7, k, k * .82, k * .50, .9); g.add_color_stop_rgba(1, k, k * .9, k * .66, 0); c.set_source(g); c.set_line_width(w[0] + (w[1] - w[0]) * r.random() ** 2); c.move_to(*p[0]); c.curve_to(*p[1], *p[2], *p[3]); c.stroke()
def hl(o): return np.where(o[..., 3:] > .003, o[..., 2::-1] / np.maximum(o[..., 3:], .003), 0) ** 2.0, o[..., 3]
@functools.lru_cache(None)
def _nape():
    p = picture('girl_back')
    if p: return ('pic', *fit(p, 470, 1160, 1560))
    body = relief([(210, 1290, 600, 1250, 150, 140, 0), (385, 1450, 380, 2100, 330, 350, -190), (395, 1130, 420, 900, 84, 76, 20), (300, 1210, 520, 1190, 92, 86, 5)], 40); armr = relief([(640, 1270, 800, 1130, 112, 84, 0), (800, 1130, 905, 860, 78, 48, 6), (905, 850, 930, 770, 46, 44, 10)] + [(925, 770, 930 + 20 * i - 34, 640 + 12 * abs(i - 1), 21, 15, 14) for i in range(4)] + [(900, 800, 868, 720, 20, 15, 12)], 14); head = relief([(440, 640, 455, 760, 172, 150, 0)], 20); return ('rel', body, armr, head)
def nape(T, gl, tilt, wince, tremble):
    a = _nape()
    if a[0] == 'pic': t, k = a[1:]; return move(glowing(t ** .8, gl), 0, -14 * wince, -tilt * 3, 470, 1500), move(k, 0, -14 * wince, -tilt * 3, 470, 1500)
    f = lambda r, g=1.: (lambda t: (glowing(full((t * pen(t * .8 + .2, r[2], .9)).astype(f32)), gl * g), full(r[1])))(.10 + .80 * lit(r[2], (.75, -.45, .45), 0) ** 1.5)
    b = f(a[1], .62); g_ = np.linspace(1.15, .25, H, dtype=f32)[:, None, None] ** 1.3; b = (b[0] * np.minimum(g_, 1), b[1]); ar = f(a[2]); ar = (move(ar[0], tremble, tremble * .6), move(ar[1], tremble, tremble * .6)); r = over(b, ar); sw = lambda s: 14 * math.sin(T * 1.3 + s)
    def hair(c):                                                               # gathered over the far shoulder, so the nape is bare
        def one(u, r):
            v = r.random(); x = 285 + 330 * u; y = 640 - 170 * math.sin(math.pi * u) ** .6 + 90 * v; e = 60 + 230 * r.random(); return (x, y), (x - 70 + 40 * v, y + 200), (150 + 120 * u + sw(u * 4), 1000 + 80 * v), (e + sw(u * 6), 1420 + 420 * v)
        c.set_source_rgb(.40, .24, .09); c.move_to(265, 700); c.curve_to(270, 420, 640, 420, 632, 700); c.curve_to(620, 860, 540, 930, 470, 940); c.curve_to(330, 980, 300, 1200, 210, 1500); c.curve_to(150, 1300, 210, 1000, 265, 700); c.fill(); strands(c, 620, one)
        for i in range(12): r = np.random.default_rng(90 + i); c.save(); c.translate(300 + 300 * r.random(), 520 + 330 * r.random()); c.rotate(r.random() * 6); c.set_source_rgba(.75, 1, .80, .9); c.move_to(0, -26); c.curve_to(14, -8, 12, 12, 0, 26); c.curve_to(-12, 12, -14, -8, 0, -26); c.fill(); c.restore()
    h = hl(cairo_(hair)); h = (h[0] * gl * 1.05, h[1]); h = (move(h[0], 0, 0, -tilt * 9, 430, 1050), move(h[1], 0, 0, -tilt * 9, 430, 1050)); r = over(r, h); return move(r[0], -50, 170 - 14 * wince, 0, 380, 960, .86), move(r[1], -50, 170 - 14 * wince, 0, 380, 960, .86)
_e = hem / GH; _face = None
def front(T, gl, mood, breath):
    """mood: 0 looking down, 1 eyes closed, 2 far away"""
    P_ = [_pic(n) for n in ('girl_down', 'girl_sigh', 'girl_far')]; dy = -10 * breath; z = 1 + .010 * breath
    if all(P_): i = min(int(mood), 1); u = float(ss(0, 1, mood - i)); (t0, a0), (t1, a1) = P_[i], P_[i + 1]; t, a = t0 * (1 - u) + t1 * u, a0 * (1 - u) + a1 * u; return move(glowing(t ** .8, gl), 0, dy, 0, 540, 1900, z), move(a, 0, dy, 0, 540, 1900, z)
    k = 2.35 * Q; M = np.array([[k, 0, 420 * Q - GW / 2 * k], [0, k, 560 * Q]], f32); t = cv2.warpAffine(GL, M, (W, H), flags=cv2.INTER_CUBIC).clip(0, 1); a = cv2.warpAffine(GA_, M, (W, H), flags=cv2.INTER_LINEAR); t = np.clip(t * 1.05 + .10, 0, 1)
    ar = relief([(610, 1140, 760, 1190, 92, 74, 0), (760, 1190, 900, 1010, 68, 46, 6), (900, 1005, 935, 930, 42, 40, 10)] + [(930, 925, 925 + 20 * i - 34, 800 + 12 * abs(i - 1), 20, 14, 14) for i in range(4)] + [(905, 950, 872, 880, 19, 14, 12)], 14); q = lit(ar[2], (-.3, -.5, .8), .25); r = (glowing(full((q * pen(q * .8 + .25, ar[2], .9)).astype(f32)), gl), full(ar[1])); sw = lambda s: 26 * math.sin(T * 1.3 + s)
    def hair(c): strands(c, 420, lambda u, r: ((290 + 260 * u, 700 + 160 * r.random()), (220 + 260 * u - 60, 900 + 100 * r.random()), (100 + 330 * u + sw(u * 4), 1250 + 90 * r.random()), (-40 + 420 * u + 160 * (r.random() - .5) + sw(u * 6), 1500 + 380 * r.random())))
    h = hl(cairo_(hair)); r = over((h[0] * gl, h[1]), r); r = over(r, (glowing(t ** .85, gl), a)); return move(r[0], 0, dy, 0, 540, 1900, z), move(r[1], 0, dy, 0, 540, 1900, z)
@functools.lru_cache(None)
def _pic(n): p = picture(n); return p and fit(p, 480, 1230, 1500)
@functools.lru_cache(None)
def _hand():
    p = picture('girl_hand')
    if p: return ('pic', *fit(p, 470, 1000, 900))
    return ('rel', relief([(-80, 1240, 230, 1120, 118, 92, 0), (330, 1060, 430, 1000, 128, 118, 0), (450, 900, 560, 690, 46, 36, 6), (560, 690, 600, 590, 35, 27, 8), (510, 940, 690, 760, 47, 37, 6), (690, 760, 770, 680, 36, 27, 8), (530, 1010, 750, 900, 45, 36, 6), (750, 900, 850, 850, 35, 26, 8), (510, 1080, 690, 1050, 40, 32, 6), (690, 1050, 775, 1040, 31, 24, 8), (360, 980, 390, 790, 46, 36, 4), (390, 790, 420, 710, 35, 28, 6)], 22, [[(250, 1090), (400, 1030), (500, 930)], [(330, 1080), (450, 1030), (560, 990)]]))
def hand(T, gl, black, press):
    """black: how far the dark has come, from the fingertips inward"""
    a = _hand(); dx = 26 * press; dy = -10 * press
    if a[0] == 'pic': t, k = a[1:]
    else: r = a[1]; q = lit(r[2], (-.2, -.6, .75), .22); t, k = full((q * pen(q * .8 + .22, r[2], .8)).astype(f32)), full(r[1])
    yy, xx = np.mgrid[0:H, 0:W].astype(f32) / Q; d = (xx - 250) * .86 - (yy - 1120) * .50; n = cv2.resize(np.random.default_rng(2).random((60, 34)).astype(f32), (W, H), interpolation=cv2.INTER_CUBIC); n2 = cv2.resize(np.random.default_rng(3).random((240, 135)).astype(f32), (W, H), interpolation=cv2.INTER_CUBIC); e = 760 - 560 * black; b = ss(e - 40, e + 30, d + 130 * (n - .5) + 60 * (n2 - .5)); edge = np.exp(-((d + 130 * (n - .5) + 60 * (n2 - .5) - e) / 16) ** 2) * (black > .01); col = glowing(t ** .85, gl) * (1 - b[..., None] * .985) + edge[..., None].astype(f32) * C('ff8a30') * .8; return move(col.astype(f32), dx, dy), move(k, dx, dy)
