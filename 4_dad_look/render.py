"""python render.py KIND [--part i/n] [--scale s] [--draft]   draws the picture in small pieces, half a second each.
Pieces already in out/KIND are kept, so a stopped render goes on where it was, and several copies can work side by side."""
import os, sys, subprocess, time
os.environ.setdefault('OMP_NUM_THREADS', '1')
import build; build.ready()
from film import draw, pace; import cuts, cv2, numpy as np
cv2.setNumThreads(1)
def plan(kind):
    """(file, scene, first second, frames per second, first frame, frame count) for every piece, in order."""
    o = []; t = 0.
    for i, (n, a, b) in enumerate(cuts.CUT[kind]):
        r = pace(n); N = (round((t + b - a) * 12 + 1e-6) - round(t * 12 + 1e-6)) * (r // 12); t += b - a; s = r // 2
        o += [(f'{i:02d}_{n}_{k // s:02d}.mp4', n, a, r, k, min(s, N - k)) for k in range(0, N, s)]
    return o
def main():
    kind = sys.argv[1]; opt = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d; i, n = map(int, opt('--part', '0/1').split('/')); q = float(opt('--scale', '1')); W, H = [int(x * q / 2) * 2 for x in cuts.SIZE[kind]]; out = f'{build.D}/out/{kind}' + (f'_{H}' if q != 1 else ''); os.makedirs(out, exist_ok=True); t0 = time.time()
    for j, (f, name, a, r, k0, N) in enumerate(plan(kind)):
        p = f'{out}/{f}'
        if j % n != i or os.path.exists(p): continue
        try: os.close(os.open(p + '.lock', os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        e = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(r), '-i', '-', '-r', '24', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19' if H > 2000 else '16', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', p + '.tmp.mp4'], stdin=subprocess.PIPE)
        for k in range(k0, k0 + N): e.stdin.write(np.ascontiguousarray(draw(name, a + k / r + .01, W, H)).tobytes())
        e.stdin.close()
        if e.wait(): sys.exit(f'ffmpeg failed on {f}')
        os.rename(p + '.tmp.mp4', p); os.remove(p + '.lock'); print(f'{f}  {time.time() - t0:.0f}s', flush=True)
if __name__ == '__main__': main()
