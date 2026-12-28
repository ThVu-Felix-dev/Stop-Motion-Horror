"""Gets everything ready once: opens the pictures and instruments, compiles the water, paints the three skies."""
import os, subprocess, sys, zipfile, glob
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D)
def ready():
    os.makedirs('img', exist_ok=True); os.makedirs('build/instruments', exist_ok=True)
    if not os.path.exists('build/instruments/bank.json'): zipfile.ZipFile('assets/instruments.zip').extractall('build/instruments')
    if not os.path.exists('libwaves.so'): subprocess.run('gcc -O3 -ffast-math -march=native -fopenmp -shared -fPIC waves.c -o libwaves.so -lm', shell=True, check=True)
    import cv2
    for f in glob.glob('assets/pictures/*.webp'):
        o = 'img/' + os.path.basename(f)[:-5] + '.png'
        if not os.path.exists(o): cv2.imwrite(o, cv2.imread(f, -1))
    if not os.path.exists('img/car.png'): subprocess.run([sys.executable, 'props.py'], check=True)
    if not os.path.exists('build_deep.npy'): subprocess.run([sys.executable, 'scenery.py'], check=True)
    if not os.path.exists('build_ring.npy'): subprocess.run([sys.executable, '-c', 'import world'], check=True)
if __name__ == '__main__': ready(); print('ready')
