"""python join.py KIND [--scale s]   checks every piece, makes the sound, puts them together: out/NAME.mp4"""
import os, sys, subprocess, build; build.ready(); D = build.D
import cuts; from render import plan
kind = sys.argv[1]; q = float(sys.argv[sys.argv.index('--scale') + 1]) if '--scale' in sys.argv else 1; H = int(cuts.SIZE[kind][1] * q / 2) * 2; d = f'{D}/out/{kind}' + (f'_{H}' if q != 1 else ''); bad = []; total = 0
for f, n, a, r, k, N in plan(kind):
    c = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f'{d}/{f}'], capture_output=True, text=True).stdout.strip().strip(','); total += N * 24 // r
    if c != str(N * 24 // r): bad.append(f'{f}: {c or "missing"}, expected {N * 24 // r}')
if bad: sys.exit('These pieces are not finished. Delete them and run render.py again:\n' + '\n'.join(bad))
open(d + '/list.txt', 'w').write(''.join(f"file '{p[0]}'\n" for p in plan(kind)))
subprocess.run([sys.executable, D + '/sound.py', kind, d + '/sound.wav'], check=True, cwd=D); o = f'{D}/out/{cuts.NAME[kind]}' + (f'_{H}p' if q != 1 else '') + '.mp4'
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', d + '/list.txt', '-i', d + '/sound.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-t', f'{total / 24:.4f}', '-movflags', '+faststart', o], check=True); print(o, f'{total / 24:.1f}s', f'{os.path.getsize(o) / 1e6:.0f} MB')
