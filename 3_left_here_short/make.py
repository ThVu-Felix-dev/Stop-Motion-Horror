"""python make.py [KIND] [--draft]   everything, start to finish. --draft: small and quick, to see that it works."""
import os, sys, subprocess, glob, build; build.ready(); D = build.D
import cuts
K = [a for a in sys.argv[1:] if not a.startswith('-')] or list(cuts.CUT); S = ['--scale', '.35'] if '--draft' in sys.argv else []; n = max(1, os.cpu_count() or 2)
for k in K:
    [os.remove(f) for f in glob.glob(f'{D}/out/{k}*/*.lock')]
    P = [subprocess.Popen([sys.executable, D + '/render.py', k] + S, env={**os.environ, 'OMP_NUM_THREADS': '1'}) for _ in range(n)]
    if any([p.wait() for p in P]): sys.exit('render stopped')
    subprocess.run([sys.executable, D + '/join.py', k] + S, check=True)
