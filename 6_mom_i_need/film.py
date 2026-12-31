"""MOM, I NEED. One shot, one road, two people. Twelve drawings a second.
    python film.py --render 0 24 out.mp4        python film.py 1,4,12 [sheet.jpg]        Q=.4 draws small
Nothing grows on her that he has not asked for: he asks, and half a second later she has become it."""
import sys, os, math, subprocess, numpy as np, cv2
from clay import *
from clay import fld
import rig, land
from rig import mix, pj
from PIL import Image, ImageDraw, ImageFont
FPS = 12; END = 56.; FRAMES = int(END * FPS)
HOOK, BABY, CHILD, TEEN, CAR, HOUSE, MORE, STOP, RAGE, SORRY, FALL, GONE, TREE = 2.5, 2.5, 7., 12., 17.5, 23., 29., 35., 39.5, 46., 49.6, 50.6, 54.9
JUMP = 26.4                                                                     # the film opens, and ends, on the woman she is at this moment
_t = np.arange(0, END + 1, 1 / 48); key = lambda t, *k: float(np.interp(t, [a for a, _ in k], [b for _, b in k]))
def ease(t, *k):
    for (a, x), (b, y) in zip(k, k[1:]):
        if t < b: return x + (y - x) * float(ss(a, b, t))
    return k[-1][1]
grow = lambda t, a, d=1.1: float(np.clip(1 - math.exp(-5.0 * max(0, t - a) / d) * math.cos(5.2 * max(0, t - a) / d), 0, 1.12)) if t > a else 0.
def m_(t): return ease(t, (0, 0), (4.6, 0), (6.2, .10), (8.4, .12), (10., .28), (13.4, .30), (15.4, .55), (18.8, .58), (20.6, .80), (24.2, .82), (25.8, 1.))
def v_(t): return key(t, (0, 1.35), (17, 1.9), (18.8, 1.9), (20.4, 3.1), (24, 2.7), (29, 2.2), (31, 1.5), (33, .9), (34.4, .45), (STOP, 0), (47.4, 0), (47.9, .55), (49.0, .4), (49.5, 0), (60, 0))
stride = lambda t: mix(1.25, 3.0, m_(t))
_C = np.cumsum([v_(t) for t in _t]) / 48; _P = np.cumsum([v_(t) / stride(t) for t in _t]) / 48
walked = lambda t: float(np.interp(t, _t, _C)); phase = lambda t: float(np.interp(t, _t, _P))
def cam_at(t): return walked(t) + (0 if t < 50 else 1.0 * (t - 50) ** 2 * .5 if t < 52 else 2 + 2. * (t - 52))    # the road does not wait for her
ZOOM = lambda t: ease(t, (0, 3000), (4, 3000), (12, 2350), (17.5, 2050), (25.5, 1200), (35, 1200), (39.6, 1330), (46, 1400), (50, 1200), (END, 1200)) * Q
GROUND = 1520 * Q; CH = 1.75; DC = 12.5; CZ = 4.5
def camera(t):
    f = ZOOM(t); c = np.zeros(17, f32); c[:3] = (-DC, CH, CZ); c[3:6] = (0, 0, -1); c[6:9] = (0, 1, 0); c[9:12] = (1, 0, 0); c[12] = f; c[13] = 2; sh = ease(t, (0, 40), (12, 60), (25, -35), (36, -35), (40, 0), (46, 0), (50, -35)) * Q; c[14] = W / 2 + sh - f * CZ / DC; c[15] = GROUND - f * CH / DC; c[16] = 7.; return c
zone = lambda d: [cam_at(t) + CZ - CZ * d / DC for t in (0, CHILD, TEEN - .3, CAR, HOUSE, MORE + 1.5, 51)]
AGES = [(BABY, 1), (CHILD, 7), (TEEN, 16), (CAR, 24), (HOUSE, 41)]
SAYS = [(0.05, 2.2, "He has never walked a single step", 0), (3.0, 4.9, 'Mom, milk', 1), (7.7, 9.8, "Mom, I'm hungry", 1), (12.7, 15., 'Mom, I need money', 1), (18.1, 20.3, 'Mom, I need a car', 1), (23.5, 25.9, 'Mom, I need a house', 1), (29.4, 30.5, 'Mom, shampoo', 1), (30.6, 31.6, 'Mom, food', 1), (31.7, 32.6, 'Mom, money', 1), (32.7, 33.4, 'Mom', 1), (33.5, 34.2, 'Mom', 2), (34.3, 35.2, 'MOM', 3), (36.9, 39.3, "I'm tired, son", -1), (41.6, 45.6, 'What have you ever\ndone for me?', 4), (46.6, 49.2, 'Sorry, son', -1), (52.3, 53.8, 'Mom?', 5)]
def state(t):
    t = max(t, 0); m = m_(t); a = ease(t, (0, 0), (CHILD - .8, 0), (CHILD + .3, 1), (TEEN - .8, 1), (TEEN + .3, 2), (CAR - .8, 2), (CAR + .3, 3), (HOUSE - .8, 3), (HOUSE + .4, 4)); L_ = lambda *v: float(np.interp(a, range(5), v)); dr = ease(t, (0, 0), (27, 0), (34.6, 1), (47.2, 1)); talk = max([float(ss(b - .15, b + .1, t) * ss(e, e - .3, t)) for b, e, _, k in SAYS if k in (1, 2, 3)] + [0]); rg = ease(t, (0, 0), (40.2, 0), (41.4, 1), (45.7, 1), (46.4, 0)); th = lambda b, e: max(0, .5 + .5 * math.sin(t * 17)) * float(ss(b, b + .15, t) * ss(e, e - .25, t)); lk = ease(t, (0, 0), (35.3, 0), (36.6, 1), (46.8, 1), (47.4, .25), (49.2, .1)); cl = ease(t, (0, 0), (49.1, 0), (49.75, 1)) ; give = lambda b, off: grow(t, b) * (1 - float(ss(off, off + .5, t)) * .0)
    F = L_(.40, .60, .80, .98, 1.28); f = L_(.55, .10, .06, .45, 1.); hr = L_(1.75, 1.42, 1.12, 1.03, 1.); sag = 1 - .10 * (F - .3)
    it = lambda a_, b_, n: n if a_ < t < b_ else None
    serve = [(grow(t, 4.75), .74, -1, *mix((-.20, .78, .95), (-.55, 3.4, 2.7), ss(5, 25, t)), 'milk' if t < 8.7 else 'bowl'), (grow(t, 9.4), .70, 1, *mix((.35, .85, .95), (1.7, 3.3, 1.9), ss(9, 25, t)), 'cash' if t > 13.6 else None), (grow(t, 14.3), .34, -1, *mix((-.9, 1.7, -.5), (-2.1, 3.3, -1.0), ss(14, 25, t)), 'car' if t > 19.6 else None)]
    seat = lambda B: B(.50) + A(0, .04 + .26 * m + .16 * F * .5 + .14 * float(ss(24, 25.5, t)), -.05)
    return dict(m=m, phase=phase(t), tired=dr, tremble=ease(t, (0, 0), (28, 0), (33, .7), (35, 1), (38, .8), (47, .5), (47.6, 1), (50, .3), (52, 0)), fall=cl, stride=stride(t), go=1 if t < 34 else float(ss(STOP, 34, t)) if t < 47 else float(ss(47.2, 47.7, t) * ss(49.6, 49.2, t)), seed=int(t * 12), l1=grow(t, 14.6, 1.3), l2=grow(t, 19.9, 1.3), house=min(1, grow(t, 24.9, 1.4)), serve=serve, seat=seat, lookup=lk, jaw=max(.75 * dr * (.6 + .4 * math.sin(t * 5)) * float(t > 28), th(36.9, 38.6), .7 * th(46.6, 47.8), .55 * m * float(t < 28)), lid=max(math.exp(-(((t % 3.7) - 1.9) / .07) ** 2), .35 * dr, float(ss(49.8, 50.6, t))), F=F * (1 + .10 * m), fat=f, headR=hr, sonH=3.2 * F, rage=rg, tel=float(ss(13.6, 14.2, t)) * (1 - rg), ask=talk * (1 - rg) if t < 29 else talk * .55, yaw=ease(t, (0, .30), (7, .30), (25, .62)), mouth=max(th(3.0, 3.9), th(7.7, 8.8), th(12.7, 14), th(18.1, 19.3), th(23.5, 24.9), .8 * talk * (.5 + .5 * math.sin(t * 19)) if t > 29 else 0, rg * (.55 + .45 * abs(math.sin(t * 11))) if 41.4 < t < 45.6 else .35 * rg), eyeop=max(L_(1, .95, .55, .22, 0), rg), t=t)
_sky = {}
def sky(b, tone, hz):
    if b not in _sky:
        yy, xx = np.mgrid[0:H, 0:W].astype(f32); dx, dy = (xx - W * .56) / W, (yy - H * .50) / W; rr = np.hypot(dx, dy) + 1e-3; th = np.arctan2(dy, dx); s = fld(dx * 2.2 + 3, dy * 3. + 1, b * .035, 5); s2 = fld(np.cos(th + rr * 1.3) * 1.7 + 5, np.sin(th + rr * 1.3) * 1.7 + s * 1.8, rr * 4 + b * .03, 5); q = ss(.10, .46, rr); s2 = s2 * q + fld(dx * 3.4 + 9, dy * 5.2 + s * 1.4, 7 + b * .03, 5) * (1 - q); _sky[b] = (rr, np.abs((((np.sqrt(rr * rr + .03) + .10 * dy) * 62 + s * 13) % 1) - .5) * 2, np.abs(((dx * 38 + dy * 60 + s2 * 8) % 1) - .5) * 2, s2)
    rr, ph, p2, s2 = _sky[b]; d = tone; Ts = np.clip(.60 - .44 * d + .95 * ss(.36, .66, s2) * (.45 + .8 * np.exp(-(rr / .62) ** 2)), 0, 1); return np.clip(.34 + .58 * Ts, 0, 1) * ss(.95 - Ts * 1.55, 1.2 - Ts * 1.55, ph) * (.55 + .45 * ss(.5 - Ts, .8 - Ts, p2))
def strips(page, z, t, s, clear):
    c = camera(t); f = c[12]
    for (img, d, s1, base), haze in zip(land.make(zone), (.52, .30, .10)):
        haze = min(1, haze + .75 * float(ss(30, 35, t))); k = f * land.Q / land.FR * land.FR / land.Q / (2000 * Q); x0 = c[14] + f * (s + CZ - s1) / d; y0 = c[15] + f * CH / d - base * k; M = np.array([[k, 0, x0], [0, k, y0]], f32); a = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_AREA if k < .8 else cv2.INTER_LINEAR).astype(f32) / 255; al = a[..., 1] * clear; g = a[..., 0]; page = page * (1 - al) + (g * (1 - haze) + .46 * haze * al)  * clear
    return page
def lines(co, gap, tone, ppu, w1, w2, soft=.16):
    g = np.maximum(gap * Q / np.maximum(ppu, 1e-3), 1e-4); lv = np.log2(1 / g); fl = np.floor(lv); out = 0
    for q in (0, 1): fr = 2.0 ** (fl + q); ph = np.abs(((co * fr + w1 * .9 + w2 * .22) % 1) - .5) * 2; wt = (1 - (lv - fl)) if q == 0 else (lv - fl); out = out + wt * ss(tone - soft, tone + soft, ph)
    return out
def engrave(o, cam, k, t, s, boil):
    z, n, m, lit, ao, al, an, warm = o[..., 0], o[..., 1:4], o[..., 4], o[..., 5], o[..., 6], o[..., 7], o[..., 8], o[..., 13]; yy, xx = np.mgrid[0:H, 0:W].astype(f32); body = m > .5; gnd = m == 0; f = cam[12]; ppu = f / np.maximum(z, .1); P3 = o[..., 9:12]; nv = np.clip(-(n[..., 0] + n[..., 1] * -(yy - cam[15]) / f - n[..., 2] * (xx - cam[14]) / f) / np.sqrt(1 + ((yy - cam[15]) / f) ** 2 + ((xx - cam[14]) / f) ** 2), 0, 1)
    alb = np.select([m == SK, m == FAT, m == SHIRT, m == SHORT, m == EYE, m == PHONE, m == BONE, m == SOLE, m == DRESS, m == WOOD], [.82, .80, .88, .20, 1.15, .06, 1.0, .12, .42, .40], .55); T = alb * (.09 * ao + lit * (.35 + .65 * ao)) + .10 * (1 - nv) ** 3 * (m == SK); w1 = fld(P3[..., 0] * 3, P3[..., 1] * 3, P3[..., 2] * 3 + boil * .05, 3) - .45; w2 = fld(P3[..., 0] * 14, P3[..., 1] * 14, P3[..., 2] * 14 + boil * .3, 2) - .4; T = T * (1 + .5 * w1 * (m == SK))
    age = float(ss(.1, .7, m_(t))); vn = np.abs(fld(P3[..., 0] * 5, P3[..., 1] * 5 + 9, P3[..., 2] * 5, 4) - .47) * 2; T = np.where(m == SK, T * (1 - age * (1 - (.42 + .58 * ss(.02, .16, vn)) * (1 - .30 * ss(.0, .25, w2)))), T); L_ = lambda co, g, tn: lines(co, g, np.clip(tn, -.2, 1.2), ppu, w1, w2)
    fat = m == FAT; st = (m == SHIRT); T = np.where(fat | st, T * (.72 + .7 * (w1 + .45)) * (1 - .30 * ss(.05, .3, w2) * fat), T); stain = ss(.10, .22, w1 + .5 * w2) * ss(20, 26, t); T = np.clip(np.where(st, T * (1 - .45 * stain), T), 0, 1.3)
    soft = (1 - age) * (m == SK); T = T * (1 + .9 * soft) + .16 * soft * ao; rad = .22; ink = L_(al + .35 * an * rad, 6.5, .86 - T * 1.9) * L_(an * rad + al * .12, 5.5, 1.02 - T * 1.75) * L_(al * .8 - an * rad * .7, 5.5, .52 - T * 3.0) * ss(.012, .075, T); page = np.clip(.60 + .62 * T, 0, 1.12) * ink
    page = np.where(st | (m == BONE), np.clip(.45 + .75 * T, 0, 1.1) * L_(al + w1 * .5, 9, .75 - T * 1.7) * L_(an * .6 + al, 8, .48 - T * 1.8) * ss(.01, .06, T), page); page = np.where(fat, np.clip(.50 + .62 * T, 0, 1.12) * L_(al, 8.5, .86 - T * 1.75) * L_(an * .5 + al * .8, 8, .42 - T * 2.1) * ss(.01, .06, T), page); page = np.where(m == DRESS, np.clip(.44 + .8 * T, 0, 1.) * L_(an * .5, 7, 1.0 - T * 2.4) * L_(al + an * .3, 8, .6 - T * 2.6) * ss(.01, .06, T), page)
    ey = np.full((H, W), 1., f32)
    for ce, gz, ri, pu, R, up in k.get('eyes', []):
        q = pj(cam, ce)[0]; h = int(R * f / q[2] * 1.5) + 3; x0, x1, y0, y1 = max(0, int(q[0]) - h), min(W, int(q[0]) + h), max(0, int(q[1]) - h), min(H, int(q[1]) + h)
        if x1 <= x0 or y1 <= y0: continue
        s_ = np.s_[y0:y1, x0:x1]; v = P3[s_] - ce; r_ = np.linalg.norm(v, axis=2); v = v / (r_[..., None] + 1e-6); a = np.arccos(np.clip(v @ gz, -1, 1)); sd = unit(np.cross(A(0, 1, 0), gz)); uu = np.cross(gz, sd); x, y = v @ sd, v @ uu; tx = .5 + .5 * np.sin(np.arctan2(y, x) * 26); ir = np.where(a < pu, 0, np.where(a < ri, .22 + .40 * tx * ss(pu, ri, a), np.where(a < ri + .07, 0, .96))); hl = np.exp(-((x + .16) ** 2 + (y - .18) ** 2) / .007); ey[s_] = np.where((r_ < R * 1.5) & (m[s_] == EYE), np.maximum(ir, hl), ey[s_])
    page = np.where(m == EYE, ey * np.clip(.60 + .8 * ao, 0, 1), page); warm = np.where(m == GLOW, 1.35, warm); page = np.where(m == GLOW, .55 + .35 * nv, page)
    # the ground knows where they are
    gx, gs = P3[..., 0], P3[..., 2] + s; Zg = zone(DC); inn = lambda a, b, e=1.: ss(a - e, a + e, gs) * ss(b + e, b - e, gs); crk = fld(gx * 1.1, 0, gs * 1.1, 4); water = inn(Zg[1] + .5, Zg[2] - .8) * ss(2.6, 3.2, gx + .8 * (crk - .47)); town = inn(Zg[2], Zg[4], 1.5); c2 = np.abs(crk - .47) * 2; tone = (.22 + .80 * lit * ao) * (.70 + .7 * fld(gx * .7, 5, gs * .7, 4)); far = np.maximum(1, 2 ** np.floor(np.log2(np.maximum(z / 9, 1)))); g1 = np.abs(((gx * 5 / far + crk * 5) % 1) - .5) * 2; crack = ss(.0, .05, c2) * (1 - town) + town; pv = np.minimum(np.abs(((gs * .55) % 1) - .5) * 2, np.abs(((gx * .55 + .5 * np.floor(gs * .55)) % 1) - .5) * 2); pave = 1 - town * (1 - ss(.02, .02 + .10 * far / 2, pv)) * ss(40, 12, z); tone = tone * crack * pave; pg = np.clip(.46 + .5 * tone, 0, 1) * ss(.74 - tone * 1.7, 1.04 - tone * 1.7, g1) * ss(.02, .10, tone); wv = np.abs(((gx * 3.2 / far + 1.6 * fld(gx * .8, t * .5, gs * .35, 3) * 2) % 1) - .5) * 2; pw = np.clip(.75 * ss(.30, .62, wv) + .05, 0, 1); pg = pg * (1 - water) + pw * water; fog = np.exp(-np.maximum(z - 16, 0) / 60); pg = pg * fog + .46 * (1 - fog); page = np.where(gnd, pg, page)
    bg = np.where(m < -.5, sky(boil % 3, float(ss(4, 26, t)), 0), page); bg = strips(bg, z, t, s, (~body).astype(f32)); mist = float(ss(30, 35, t)) * .62; hy = cam[15]; bg = bg * (1 - mist * np.exp(-((yy - hy) / (.16 * H)) ** 2)) + .50 * mist * np.exp(-((yy - hy) / (.16 * H)) ** 2); page = np.where(body, page, bg)
    halo = cv2.GaussianBlur(body.astype(f32), (0, 0), 13 * Q); page = np.where(body | gnd & (yy > hy + .06 * H), page, page + .34 * np.clip(halo * 1.9, 0, 1) * (1 - page)); lz = np.log(np.minimum(z, 60)); e = np.zeros((H, W), f32)
    for rd, wt in ((1.1, 1.), (2.6, .9)):
        for ax, ay in ((1, 0), (0, 1), (1, 1), (1, -1)): M = lambda sx: cv2.warpAffine(lz, np.array([[1, 0, sx * ax * rd * Q], [0, 1, sx * ay * rd * Q]], f32), (W, H), borderMode=cv2.BORDER_REPLICATE); e = np.maximum(e, wt * ss(.005, .02, np.abs(M(1) + M(-1) - 2 * lz)))
    N3 = np.dstack([cv2.Laplacian(cv2.GaussianBlur(n[..., i], (0, 0), .9 * Q), cv2.CV_32F) for i in range(3)]); e = np.maximum(e, .8 * body * ss(.10, .30, np.abs(N3).sum(2) * Q)); return page * (1 - e * (cv2.dilate(body.astype(np.uint8), np.ones((3, 3))) > 0)), warm
def strokes(page, o, cam, k, t, boil):
    """hair, rags, bristles, sweat, smoke: single strokes of the brush"""
    z = o[..., 0]; HP, HR, hs, KP, KR, B, F = k['HP'], k['HR'], k['hs'], k['KP'], k['KR'], k['B'], k['F']; m = m_(t); lay, edge = np.zeros((H, W), f32), np.zeros((H, W), f32)
    def st(P, w0, w1, bias=.12, hl=True):
        q = pj(cam, P); n = len(q); ppu = cam[12] / q[:, 2]
        for i in range(n - 1):
            x, y = q[i, 0], q[i, 1]
            if not (0 <= x < W and 0 <= y < H) or q[i, 2] > z[int(y), int(x)] + bias: continue
            f = i / (n - 1); w = max(1, int(round((w0 * (1 - f) + w1 * f) * ppu[i]))); a = (int(x * 16), int(y * 16)); b = (int(q[i + 1, 0] * 16), int(q[i + 1, 1] * 16))
            if hl and f < .55: cv2.line(edge, a, b, 1., w + max(1, int(1.6 * Q)), cv2.LINE_AA, 4)
            if hl: cv2.line(edge, a, b, 0., w, cv2.LINE_AA, 4)
            cv2.line(lay, a, b, 1., w, cv2.LINE_AA, 4)
    u = np.linspace(0, 1, 18)[:, None]; r = np.random.default_rng(7); j = np.random.default_rng(boil); wind = .10 * math.sin(t * 2.1)
    lost = float(ss(12.8, 15.5, t)) * .45 + .45 * float(ss(29.5, 31, t)); n = 420                                     # he needs shampoo, and it is her hair that goes
    for i in range(n):
        a, e, ln, x1, x2, wd, keep = r.uniform(-2.75, 2.75), r.uniform(.12, 1.25), r.uniform(.5, 1.5), r.normal(0, .16), r.normal(0, .16), r.uniform(.010, .026), r.random()
        if keep < lost or (abs(a) > 2.2 and e < .5): continue
        if m < .5 and (math.cos(a) < 0) and e < 1.0: continue                  # drawn back from her face while she still has time for it
        d = A(math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e) * .8 + .1 * math.sin(e)); pull = float(ss(.5, .1, m)); p = HP + HR @ ((A(0, .22, -.10) + d * A(.43, .47, .52)) * hs); g = hs * ln; o_ = HR @ d; back = -HR[:, 2] * (1 - m) * (.55 + .9 * pull) - HR[:, 0] * d[0] * .5 * pull; st(p + o_ * .16 * hs * np.sqrt(u) + (A(0, -1, 0) + back) * g * (.95 - .15 * m) * u ** 1.35 + A(x1, 0, x2 + wind) * hs * u ** 1.3 + A(.10, 0, -.08) * hs * np.sin(u * (4 + 4 * keep) + i // 6) * u ** .7 * (.3 + .7 * m) + j.normal(0, .006, 3), wd * hs * .8, .003)
    if m < .4:
        for i in range(46): a = r.uniform(-.02, .16); s_ = r.choice([-1, 1]); p = B(a) + A(s_ * r.uniform(.20, .30), -.20, r.normal(-.02, .06)); st(p + A(s_ * .05, 0, 0) * np.sqrt(u) + A(0, -1, 0) * r.uniform(.42, .62) * u + A(0, 0, -.10 + wind) * u ** 2, .003, .006, .1, False)
    if m > .3:
        for i in range(170): a = r.uniform(.0, .32); s_ = r.choice([-1, 1]); w_ = r.uniform(.3, .74); p = B(a) + A(s_ * w_, -.18 - .35 * (w_ < .6), r.normal(0, .12)); ln = r.uniform(.3, 1.1) * float(ss(.3, .6, m)); st(p + A(s_ * .10, 0, 0) * np.sqrt(u) + A(0, -1, 0) * ln * u + A(r.normal(0, .12), 0, r.normal(0, .12) + wind) * u ** 2 + A(.06, 0, .05) * np.sin(u * 8 + i) * u, r.uniform(.02, .06), .005)
    n = int(np.interp(t, [0, 7, 8, 40], [70, 90, 340, 340])); hl = np.interp(t, [0, 7, 8, 14], [.10, .10, .26, .34])
    for i in range(n):
        a = r.uniform(-math.pi, math.pi); e = r.uniform(.42, 1.5); d = A(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)); ln, x1, wd = r.uniform(.4, 1.3) * hl * F, r.normal(0, .25), r.uniform(.6, 1.2)
        if d[2] > .45 and d[1] < .72: continue
        p = KP + KR @ ((A(0, .20, -.04) + d * A(.42, .42, .46)) * .92 * F); st(p + KR @ d * ln * .5 * u[::2] + (KR @ A(d[0] * .6 + x1, -.55, .35)) * ln * u[::2] ** 1.6 + j.normal(0, .004, 3), .018 * F * wd, .003, .2)
    if t > 17:
        for i in range(int(260 * ss(17, 25, t))): a, e = r.uniform(-1.1, 1.1), r.uniform(-.95, -.28); d = A(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)); p = KP + KR @ ((A(0, -.12, .10) + d * A(.47, .42, .42)) * .92 * F); st(p + A(0, -.10, 0) * u[:4], .006 * F, .004, .3, False)
    S = state(t); rg = S['rage']
    if S['eyeop'] < .06:
        for q in (-1, 1): st(np.array([KP + KR @ (A((.155 + .078 * a) * q, .055 + .022 * (1 - a * a), .475 - .06 * a * a - .05 * a) * .92 * F) for a in np.linspace(-1, 1, 9)]), .030 * F, .020 * F, .3, False); st(np.array([KP + KR @ (A((.155 + .10 * a) * q, -.035 - .03 * (1 - a * a), .46 - .05 * a) * .92 * F) for a in np.linspace(-1, 1, 8)]), .010, .006, .3, False)
    for q in (-1, 1): st(np.array([KP + KR @ (A((.165 + .11 * a) * q, .235 - .075 * rg * (1 - a) - .02 * a * a, .44 - .09 * a) * .92 * F) for a in np.linspace(-1, 1, 9)]), (.020 + .030 * rg) * F, .010 * F, .35, False)
    if rg > .3:                                                                # the vein, and the steam coming off him
        for q in (-1, 1): st(np.array([KP + KR @ (A(q * (.27 + .03 * math.sin(i * 1.9)), .26 + i * .035, .36 - i * .03) * .92 * F) for i in range(7)]), .016 * F * rg, .008 * F, .3, False)
        for i in range(9): a = -1.3 + i * .325; d = KR @ A(math.sin(a), math.cos(a) * .9 + .15, 0); st(KP + d * F * (.95 + .35 * u + .06 * j.random()) , .014 * F * rg, .034 * F * rg, 9, True)
    tr = S['tremble'] * (t < 49.8)
    if tr > .25:                                                               # she shakes: the hand that draws her shakes
        for i in range(12): p = B(.15 + .8 * j.random()) + A(-1.1 - .5 * j.random(), .2 + .5 * j.random(), 0); st(p + A(0, .34, .07) * (u - .5) + A(0, 0, .05) * np.sin(u * 9), .016 * tr, .006, 9, True)
        for i in range(5): a = (t * 1.1 + i * .37) % 1; p = HP + HR @ (A(-.36 + .16 * i, .30 - .95 * a, .40) * hs); st(p + A(0, -.09, 0) * u[:5], .018, .034, .3, True)
    if k.get('smoke') is not None:
        for i in range(7): a = (t * .28 + i / 7) % 1; p = k['smoke'] + A(.0, 1.5 * a, -1.4 * a * a - .2 * a); g = .10 + .30 * a; st(p + np.concatenate([0 * u, g * np.cos(u * 3.1 + i * 2.3) * (1 + .3 * np.sin(u * 7)), g * .7 * np.sin(u * 3.1 + i * 2.3)], 1), .012 * (1 - a), .004, 9, True)
    return np.clip(page * (1 - lay) + .8 * edge * (1 - lay) * .75, 0, 1.2)
def bark(page, x, boil):
    """a black tree goes by, close to us"""
    r = np.random.default_rng(3); yy, xx = np.mgrid[0:H, 0:W].astype(f32); n = lambda s: cv2.GaussianBlur(np.interp(yy[:, 0], np.linspace(0, H, 40), r.normal(0, s * Q * 1.6, 40)).astype(f32)[:, None], (1, 0) if False else (0, 0), 26 * Q); a, b = x * W + n(14), (x + 1.45) * W + n(14); u = (xx - x * W) / W; g = fld(u * 9, yy / H * 1.3, 2 + .02 * (boil % 3), 4); l = np.abs(((u * 24 + g * 9) % 1) - .5) * 2; t = .10 + .38 * ss(.86, .99, l) * ss(.35, .6, g); k = ss(-2 * Q, 2 * Q, xx - a) * ss(-2 * Q, 2 * Q, b - xx); return page * (1 - k) + t * k
_ft = {}
def text(im, t, boil):
    for i, (b, e, s, kd) in enumerate(SAYS):
        if not b <= t < e: continue
        sz = {0: 112, -1: 150, 1: 150, 2: 200, 3: 300, 4: 165, 5: 110}[kd]; x, y = (540, 250) if kd != -1 else (540, 1700); f = ImageFont.truetype('fonts/ReenieBeanie.ttf', int(sz * Q))
        if kd == 0: s = 'He has never walked\na single step'
        wd = max(f.getlength(q) for q in s.split('\n')) / Q
        if wd > 900: f = ImageFont.truetype('fonts/ReenieBeanie.ttf', int(sz * Q * 900 / wd))
        l = Image.new('L', (W, H)); r = np.random.default_rng(boil % 3 + i * 7); d = ImageDraw.Draw(l); d.multiline_text(((x + r.normal(0, 1.5)) * Q, (y + r.normal(0, 1.5)) * Q), s, font=f, fill=255, anchor='mm', align='center', spacing=int(6 * Q), stroke_width=max(1, int((1.3 + (kd in (3, 4)) * 1.5) * Q))); l = np.asarray(l.rotate((-3 if kd > 0 else 2) + r.normal(0, .3), center=(x * Q, y * Q), resample=Image.BICUBIC), f32) / 255; a = float(ss(b - .01, b + .12, t) * ss(e, e - .15, t)); bk = cv2.GaussianBlur(cv2.dilate(l, np.ones((max(3, int(13 * Q)),) * 2)), (0, 0), 9 * Q); im = im * (1 - a * np.clip(bk * 1.2, 0, .94))[..., None]; im = im * (1 - a * l[..., None]) + (a * l)[..., None] * np.array([240, 234, 220], f32)
    ag = [n for b, n in AGES if t >= b][-1] if HOOK <= t < 50 else None
    if ag: l = Image.new('L', (W, H)); ImageDraw.Draw(l).text((78 * Q, 1838 * Q), f'AGE {ag}', font=ImageFont.truetype('fonts/ReenieBeanie.ttf', int(104 * Q)), fill=255, anchor='ls', stroke_width=max(1, int(1.2 * Q))); l = np.asarray(l, f32) / 255; bk = cv2.GaussianBlur(cv2.dilate(l, np.ones((max(3, int(11 * Q)),) * 2)), (0, 0), 8 * Q); im = im * (1 - np.clip(bk, 0, .85))[..., None]; im = im * (1 - l[..., None]) + l[..., None] * np.array([240, 234, 220], f32)
    return im
def frame(i):
    T = (i % FRAMES) / FPS; boil = i % 1000; t = JUMP + T if T < HOOK - .22 else JUMP + T - END if T >= TREE + .55 else T; loop = t != T; np.random.seed(i); cam = camera(t); s = cam_at(t); S = state(t); off = walked(t) - s; c, k = rig.build(S)
    if off < 0: 
        for q in c.p: q[3] += off; q[6] += off * (q[0] == 0)
        for x in ('HP', 'KP', 'O', 'PH', 'smoke'):
            if k.get(x) is not None: k[x] = k[x] + A(0, 0, off)
        k['eyes'] = [(e[0] + A(0, 0, off), *e[1:]) for e in k['eyes']]; B0 = k['B']; k['B'] = lambda a: B0(a) + A(0, 0, off)
    a = c.arr(); L.load(ptr(a), len(a)); ph = k.get('PH', k['KP']); B = k['B']; hs = S['house']; lamps = np.array([[-9, 11, 7, 1.15, 0, 9], [8, 6, -8, .75, 0, 9], [*(ph + A(0, .05, -.10)), .75 * S['tel'], .55, 6], [*(B(.62) - A(0, .75, 0)), 2.6 * hs, .35, 6], [*(B(.42) - A(0, .75, 0)), 2.2 * hs, .35, 6]], f32); o = np.zeros((H, W, 14), f32); L.trace(W, H, ptr(cam), ptr(lamps), len(lamps), ptr(o)); page, warm = engrave(o, cam, k, t, s, boil); page = strokes(page, o, cam, k, t, boil)
    for a_, b_ in ((HOOK - .50, HOOK + .10), (TREE + .27, TREE + .87)):
        if a_ <= T < b_: page = bark(page, -1.5 + 2.6 * (T - a_) / (b_ - a_), boil); warm = warm * 0
    dim = 1 - .30 * float(ss(47, 50, t)) * (t < 51.5) - (.30 * float(ss(54.5, 51.5, t)) if t >= 51.5 else 0); im = paper(page * dim * (1 + .012 * math.sin(i * 2.4)), warm * (.92 + .08 * math.sin(i * 1.7)), o, i % 4).astype(f32); im = text(im, T if T < HOOK or not loop else -1, boil); g = np.random.default_rng(i).normal(0, .5, 2) * Q; return np.clip(cv2.warpAffine(im, np.array([[1.002, 0, g[0]], [0, 1.002, g[1]]], f32), (W, H), borderMode=cv2.BORDER_REPLICATE), 0, 255).astype(np.uint8)
if __name__ == '__main__':
    if sys.argv[1] == '--render':
        a, b, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; tmp = out[:-4] + '.part.mp4'; f = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -vf scale=1080:1920:flags=lanczos,fps=24 -c:v libx264 -preset medium -crf 15 -pix_fmt yuv420p {tmp}', shell=True, stdin=subprocess.PIPE); [f.stdin.write(frame(i).tobytes()) for i in range(a, b)]; f.stdin.close(); assert f.wait() == 0; os.replace(tmp, out)
    else:
        ims = [frame(int(round(float(x) * FPS))) for x in sys.argv[1].split(',')]; n = int(os.environ.get('COLS', 6)); ims += [ims[0] * 0] * (-len(ims) % n); cv2.imwrite(sys.argv[2] if len(sys.argv) > 2 else 'sheet.jpg', np.vstack([np.hstack(ims[j:j + n]) for j in range(0, len(ims), n)])[..., ::-1], [1, 93])
