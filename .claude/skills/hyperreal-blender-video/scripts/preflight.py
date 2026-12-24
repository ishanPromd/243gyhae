"""Check the machine and estimate render time.
python preflight.py [--frames 360] [--sec-per-frame 15]   (time one real frame of YOUR scene for the second value)"""
import argparse, importlib.util as u, os, shutil
a = argparse.ArgumentParser(); a.add_argument('--frames', type=int, default=360); a.add_argument('--sec-per-frame', type=float); a = a.parse_args()
bad = 0
for mod, pkg in dict(bpy='bpy', cv2='opencv-python-headless', scipy='scipy', PIL='pillow', OpenEXR='OpenEXR', numpy='numpy').items():
    ok = u.find_spec(mod) is not None; bad += not ok; print(('ok      ' if ok else 'MISSING ') + pkg)
ok = shutil.which('ffmpeg') is not None; bad += not ok; print(('ok      ' if ok else 'MISSING ') + 'ffmpeg')
free = shutil.disk_usage('.').free / 1e9; need = a.frames * .012
print(f'cores {os.cpu_count()}, free disk {free:.0f} GB, about {need:.1f} GB needed for frames')
if a.sec_per_frame: s = a.frames * (a.sec_per_frame + 1.5); print(f'estimate: {s / 3600:.1f} h for {a.frames} frames including the phone look')
else: print('no estimate: time one frame of the real scene and pass --sec-per-frame')
raise SystemExit(1 if bad else 0)
