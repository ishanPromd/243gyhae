"""One-off asset step: turns MPFB's CC0 skin-region pictures into per-vertex weights, so the film
itself needs no image files.   python scripts/make_face_masks.py <mpfb data folder>"""
import gzip
import json
import os
import sys
import bpy
import numpy as np

here = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "mpfb_cc0")
src = os.path.join([a for a in sys.argv if os.path.isdir(a)][-1], "textures")
uv, pairs, g = [], set(), ""
with gzip.open(os.path.join(here, "base.obj.gz"), "rt") as f:
    for ln in f:
        if ln.startswith("vt "):
            uv.append([float(x) for x in ln.split()[1:3]])
        elif ln.startswith("g "):
            g = ln.split()[1]
        elif ln.startswith("f ") and not g.startswith("joint-"):
            pairs |= {tuple(int(q) - 1 for q in p.split("/")[:2]) for p in ln.split()[1:]}
uv, pairs = np.array(uv), np.array(sorted(pairs))
out = {}
for name in ("lips", "eyelids", "ears", "fingernails", "inside-mouth", "face"):
    im = bpy.data.images.load(os.path.join(src, f"mpfb_{name}.jpg"))
    w, h = im.size
    px = np.empty(w * h * im.channels, np.float32)
    im.pixels.foreach_get(px)
    a = px.reshape(h, w, im.channels)[:, :, 0]
    q = uv[pairs[:, 1]]
    v = a[np.clip((q[:, 1] * h).astype(int), 0, h - 1), np.clip((q[:, 0] * w).astype(int), 0, w - 1)]
    best = {}
    for i, x in zip(pairs[:, 0], v):
        if x > 0.04:
            best[int(i)] = max(best.get(int(i), 0), round(float(x), 3))
    out[name] = best
    print(name, len(best))
with gzip.open(os.path.join(here, "skin_regions.json.gz"), "wt") as f:
    json.dump(out, f)
