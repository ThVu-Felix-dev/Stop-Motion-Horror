"""Compiles the two engines and carves the 90-odd faces, hands and statues, once."""
import os, subprocess; D = os.path.dirname(os.path.abspath(__file__))
def cc(src, out):
    s, o = f'{D}/{src}', f'{D}/{out}'
    if not os.path.exists(o) or os.path.getmtime(o) < os.path.getmtime(s): t = f'{o}.{os.getpid()}'; subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', '-o', t, s, '-lm'], check=True); os.replace(t, o)
def ready():
    cc('room.c', 'libroom.so'); cc('relief.c', 'librelief.so')
    if not os.path.exists(D + '/build/lib.npz'): print('carving the faces, once (about a minute)', flush=True); subprocess.run([__import__('sys').executable, D + '/library.py'], check=True, cwd=D)
if __name__ == '__main__': ready()
