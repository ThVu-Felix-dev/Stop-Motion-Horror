import ctypes as C, numpy as np, cv2, math, os
D = os.path.dirname(os.path.abspath(__file__)); L = C.CDLL(D + "/libengine.so"); fp = C.POINTER(C.c_float); up = C.POINTER(C.c_ubyte); ip = C.POINTER(C.c_int); _k = []
K = {k: i for i, k in enumerate("TILT PANL PANR FLOORY HEADX HEADY HEADZ FLASH CLOUD VX VY HAZE NOJ ROCK OPEN HOODIN LOWCL PILL CURL SKYD LEAN DEEP HALO EYE EX EY EZ DR DX DY DZ LX LY LZ LI DARK SF SPIN ARM FIST WAVE RISE".split())}
BASE = dict(TILT=0, PANL=22, PANR=22, FLOORY=0, CLOUD=0, VX=0, VY=.9, HAZE=420, PILL=1, CURL=.15, SKYD=.12, HALO=1, WAVE=1)
def mips(a):
    o = [np.ascontiguousarray(a, np.float32)]
    for _ in range(5): o.append(cv2.resize(o[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
    _k.append(o); return (fp * 6)(*[x.ctypes.data_as(fp) for x in o])
RNG = {'w': (-2.4750871658325195, 1.0), 'g': (-0.30814969539642334, 1.0)}; big_ = lambda k: (cv2.merge([cv2.imread(f"{D}/assets/relief_{k}{i}.png", -1) for i in range(3)]).astype(np.float32) / 65535 * (RNG[k][1] - RNG[k][0]) + RNG[k][0]).astype(np.float32); z = {k: big_(k) for k in RNG}; r = np.random.default_rng(1); T = sum(cv2.resize(r.normal(0, 1, (1024 // k,) * 2).astype(np.float32), (1024, 1024), interpolation=cv2.INTER_CUBIC) * w for k, w in ((1, .6), (2, .8), (4, .4), (64, .25))); T = np.clip(.5 + T * .22, 0, 1).astype(np.float32); _k.append(T); L.setup(mips(z["w"]), mips(z["g"]), T.ctypes.data_as(fp))
def basis(yaw, pitch, roll):
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll); F = np.array([sy * cp, sp, cy * cp]); X = np.array([cy, 0, -sy]); U = np.cross(F, X); X, U = X * cr + U * sr, U * cr - X * sr; return X, U, F
FRAME = dict(zoom=1.0, yaw=0.0, pitch=0.0)   # how each scene is re-aimed for a tall picture
class View:
    def __init__(s, W, cam, yaw=0, pitch=0, roll=0, fov=74): s.W, s.H, s.cam, s.B = W, W * 16 // 9, np.array(cam, float), basis(yaw + FRAME["yaw"], pitch + FRAME["pitch"], roll); s.f = FRAME["zoom"] * s.H / 2 / math.tan(math.radians(fov) / 2)
    def at(s, p): d = np.array(p, float) - s.cam; X, U, F = s.B; q = d @ F; return np.array([s.W / 2 + s.f * (d @ X) / q, s.H / 2 - s.f * (d @ U) / q]), s.f / q
def frame(v, t, sc=1, S=None, **par):
    P = np.zeros(64, np.float32)
    for k, x in {**BASE, **par}.items(): P[K[k]] = x
    L.scene(sc, P.ctypes.data_as(fp)); R = np.concatenate(v.B).astype(np.float32); c = v.cam.astype(np.float32); o = np.empty((v.H, v.W, 3), np.uint8); L.render(v.W, v.H, c.ctypes.data_as(fp), R.ctypes.data_as(fp), C.c_float(v.f), C.c_float(t), C.c_float(S or 4.6 * v.W / 1080), o.ctypes.data_as(up)); return o

_r = np.random.default_rng(12); _st = cv2.GaussianBlur(np.tile(_r.random((720, 64)).astype(np.float32), (3, 3)), (0, 0), 2.2)[720:1440, 64:128]; _st = np.clip((_st - _st.mean()) / _st.std() * .5 + .5, 0, 1.6)
def rays(f, v, src, amt, t, reach=.9930, tint=(255, 250, 236)):
    """Light leaves the storm, squeezes past every pillar, sleeve and stone, and lands on the crowd. src: direction or world point."""
    if amt <= 0: return f
    k = 4; w, h = v.W // k, v.H // k; m = np.empty((h, w), np.uint8); L.skymask(v.W, v.H, k, m.ctypes.data_as(up)); X, U, F = v.B; d = np.array(src, float) - (v.cam if len(src) == 3 and max(map(abs, src)) > 5 else 0); q = d @ F
    if q <= .02: return f
    c = (w / 2 + v.f / k * (d @ X) / q, h / 2 - v.f / k * (d @ U) / q); R = float(max(math.hypot(c[0] - x, c[1] - y) for x in (0, w) for y in (0, h))); n = 360; P = cv2.warpPolar(m.astype(np.float32) / 255 + 1, (n, 720), c, R, cv2.WARP_POLAR_LINEAR | cv2.WARP_FILL_OUTLIERS); P = np.where(P < .99, .16, np.clip(P - 1, 0, 1)); acc = np.zeros(720, np.float32); O = np.empty_like(P); dec = reach ** (R / n * 1920 / v.H * 2.0); sc = 480 / h
    s1 = _st[:, int(t * 3) % 64] * (1 - (t * 3) % 1) + _st[:, (int(t * 3) + 1) % 64] * ((t * 3) % 1); s2 = np.roll(_st[:, 9], int(t * 9)); st = .35 + .9 * s1 * (.4 + s2)
    for i in range(n): acc = acc * dec + P[:, i] * (1 - dec) * 2.1; O[:, i] = acc
    O *= st[:, None]; r = cv2.warpPolar(O, (w, h), c, R, cv2.WARP_POLAR_LINEAR | cv2.WARP_INVERSE_MAP | cv2.WARP_FILL_OUTLIERS); r = cv2.GaussianBlur(r, (0, 0), 1.2 * h / 480); r = cv2.resize(np.clip(r * amt, 0, .86), (v.W, v.H), interpolation=cv2.INTER_LINEAR); vm = np.empty((v.H, v.W), np.uint8); L.voidmask(v.W, v.H, vm.ctypes.data_as(up)); r *= 1 - cv2.GaussianBlur(vm, (0, 0), 1.5).astype(np.float32) / 255; A = cv2.merge([r, r, r]); return cv2.convertScaleAbs(cv2.add(cv2.multiply(f.astype(np.float32), 1 - A), A * np.float32(tint)))
def shock(f, v, p, u, amt=1.0):
    """The blow itself: a ring of bent air running out from the point it struck."""
    if not 0 <= u < .9: return f
    c, _ = v.at(p); k = 4; h, w = v.H // k, v.W // k; y, x = np.mgrid[:h, :w].astype(np.float32); dx, dy = x * k - c[0], y * k - c[1]; r = np.sqrt(dx * dx + dy * dy) + 1; R = v.H * (1.35 * u ** .75); wd = v.H * (.035 + .05 * u); g = np.exp(-((r - R) / wd) ** 2) * amt * (1 - u / .9); s = g * v.H * .022; mx = cv2.resize(np.float32(x * k - dx / r * s), (v.W, v.H)); my = cv2.resize(np.float32(y * k - dy / r * s), (v.W, v.H)); f = cv2.remap(f, mx + (k - 1) * 0, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); g = cv2.resize(np.float32(g * .42), (v.W, v.H)); A = cv2.merge([g, g, g]); return cv2.convertScaleAbs(f.astype(np.float32) * (1 - A) + 248 * A)
def grade(f, v, k=.5, c=(.5, .42)):
    """The edges of the picture fall away into the dark."""
    y, x = np.mgrid[:48, :27].astype(np.float32); q = 1 - k * np.clip(((x / 26 - c[0]) ** 2 * 1.5 + (y / 47 - c[1]) ** 2 * 1.5) * 1.7 - .16, 0, 1); q = cv2.resize(q, (v.W, v.H), interpolation=cv2.INTER_CUBIC); return cv2.convertScaleAbs(cv2.multiply(f.astype(np.float32), cv2.merge([q, q, q])))
