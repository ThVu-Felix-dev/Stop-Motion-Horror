"""python make.py [--draft]   everything, start to finish. --draft: half size, to see that it works."""
import os, sys, glob, subprocess, build; build.ready(); S = [a for a in sys.argv[1:] if a == '--draft']
[os.remove(f) for f in glob.glob('out/dad*/*.lock')]
P = [subprocess.Popen([sys.executable, 'render.py', 'dad'] + S) for _ in range(max(1, os.cpu_count() or 2))]
if any([p.wait() for p in P]): sys.exit('render stopped')
subprocess.run([sys.executable, 'join.py', 'dad'] + S, check=True)
