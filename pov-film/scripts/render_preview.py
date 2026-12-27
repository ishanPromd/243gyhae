"""Fast look at the whole story: one still per beat plus a contact sheet.

python scripts/render_preview.py                 32 samples, 540x960, 14 beats -> output/preview/
python scripts/render_preview.py --animatic      every 3rd frame, tiny, for checking motion
Any option of render_frames.py can be appended (--threads, --device, --samples ...).
"""
import os
import runpy
import subprocess
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from film import config as C

T = C.T
BEATS = [T["mirror_hold"] + .2, T["mirror2_hold"] + .4, T["flee"] + 1.0, T["look1"] + .8, T["freeze_b"] + .4, 12.9, 14.0, T["face"], T["hand_reveal"] + .2,
         T["keeper_nod"] + .1, T["pull_a"] + .3, 24.6, T["barrier"] + .8, 31.6]


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out = os.path.join(C.OUTPUT, "preview")
    if "--animatic" in extra:
        extra.remove("--animatic")
        args = ["--profile", "draft", "--frames", f"1-{C.FRAMES}", "--step", "3", "--res", "180", "--samples", "6", "--no-mb", "--out", out + "_animatic"]
    else:
        args = ["--profile", "preview", "--frames", ",".join(str(C.t2f(b)) for b in BEATS), "--out", out]
    script = os.path.join(HERE, "render_frames.py")
    sys.argv = [script] + args + extra
    runpy.run_path(script, run_name="__main__")
    if "_animatic" in " ".join(args):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "10", "-pattern_type", "glob", "-i", out + "_animatic/*.png", "-i", os.path.join(C.OUTPUT, "still_on_duty.wav"),
                        "-vf", "scale=360:640", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", os.path.join(C.OUTPUT, "animatic.mp4")], check=True)
    else:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-pattern_type", "glob", "-i", out + "/*.png", "-vf", "scale=270:-1,tile=7x2:padding=6", "-frames:v", "1",
                        os.path.join(C.OUTPUT, "contact_sheet.png")], check=True)


main()
