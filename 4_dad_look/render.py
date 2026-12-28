"""python render.py dad [--part 3/10]   draws every piece that is not there yet. Run it several times at once: they share the work."""
import os, sys, subprocess
import build; build.ready(); import cuts
def plan(kind, part=(0, 1)): L = list(range(0, cuts.FRAMES, cuts.PIECE)); return [(a, f'{a:04d}.mp4') for i, a in enumerate(L) if (i * 7 % len(L)) % part[1] == part[0]]
if __name__ == '__main__':
    kind = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1][0] != '-' else 'dad'; p = sys.argv[sys.argv.index('--part') + 1].split('/') if '--part' in sys.argv else (0, 1); half = '--draft' in sys.argv; d = f'out/{kind}' + ('_draft' if half else ''); os.makedirs(d, exist_ok=True)
    for a, f in plan(kind, (int(p[0]), int(p[1]))):
        o = f'{d}/{f}'; lock = o + '.lock'
        if os.path.exists(o): continue
        try: os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        subprocess.run([sys.executable, 'ending.py', '--render', str(a), str(min(a + cuts.PIECE, cuts.FRAMES)), o], check=True, env={**os.environ, 'OMP_NUM_THREADS': '1', 'Q': '.5' if half else '1'}); os.remove(lock); print(o, flush=True)
