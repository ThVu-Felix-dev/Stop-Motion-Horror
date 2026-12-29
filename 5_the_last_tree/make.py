"""python make.py [--draft]    the picture, the music, and both together: out/THE_LAST_TREE.mp4      --draft: small and quick      Q=1.5 draws every frame larger than it is shown"""
import os, sys, glob, subprocess, zipfile
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D); draft = '--draft' in sys.argv; d = 'out/draft' if draft else 'out/full'; os.makedirs(d, exist_ok=True); os.makedirs('build', exist_ok=True); FR, PIECE = 1248, 24
if not os.path.exists('build/instruments/bank.json'): zipfile.ZipFile('assets/instruments.zip').extractall('build/instruments')
env = {'Q': '1.5', **os.environ, 'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1'}
if draft: env['Q'] = '.4'
if '--piece' in sys.argv:                                                     # a worker: takes the next piece nobody has
    import film as F
    for a in range(0, FR, PIECE):
        o = f'{d}/{a:04d}.mp4'
        if os.path.exists(o): continue
        try: os.close(os.open(o + '.lock', os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        F.main(['--render', str(a), str(a + PIECE), o]); os.remove(o + '.lock'); print(o, flush=True)
    sys.exit()
[os.remove(f) for f in glob.glob(d + '/*.lock')]; a = ['--draft'] if draft else []
subprocess.run([sys.executable, '-c', 'import world'], check=True, env=env)   # grow the tree and paint the sky once
p = [subprocess.Popen([sys.executable, 'make.py', '--piece'] + a, env=env) for _ in range(os.cpu_count() or 2)]
if any([x.wait() for x in p]): sys.exit('drawing stopped')
L = [f'{i:04d}.mp4' for i in range(0, FR, PIECE)]
for f in L:
    n = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f'{d}/{f}'], capture_output=True, text=True).stdout.strip().strip(',')
    if n != str(PIECE): sys.exit(f'{f} is not finished: delete it and run again')
open(d + '/list.txt', 'w').write(''.join(f"file '{f}'\n" for f in L)); subprocess.run([sys.executable, 'sound.py', d + '/sound.wav'], check=True); o = 'out/THE_LAST_TREE' + ('_draft' if draft else '') + '.mp4'
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', d + '/list.txt', '-i', d + '/sound.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-t', '52', '-movflags', '+faststart', o], check=True); print(o, f'{os.path.getsize(o) / 1e6:.0f} MB')
