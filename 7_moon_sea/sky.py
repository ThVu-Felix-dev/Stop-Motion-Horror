"""The sky: one painted card 130 x 86 degrees wide. Moon, nebula, aurora, thin clouds."""
import numpy as np, cv2
AZ, EL0, EL1 = 65., -6., 80.
MOON = (0., 19.5, 13.2)                                    # azimuth, height, radius in degrees
sm = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))


def fbm(w, h, s, o=6, seed=0, g=.55, ax=1.0):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); a = 1; t = 0
    for i in range(o):
        n = (max(2, int(h / w * s * 2 ** i * ax) + 2), int(s * 2 ** i) + 2); out += a * cv2.resize(r.random(n).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); t += a; a *= g
    return out / t


def warp(im, dx, dy):
    h, w = im.shape[:2]; X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); return cv2.remap(im, X + dx.astype(np.float32), Y + dy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def grid(w, h):
    a = np.linspace(-AZ, AZ, w, dtype=np.float32); e = np.linspace(EL1, EL0, h, dtype=np.float32); return np.meshgrid(a, e)


def moon_face(n, seed=4):
    """a disc n x n: seas, craters, rays"""
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j].astype(np.float32); r = np.hypot(x, y); z = np.sqrt(np.clip(1 - r * r, 0, 1)); a = fbm(n, n, 4, 6, seed, .55); b = fbm(n, n, 14, 6, seed + 1, .6); R = np.random.default_rng(seed); m = np.ones((n, n), np.float32) * .92
    sea = sm(a + .10 * (b - .5), .50, .585) * sm(1 - r, .04, .35); m -= .46 * sea; m += .55 * (b - .5); hgt = np.zeros((n, n), np.float32)
    for i in range(900):
        t, q = R.uniform(0, 6.283), np.sqrt(R.random()) * .97; cx, cy = q * np.cos(t), q * np.sin(t); s = .006 + .066 * R.random() ** 16; f = np.sqrt(max(.05, 1 - q * q)); c0, c1 = [int((v + 1) / 2 * n) for v in (cx, cy)]; w = int(s * 2.2 * n / 2) + 3; sl = (slice(max(0, c1 - w), c1 + w), slice(max(0, c0 - w), c0 + w)); X, Y = x[sl] - cx, y[sl] - cy; u = X * np.cos(t) + Y * np.sin(t); v = -X * np.sin(t) + Y * np.cos(t); d = np.hypot(u / f, v) / s
        hgt[sl] += min(s, .012 + .25 * s) * (np.exp(-((d - 1) / .20) ** 2) - .9 * np.exp(-(d / .75) ** 4))
    gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0) * n / 16; gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1) * n / 16; m *= 1 + np.clip(.12 * gx - .17 * gy, -.30, .34)
    for t0, q, L in ((1.25, .62, .75), (3.6, .45, .4)):
        cx, cy = q * np.cos(t0), q * np.sin(t0); th = np.arctan2(y - cy, x - cx); d = np.hypot(x - cx, y - cy); m += .17 * np.exp(-d / L * 2.2) * np.clip(np.sin(th * 11 + 2 * np.sin(th * 5)), 0, 1) ** 2
    m *= .72 + .28 * z ** .5; return np.clip(m, .1, 1.5), sm(1 - r, -.001, .006)


def base(w=4096):
    h = int(w * (EL1 - EL0) / (2 * AZ)); A, E = grid(w, h); e = np.clip(E / 80, 0, 1); c = np.zeros((h, w, 3), np.float32)
    stops = [(0, (.30, .085, .17)), (.06, (.145, .045, .17)), (.18, (.040, .024, .135)), (.42, (.009, .014, .075)), (1, (.003, .006, .034))]
    for i in range(3): c[..., i] = np.interp(e, [s[0] for s in stops], [s[1][i] for s in stops])
    # the river of stars, from low left to high right, behind the moon
    u = (A * .52 + (E - 34) * .85); v = (A * .85 - (E - 34) * .52); n1, n2, n3 = fbm(w, h, 5, 7, 1), fbm(w, h, 9, 8, 2, .6), fbm(w, h, 3, 5, 3); wx = (n1 - .5) * 420; f = warp(fbm(w, h, 12, 8, 6, .62), wx, (n3 - .5) * 420); u2 = v + (n3 - .5) * 30; band = np.exp(-(u2 / 15) ** 2); dust = sm(f, .47, .60) * np.exp(-(u2 / 8) ** 2)
    neb = band * sm(n2 + .5 * (f - .5), .34, .72); c += neb[..., None] * np.float32((.42, .14, .66)) * .34; c += (band * sm(f, .50, .72) * sm(n1, .42, .62))[..., None] * np.float32((1.0, .18, .50)) * .46; c += (band * sm(1 - f, .46, .66) * sm(1 - n1, .42, .62))[..., None] * np.float32((.06, .50, .90)) * .36; c += (np.exp(-(u2 / 6) ** 2) * sm(n2, .40, .7))[..., None] * np.float32((1.0, .74, .52)) * .20; c *= (1 - .72 * dust)[..., None]
    fine = np.random.default_rng(9).random((h, w)).astype(np.float32); c += ((fine > 1 - .0045 * band) * band)[..., None] * np.float32((.9, .85, 1)) * .8
    c *= np.float32((.62, .66, .80))
    # the moon and its air
    d = np.hypot((A - MOON[0]) * np.cos(np.radians(E)), E - MOON[1]); R = MOON[2]; c += np.exp(-np.clip(d - R, 0, 99) / 3.2)[..., None] * np.float32((1.0, .52, .30)) * .34 + np.exp(-np.clip(d - R, 0, 99) / 12)[..., None] * np.float32((.42, .12, .44)) * .13 + np.exp(-((d - 21.5) / .9) ** 2)[..., None] * np.float32((.35, .5, .6)) * .10
    m, a = moon_face(1500); px = w / (2 * AZ); cx, cy = (MOON[0] + AZ) * px, (EL1 - MOON[1]) * px; M = cv2.warpAffine(np.dstack([m, a]), np.float32([[2 * R * px / 1500, 0, cx - R * px], [0, 2 * R * px / 1500, cy - R * px]]), (w, h), flags=cv2.INTER_AREA); warm = np.clip((MOON[1] + R - E) / (2 * R), 0, 1)[..., None]; tint = np.float32((1.0, .93, .80)) * (1 - warm) + np.float32((1.0, .66, .44)) * warm; g = M[..., 1:2]; c = c * (1 - g) + (M[..., :1] ** 2.3)[..., :] * tint * 1.28 * g
    return c


def clouds(w=3072):
    """alpha and light of thin clouds, wide so that they can slide"""
    h = int(w * (EL1 - EL0) / (2 * AZ)); A, E = grid(w, h); n = fbm(w, h, 5, 8, 21, .56, 4.2); n = warp(n, (fbm(w, h, 4, 4, 22) - .5) * 260, (fbm(w, h, 6, 4, 23) - .5) * 60); den = sm(n, .50, .70) * (np.exp(-((E - 5) / 7) ** 2) + .62 * np.exp(-((E - 25.5) / 5) ** 2) + .35 * np.exp(-((E - 44) / 9) ** 2)); return np.clip(den, 0, .95).astype(np.float32), n


def aurora(t, w=1100):
    """curtains that hang from folded lines; they answer the leap"""
    h = int(w * (EL1 - EL0) / (2 * AZ)); A, E = grid(w, h); out = np.zeros((h, w, 3), np.float32); p = .55 + .75 * sm(t, 6.9, 9.2)
    for k, (e0, ph, am, tall, lo, hi) in enumerate(((41, .0, 7, 17, (.10, 1.0, .55), (.55, .16, .95)), (54, 2.1, 6, 15, (.05, .75, .95), (.95, .15, .65)), (33, 4.4, 4, 11, (.25, .95, .45), (.2, .3, 1.0)))):
        x = A / 13; line = e0 + am * (np.sin(x * .9 + ph + t * .22) + .45 * np.sin(x * 2.3 - ph * 2 + t * .33)) + .12 * A * (-1) ** k; q = E - line; ray = .45 + .55 * np.sin(A * 1.9 + 3 * np.sin(A * .37 + ph) + t * .9 + ph) * np.sin(A * .73 - t * .5 + ph); ray = .35 + .65 * np.clip(ray, 0, 1); g = np.where(q > 0, np.exp(-q / (tall * (.5 + .6 * ray))), np.exp(-(q / 1.1) ** 2)) * ray * sm(65 - np.abs(A), 0, 22) * (.5 + .5 * np.sin(A * .09 + ph + t * .15)); m = np.clip(q / tall, 0, 1)[..., None]; out += g[..., None] * (np.float32(lo) * (1 - m) + np.float32(hi) * m) * (.62, .5, .30)[k]
    d = np.hypot(A - MOON[0], E - MOON[1]); return out * p * sm(d, MOON[2] * 1.0, MOON[2] * 1.9)[..., None]
