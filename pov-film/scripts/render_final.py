"""Final render: 1080x1920, 256 samples (or --master for 512), motion blur, denoise, AgX, 16-bit PNG sequence.

blender -b -P scripts/render_final.py --                         auto-detects OPTIX / CUDA / HIP / METAL / ONEAPI, else CPU
blender -b -P scripts/render_final.py -- --master                512 samples
blender -b -P scripts/render_final.py -- --shard 0/3             one machine out of three
Interrupted renders continue where they stopped: finished frames are skipped.
"""
import os
import runpy
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import bpy
from film import config as C


def best_device():
    if "cycles" not in bpy.context.preferences.addons:
        return "CPU"
    pr = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            pr.compute_device_type = kind
            pr.get_devices()
        except TypeError:                       # back-end not compiled into this Blender
            continue
        if any(d.type == kind for d in pr.devices):
            return kind
    return "CPU"


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    profile = "final"
    if "--master" in extra:
        extra.remove("--master")
        profile = "master"
    dev = [] if "--device" in extra else ["--device", best_device()]
    if not os.path.exists(C.BLEND):
        raise SystemExit("Build the scene first: scripts/build_scene.py")
    print("final render:", C.PROFILES[profile], "device", dev or extra)
    script = os.path.join(HERE, "render_frames.py")
    sys.argv = [script, "--profile", profile] + dev + extra
    runpy.run_path(script, run_name="__main__")


main()
