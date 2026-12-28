"""python join.py dad [--draft]   checks every piece, plays the music, puts them together: out/DAD_LOOK.mp4"""
import os, sys, subprocess, build; build.ready(); import cuts; from render import plan
kind = sys.argv[1]; half = '--draft' in sys.argv; d = f'out/{kind}' + ('_draft' if half else ''); bad = []
for a, f in plan(kind):
    n = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f'{d}/{f}'], capture_output=True, text=True).stdout.strip().strip(',')
    if n != str(min(cuts.PIECE, cuts.FRAMES - a)): bad.append(f'{f}: {n or "missing"}')
if bad: sys.exit('These pieces are not finished. Delete them and run render.py again:\n' + '\n'.join(bad))
open(d + '/list.txt', 'w').write(''.join(f"file '{f}'\n" for a, f in plan(kind))); subprocess.run([sys.executable, 'sound.py', d + '/sound.wav'], check=True); o = f'out/{cuts.NAME[kind]}' + ('_draft' if half else '') + '.mp4'
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', d + '/list.txt', '-i', d + '/sound.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-t', f'{cuts.FRAMES / 24:.4f}', '-movflags', '+faststart', o], check=True); print(o, f'{os.path.getsize(o) / 1e6:.0f} MB')
