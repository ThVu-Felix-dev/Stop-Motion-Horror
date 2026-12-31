"""python make.py                 the whole film, here, on every core (many hours)
python make.py --part 3/14       only that share of the frames (GitHub gives each share its own machine)
python make.py --join            sound, and everything put together: out/MOM_I_NEED.mp4
Q=1.5 draws every frame larger than it is shown; Q=.4 is a quick look"""
import os, sys, subprocess
from concurrent.futures import ThreadPoolExecutor
env = {'Q': '1.5', **os.environ, 'OMP_NUM_THREADS': '1'}; FRAMES, STEP = 672, 12; pieces = [(a, min(a + STEP, FRAMES)) for a in range(0, FRAMES, STEP)]; name = lambda a: f'out/pieces/{a:04d}.mp4'; py = sys.executable
def draw(ps):
    os.makedirs('out/pieces', exist_ok=True); subprocess.check_call([py, '-c', "import film, land; land.make(film.zone)"], env=env)
    def one(p):
        if not os.path.exists(name(p[0])): subprocess.check_call([py, 'film.py', '--render', str(p[0]), str(p[1]), name(p[0])], env=env); print('drawn', *p, flush=True)
    with ThreadPoolExecutor(int(os.environ.get('WORKERS', os.cpu_count()))) as ex: list(ex.map(one, ps))
def join():
    miss = [p for p in pieces if not os.path.exists(name(p[0]))]; assert not miss, f'missing pieces: {miss}'; os.makedirs('build', exist_ok=True); subprocess.check_call([py, 'sound.py', 'build/sound.wav'], env={**env, 'Q': '.2'}); open('build/list.txt', 'w').write(''.join(f"file '../{name(p[0])}'\n" for p in pieces)); subprocess.check_call('ffmpeg -v error -y -f concat -safe 0 -i build/list.txt -i build/sound.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 18 -maxrate 22M -bufsize 44M -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart out/MOM_I_NEED.mp4', shell=True); print('out/MOM_I_NEED.mp4')
if '--part' in sys.argv: k, n = map(int, sys.argv[sys.argv.index('--part') + 1].split('/')); draw(pieces[k::n])
elif '--join' in sys.argv: join()
else: draw(pieces); join()
