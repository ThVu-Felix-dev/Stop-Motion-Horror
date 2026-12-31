"""MOON SEA. Ten seconds.  0-3 a child lifts a lantern and the sea begins to glow: a call.  3-7 what heard it leaps across the moon.
7-10 it falls, a ring of light runs over the water and lifts the boat, the sparks climb and stay as stars: an answer."""
import bpy, math, numpy as np, cv2, sky
from sea import Sea, fan, sm
FPS, END = 24, 10.0; FR = int(FPS * END); TAU = 2 * math.pi
Vn = lambda a: a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-9)
def key(t, *k): 
    from scipy.interpolate import PchipInterpolator as I
    a = np.array([[q[0], *np.atleast_1d(q[1])] for q in k], float); r = I(a[:, 0], a[:, 1:])(np.clip(t, a[0, 0], a[-1, 0])); return r if r.shape[-1] > 1 else r[..., 0]


# ------------------------------------------------------------------ what happens
SEA = Sea(); BOAT = np.array([.35, 15.5]); LW = 46.0; YW = 66.0
def cam(t): return np.array([key(t, (0, -.5), (10, .25)), key(t, (0, -1.5), (3.2, 1.4), (10, 3.2)), key(t, (0, .95), (3, 1.55), (7, 2.6), (10, 3.9))]), float(key(t, (0, 8.0), (2.6, 13.), (5, 18.), (7.4, 16.), (9.2, 17.4), (10, 17.8)))
# the leap: an arch, the body runs along it like a train along a rail
_x = np.linspace(-1.9, 1.9, 1600); ARC = np.stack([_x * 21.5 - .5, np.full(1600, YW), 25.5 * (1 - np.abs(_x) ** 2.0)], 1); ARC[:, 2] = np.maximum(ARC[:, 2], -45); ARC[:, 1] += 3.2 * np.sin(_x * .9); _s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ARC, axis=0), axis=1))]; s_out = np.interp(-1, _x, _s); s_in = np.interp(1, _x, _s)
T_OUT, T_IN = 3.15, 6.55
def nose(t): return key(t, (0, s_out - 60), (T_OUT, s_out), (4.15, s_out + 28), (5.3, s_out + 50), (T_IN, s_in), (7.75, s_in + LW + 3), (10, s_in + 60))
def along(s): return np.stack([np.interp(s, _s, ARC[:, i]) for i in range(3)], -1)
OUT, IN = along(s_out), along(s_in); T_TAIL = 5.0
def ring(t): return 31 * max(0, t - 6.9) ** .93
def under(t): return np.array([key(t, (.5, 2.), (1.2, 1.4), (2.0, -1.5), (3.1, OUT[0])), key(t, (.5, -7), (1.2, 7), (2.0, 26), (3.1, OUT[1]))]), float(sm(t, .55, .95) * (1 - sm(t, 3.2, 3.9)))


def swell(x, y, t):
    """what the visitor does to the water: (height, light)"""
    h = np.zeros_like(x); g = np.zeros_like(x); p, k = under(t); d = np.hypot((x - p[0]) / 1.0, (y - p[1]) / 2.1); h += .42 * k * np.exp(-(d / 4.2) ** 2); q = under(min(t, 3.0) + .05)[0] - under(min(t, 3.0))[0]; q = q / (np.hypot(*q) + 1e-6); ly = -((x - p[0]) * q[0] + (y - p[1]) * q[1]) / 22 + .35; lx = np.abs((x - p[0]) * q[1] - (y - p[1]) * q[0]); w = np.interp(ly, [-.03, 0, .06, .22, .36, .6, .8, .92, 1.02], [.0, .5, 1.5, 2.2, 2.3, 1.6, .7, .4, .2]); G = 1 - sm(lx - w, -.35, .9); G *= sm(ly, -.05, .02) * (1 - sm(ly, 1., 1.05)); G = np.maximum(G, (1 - sm(np.abs(ly - .27 - lx * .030), .025, .065)) * (1 - sm(lx, 6.0, 7.4))); G = np.maximum(G, (1 - sm(np.abs(ly - .97 - lx * .012), .02, .055)) * (1 - sm(lx, 3.0, 4.0))); g += k * (1.15 * G + .22 * np.exp(-(d / 5) ** 2))
    d = np.hypot(x - OUT[0], y - OUT[1]); u = sm(t, 2.5, 3.3) * (1 - sm(t, 3.4, 4.6)); h += 4.2 * u * np.exp(-(d / 5.5) ** 2); a = max(0, t - 3.2); g += sm(t, 2.4, 3.3) * np.exp(-(d / (6 + 5 * a)) ** 2) * (1 - .8 * sm(t, 5, 8)) * 1.4; h += .7 * np.exp(-((d - 9 * a) / 2.4) ** 2) * (a > 0) * np.exp(-a * .7)
    d = np.hypot(x - IN[0], y - IN[1]); a = t - 6.55; h += (-2.6 * sm(t, 6.6, 7.2) * (1 - sm(t, 7.2, 8.3)) + 4.8 * sm(t, 7.3, 7.9) * (1 - sm(t, 7.9, 8.9))) * np.exp(-(d / 5) ** 2); g += sm(t, 6.5, 7.) * np.exp(-(d / (7 + 6 * max(0, a))) ** 2) * (1.7 - .9 * sm(t, 8, 10))
    r = ring(t); k = sm(t, 6.9, 7.2); w = 2.2 + .045 * r; h += k * (1.9 * np.exp(-r / 48) + .35) * np.exp(-((d - r) / w) ** 2); g += k * (1.5 * np.exp(-((d - r) / (w * .8)) ** 2) + .55 * np.exp(-np.clip(r - d, 0, 999) / (8 + r * .3)) * (d < r)); g += .30 * k * np.exp(-((d - r * .62) / (w * .7)) ** 2); return h, g


# ------------------------------------------------------------------ small tools
def mk(name, V, F, mat=None, smooth=True):
    m = bpy.data.meshes.new(name); m.vertices.add(len(V)); m.vertices.foreach_set("co", np.asarray(V, np.float32).ravel()); F = np.asarray(F, np.int32); k = F.shape[1]; m.loops.add(F.size); m.loops.foreach_set("vertex_index", F.ravel()); m.polygons.add(len(F)); m.polygons.foreach_set("loop_start", np.arange(0, F.size, k, dtype=np.int32)); m.update(calc_edges=True)
    if smooth: m.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); mat and m.materials.append(mat); return o
def attr(o, name, v):
    d = o.data; k = "FLOAT" if v.ndim == 1 else "FLOAT_COLOR"; a = d.attributes.get(name) or d.attributes.new(name, k, "POINT"); a.data.foreach_set("value" if v.ndim == 1 else "color", np.asarray(v, np.float32).ravel())
def put(o, V): o.data.vertices.foreach_set("co", np.asarray(V, np.float32).ravel()); o.data.update()
def tube(P, R, n=14, flat=1.0):
    P = np.asarray(P, float); R = np.broadcast_to(np.asarray(R, float), (len(P),)); T = Vn(np.gradient(P, axis=0)); up = np.array([0, 0, 1.]) if abs(T[:, 2]).mean() < .8 else np.array([0, 1., 0]); A = Vn(np.cross(T, up)); B = np.cross(A, T); a = np.linspace(0, TAU, n, endpoint=False); V = P[:, None] + (A[:, None] * np.cos(a)[None, :, None] + B[:, None] * np.sin(a)[None, :, None] * flat) * R[:, None, None]; return V.reshape(-1, 3), quads(len(P), n)
def quads(m, n, wrap=True): i = np.arange(m * n).reshape(m, n); j = np.roll(i, -1, 1) if wrap else None; return np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4) if wrap else np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
def join(*L):
    V, F, n = [], [], 0
    for v, f in L: V.append(v); F.append(np.asarray(f) + n); n += len(v)
    return np.concatenate(V), np.concatenate(F)
def ball(c, r, n=14):
    r = np.broadcast_to(r, 3); a = np.linspace(0, math.pi, n); b = np.linspace(0, TAU, n * 2, endpoint=False); return np.stack([np.outer(np.sin(a), np.cos(b)) * r[0] + c[0], np.outer(np.sin(a), np.sin(b)) * r[1] + c[1], np.outer(np.cos(a), np.ones(n * 2)) * r[2] + c[2]], -1).reshape(-1, 3), quads(n, n * 2)
class Nodes:
    def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.n = s.m.node_tree.nodes; s.l = s.m.node_tree.links; s.p = s.n.get("Principled BSDF"); s.o = s.n["Material Output"]
    def add(s, t, **k):
        q = s.n.new("ShaderNode" + t); [setattr(q, a, b) for a, b in k.items()]; return q
    def at(s, name, out="Fac"): return s.add("Attribute", attribute_name=name).outputs[out]
    def link(s, a, b): s.l.new(a, b)
    def ma(s, op, *v):
        q = s.add("Math", operation=op)
        for i, x in enumerate(v): s.link(x, q.inputs[i]) if hasattr(x, "node") else setattr(q.inputs[i], "default_value", x)
        return q.outputs[0]
    def ramp(s, f, *st):
        q = s.add("ValToRGB"); e = q.color_ramp.elements
        for i, (p, c) in enumerate(st): x = e[i] if i < 2 else e.new(p); x.position = p; x.color = (*c, 1)
        s.link(f, q.inputs[0]); return q.outputs[0]
def glow_mat(name, col, k):
    m = Nodes(name); e = m.add("Emission"); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = k; m.link(e.outputs[0], m.o.inputs[0]); return m.m


# ------------------------------------------------------------------ the visitor
NU, NV = 420, 176
def whale_rest():
    """u along the body, v around. Returns local coordinates (s back from the nose, side, up) and what glows on the skin."""
    u = np.linspace(0, 1, NU) ** 1.3; v = np.linspace(0, TAU, NV, endpoint=False); U, V = np.meshgrid(u, v, indexing="ij")
    w = np.interp(u, [0, .015, .05, .12, .22, .34, .48, .62, .75, .86, .93, 1], [.002, .026, .043, .062, .082, .092, .084, .062, .037, .019, .011, .008]); tp = np.interp(u, [0, .015, .05, .12, .2, .32, .48, .62, .75, .86, .93, 1], [.002, .018, .027, .036, .052, .074, .076, .060, .041, .027, .019, .012]); bt = np.interp(u, [0, .015, .05, .12, .22, .33, .48, .62, .75, .86, .93, 1], [.002, .024, .046, .080, .108, .104, .084, .058, .037, .025, .018, .011])
    from scipy.ndimage import gaussian_filter1d as gf; w, tp, bt = [gf(a, 5, mode="nearest") for a in (w, tp, bt)]; c, s_ = np.cos(V), np.sin(V); R = np.where(s_ > 0, tp[:, None], bt[:, None]); X = w[:, None] * np.sign(c) * np.abs(c) ** .92; Z = R * np.sign(s_) * np.abs(s_) ** .96
    ven = np.clip(-s_, 0, 1); gz = sm(ven, .18, .5) * sm(U, .015, .05) * (1 - sm(U, .44, .56)); ph = V * 21; gr = np.abs(np.sin(ph)) ** .55; k = 1 - .052 * gz * (1 - gr); X = X * k; Z = Z * k
    r = np.random.default_rng(5); bump = np.zeros_like(X)
    for _ in range(46):
        a, b = r.uniform(.012, .15), r.choice([1, -1]) * r.uniform(0, 1.15) + math.pi / 2; bump += .0019 * np.exp(-((U - a) / .0055) ** 2 - (((V - b + math.pi) % TAU - math.pi) / .13) ** 2)
    fin = .026 * np.exp(-((U - .665) / .030) ** 2) * np.clip(1 - np.abs(V - math.pi / 2) / .22, 0, 1) * (1 + .5 * sm(U, .64, .69)); Z += bump * s_ + fin; X += bump * c
    glow = np.zeros_like(X); hue = np.zeros_like(X); li = np.exp(-((np.abs(np.sin(ph)) - 0) / .17) ** 2) * gz; glow += .62 * li * (.5 + .5 * sm(ven, .2, .8)); hue += .12 * li
    for j in range(170):                                       # a sky of its own on the flanks, along three rivers
        q = j % 3; a = r.uniform(.05, .93); side = r.choice([0, math.pi]); lift = (.50 * math.sin(a * 7 + q * 2) + .32 * (q - 1) + r.normal(0, .10)); b = lift if side == 0 else math.pi - lift; z = r.uniform(.0014, .0046) * (1.4 if r.random() < .12 else 1); e = np.exp(-(((U - a) / z) ** 2 + (((V - b + math.pi) % TAU - math.pi) * w[:, None] / z) ** 2)); glow = np.maximum(glow, e * r.uniform(.7, 1.6)); hue = np.where(e > .2, r.choice([.05, .35, .65, 1.0]), hue)
    for q in range(3):
        for side in (0, math.pi): lift = .50 * np.sin(U * 7 + q * 2) + .32 * (q - 1); b = lift if side == 0 else math.pi - lift; d = np.abs((V - b + math.pi) % TAU - math.pi) * w[:, None]; e = np.exp(-(d / .0014) ** 2) * sm(U, .04, .12) * (1 - sm(U, .84, .95)) * (.55 + .45 * np.sin(U * 60 + q)); hue = np.where(e > glow, .25 + .3 * q, hue); glow = np.maximum(glow, .36 * e)
    for side in (0, math.pi): b = -.30 if side == 0 else math.pi + .30; e = np.exp(-(((U - .148) / .0036) ** 2 + (((V - b + math.pi) % TAU - math.pi) * .066 / .0040) ** 2)); glow = np.maximum(glow, 2.2 * e); hue = np.where(e > .15, 2.0, hue)
    return np.stack([U, X, Z], -1).reshape(-1, 3), quads(NU, NV), glow.ravel(), hue.ravel(), ven.ravel()
def fin_rest(kind, side):
    """a flat blade: (s, side, up) in body lengths"""
    m, n = 60, 34; a = np.linspace(0, 1, m); b = np.linspace(0, TAU, n, endpoint=False)
    if kind == "arm": ch = np.interp(a, [0, .08, .3, .6, .85, 1], [.030, .036, .038, .030, .018, .002]); ax = np.stack([.235 + .16 * a ** 1.25, side * (.070 + .245 * a - .05 * a * a), -.052 - .085 * a + .05 * a * a], 1); lead = 1 + .11 * np.abs(np.sin(a * 27)) * (a < .95); th = .011 * (1 - .75 * a)
    else: ch = np.interp(a, [0, .15, .45, .8, 1], [.045, .046, .038, .018, .0015]); ax = np.stack([.965 + .060 * a ** 1.8, side * .165 * a, .004 + .012 * a], 1); lead = np.ones(m); th = .008 * (1 - .75 * a)
    c = np.cos(b); f = np.where(c < 0, c * lead[:, None], c * (1 + .0 * a[:, None])); V = np.stack([ax[:, :1] + ch[:, None] * f * .9, np.repeat(ax[:, 1:2], n, 1), ax[:, 2:3] + th[:, None] * np.sin(b)[None]], -1); r = np.random.default_rng(3 + (side > 0) + 2 * (kind == "arm")); g = np.zeros((m, n)); A = np.repeat(a[:, None], n, 1); C = np.repeat(c[None], m, 0); 
    for _ in range(26): p, q = r.uniform(.05, .95), r.uniform(-.8, .8); g = np.maximum(g, np.exp(-((A - p) / .012) ** 2 - ((C - q) / .10) ** 2) * r.uniform(.6, 1.3))
    g = np.maximum(g, .8 * np.exp(-((C + 1) / .06) ** 2) * sm(A, .02, .2)); return V.reshape(-1, 3), quads(m, n), g.ravel(), (A * .8 + .1).ravel()
class Whale:
    def __init__(s, mat):
        L = [whale_rest()[:4]]; s.part = [np.zeros(len(L[0][0]))]
        for k, (kind, side) in enumerate((("arm", 1), ("arm", -1), ("fluke", 1), ("fluke", -1))): L.append(fin_rest(kind, side)); s.part.append(np.full(len(L[-1][0]), 1 + k))
        V, F = join(*[(q[0], q[1]) for q in L]); s.q = V; s.part = np.concatenate(s.part); s.g = np.concatenate([q[2] for q in L]); s.o = mk("whale", V, F, mat); attr(s.o, "glow", s.g); attr(s.o, "hue", np.concatenate([q[3] for q in L])); attr(s.o, "belly", np.r_[whale_rest()[4], np.zeros(len(V) - NU * NV)])
    def pose(s, t):
        q = s.q.copy(); a = s.part; beat = math.sin(TAU * .52 * (t - 3.3)); open_ = float(key(t, (3.2, -.55), (4.1, .10), (5.2, .62), (6.4, .15), (7.2, -.4)))
        for side, k in ((1, 1), (-1, 2)):
            m = a == k; y = q[m, 1] * side - .068; z = q[m, 2] + .052; an = open_ * (1 + .1 * side) + .10; q[m, 1] = side * (.068 + y * math.cos(an) - z * math.sin(an)); q[m, 2] = -.052 + y * math.sin(an) + z * math.cos(an)
        n = nose(t); S = n - q[:, 0] * LW; P = along(S); T = Vn(along(S + .2) - along(S - .2)); side = np.array([0, 1., 0]); up = Vn(np.cross(T, side)); up *= np.where(up[:, 2:] < 0, 1, 1); u = q[:, 0:1]; P = P + up * (LW * .030 * beat * np.clip(u - .35, 0, 1) ** 1.6 * 3 + 0); 
        ro = float(key(t, (3.0, .05), (4.6, .42), (5.8, .85), (7.4, 1.25))) * (1 - .35 * u); y, z = q[:, 1:2], q[:, 2:3]; Y = y * np.cos(ro) - z * np.sin(ro); Z = y * np.sin(ro) + z * np.cos(ro); lat = Vn(np.cross(up, T)); W = P + (lat * Y + up * Z) * LW; put(s.o, W); s.W = W; return W


# ------------------------------------------------------------------ boat, child, lantern
def boat_parts():
    L = 3.7; a = np.linspace(0, 1, 40); b = np.linspace(-1, 1, 23); W = .74 * np.sin(np.pi * a) ** .60; sheer = .40 + .46 * np.abs(2 * a - 1) ** 3; ke = -.20 + .62 * np.abs(2 * a - 1) ** 7; o = np.sign(b)[None] * np.abs(b)[None] ** .72; X = W[:, None] * o; Y = np.repeat(((a - .5) * L * (1.03))[:, None], 23, 1); Z = ke[:, None] + (sheer - ke)[:, None] * np.abs(b)[None] ** 2.5; out = np.stack([X, Y, Z], -1); inn = np.stack([X * .92, Y * .975, np.maximum(Z + .035, -.02)], -1); q = quads(40, 23, False); parts = [(out.reshape(-1, 3), q), (inn.reshape(-1, 3), q[:, ::-1])]
    for s in (0, -1): parts.append(tube(out[:, s] + [0, 0, .01], .035, 8))
    for j in range(3, 38, 5): parts.append(tube(inn[j, 1:-1], .018, 6))
    for y in (-.85, .15, 1.0): w = .92 * float(np.interp((y / L) + .5, a, W)) * .93; parts.append(tube([(-w, y, .20), (w, y, .20)], .10, 8, .22))
    parts.append(tube([(.62, -.1, .44), (1.0, .55, .30), (1.75, 1.75, -.05)], .022, 8)); return join(*parts)
def child(t):
    """seen from behind, standing; the arm goes up between 0.9 and 2.0, and stays"""
    k = float(sm(t, .15, 1.0)); wow = float(sm(t, 3.6, 4.6)); sway = .02 * math.sin(t * 1.7); z0 = .24; H = np.array([.0 + sway, .02 - .05 * wow, z0 + 1.04]); coat = tube([(0, 0, z0 + .18), (0, 0, z0 + .30), (0, .01, z0 + .55), (sway, .01, z0 + .80), (sway, .0, z0 + .885)], [.235, .225, .175, .135, .055], 22); leg = [tube([(q * .075, 0, z0 - .02), (q * .07, 0, z0 + .22)], [.055, .06], 10) for q in (-1, 1)]; boot = [ball((q * .078, .03, z0 + .02), (.06, .10, .05), 8) for q in (-1, 1)]
    hood = ball(H, (.135, .14, .150), 16); tip = tube([H + [0, -.06, .09], H + [0, -.13, .145], H + [0, -.21, .13]], [.085, .045, .008], 12); sh = np.array([.115 + sway, .0, z0 + .80]); up = np.array([.27, .10, z0 + 1.42]) * k + np.array([.25, .12, z0 + .50]) * (1 - k); el = (sh + up) / 2 + np.array([.07, .0, -.05]); arm = tube([sh, el, up], [.058, .05, .040], 12); s2 = np.array([-.115 + sway, 0, z0 + .80]); arm2 = tube([s2, s2 + [-.075, .02, -.16], s2 + [-.055, .06, -.33]], [.058, .05, .042], 12)
    sc = tube([H + [-.09, .03, -.125], H + [0, -.10, -.135], H + [.09, .03, -.125]], .048, 10); w = .16 * math.sin(t * 3.1); end = tube([H + [.03, -.12, -.14], H + [.06 + .10 * w, -.19, -.25], H + [.10 + .3 * w, -.21, -.38]], [.045, .042, .034], 10, .4); hang = up + np.array([.15 + .03 * math.sin(t * 2.3), -.04, -.17]); return join(coat, hood, tip, arm, arm2, *leg, *boot), join(sc, end), up, hang
def lamp(up, c):
    r = [tube([up + [-.03, 0, .02], up + [.15, -.03, .05]], .012, 6), tube([up + [.15, -.03, .05], c + [0, 0, .13]], .006, 5), tube([c + [0, 0, .100], c + [0, 0, .140]], [.105, .02], 10), tube([c + [0, 0, -.120], c + [0, 0, -.095]], .092, 10)]; r += [tube([c + [.082 * math.cos(a), .082 * math.sin(a), -.10], c + [.082 * math.cos(a), .082 * math.sin(a), .11]], .006, 5) for a in np.arange(4) * TAU / 4 + .5]; return join(*r)
def ride(t):
    x, y = BOAT; f = lambda a, b: SEA.height(a, b, t) * .8 + float(swell(np.float32([[a]]), np.float32([[b]]), t)[0][0, 0]); h, hx, hy = f(x, y), f(x + .7, y) - f(x - .7, y), f(x, y + 1.6) - f(x, y - 1.6); ry, rx = -math.atan2(hx, 1.4) * .75, math.atan2(hy, 3.2) * .8; ya = -.30 + .10 * sm(t, 2, 6); cz, sz, cx, sx, cy, sy = math.cos(ya), math.sin(ya), math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry); M = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); return M, np.array([x, y, h + .10])


# ------------------------------------------------------------------ spray: every drop knows when it was born
class Spray:
    def __init__(s, whale):
        r = np.random.default_rng(12); P, V, B, L, Z, C, K = [], [], [], [], [], [], []
        def add(p, v, b, l, z, c, k): [q.append(np.asarray(a, np.float32)) for q, a in zip((P, V, B, L, Z, C, K), (p, v, b, l, z, c, np.broadcast_to(k, len(b))))]
        def crown(c, n, t0, t1, up, out, rad, z, hue): a = r.uniform(0, TAU, n); q = r.random(n) ** .5; b = t0 + (t1 - t0) * r.random(n) ** 1.6; e = r.random(n) ** 1.5; add(np.stack([c[0] + rad * q * np.cos(a), c[1] + rad * q * np.sin(a) * .8, np.full(n, -.2)], 1), np.stack([np.cos(a) * out * (.3 + q) * r.uniform(.3, 1.1, n), np.sin(a) * out * (.3 + q) * r.uniform(.3, 1.1, n), up * (.25 + .85 * e)], 1), b, r.uniform(1.4, 3.6, n), z * (.22 + 1.5 * r.random(n) ** 5), np.clip(hue + r.normal(0, .22, n), 0, 1.2), 0)
        crown(OUT, 30000, 3.02, 3.9, 19, 6.5, 5.4, .060, .10); crown(OUT, 16000, 3.7, 5.1, 11, 4.5, 4.6, .05, .3); crown(IN, 30000, 6.45, 7.3, 16, 7.5, 5.2, .060, .2); crown(IN, 40000, 7.25, 8.1, 27, 9.5, 5.8, .066, .5)
        n = 40000; b = np.sort(r.uniform(3.3, 7.3, n)); k = r.integers(0, NU * NV, n); p = np.zeros((n, 3)); v = np.zeros((n, 3))                 # water that streams off the skin
        for i0 in range(0, n, 260):
            sl = slice(i0, i0 + 260); t = b[i0]; W0 = whale.pose(t)[k[sl]].copy(); W1 = whale.pose(t + .03)[k[sl]]; p[sl] = W0; v[sl] = (W1 - W0) / .03
        ok = p[:, 2] > .3; add(p[ok], v[ok] * .55 + r.normal(0, .8, (ok.sum(), 3)), b[ok], r.uniform(.8, 2.4, ok.sum()), .036 * (.25 + 1.3 * r.random(ok.sum()) ** 4), r.choice([.05, .2, .4, .9], ok.sum()), 0)
        n = 5200; a = r.uniform(0, TAU, n); q = 2 + 26 * r.random(n) ** .8; add(np.stack([IN[0] * .75 + q * np.cos(a) * 1.0, IN[1] - 6 + q * np.sin(a), np.zeros(n)], 1), np.stack([r.normal(0, .5, n), r.normal(0, .5, n), r.uniform(5, 17, n)], 1), 7.0 + q / 31 + r.random(n) * 1.3, np.full(n, 9.), .10 * r.uniform(.4, 1, n), r.choice([.0, .9, 1.4, 1.5], n), 1)   # sparks that climb and stay
        n = 500; add(np.stack([r.uniform(-7, 7, n), r.uniform(2, 26, n), np.zeros(n)], 1), np.stack([r.normal(0, .15, n), r.normal(0, .15, n), r.uniform(.25, .8, n)], 1), r.uniform(-1, 9, n), r.uniform(1.5, 3, n), .011 * r.uniform(.5, 1.2, n), r.choice([.05, .3, 1.4], n), 2)   # breath of the water near the boat
        n = 3000; w = whale_rest()[0]; f = [fin_rest(k_, -1)[0] for k_ in ("arm", "fluke")]; nv = np.arange(len(w)) % NV; edge = np.where((np.abs(nv - NV / 4) < 4) | (np.abs(nv - 3 * NV / 4) < 4))[0]; g_ = whale_rest()[2]; star = np.where((g_ > .55) & (nv < NV // 2 + 20))[0]; q = np.concatenate([w[r.choice(edge, 1500)][:, [0, 2]], w[r.choice(star, 850)][:, [0, 2]], np.stack([f[0][:, 0], -.07 - .40 * np.abs(f[0][:, 1] + .07)], 1)[r.integers(0, len(f[0]), 400)], np.stack([f[1][:, 0] + .02, f[1][:, 2] + .55 * np.abs(f[1][:, 1])], 1)[r.integers(0, len(f[1]), 250)]]); th = np.radians(38 - 80 * q[:, 0]); R_ = 22.6 + 47 * q[:, 1]; az, el = np.radians(sky.MOON[0] + 1 + R_ * np.sin(th)), np.radians(sky.MOON[1] + R_ * np.cos(th)); D = 420.
        s.goal = np.stack([D * np.sin(az) * np.cos(el), D * np.cos(az) * np.cos(el), D * np.sin(el)], 1) + cam(9.8)[0] + r.normal(0, .5, (n, 3)); a = r.uniform(0, TAU, n); q2 = 1 + 20 * r.random(n) ** .8; add(np.stack([IN[0] * .7 + q2 * np.cos(a), IN[1] - 6 + q2 * np.sin(a), np.zeros(n)], 1), np.stack([r.normal(0, 1, n), r.normal(0, 1, n), r.uniform(12, 26, n)], 1), 6.9 + q2 / 40 + .5 * r.random(n), np.full(n, 9.), .11 * r.uniform(.5, 1, n), r.choice([.98, 1.0, 1.05, 1.0, .72], n), 3)   # the ones that remember its shape
        s.P, s.V, s.B, s.L, s.Z, s.C, s.K = [np.concatenate(q) for q in (P, V, B, L, Z, C, K)]; s.r = r.uniform(0, TAU, len(s.B)).astype(np.float32); print("drops", len(s.B))
    def at(s, t):
        T = t - s.B; m = (T > 0) & (T < s.L); T = T[m][:, None]; K = s.K[m]; gl = np.zeros((len(K), 3), np.float32); gl[K == 3] = s.goal[(np.where(m)[0] - (len(s.B) - len(s.goal)))[K == 3]]; tb = s.B[m][:, None]
        def w(T): g = np.where(K == 0, -9.81, 0)[:, None] * np.float32([[0, 0, 1]]); d = np.where(K == 0, .22, np.where(K == 1, .42, .3))[:, None]; e = (1 - np.exp(-d * T)) / d; q = s.P[m] + s.V[m] * e + g * (T - e) / d; ph = s.r[m][:, None]; q = q + np.where(K > 0, .5, 0)[:, None] * np.where(K == 2, .2, 1)[:, None] * np.concatenate([np.sin(T * 1.3 + ph), np.cos(T * 1.1 + ph * 2), 0 * T], 1); e3 = np.where(K == 3, 1, 0)[:, None] * sm(tb + T, tb + .25, 9.0 + .35 * np.sin(ph * 5)) ** 1.15; return q * (1 - e3) + gl * e3
        a, b = w(T), w(np.maximum(T - .020, 0)); f = np.clip(T[:, 0] / .06, 0, 1) * np.clip((s.L[m] - T[:, 0]) / .5, 0, 1); tw = np.where((K == 1) | (K == 3), .62 + .38 * np.sin(t * 7 + s.r[m] * 9), 1); ok = a[:, 2] > -.6; return a[ok], b[ok], (np.where(K == 3, np.maximum(s.Z[m] * .45, np.linalg.norm(a, axis=1) * .00085 * (s.Z[m] / .08)), s.Z[m]) * f ** .5)[ok], s.C[m][ok], (f * tw * np.where(K == 3, 2.8, np.where(K == 1, 2.4, np.where(K == 2, 1.4, 1))))[ok]


# ------------------------------------------------------------------ everything in Blender
HUE = [(0, (.05, .75, 1.0)), (.18, (.06, 1.0, .80)), (.36, (.16, .38, 1.0)), (.55, (.60, .20, 1.0)), (.72, (1.0, .16, .60)), (1.0, (1.0, .58, .20))]
class Stage:
    def __init__(s, w, h, spp, rows=1050, cols=820):
        bpy.ops.wm.read_factory_settings(use_empty=True); S = s.S = bpy.context.scene; S.render.engine = "CYCLES"; C = S.cycles; C.samples = spp; C.use_denoising = True; C.max_bounces = 4; C.glossy_bounces = 3; C.diffuse_bounces = 1; C.transmission_bounces = 0; C.transparent_max_bounces = 128; C.sample_clamp_indirect = 6; C.sample_clamp_direct = 40; C.use_adaptive_sampling = True; C.adaptive_threshold = .02; S.render.resolution_x, S.render.resolution_y = w, h; S.view_settings.view_transform = "Raw"; S.render.image_settings.file_format = "OPEN_EXR"; S.render.image_settings.color_mode = "RGB"; S.render.use_persistent_data = False
        W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True; W.node_tree.nodes["Background"].inputs[0].default_value = (.012, .016, .050, 1)
        c = bpy.data.cameras.new("c"); s.cam = bpy.data.objects.new("c", c); S.collection.objects.link(s.cam); S.camera = s.cam; c.sensor_fit = "VERTICAL"; c.sensor_height = 36; c.lens = 25; c.clip_start = .05; c.clip_end = 30000
        s.sky(); s.water(rows, cols); s.whale = Whale(s.skin()); s.spray = Spray(s.whale); s.people(); s.lights(); s.drops = s.drop_mat()
    def image(s, name, a):
        im = bpy.data.images.new(name, a.shape[1], a.shape[0], float_buffer=True, alpha=True); im.colorspace_settings.name = "Non-Color"; s.fill(im, a); return im
    def fill(s, im, a): b = np.ones(a.shape[:2] + (4,), np.float32); b[..., :3] = a[::-1] if a.ndim == 3 else a[::-1, :, None]; im.pixels.foreach_set(b.ravel()); im.update()
    def sky(s):
        n, m, R = 96, 64, 9000.; a = np.radians(np.linspace(-sky.AZ, sky.AZ, n)); e = np.radians(np.linspace(sky.EL0, sky.EL1, m)); A, E = np.meshgrid(a, e); V = np.stack([R * np.sin(A) * np.cos(E), R * np.cos(A) * np.cos(E), R * np.sin(E)], -1); m_ = s.skm = Nodes("sky"); s.dome = mk("dome", V.reshape(-1, 3), quads(m, n, False), m_.m); uv = s.dome.data.uv_layers.new(name="u"); li = np.empty(len(s.dome.data.loops), np.int32); s.dome.data.loops.foreach_get("vertex_index", li); U = np.stack([(li % n) / (n - 1), (li // n) / (m - 1)], 1); uv.data.foreach_set("uv", U.astype(np.float32).ravel())
        tx = lambda im: (lambda q: (setattr(q, "image", im), setattr(q, "extension", "EXTEND"), q)[2])(m_.add("TexImage")); b = tx(s.image("base", sky.base())); s.aur = s.image("aur", sky.aurora(0)); au = tx(s.aur); cl, nz = sky.clouds(); ci = tx(s.image("cl", np.dstack([cl, nz, cl]))); uvn = m_.add("UVMap"); s.slide = m_.add("Mapping"); s.slide.inputs["Scale"].default_value = (.90, 1, 1); m_.link(uvn.outputs[0], s.slide.inputs[0]); m_.link(s.slide.outputs[0], ci.inputs[0])
        sp = m_.add("SeparateColor"); m_.link(ci.outputs[0], sp.inputs[0]); mx = m_.add("Mix", data_type="RGBA"); m_.link(m_.ma("MULTIPLY", sp.outputs[0], .86), mx.inputs[0]); m_.link(b.outputs[0], mx.inputs[6]); bl = m_.add("Mix", data_type="RGBA"); bl.inputs[0].default_value = .16; m_.link(m_.ramp(sp.outputs[1], (.35, (.022, .010, .045)), (.62, (.13, .040, .085)), (.75, (.34, .14, .12))), bl.inputs[6]); m_.link(b.outputs[0], bl.inputs[7]); m_.link(bl.outputs[2], mx.inputs[7]); ad = m_.add("Mix", data_type="RGBA", blend_type="ADD"); ad.inputs[0].default_value = 1; m_.link(mx.outputs[2], ad.inputs[6]); m_.link(au.outputs[0], ad.inputs[7]); em = m_.add("Emission"); m_.link(ad.outputs[2], em.inputs[0]); m_.link(em.outputs[0], m_.o.inputs[0]); s.dome.visible_shadow = False
        r = np.random.default_rng(2); k = 5200; a = np.radians(r.uniform(-60, 60, k)); e = np.radians(r.uniform(3, 78, k)); d = np.hypot(np.degrees(a) - sky.MOON[0], np.degrees(e) - sky.MOON[1]); ok = d > sky.MOON[2] + 1.5; a, e = a[ok], e[ok]; s.sp = np.stack([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)], 1) * 8500; mg = r.random(len(a)) ** 5; s.sr = 1.6 + 6.5 * mg; s.st = mk("stars", *s.dots(s.sp, s.sr), None, False); col = np.array([(.7, .82, 1), (1, .95, .9), (1, .72, .5), (.8, .7, 1)])[r.integers(0, 4, len(a))] * (1.0 + 7 * mg)[:, None]; attr(s.st, "c", np.repeat(np.c_[col, np.ones(len(a))], 6, 0)); q = Nodes("st"); e_ = q.add("Emission"); q.link(q.at("c", "Color"), e_.inputs[0]); q.link(e_.outputs[0], q.o.inputs[0]); s.st.data.materials.append(q.m); s.st.visible_glossy = False
    def dots(s, P, R): O = np.float32([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]); V = (P[:, None] + O[None] * R[:, None, None]).reshape(-1, 3); f = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]); return V, (f[None] + 6 * np.arange(len(P))[:, None, None]).reshape(-1, 3)
    def water(s, rows, cols):
        s.A, s.R, F = fan(rows, cols, .55, 7000, math.radians(33)); m = s.wm = Nodes("water"); p = m.p; p.inputs["IOR"].default_value = 1.333; s.sea = mk("sea", np.zeros((rows * cols, 3)), F, m.m)
        for a in ("glow", "crest", "rough", "far"): attr(s.sea, a, np.zeros(rows * cols))
        g = m.at("glow"); cr = m.at("crest"); fa = m.at("far"); tc = m.add("TexCoord"); n1 = m.add("TexNoise", noise_dimensions="4D"); n1.inputs["Scale"].default_value = 5.5; n1.inputs["Detail"].default_value = 5; s.n1 = n1; m.link(tc.outputs["Object"], n1.inputs["Vector"]); n2 = m.add("TexVoronoi", voronoi_dimensions="4D", feature="SMOOTH_F1"); n2.inputs["Scale"].default_value = 9; s.n2 = n2; m.link(tc.outputs["Object"], n2.inputs["Vector"]); sp = m.add("TexVoronoi"); sp.inputs["Scale"].default_value = 26; m.link(tc.outputs["Object"], sp.inputs["Vector"])
        cell = m.ma("POWER", n2.outputs["Distance"], 2.4); g2 = m.ma("MULTIPLY", g, m.ma("ADD", .16, m.ma("MULTIPLY", cell, 5.0))); pin = m.ma("MULTIPLY", m.ma("LESS_THAN", sp.outputs["Distance"], .16), m.ma("MULTIPLY", g, 2.6)); tot = m.ma("ADD", g2, pin)
        mx = m.add("Mix", data_type="RGBA"); m.link(cr, mx.inputs[0]); mx.inputs[6].default_value = (.002, .007, .026, 1); mx.inputs[7].default_value = (.004, .13, .17, 1); m.link(mx.outputs[2], p.inputs["Base Color"]); m.link(m.at("rough"), p.inputs["Roughness"]); b = m.add("Bump"); b.inputs["Distance"].default_value = .028; m.link(n1.outputs[0], b.inputs["Height"]); m.link(m.ma("MULTIPLY", m.ma("SUBTRACT", 1, fa), .32), b.inputs["Strength"]); m.link(b.outputs[0], p.inputs["Normal"])
        col = m.ramp(m.ma("MULTIPLY", tot, .42), (0, (0, 0, 0)), (.10, (.004, .045, .24)), (.30, (.010, .34, .80)), (.58, (.05, .95, .88)), (1.0, (.72, 1.25, 1.1))); ad = m.add("Mix", data_type="RGBA", blend_type="ADD"); ad.inputs[0].default_value = 1; m.link(col, ad.inputs[6]); sc = m.add("Mix", data_type="RGBA", blend_type="MULTIPLY"); sc.inputs[0].default_value = 1; m.link(m.ramp(cr, (0, (0, 0, 0)), (.45, (.001, .018, .035)), (1, (.010, .16, .19))), ad.inputs[7]); m.link(ad.outputs[2], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = 1.15
        em = m.add("Emission"); em.inputs[0].default_value = (.105, .032, .085, 1); ms = m.add("MixShader"); m.link(m.ma("MULTIPLY", m.ma("POWER", fa, 5.), .92), ms.inputs[0]); m.link(p.outputs[0], ms.inputs[1]); m.link(em.outputs[0], ms.inputs[2]); m.link(ms.outputs[0], m.o.inputs[0])
    def skin(s):
        m = Nodes("skin"); p = m.p; tc = m.add("TexCoord"); n = m.add("TexNoise"); n.inputs["Scale"].default_value = .8; n.inputs["Detail"].default_value = 8; mx = m.add("Mix", data_type="RGBA"); m.link(m.at("belly"), mx.inputs[0]); mx.inputs[6].default_value = (.012, .022, .055, 1); mx.inputs[7].default_value = (.12, .16, .24, 1); m.link(mx.outputs[2], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .20; p.inputs["Coat Weight"].default_value = .8; p.inputs["Coat Roughness"].default_value = .10; m.link(m.ramp(m.ma("MULTIPLY", m.at("hue"), .5), *[(a / 2, c) for a, c in HUE], (.95, (1, .62, .22))), p.inputs["Emission Color"]); s.gl = m.add("Math", operation="MULTIPLY"); m.link(m.at("glow"), s.gl.inputs[0]); m.link(s.gl.outputs[0], p.inputs["Emission Strength"]); return m.m
    def drop_mat(s):
        m = Nodes("drop"); e = m.add("Emission"); m.link(m.ramp(m.ma("MULTIPLY", m.at("hue"), .66), *[(a * .66, tuple(.62 * np.array(c) + .38)) if a < .5 else (a * .66, c) for a, c in HUE]), e.inputs[0]); m.link(m.ma("MULTIPLY", m.at("k"), 1.7), e.inputs[1]); m.link(e.outputs[0], m.o.inputs[0]); return m.m
    def mist(s, t, eye):
        m = getattr(s, "mm", None)
        if m is None:
            q = Nodes("mist"); uv = q.at("uv", "Vector"); ln = q.add("VectorMath", operation="LENGTH"); q.link(uv, ln.inputs[0]); tc = q.add("TexCoord"); nz = q.add("TexNoise"); nz.inputs["Scale"].default_value = .55; nz.inputs["Detail"].default_value = 5; q.link(tc.outputs["Object"], nz.inputs["Vector"]); f = q.ma("POWER", q.ma("MAXIMUM", q.ma("SUBTRACT", 1, ln.outputs["Value"]), 0), 1.8); al = q.ma("MULTIPLY", q.ma("MULTIPLY", f, q.ma("MAXIMUM", q.ma("SUBTRACT", q.ma("MULTIPLY", nz.outputs[0], 2.6), .75), 0)), q.at("k")); e = q.add("Emission"); q.link(q.ramp(q.at("hue"), (0, (.10, .62, .95)), (.5, (.42, .46, 1.0)), (1, (.85, .42, .80))), e.inputs[0]); e.inputs[1].default_value = .85; tr = q.add("BsdfTransparent"); mx = q.add("MixShader"); q.link(q.ma("MINIMUM", al, .8), mx.inputs[0]); q.link(tr.outputs[0], mx.inputs[1]); q.link(e.outputs[0], mx.inputs[2]); q.link(mx.outputs[0], q.o.inputs[0]); s.mm = q.m; r = np.random.default_rng(8); L = []
            for c, t0, n, up, out, big, h in ((OUT, 3.05, 26, 7, 5, 3.2, .1), (IN, 6.55, 22, 6, 6, 3.4, .25), (IN, 7.3, 40, 12, 9, 4.2, .55)):
                for _ in range(n): a = r.uniform(0, TAU); w = r.random(); L.append((c[0], c[1], t0 + .5 * r.random(), out * w * math.cos(a), out * w * math.sin(a), up * r.uniform(.2, 1.1), big * r.uniform(.6, 1.3), np.clip(h + r.normal(0, .2), 0, 1), r.uniform(1.6, 3.2)))
            s.pf = np.array(L)
        L = s.pf; T = t - L[:, 2]; ok = (T > 0) & (T < L[:, 8]); L, T = L[ok], T[ok]; old = bpy.data.objects.get("mist")
        if old: d = old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(d)
        if not len(L): return
        e = (1 - np.exp(-1.1 * T)) / 1.1; C = np.stack([L[:, 0] + L[:, 3] * e, L[:, 1] + L[:, 4] * e, .8 + L[:, 5] * e * 1.5 - 1.1 * T * T], 1); R = L[:, 6] * (.7 + .75 * T); k = np.clip(T / .15, 0, 1) * np.clip((L[:, 8] - T) / 1.2, 0, 1) * .55; f = Vn(C - eye); a = Vn(np.cross(f, [0, 0, 1.])); b = np.cross(a, f); uv = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]); V = C[:, None] + (a[:, None] * uv[None, :, :1] + b[:, None] * uv[None, :, 1:]) * R[:, None, None]; n = len(C); o = mk("mist", V.reshape(-1, 3), np.arange(4 * n).reshape(n, 4), s.mm, False); at = o.data.attributes.new("uv", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", np.tile(np.c_[uv, np.zeros(4)], (n, 1)).astype(np.float32).ravel()); attr(o, "k", np.repeat(k, 4)); attr(o, "hue", np.repeat(L[:, 7], 4)); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
    def people(s):
        w = Nodes("wood"); w.p.inputs["Base Color"].default_value = (.13, .055, .028, 1); w.p.inputs["Roughness"].default_value = .55; c = Nodes("coat"); c.p.inputs["Base Color"].default_value = (.62, .30, .03, 1); c.p.inputs["Roughness"].default_value = .6; r = Nodes("scarf"); r.p.inputs["Base Color"].default_value = (.60, .03, .05, 1); i = Nodes("iron"); i.p.inputs["Base Color"].default_value = (.05, .04, .04, 1); V, F = boat_parts(); s.bv = V; s.bo = mk("boat", V, F, w.m); a, b, u, h = child(0); s.co = mk("child", *a, c.m); s.so = mk("scarf", *b, r.m); s.lo = mk("lamp", *lamp(u, h), i.m); s.fl = mk("flame", *ball((0, 0, 0), (.066, .066, .088), 10), glow_mat("flame", (1.0, .44, .11), 34))
    def lights(s):
        L = lambda n, k, e, c: (lambda l: (setattr(l, "energy", e), setattr(l, "color", c), bpy.data.objects.new(n, l))[2])(bpy.data.lights.new(n, k)); a, e = np.radians(sky.MOON[0]), np.radians(sky.MOON[1]); d = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)]); from mathutils import Vector as Q; s.mo = L("moon", "SUN", 1.5, (1, .80, .62)); s.mo.data.angle = math.radians(6); s.mo.rotation_euler = Q(d).to_track_quat("Z", "Y").to_euler(); s.la = L("lamp", "POINT", 60, (1, .50, .18)); s.la.data.shadow_soft_size = .09; s.be = L("below", "AREA", 0, (.08, .75, 1)); s.be.data.size = 24; s.ke = L("key", "AREA", 15000, (.34, .42, 1)); s.ke.data.size = 40; s.ke.location = (-34, 12, 26); s.ke.rotation_euler = (Q((-34, 12, 26)) - Q((0, 60, 12))).to_track_quat("Z", "Y").to_euler(); s.fx = L("flash", "POINT", 0, (.10, .85, 1)); s.fx.data.shadow_soft_size = 3
        for o in (s.mo, s.la, s.be, s.ke, s.fx): s.S.collection.objects.link(o); o.visible_glossy = False
    def set(s, t):
        p, pitch = cam(t); s.cam.location = p; s.cam.rotation_euler = (math.radians(90 + pitch), 0, math.radians(float(key(t, (0, 1.2), (10, -1.0))))); k = float(sm(t, 6.6, 7.1) * (1 - sm(t, 7.2, 8.6))); s.cam.location.z += .05 * k * math.sin(t * 31); s.cam.rotation_euler.z += .0022 * k * math.sin(t * 37)
        x = p[0] + s.R * np.sin(s.A); y = p[1] + s.R * np.cos(s.A); D, F = SEA(x, y, t, s.R); H, g = swell(x, y, t); H, g = H.astype(np.float32), g.astype(np.float32); s.D = D; V = np.dstack([x + D[..., 0], y + D[..., 1], D[..., 2] + H]); d = np.hypot(x - BOAT[0], y - BOAT[1]); call = 1.5 * np.exp(-((d - 8 * max(0, t - .6)) / (1.5 + .5 * max(0, t - .6))) ** 2) * sm(t, .5, .8) * (1 - sm(t, 2., 3.4)) + .9 * np.exp(-(d / 2.6) ** 2)
        wake = np.exp(-((x - p[0]) / (.35 + .12 * np.abs(y - p[1]))) ** 2) * 0; foam = F * (.20 + .9 * g + .45 * call); lit = foam * 2.3 + g * (.15 + .5 * np.clip(D[..., 2] + .3, 0, 1)) + .10 * call; attr(s.sea, "glow", (lit * (1 - .4 * sm(s.R, 300, 2000))).ravel()); attr(s.sea, "crest", np.clip((D[..., 2] + .35 * H - .12) / 1.0, 0, 1).ravel()); attr(s.sea, "rough", (.045 + .20 * sm(s.R, 20, 900)).ravel()); attr(s.sea, "far", sm(np.log(s.R), math.log(60), math.log(6500)).ravel()); M, o = ride(t); q = V[..., :2] - o[:2]; lx, ly = q @ M[:2, 0], q @ M[:2, 1]; V[..., 2] -= .6 * (1 - sm(np.hypot(lx / .66, ly / 1.72), .80, .98)).astype(np.float32); put(s.sea, V.reshape(-1, 3)); s.n1.inputs["W"].default_value = t * .9; s.n2.inputs["W"].default_value = t * .5
        s.whale.pose(t); s.whale.o.hide_render = not (2.9 < t < 8.3); s.gl.inputs[1].default_value = float(key(t, (3, 5.), (5.2, 3.4), (7, 5.))); s.be.location = (float(np.interp(t, [3, 7.6], [OUT[0], IN[0]])), YW - 6, .4); s.be.rotation_euler = (math.pi, 0, 0); s.be.data.energy = 16000 * float(sm(t, 2.8, 3.5) * (1 - sm(t, 7.6, 9))); fk = float(sm(t, 2.9, 3.3) * (1 - sm(t, 3.5, 5)) * .6 + sm(t, 6.5, 7.4) * (1 - .8 * sm(t, 7.8, 9.8))); q = OUT if t < 5.4 else IN; s.fx.location = (q[0], q[1] - 3, 4.5); s.fx.data.energy = 42000 * fk
        M, o = ride(t); T = lambda v: np.asarray(v) @ M.T + o; put(s.bo, T(s.bv)); a, b, u, h = child(t); put(s.co, T(a[0])); put(s.so, T(b[0])); put(s.lo, T(lamp(u, h)[0])); fl = 1 + .10 * math.sin(t * 23) + .07 * math.sin(t * 37 + 1); put(s.fl, T(ball(h, (.066, .066, .088 * fl), 10)[0])); s.la.location = T(h + [0, 0, .0]); s.la.data.energy = 85 * fl * (.5 + .5 * float(sm(t, .15, 1.)))
        tw = 1 + .35 * np.sin(t * 5 + np.arange(len(s.sr)) * 2.4); put(s.st, s.dots(s.sp, s.sr * tw)[0]); s.fill(s.aur, sky.aurora(t)); s.slide.inputs["Location"].default_value = (.02 + .0040 * t, 0, 0)
        ob = bpy.data.objects.get("spray"); 
        if ob: d = ob.data; bpy.data.objects.remove(ob); bpy.data.hair_curves.remove(d)
        s.mist(t, p); a, b, z, c, k = s.spray.at(t); n = len(a)
        if n:
            full = z / np.maximum(z, .00036 * np.linalg.norm(a - p, axis=1)); k = k * np.clip(.35 + .9 * full, 0, 1.25); z = np.maximum(z, .00036 * np.linalg.norm(a - p, axis=1)); b = np.where(np.linalg.norm(a - b, axis=1, keepdims=True) < z[:, None] * .8, a - np.float32([[0, 0, 1]]) * z[:, None] * .8, b); h_ = bpy.data.hair_curves.new("spray"); h_.add_curves([2] * n); h_.points.foreach_set("position", np.stack([a, b], 1).astype(np.float32).ravel()); r = h_.attributes.get("radius") or h_.attributes.new("radius", "FLOAT", "POINT"); r.data.foreach_set("value", np.stack([z, z * .5], 1).astype(np.float32).ravel())
            for nm, v in (("hue", c), ("k", k)): q = h_.attributes.new(nm, "FLOAT", "CURVE"); q.data.foreach_set("value", v.astype(np.float32))
            ob = bpy.data.objects.new("spray", h_); s.S.collection.objects.link(ob); h_.materials.append(s.drops); ob.visible_diffuse = False; ob.visible_shadow = False
    def shoot(s, t, path):
        s.set(t); s.S.render.filepath = path; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(path); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[::-1, :, :3].copy()


def grade(a, t):
    """light that spills, then film"""
    h, w = a.shape[:2]; a = np.nan_to_num(np.clip(a, 0, 60)); b = np.minimum(np.clip(a - .62, 0, None), 7); o = a.copy()
    for s, k in ((.0022, .30), (.008, .20), (.028, .13), (.085, .075)): f = max(1, int(s * h / 3)); q = cv2.resize(b, (w // f, h // f), interpolation=cv2.INTER_AREA); q = cv2.GaussianBlur(q, (0, 0), s * h / f); o += k * cv2.resize(q, (w, h), interpolation=cv2.INTER_LINEAR)
    st = cv2.GaussianBlur(cv2.resize(np.minimum(np.clip(a - 1.6, 0, None), 6), (w // 2, h // 2), interpolation=cv2.INTER_AREA), (0, 0), h * .035, sigmaY=h * .0009); o += .16 * cv2.resize(st, (w, h)) * np.float32((.6, .8, 1.3))
    o *= 1.06; l = o @ np.float32((.25, .60, .15)); o = np.clip(l[..., None] + (o - l[..., None]) * 1.10, 0, None); o = (o * (2.51 * o + .03)) / (o * (2.43 * o + .59) + .14); y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; o *= (1 - .30 * np.clip(np.hypot(x * .8, y * .9) - .55, 0, 1) ** 1.3)[..., None]; o = np.clip(o, 0, 1) ** (1 / 2.2); g = np.random.default_rng(int(t * 1000)).normal(0, .011, (h, w, 1)); return (np.clip(o + g * (1 - o * .6), 0, 1) * 255 + .5).astype(np.uint8)
