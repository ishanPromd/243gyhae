"""Mix the synchronised soundtrack: output/still_on_duty.wav (needs cache/motion.npz from the build)."""
import os
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from film import audio, config as C

d = np.load(os.path.join(C.CACHE, "motion.npz"))
t = time.time()
p = os.path.join(C.OUTPUT, "still_on_duty.wav")
r = audio.render(dict(pos=d["cam_pos"], yaw=d["cam_yaw"]), {k: d[k] for k in ("x", "y", "w", "world_speed", "nose", "keeper")}, p)
print(f"audio {p}: {r['lufs']:.1f} LUFS (5.1: {r['lufs6']:.1f}), peak {r['peak']:.1f} dBFS, train arrives at {r['hit']:.2f} s, {len(r['beats'])} heartbeats ({time.time() - t:.1f} s)")
