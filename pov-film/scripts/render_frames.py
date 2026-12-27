"""Render frames from the built .blend. Resumable: existing frames are skipped.

python scripts/render_frames.py --profile preview --frames 1-1020
python scripts/render_frames.py --profile final   --frames 280,560,700 --out output/stills
python scripts/render_frames.py --profile container --shard 0/2          (split across processes)
blender -b -P scripts/render_frames.py -- --profile final --device OPTIX
"""
import argparse
import os
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
from film import config as C, post
from film.timeline import TC

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
ap = argparse.ArgumentParser()
ap.add_argument("--profile", default="preview", choices=list(C.PROFILES))
ap.add_argument("--frames", default=f"1-{C.FRAMES}")
ap.add_argument("--step", type=int, default=1)
ap.add_argument("--out", default=None)
ap.add_argument("--shard", default="0/1")
ap.add_argument("--threads", type=int, default=0)
ap.add_argument("--samples", type=int, default=0)
ap.add_argument("--res", type=int, default=0, help="override width, height follows 9:16")
ap.add_argument("--device", default="CPU", help="CPU, OPTIX, CUDA, HIP, METAL, ONEAPI")
ap.add_argument("--blend", default=C.BLEND)
ap.add_argument("--no-mb", action="store_true")
ap.add_argument("--progressive", action="store_true", help="every 8th frame first, then 4th, 2nd, all: the whole film is reviewable early")
a = ap.parse_args(argv)

bpy.ops.wm.open_mainfile(filepath=a.blend)
S = bpy.context.scene
post.render_settings(S, a.profile)
if a.res:
    S.render.resolution_x, S.render.resolution_y = a.res, a.res * 16 // 9
if a.samples:
    S.cycles.samples = a.samples
if a.threads:
    S.render.threads_mode, S.render.threads = "FIXED", a.threads
if a.device != "CPU":
    pr = bpy.context.preferences.addons["cycles"].preferences
    pr.compute_device_type = a.device
    pr.get_devices()
    for d in pr.devices:
        d.use = True
    S.cycles.device = "GPU"
    S.cycles.denoiser = "OPTIX" if a.device == "OPTIX" else "OPENIMAGEDENOISE"

frames = []
for part in a.frames.split(","):
    if "-" in part:
        lo, hi = map(int, part.split("-"))
        frames += list(range(lo, hi + 1, a.step))
    else:
        frames.append(int(part))
if a.progressive:
    order = {0: 0, 4: 1, 2: 2, 6: 2}
    frames.sort(key=lambda f: (order.get((f - 1) % 8, 3), f))
i, n = map(int, a.shard.split("/"))
frames = frames[i::n]
out = os.path.abspath(a.out or os.path.join(C.OUTPUT, "frames_" + a.profile))
os.makedirs(out, exist_ok=True)
mb = S.render.use_motion_blur and not a.no_mb
base = S.cycles.samples
t0, done = time.time(), 0
for f in frames:
    path = os.path.join(out, f"{f:04d}.png")
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        continue
    # nothing but the lens moves while time is stopped: spend blur only where it shows
    frozen = TC.rate("world", C.f2t(f)) < 1e-4
    S.render.use_motion_blur = mb and not (frozen and a.profile in ("container", "social", "draft"))
    if a.profile in ("container", "social"):    # held frames are looked at longer, moving ones are blurred
        S.cycles.samples = round(base * max([1.3 if frozen else 1.0] + [k for lo, hi, k in C.HERO if lo <= f <= hi]))
    if a.profile == "social":
        S.cycles.denoising_prefilter = "FAST" if any(lo <= f <= hi for lo, hi in C.FOGGED) else "ACCURATE"
    t1 = time.time()
    S.frame_set(f)
    S.render.filepath = path + ".tmp.png"
    bpy.ops.render.render(write_still=True)
    os.replace(path + ".tmp.png", path)
    done += 1
    el = time.time() - t0
    print(f"FRAME {f} {time.time() - t1:.1f}s  avg {el / done:.1f}s", flush=True)
print("DONE", done, "frames")
