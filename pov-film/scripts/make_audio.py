"""Synthesise the synchronised soundtrack: output/still_on_duty.wav (needs cache/motion.npz from the build)."""
import os
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from film import audio, config as C

d = np.load(os.path.join(C.CACHE, "motion.npz"))
t = time.time()
p = os.path.join(C.OUTPUT, "still_on_duty.wav")
audio.render(dict(pos=d["cam_pos"], yaw=d["cam_yaw"]), {k: d[k] for k in ("y", "w", "world_speed", "nose")}, p)
print("audio", p, round(time.time() - t, 1), "s")
