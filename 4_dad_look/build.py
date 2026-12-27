"""Compiles the drawing engine once."""
import os, subprocess; D = os.path.dirname(os.path.abspath(__file__))
def cc(src, out):
    s, o = f'{D}/{src}', f'{D}/{out}'
    if not os.path.exists(o) or os.path.getmtime(o) < os.path.getmtime(s): t = f'{o}.{os.getpid()}'; subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-fwrapv', '-fopenmp', '-shared', '-fPIC', '-o', t, s, '-lm'], check=True); os.replace(t, o)
def ready(): cc('look.c', 'liblook.so')
if __name__ == '__main__': ready()
