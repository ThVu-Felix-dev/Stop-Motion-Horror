"""Mother and son as they are at any moment. m: how much of her is gone (0 a young woman, 1 what is left). Front is +z, we look from -x."""
from clay import *
from scipy.interpolate import CubicSpline
mix = lambda a, b, t: np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t
def head_mother(c, P, R, s, e, jaw, eyes, look, lid=0.):
    """e: how far the face has been pulled out of shape"""
    T = lambda *a: P + R @ (A(*a) * s); E = lambda a, r, **k: c.ell(T(*a), A(*r) * s, R=R, **k); am = .010 * e; K = lambda a, b, r1, r2=None, **k: c.cap(T(*a), T(*b), r1 * s, (r1 if r2 is None else r2) * s, **{**dict(amp=am), **k}); X = dict(k=.06 * s, amp=am); d = .26 * e; ch = -.60 - d
    E((0, .22, -.10), (.43, .47, .52), **X); E((0, -.14 - d * .1, .10), (.31, .46, .33), **X); E((.05 * e, -.40 - d * .85, .13), (.21, .24, .24), **X); K((-.27, .16, .33), (.27, .16, .33), .06 + .025 * e, **X)
    for q in (-1, 1): K((.17 * q, -.10, .38), (.35 * q, .02, .16), .085, .07, **X); E((.165 * q, .03, .50), (.125, .098, .13), sub=1, k=.05 * s, amp=0); E((.30 * q, -.36, .30), (.12, .20, .15), sub=1, k=.10 * s, amp=0) if e > .15 else 0
    K((0, .10, .40), (.01, -.13, .52 + .03 * e), .038, .055 + .013 * e, k=.05 * s, amp=0); [E((.055 * q, -.15, .485), (.04, .036, .045), k=.03 * s, amp=0) for q in (-1, 1)]
    my = -.33 - .02 * e; op = .02 + jaw * (.10 + .10 * e); cx = .05 * e
    if op > .03: E((cx, my - op, .37), (.085 + .03 * e, op, .20), sub=1, k=.03 * s, amp=0)
    K((-.10 + cx, my + .015, .40), (.10 + cx, my + .02, .40), .030, k=.03 * s); K((-.085 + cx, my - .03 - op * 1.75, .385 - op * .2), (.085 + cx, my - .02 - op * 1.75, .385 - op * .2), .038, k=.03 * s); E((cx * 1.6, ch, .27), (.15, .10, .13), **X)
    if op > .06:
        for i in range(6): x = cx - .09 + i * .036; K((x, my - .005, .38), (x + .004, my - .05 - .012 * (i % 2), .385), .015, .011, m=BONE, k=.004)
    for q in (-1, 1):
        c.new(); ce = T(.165 * q, .025, .345); c.ell(ce, A(1, 1, 1) * .105 * s, m=EYE, k=.001, amp=0); eyes.append((ce, unit(look - ce), .47, .20, .105 * s, .0)); c.new(); up = [(.045, .015), (.10, .078), (.17, .092), (.24, .055), (.285, -.012)]; lo = [(.045, .012), (.10, -.045), (.17, -.062), (.24, -.045), (.285, -.012)]; z = lambda x, b: b - abs(x - .15) * .35
        c.path([T(x * q, y * (1 - lid) + (b[1] + .01) * lid, z(x, .458)) for (x, y), b in zip(up, lo)], [.020 * s, .032 * s, .036 * s, .032 * s, .02 * s], k=.02 * s, amp=0); c.path([T(x * q, y, z(x, .445)) for x, y in lo], [.014 * s, .018 * s, .022 * s, .018 * s, .014 * s], k=.02 * s, amp=0)
        if e > .3: c.path([T(x * q, y, z(x, .435)) for x, y in [(.07, -.10), (.16, -.135), (.26, -.09)]], [.014 * s, .022 * s, .014 * s], k=.02 * s, amp=0)
        c.path([T(x * q, y, .44 - abs(x - .12) * .4) for x, y in [(.05, .205 + .03 * e), (.16, .205), (.28, .145)]], [.016 * s, .018 * s, .010 * s], m=SHORT, k=.01, amp=0)
def head_son(c, P, R, s, fat, op, rage, mouth, eyes, look):
    """op: how open the eyes are (a baby looks at everything, a grown man at one thing)"""
    T = lambda *a: P + R @ (A(*a) * s); E = lambda a, r, **k: c.ell(T(*a), A(*r) * s, R=R, **{**dict(m=FAT, amp=0, k=.10 * s), **k}); K = lambda a, b, r1, r2=None, **k: c.cap(T(*a), T(*b), r1 * s, (r1 if r2 is None else r2) * s, **{**dict(m=FAT, amp=0, k=.03 * s), **k}); w = .78 + .22 * fat
    E((0, .20, -.04), (.42, .42, .46)); E((0, -.16, .08), (.47 * w, .36, .40)); [E((.27 * q * w, -.20 + .04 * rage, .22), (.23 * w, .24, .20)) for q in (-1, 1)]; E((0, -.42 - .10 * mouth, .16), (.34 * w, .16, .26), k=.05 * s)
    if fat > .3: E((0, -.58 - .06 * mouth, .10), (.48 * fat, .17, .36), k=.045 * s); E((0, -.74, .02), (.58 * fat, .17, .42), k=.045 * s)
    E((0, -.03, .46), (.075, .075, .08), k=.05 * s); [E((.075 * q, -.06, .44), (.05, .045 + .01 * rage, .05), k=.03 * s) for q in (-1, 1)]
    for q in (-1, 1):
        E((.45 * q * (.9 + .1 * fat), .02, -.02), (.07, .13, .10), k=.03 * s)
        if op > .05: E((.165 * q, .085, .47), (.095, .035 + .055 * op, .09), sub=1, k=.03 * s)
        else: E((.155 * q, .075, .46), (.085, .03, .07), sub=1, k=.03 * s)
        if rage > .1: K((.05 * q, .185 - .035 * rage, .465), (.17 * q, .225, .42), .034, k=.04 * s); K((.17 * q, .225, .42), (.30 * q, .26 + .05 * rage, .32), .032, .02, k=.04 * s); K((.10 * q, -.05, .455), (.24 * q, -.21, .37), .028, .02, k=.03 * s); K((.03 * q, .14, .45), (.035 * q, .28, .43), .018, k=.02 * s)
        else: K((.06 * q, .17, .41), (.26 * q, .20, .34), .030, k=.05 * s)
    if mouth > .05:
        E((0, -.265 - .07 * mouth, .44), (.13 + .09 * rage, .15 * mouth + .02, .16), sub=1, k=.025 * s)
        if rage > .3:
            for i in range(8): x = -.135 + i * .0385; K((x, -.200, .435 - abs(x) * .35), (x, -.250, .44 - abs(x) * .35), .019, .016, m=BONE, k=.003); K((x * .9, -.265 - .19 * mouth, .42 - abs(x) * .35), (x * .9, -.235 - .18 * mouth, .43 - abs(x) * .35), .018, .015, m=BONE, k=.003)
    else: E((0, -.225, .47), (.062, .022, .06), sub=1, k=.02 * s); K((-.085, -.205, .435), (.085, -.205, .435), .030, k=.025 * s); K((-.065, -.255, .43), (.065, -.255, .43), .036, k=.025 * s)
    if op > .05:
        for q in (-1, 1): c.new(); ce = T(.165 * q, .085, .345); c.ell(ce, A(1, 1, 1) * .112 * s, m=EYE, k=.001, amp=0); eyes.append((ce, unit(look - ce), .50 - .24 * rage, .26 - .14 * rage, .112 * s, .10 * (1 - rage)))
def ik(a, d, l1, l2, pole):
    D = d - a; L_ = np.linalg.norm(D); k = max(1, L_ / ((l1 + l2) * .985)); l1, l2 = l1 * k, l2 * k; x = (l1 * l1 - l2 * l2 + L_ * L_) / (2 * L_); h = math.sqrt(max(l1 * l1 - x * x, 0)); n = D / L_; p = np.asarray(pole, float); p = unit(p - n * np.dot(p, n)); return a + n * x + p * h
def gait(p, L_, lift, st=.66):
    """where a foot is in its step: it holds the ground, then it is thrown forward"""
    p %= 1; z = L_ * st * (.5 - p / st) if p < st else L_ * st * (-.5 + ss(0, 1, (p - st) / (1 - st))); return z, 0 if p < st else lift * math.sin(math.pi * (p - st) / (1 - st))
def build(S):
    c = Clay(); eyes = []; k = {}; m, ph, dr, tr, cl = S['m'], S['phase'], S['tired'], S['tremble'], S['fall']; rnd = np.random.default_rng(S['seed']); J = lambda a=1.: rnd.normal(0, 1, 3) * .022 * tr * a; big = 1 + .27 * ss(.55, 1, m)
    L_ = S['stride']; zs, zh, ys, yh = mix(.72, 1.30, m), mix(-.62, -3.0, m), mix(1.34, 2.95 * big, m), mix(1.30, 2.45 * big, m); bob = .05 * (1 + m) * math.sin(ph * 4 * math.pi) * S['go']; ys, yh = [y * (1 - .13 * dr) * (1 - cl) + cl * (.55 + .35 * m) + bob for y in (ys, yh)]; arch = mix(.10, .72, m) * (1 - .25 * dr)
    n = np.linspace(0, 1, 8); pts = np.stack([.05 * m * np.sin(n * 5), yh * (1 - n) + ys * n + arch * np.sin(np.pi * n) ** .9, zh * (1 - n) + zs * n], 1); pts = pts + J(.6); sp = CubicSpline(n, pts); B = lambda t: sp(t); D = lambda t: unit(sp(t, 1)); k['B'] = B
    thin = mix(1, .62, m); t = np.linspace(0, 1, 14); human = 1 - ss(.05, .55, m); mt = SK if m > .5 else DRESS
    # the trunk: a body, then only a spine
    c.new(); c.path([B(a) - A(0, .18 + .10 * m, 0) for a in t], [float(np.interp(a, [0, .3, .62, .9, 1], mix([.27, .22, .23, .27, .16], [.46, .30, .34, .50, .34], m))) for a in t], k=.16, m=mt, amp=.03 * m)
    for a in np.linspace(.03, 1.0, 24):
        if m > .12: d = D(a); u = unit(np.cross(d, A(1, 0, 0))); u = u if u[1] > 0 else -u; p = B(a); g = ss(.12, .6, m); c.cap(p - u * .10, p + u * (.02 + .13 * g), .06 + .06 * g, .055 * g + .01, k=.07, amp=.01); [c.cap(p, p + A(q * .19 * g, -.03, 0), .06 * g + .01, .04 * g + .01, k=.05, amp=.01) for q in (-1, 1)]
    if human > .02: h = human; c.new(); c.path([B(a) - A(0, .17, 0) for a in np.linspace(.0, .97, 9)], [r_ * (.35 + .65 * h) for r_ in (.31, .30, .25, .22, .22, .25, .28, .28, .20)], m=DRESS, k=.12, amp=.03 * (1 - h)); c.path([B(.06) - A(0, .16, 0), B(.0) - A(0, .16 + .34 * h, .02), B(0) - A(0, .16 + .62 * h, -.10)], [.28, .24, .20], m=DRESS, k=.16, amp=.03)
    # ribs, opened like the frame of a house, and in time somebody lives there
    rb = ss(.30, .75, m)
    if rb > .02:
        for i, a in enumerate(np.linspace(.30, .84, 12)):
            p = B(a); w = (.98 - .04 * abs(i - 7)) * big; h = (1.45 - .05 * abs(i - 5)) * big * mix(1, .6, cl)
            for q in (-1, 1): c.new(); c.path([p + A(q * x * w * rb, y * h * rb, .16 * z * rb) for x, y, z in ((.08, -.05, 0), (.52, -.06, .1), (.92, -.36, .3), (1.0, -.74, .6), (.74, -1.04, 1.), (.30, -1.13, 1.3))], [r_ * (.4 + .6 * rb) for r_ in (.085, .092, .088, .080, .070, .055)], k=.05, amp=.018)
        c.new(); c.path([B(a) - A(0, 1.62 * rb * big * mix(1, .6, cl), -.10) for a in np.linspace(.36, .82, 6)], [.10 * rb] * 6, k=.06)
    hs = S['house']
    if hs > .02:
        c.new(); [c.ell(B(a) - A(0, .78 * big, -.12), A(.62, .55, .42) * hs, m=GLOW, k=.2, amp=0) for a in (.42, .56, .70)]
        for a in np.linspace(.20, .90, 15):
            for q in (-1, 1): c.new(); p = B(a) + A(0, .12, 0); c.path([p, p + A(q * 1.05, -.42, 0) * hs, p + A(q * 1.75, -.92, .02) * hs], [.06, .085, .07], m=WOOD, k=.03, amp=.012)
        for f in (.45, .80, 1.): c.new(); [c.path([B(a) + A(0, .12, 0) + A(q * 1.75 * f, -.92 * f, 0) * hs + A(0, .09, 0) for a in np.linspace(.18, .92, 7)], [.05] * 7, m=WOOD, k=.02, amp=.012) for q in (-1, 1)]
        p = B(.10) + A(-.25, 0, 0); c.new(); c.cap(p, p + A(0, 1.15 * hs, 0), .20, .17, m=WOOD, k=.02, amp=.04); c.cap(p + A(0, 1.12 * hs, 0), p + A(0, 1.2 * hs, 0), .25, .25, m=WOOD, k=.02, amp=.02); k['smoke'] = p + A(0, 1.25 * hs, 0)
    # hips
    c.new(); c.ell(B(.03) - A(0, .17, 0), mix((.28, .25, .28), (.62, .42, .46), m), k=.15, m=mt, amp=.03 * m)
    # the limbs that walk: (place on the spine, side, how far out, where it falls, turn in the step, how far it has grown, arm?)
    ls = [(.93, -1, mix(.42, 1.75, m), mix(.10, .75, m), .0, 1, 1), (.93, 1, mix(.42, 1.6, m), mix(.10, .75, m), .5, 1, 1), (.06, -1, mix(.30, 1.70, m), mix(.10, -.1, m), .62, 1, 0), (.06, 1, mix(.30, 1.8, m), mix(.10, -.1, m), .12, 1, 0), (.62, -1, 2.35, -.1, .33, S['l1'], 1), (.66, 1, 2.3, .2, .83, S['l1'], 1), (.30, -1, 2.35, -.35, .80, S['l2'], 1), (.34, 1, 2.3, -.3, .30, S['l2'], 1)]
    for a, q, ox, oz, po, g, arm in ls:
        if g < .03: continue
        z, y = gait(ph + po, L_, (.20 + .28 * m) * (1 - .62 * dr)); go = S['go']; z, y = z * max(go, .35), y * go; an = B(a) + A(q * mix(.20, .62, m), -.12, 0); s = mix(.29 if arm else .28, .95, m) * (.35 + .65 * g); w = A(q * ox * (1 + .25 * cl), .10 * s * 2 + y, an[2] + oz + z) + J(.5); w = mix(an + A(q * .6, -.4 - .5 * g, .2), w, ss(0, 1, g)); H_ = max(an[1], .6); pole = A(q * mix(.45, .75, m), mix(.15, 1.3, m) * (1 - .6 * cl), mix(-1. if arm else 1., .2, m)); e = ik(an, w, mix(.56, .62, m) * H_ * (1 + .1 * m), mix(.56, .98, m) * H_, pole); f = mix(.42, 1, m) * (.4 + .6 * g); rr = [x * f for x in ((.27, .17, .135, .085) if arm else (.34, .20, .15, .09))]; rr = [x * mix(.80, 1, m) for x in rr]
        c.new(); limb(c, an, e, w, rr, bow=.12 * m, knob=mix(1.0, 1.4, m), amp=.022 * m) if False else limb(c, an, e, w, rr, bow=.12 * m, knob=mix(.95, 1.4, m)); hand(c, w, A(q * mix(.1, .35, m), -.10, 1), A(0, 1, 0), s, long=mix(1.75 if arm else .8, 2.3 if arm else 1.6, m), spread=mix(.7, 1.25, m), curl=mix(.15, .35, m), n=4)
    # the arms he asked for
    items = []
    for g, a, q, tx, ty, tz, it in S['serve']:
        if g < .03: continue
        an = B(a) + A(q * .25 * (1 + m), .05, 0); w = S['seat'](B) + A(tx, ty, tz) + A(0, .06 * math.sin(ph * 2 * math.pi + a * 9), 0) + J(); w = mix(an + A(q * .3, .2, .1), w, ss(0, 1, g)); L0 = np.linalg.norm(w - an); f = (.45 + .5 * m) * (.4 + .6 * g); e = ik(an, w, L0 * .58, L0 * .58, A(q * .9, .1, .5)); c.new(); limb(c, an, e, w, [x * f for x in (.17, .115, .09, .062)], bow=.08); s = .36 + .28 * m; hand(c, w, A(0, .85, .25), A(-q * .3, -.2, -.6), s * (.4 + .6 * g), curl=.8, long=1.9)
        if it and g > .5: items.append((it, w + A(-.10, .50 * s, .10), s * mix(1.75, 1.25, m)))
    for it, p, s in items:
        c.new()
        if it == 'milk': u = s * 1.5; c.cap(p, p + A(.02, .30, .05) * u, .125 * u, m=BONE, k=.02, amp=0); c.cap(p + A(.02, .43, .06) * u, p + A(.02, .47, .06) * u, .09 * u, m=SHORT, k=.01, amp=0); c.cap(p + A(.02, .55, .07) * u, p + A(.02, .64, .08) * u, .045 * u, .026 * u, m=BONE, k=.03, amp=0)
        if it == 'bowl':
            c.ell(p + A(0, .10, 0), A(.40, .27, .40) * s * 1.3, m=SHIRT, k=.02, amp=0); c.ell(p + A(0, .32 * s * 1.3 + .10, 0), A(.44, .26, .44) * s * 1.3, m=SHIRT, sub=1, k=.01, amp=0); c.new(); r2 = np.random.default_rng(4); [c.ell(p + A(*(r2.normal(0, .16, 2) * s * 1.2), 0)[[0, 2, 1]] + A(0, .16 + r2.uniform(0, .16) * s, 0), A(1, .8, 1) * r2.uniform(.09, .15) * s * 1.2, m=SHIRT, k=.02, amp=0) for _ in range(16)]; [c.cap(p + A(x, .14, .05), p + A(x + .10, .62, -.22), .014, m=WOOD, k=.005, amp=0) for x in (.0, .07)]
        if it == 'car': u = s * 1.15; [c.cap(p + A(x, .16, z) * u, p + A(x, .16, z + .75) * u, .12 * u, m=SHORT, k=.03, amp=0) for x in (-.15, .15) for z in (-.38,)]; [c.cap(p + A(x, .34, -.12) * u, p + A(x, .34, .18) * u, .11 * u, m=BONE, k=.03, amp=0) for x in (-.11, .11)]; [c.cap(p + A(x - .05, .05, z) * u, p + A(x + .05, .05, z) * u, .12 * u, m=PHONE, k=.004, amp=0) for x in (-.25, .25) for z in (-.24, .26)]
        if it == 'cash': [c.cap(p + A(-.05 + .03 * i, .0 + i * .03, -.26) * s * 1.6, p + A(-.05 + .03 * i, .10 + i * .05, .26) * s * 1.6, .03 * s, .03 * s, m=BONE, k=.004, amp=0) for i in range(7)]
    # her head
    e = ss(.10, 1, m); hs_ = mix(.50, 1.42, m); LK = S['lookup']; P0 = B(1.0) - A(0, .05, 0); HP = P0 + mix((-.02, .10, .42), (-.62, -1.10 * big, 1.75), m); HP = mix(HP, P0 + mix((-.10, .35, .35), (-1.35, .55, 1.15), m), LK); HP[1] = HP[1] * (1 - .12 * dr * m) * (1 - cl) + cl * .62 * hs_ + J()[1]; HP += J(.7); son = S['seat'](B) + A(0, S['sonH'], .2); fw = mix(A(-1.05, .10, .72), mix(A(-.70, .02 - .22 * dr, .95), A(-.70, .02, .95), 0), m); fw = mix(fw, unit(son - HP) * .42 + A(-1.0, .06, .50), LK); HR = frame(fw, roll=mix(.05, .24, m) * (1 - LK) + .9 * cl); c.new()
    q0 = P0 - A(0, .10, .12); q3 = HP + HR @ (A(0, -.05, -.36) * hs_); q1 = q0 + D(1.) * np.linalg.norm(q3 - q0) * .4 + A(0, .10 * LK, 0); q2 = q3 - HR @ A(0, .25, .55) * np.linalg.norm(q3 - q0) * .28; bz = [q0 * (1 - u) ** 3 + 3 * q1 * u * (1 - u) ** 2 + 3 * q2 * u * u * (1 - u) + q3 * u ** 3 for u in np.linspace(0, 1, 7)]; c.path(bz, np.linspace(mix(.15, .32, m), mix(.12, .24, m), 7), k=.12, amp=.03 * m); [c.path([b + A(q * .14, -.06, 0) * mix(.6, 1.2, m) for b in bz[:6]], [.055 * mix(.5, 1, m)] * 6, k=.07) for q in (-1, 1)]
    head_mother(c, HP, HR, hs_, e, S['jaw'], eyes, mix(A(-12.5, 1.9, 4.5), son, min(1, LK * 1.3)), S['lid']); k.update(HP=HP, HR=HR, hs=hs_)
    # rags over the hips
    if m > .3: g = ss(.3, .6, m); c.new(); c.ell(B(.08) - A(0, .16, 0), A(.74, .52, .60) * g, m=DRESS, k=.1, amp=.05); c.ell(B(.18) - A(0, .20, 0), A(.60, .44, .50) * g, m=DRESS, k=.15, amp=.05)
    son_(c, S, S['seat'](B), k, eyes); k['eyes'] = eyes; return c, k
def son_(c, S, O, k, eyes):
    F, f, hr, rg, ta, pt = S['F'], S['fat'], S['headR'], S['rage'], S['tel'], S['ask']; i0 = len(c.p); w = .50 + .50 * f; dp = .50 + .50 * f; X = dict(k=.22, amp=0); ln = .30 * rg; sh = A(math.sin(S['t'] * 41), math.cos(S['t'] * 37), 0) * .03 * rg; Z = A(0, 0, 0); br = .03 * math.sin(S['t'] * 2.2)
    top = SHIRT; c.new(); c.ell(Z + A(0, .35, .05), (1.22 * w, .75 * (.62 + .38 * f), 1.02 * dp), m=SHORT, **X); c.new(); c.ell(Z + A(0, 1.15, .10 + .18 * f), (1.26 * w, .98, 1.12 * dp + br), m=top, **X); c.ell(Z + A(0, 1.95, .02 + ln * .6), (1.16 * w * (1 + .1 * (1 - f)), .80, .80 * dp), m=top, **X)
    if f > .5: g = (f - .5) * 2; [c.ell(Z + A(q * .50 * w, 1.92, .52 * dp + ln * .6), A(.50, .38, .42) * g, m=top, k=.12, amp=0) for q in (-1, 1)]
    c.new(); sx = 1.08 * w * (1 + .12 * (1 - f)); ar = .50 + .50 * f; c.ell(Z + A(0, 2.42, -.05 + ln * .8), (.98 * w, .34, .52 * dp), m=FAT, k=.2, amp=0); [c.ell(Z + A(q * sx, 2.18, -.02 + ln * .7), A(.44, .46, .44) * ar, m=FAT, k=.2, amp=0) for q in (-1, 1)]
    if f > .6: c.ell(Z + A(0, .62, 1.18), A(.80, .30, .22) * (f - .4) / .6, m=FAT, k=.12, amp=0)
    def arm(q, el, ha, fw, up, **kw): a = Z + A(q * sx, 2.1, ln * .7); c.new(); c.path([a, el, ha], [.38 * ar, .35 * ar, .21 * (.6 + .4 * f)], m=FAT, k=.14, amp=0); hand(c, ha + unit(fw) * .06, fw, up, .52 * (.75 + .25 * f), m=FAT, long=1.12, thick=1.1 + .65 * f, **kw)
    lap = (A(-1.40 * w - .1, 1.25, .45), A(-.72 * w, 1.0, 1.25 * dp + .1)); tl = (A(-1.40 * w - .1, 1.25, .45), A(-.64 * w - .1, 1.24, 1.20 * dp + .22)); E0, H0 = mix(lap[0], tl[0], ta), mix(lap[1], tl[1], ta)
    if pt > 0: E0, H0 = mix(E0, A(-1.25 * w - .1, 1.75 - .35 * f, .85), pt), mix(H0, A(-1.05 * w, 2.15 - .75 * f, 2.05), pt)
    arm(-1, E0 + sh, H0 + sh, mix(A(.5 * ta - .1, .2 * ta, 1), A(-.1, .1, 1), pt), mix(A(-.3 * ta, 1 - .7 * ta, -ta), A(0, 1, 0), pt), curl=.5 - .3 * pt, thumb=1)
    fe, fh = A(1.52 * w, 1.30, .35), A(1.05 * w, .72, 1.05 * dp + .1); fe, fh = mix(fe, A(1.55, 2.6, .55), rg), mix(fh, A(1.25, 3.55, .95) + sh * 4, rg); arm(1, fe, fh, mix(A(-.25, -.1, 1), A(-.1, 1, .3), rg), mix(A(0, 1, 0), A(0, -.1, -1), rg), curl=.6 + 1.6 * rg, thumb=-1)
    st = .22 * rg * abs(math.sin(S['t'] * 9))
    for q in (-1, 1):
        lw = .50 + .50 * f; kx = q * (1.28 * w + .10 * (1 - f)); y = st if q < 0 else 0; c.new(); c.path([Z + A(q * .62 * w, .28, .2), Z + A(kx, .06 + y, .75)], [.58 * lw, .50 * lw], m=SHORT, k=.15, amp=0); c.new(); c.path([Z + A(kx * .95, .06 + y, .70), Z + A(kx * 1.05, -.42 + y, .85), Z + A(kx, -1.12 + y, .72)], [.44 * lw, .37 * lw, .24 * lw], m=FAT, k=.12, amp=0); c.ell(Z + A(kx, -1.30 + y, .95), A(.23, .17, .42) * (.7 + .3 * f), m=FAT, k=.10, amp=0)
        if F > .7: c.new(); c.ell(Z + A(kx, -1.47 + y, .97), (.26, .055, .48), m=SOLE, k=.02, amp=0)
    if ta > .3 and pt < .6:
        c.new(); PH = H0 + A(.30, .34, .16); PR = frame(A(.10, .30, -1), roll=-.1); [c.cap(PH + PR @ A(a, -.28, 0), PH + PR @ A(a, .28, 0), .035, m=PHONE, k=.01, amp=0) for a in np.linspace(-.13, .13, 5)]; k['PH'] = PH
    ya = -S['yaw']; Yi = np.array([[math.cos(ya), 0, -math.sin(ya)], [0, 1, 0], [math.sin(ya), 0, math.cos(ya)]])
    KP = Z + A(-.04 * rg, 2.62 + .54 * hr, .16 + ln * 1.6 - .12 * (1 - f)); HPl = Yi @ (k['HP'] - O) / F; eyel = Yi @ (A(-12.5, 1.9, 4.5) - O) / F; fw = mix(A(-.38, -.22 * ta, 1), unit(HPl - KP) * .62 + A(-.55, .0, .55), rg); fw = mix(fw, A(-.35, -.05, 1), pt * (1 - rg)); KR = frame(fw, roll=-.08 + .05 * rg * math.sin(S['t'] * 30)); c.new(); n0 = len(eyes); head_son(c, KP, KR, .92 * hr, f, S['eyeop'], rg, S['mouth'], eyes, mix(eyel, HPl, rg))
    ya = -S['yaw']; Y = np.array([[math.cos(ya), 0, math.sin(ya)], [0, 1, 0], [-math.sin(ya), 0, math.cos(ya)]]); turn = lambda p: O + Y @ np.asarray(p) * F
    for q in c.p[i0:]:
        q[1:4] = turn(q[1:4])
        if q[0]: q[4:7] = [x * F for x in q[4:7]]; q[12:21] = (np.array(q[12:21]).reshape(3, 3) @ Y.T).ravel()
        else: q[4:7] = turn(q[4:7])
        q[7] *= F; q[8] *= F; q[9] *= F
    for i in range(n0, len(eyes)): e = eyes[i]; eyes[i] = (turn(e[0]), Y @ e[1], *e[2:4], e[4] * F, e[5])
    k.update({'PH': turn(k['PH'])} if 'PH' in k else {}); k.update(KP=turn(KP), KR=Y @ KR, F=F * hr, O=O)
