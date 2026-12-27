"""Calm the grain of a low-sample full-size render. Classic picture arithmetic: nothing is invented, only averaged.

1. The neighbouring frames are moved onto this one along the measured motion and averaged in wherever they show the same
   thing. Rain, sparks and everything the motion does not explain is left exactly as rendered.
2. If a second render of the same film exists (the half-size `container` frames), the broad light of both is averaged too.

python scripts/steady.py output/frames_social output/frames_steady --prior output/frames_container --frames 1-1128
"""
import argparse
import os
from multiprocessing import Pool
import cv2
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("out")
ap.add_argument("--prior", default=None)
ap.add_argument("--frames", default="1-1128")
ap.add_argument("--reach", type=int, default=2, help="neighbours used on each side")
ap.add_argument("--jobs", type=int, default=os.cpu_count())
a = ap.parse_args()


def load(d, f):
    p = os.path.join(d, f"{f:04d}.png")
    return cv2.imread(p).astype(np.float32) if os.path.exists(p) else None


def blur(x, s):
    return cv2.GaussianBlur(x, (0, 0), s)


def small(x):
    return cv2.resize(x, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)


def grey(x):
    return np.clip(blur(cv2.cvtColor(small(x), cv2.COLOR_BGR2GRAY), 1.0) * 1.6, 0, 255).astype(np.uint8)


def work(f):
    cv2.setNumThreads(1)
    cur = load(a.src, f)
    if cur is None:
        return f, None
    h, w = cur.shape[:2]
    lum = blur(cur, 3).max(2)
    tol = 2.0 + 0.055 * lum                                     # how far two views of the same thing may differ
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    g0, wide = grey(cur), blur(small(small(cur)), 12) + 2
    tot, wsum = cur.copy(), np.ones((h, w), np.float32)
    for k in range(-a.reach, a.reach + 1):
        nb = load(a.src, f + k) if k else None
        if nb is None:
            continue
        fl = cv2.resize(dis.calc(g0, grey(nb), None), (w, h), interpolation=cv2.INTER_LINEAR) * 2
        wp = cv2.remap(nb, gx + fl[..., 0], gy + fl[..., 1], cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT, borderValue=(-999,) * 3)
        inside = wp.min(2) > -60
        wp = np.clip(wp, 0, 255)
        gain = np.clip(wide / (blur(small(small(wp)), 12) + 2), 0.6, 1.6)       # exposure rides and heartbeats
        wp = wp * cv2.resize(gain, (w, h), interpolation=cv2.INTER_LINEAR)
        d = blur(np.abs(blur(wp - cur, 1.6)).max(2), 1.2)
        wt = np.exp(-(d / tol) ** 2) * inside
        tot += wp * wt[..., None]
        wsum += wt
    out = tot / wsum[..., None]
    prior = load(a.prior, f) if a.prior else None
    if prior is not None:
        d = blur(prior - small(out), 3.0)
        t = 2.0 + 0.055 * small(lum)
        d *= np.exp(-(np.abs(d).max(2) / t) ** 2)[..., None]
        out += 0.5 * cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC)
    rng = np.random.default_rng(f)
    out += rng.random((h, w, 1), np.float32) - 0.5               # dither: no bands in the dark sky
    cv2.imwrite(os.path.join(a.out, f"{f:04d}.png"), np.clip(np.round(out), 0, 255).astype(np.uint8))
    return f, float(wsum.mean())


if __name__ == "__main__":
    os.makedirs(a.out, exist_ok=True)
    fr = []
    for part in a.frames.split(","):
        lo, _, hi = part.partition("-")
        fr += range(int(lo), int(hi or lo) + 1)
    with Pool(a.jobs) as p:
        got = [r for r in p.imap_unordered(work, fr) if r[1]]
    print("DONE", len(got), "frames, on average", round(float(np.mean([g[1] for g in got])), 2), "pictures in each")
