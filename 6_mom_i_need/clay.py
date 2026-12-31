"""Clay: everything is built out of capsules and eggs, then carved by ink.c"""
import numpy as np, ctypes, os, math, cv2, sys, subprocess
Q = float(os.environ.get('Q', 1)); W, H = int(1080 * Q), int(1920 * Q); f32 = np.float32; A = lambda *a: np.array(a, float)
if not os.path.exists('libink.so') or os.path.getmtime('libink.so') < os.path.getmtime('ink.c'): subprocess.check_call('gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC ink.c -o libink.so -lm', shell=True)
L = ctypes.CDLL('./libink.so'); ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)
SK, FAT, SHIRT, SHORT, EYE, PHONE, BONE, HOLE, SOLE = range(1, 10); GLOW, DRESS, WOOD = 10, 11, 12
def ss(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def unit(a): a = np.asarray(a, float); return a / (np.linalg.norm(a) + 1e-9)
class Clay:
    def __init__(s): s.p = []; s.g = 0
    def new(s): s.g += 1
    def cap(s, a, b, r1, r2=None, m=SK, k=.08, amp=.02, sub=0): s.p.append([0, *a, *b, r1, r1 if r2 is None else r2, k, m, sub, 1, 0, 0, 0, 1, 0, 0, 0, 1, s.g, amp, 0])
    def ell(s, a, r, m=SK, k=.08, amp=.02, sub=0, R=np.eye(3)): s.p.append([1, *a, *r, 0, 0, k, m, sub, *np.asarray(R).T.ravel(), s.g, amp, 0])
    def path(s, pts, rs, **kw): [s.cap(pts[i], pts[i + 1], rs[i], rs[i + 1], **kw) for i in range(len(pts) - 1)]
    def arr(s): return np.array(s.p, f32)
def limb(c, a, b, d, r, m=SK, bow=.12, knob=1.35, twist=1):
    """thigh or upper arm, a joint that is too big, shin or forearm; tendons run along it"""
    r0, r1, r2, r3 = r; mid1 = (a + b) / 2 + unit(np.cross(b - a, A(0, 1, .3))) * bow * twist; c.path([a, mid1, b], [r0, r1 * 1.15, r1], m=m, k=.10); c.ell(b, A(1, 1, 1) * r1 * knob, m=m, k=.09); mid2 = b * .55 + d * .45 + unit(np.cross(d - b, A(0, 1, .3))) * bow * .6 * twist; c.path([b, mid2, d], [r1, r2 * 1.18, r3], m=m, k=.09)
    for o in (-1, 1): s = unit(np.cross(d - b, A(.2, .4, 1))) * r2 * .75 * o; c.path([b + s, mid2 + s * 1.25, d + s * .4], [r2 * .34, r2 * .30, r3 * .4], m=m, k=.05)
def hand(c, w, fwd, up, s, m=SK, spread=1., curl=.35, long=1.9, n=4, thumb=1, thick=1.):
    fwd = unit(fwd); up = unit(up - fwd * np.dot(up, fwd)); side = np.cross(up, fwd); c.ell(w + fwd * .24 * s, A(.22, .11, .28) * s * A(thick, thick, 1), m=m, k=.05, R=np.stack([side, up, fwd], 1)); c.ell(w, A(.13, .12, .15) * s * thick, m=m, k=.06)
    for i in range(n):
        f = (i - (n - 1) / 2) / max(1, (n - 1) / 2); a = f * .42 * spread; d = fwd * math.cos(a) + side * math.sin(a); p = w + fwd * .40 * s + side * f * .19 * s * thick; l = s * long * (.30 - .05 * abs(f) - .02 * (f > .5)); q1 = p + d * l + up * l * .42; q2 = q1 + d * l * .85 - up * l * curl * .9; q3 = q2 + d * l * .55 - up * l * curl * 1.1; rr = s * .062 * thick; c.path([w + fwd * .1 * s, p, q1, q2, q3], [rr * .8, rr * 1.25, rr, rr * .86, rr * .45], m=m, k=.03); [c.ell(z, A(1, 1, 1) * rr * 1.42, m=m, k=.03) for z in (p, q1, q2)]
        c.cap(q3, q3 + d * s * .10 - up * s * .05, rr * .42, rr * .1, m=BONE, k=.01, amp=0)
    if thumb: d = unit(fwd * .55 + side * thumb * .9); p = w + fwd * .16 * s + side * thumb * .17 * s; q1 = p + d * .28 * s + up * .06 * s; q2 = q1 + unit(d + fwd * .5) * .26 * s - up * .10 * s; c.path([p, q1, q2], [.085 * s * thick, .07 * s * thick, .035 * s], m=m, k=.04)
def pj(c, p): p = np.atleast_2d(np.asarray(p, float)) - c[:3]; z = p @ c[9:12]; return np.stack([c[14] + c[12] * (p @ c[3:6]) / np.maximum(z, 1e-3), c[15] - c[12] * (p @ c[6:9]) / np.maximum(z, 1e-3), z], 1)
def frame(fwd, up=A(0, 1, 0), roll=0.): f = unit(fwd); r = unit(np.cross(up, f)); u = np.cross(f, r); c_, s_ = math.cos(roll), math.sin(roll); return np.stack([r * c_ + u * s_, u * c_ - r * s_, f], 1)
def fld(x, y, z, o): x, y, z = [np.ascontiguousarray(np.broadcast_to(np.asarray(a, f32), (H, W))) for a in (x, y, z)]; r = np.zeros((H, W), f32); L.field(W, H, ptr(x), ptr(y), ptr(z), o, ptr(r)); return r
def paper(page, warm, o, seed=1):
    r = np.random.default_rng(seed); g = cv2.resize(r.normal(0, 1, (1920, 1080)).astype(f32), (W, H), interpolation=cv2.INTER_CUBIC); g2 = cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (480, 270)).astype(f32), (0, 0), 2), (W, H), interpolation=cv2.INTER_CUBIC); yy, xx = np.mgrid[0:H, 0:W].astype(f32); vg = 1 - .62 * ss(.45, 1.05, np.hypot((xx - W / 2) / W * 1.05, (yy - H * .47) / H * 1.05) * 1.35); p = np.clip(page * vg * (1 + .045 * g + .22 * g2), 0, 1.2); im = p[..., None] * np.array([.90, .885, .845], f32) + .018
    w = np.clip(warm * 1.25, 0, 1.6)[..., None]; im = im * (1 - np.clip(w * .5, 0, .6)) + (im * 1.0 + .10) * w * np.array([1.5, .80, .26], f32); b = cv2.GaussianBlur(w[..., 0] * (page + .1), (0, 0), 22 * Q); im = im + b[..., None] * np.array([.55, .27, .07], f32); return (np.clip(im, 0, 1) ** .92 * 255).astype(np.uint8)
def words(im, t, x, y, size, rot=-4):
    from PIL import Image, ImageDraw, ImageFont; f = ImageFont.truetype('fonts/ReenieBeanie.ttf', int(size * Q)); l = Image.new('L', (W, H)); d = ImageDraw.Draw(l); d.text((x * Q, y * Q), t, font=f, fill=255, anchor='mm', stroke_width=int(1.5 * Q)); l = np.asarray(l.rotate(rot, center=(x * Q, y * Q), resample=Image.BICUBIC), f32)[..., None] / 255; bk = cv2.GaussianBlur(cv2.dilate(l[..., 0], np.ones((int(9 * Q),) * 2)), (0, 0), 7 * Q)[..., None]; return (im * (1 - np.clip(bk * 1.1, 0, .92)) * (1 - l) + l * np.array([240, 234, 220])).astype(np.uint8)
