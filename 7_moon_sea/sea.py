"""The water. Three sizes of wave made with the Fourier method, sampled on a fan-shaped net that is finest under the camera."""
import numpy as np, cv2
G = 9.81; N = 512


class Tile:
    def __init__(s, L, lo, hi, rms, wind, seed, spread=2):
        r = np.random.default_rng(seed); k = np.fft.fftfreq(N, L / N) * 2 * np.pi; s.kx, s.ky = np.meshgrid(k, k); s.k = np.hypot(s.kx, s.ky); s.L = L; kk = np.where(s.k > 0, s.k, 1)
        c = (s.kx * wind[0] + s.ky * wind[1]) / kk; P = np.where((s.k > lo) & (s.k < hi), kk ** -4.0 * (np.abs(c) ** spread * np.where(c > 0, 1, .12) + .04), 0)
        s.h0 = np.sqrt(P) * (r.normal(size=(N, N)) + 1j * r.normal(size=(N, N))); s.w = np.sqrt(G * s.k); s.a = 1; s.a = rms / np.fft.ifft2(s.spec(0)).real.std()
    def spec(s, t):
        e = s.h0 * np.exp(-1j * s.w * t); return s.a * (e + np.conj(np.roll(e[::-1, ::-1], 1, (0, 1))))
    def at(s, t, chop):
        H = s.spec(t); kk = np.where(s.k > 0, s.k, 1); f = lambda a: np.fft.ifft2(a).real.astype(np.float32); h = f(H); dx = -chop * f(-1j * s.kx / kk * H); dy = -chop * f(-1j * s.ky / kk * H)
        g = N / s.L / 2; jx = (np.roll(dx, -1, 1) - np.roll(dx, 1, 1)) * g; jy = (np.roll(dy, -1, 0) - np.roll(dy, 1, 0)) * g; jc = (np.roll(dx, -1, 0) - np.roll(dx, 1, 0)) * g
        return np.dstack([dx, dy, h]), ((1 + jx) * (1 + jy) - jc * jc).astype(np.float32)


def look(img, L, x, y):
    u = (np.mod(x / L, 1) * N).astype(np.float32); v = (np.mod(y / L, 1) * N).astype(np.float32); p = np.pad(img, ((2, 3), (2, 3)) + ((0, 0),) * (img.ndim - 2), mode="wrap"); return cv2.remap(p, u + 2, v + 2, cv2.INTER_LINEAR)


sm = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))


class Sea:
    def __init__(s):
        w = np.array([.45, -.89]); s.T = [Tile(260, 0, .75, .34, w, 3), Tile(47, .75, 4.2, .105, w, 5, 1), Tile(9.1, 4.2, 60, .017, w, 8, .5)]; s.fade = [(4000, 9000), (260, 1100), (22, 75)]; s.chop = (1.25, 1.2, 1.0); s.c = {}
    def tex(s, t):
        if s.c.get("t") != t: s.c = dict(t=t, a=[q.at(t, c) for q, c in zip(s.T, s.chop)])
        return s.c["a"]
    def __call__(s, x, y, t, dist):
        """displacement (…,3) and foam 0..1 at rest points x, y"""
        D = np.zeros(x.shape + (3,), np.float32); F = np.zeros(x.shape, np.float32)
        for (d, j), q, (a, b), th in zip(s.tex(t), s.T, s.fade, (.50, .30, .2)):
            k = 1 - sm(dist, a, b); D += look(d, q.L, x, y) * k[..., None]; J = look(j, q.L, x, y); F = np.maximum(F, np.clip((th - J) / .55, 0, 1) * k)
        return D, F
    def height(s, x, y, t):
        X, Y = np.float32([[x]]), np.float32([[y]]); px, py = X.copy(), Y.copy()
        for _ in range(4): D, _f = s(px, py, t, np.zeros_like(px)); px, py = X - D[..., 0], Y - D[..., 1]
        return float(D[0, 0, 2])


def fan(rows, cols, near, far, half):
    """angles and distances of the net; rows of equal ratio"""
    r = near * (far / near) ** np.linspace(0, 1, rows); a = np.linspace(-half, half, cols); A, R_ = np.meshgrid(a, r); i = np.arange(rows * cols).reshape(rows, cols); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    return A.astype(np.float32), R_.astype(np.float32), F
