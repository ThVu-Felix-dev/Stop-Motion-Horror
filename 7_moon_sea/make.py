"""python make.py                 the whole scene, here (many hours)
python make.py --part 3/20      only that share of the frames (GitHub gives each share its own machine)
python make.py --only 74,75      just these frames
python make.py --join           sound, and everything put together: out/MOON_SEA.mp4
SIZE=360 SPP=12 is a quick look"""
import os, sys, time, subprocess
W = int(os.environ.get("SIZE", 1080)); H = W * 16 // 9; SPP = int(os.environ.get("SPP", 28)); FRAMES = 240; name = lambda f: f"out/frames/{f:04d}.jpg"
def draw(fs):
    import cv2, scene
    os.makedirs("out/frames", exist_ok=True); os.makedirs("build", exist_ok=True); fs = [f for f in fs if not os.path.exists(name(f))]; S = scene.Stage(W, H, SPP)
    for f in fs: t0 = time.time(); a = S.shoot(f / scene.FPS, os.path.abspath("build/x.exr")); cv2.imwrite("build/x.jpg", scene.grade(a, f / scene.FPS)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 98, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); os.replace("build/x.jpg", name(f)); print(f"FRAME {f} drawn in {time.time() - t0:.0f} s", flush=True)
def join():
    miss = [f for f in range(FRAMES) if not os.path.exists(name(f))]; assert not miss, f"missing frames: {miss}"; subprocess.check_call([sys.executable, "sound.py", "build/sound.wav"]); subprocess.check_call("ffmpeg -v error -y -framerate 24 -i out/frames/%04d.jpg -i build/sound.wav -map 0:v -map 1:a -vf format=yuv420p -c:v libx264 -preset slow -crf 15 -maxrate 40M -bufsize 80M -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -shortest -movflags +faststart out/MOON_SEA.mp4", shell=True); print("out/MOON_SEA.mp4")
if "--part" in sys.argv: k, n = map(int, sys.argv[sys.argv.index("--part") + 1].split("/")); draw(range(k, FRAMES, n))
elif "--only" in sys.argv: draw([int(f) for f in sys.argv[sys.argv.index("--only") + 1].split(",")])
elif "--join" in sys.argv: join()
else: draw(range(FRAMES)); join()
