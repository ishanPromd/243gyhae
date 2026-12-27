"""What a braking train does to the place it arrives in: grit dancing on the boards before it is seen, a storm of
sparks and thrown rain at the locked wheels, and the wall of water it pushes in front of itself.

Everything is laid out in world time and baked to point caches, so it hangs in the air when time stops."""
import os
import numpy as np
import bpy
from . import config as C, geo
from .nodes import material
from .simulation import write_pc2
from .timeline import TC, W_FREEZE, W_JAM, smoother

FPS_W = 60
T = C.T
W = lambda k: float(TC.local("world", T[k] if isinstance(k, str) else k))
nose = lambda w: C.LANE_X + C.TRAIN_GAP - C.TRAIN_SPEED * (np.asarray(w) - W_FREEZE)
AXLES = np.array([1.95, 4.25, 9.85, 12.15])                   # locomotive wheelsets, metres behind the nose
RAIL_Y = C.TRACK_GAUGE / 2
SPINDLE = np.array([(-.5, 0, 0), (.5, 0, 0), (0, 1, 0), (0, -.5, .87), (0, -.5, -.87)])
SPINDLE_F = [(0, 3, 2), (0, 4, 3), (0, 2, 4), (1, 2, 3), (1, 3, 4), (1, 4, 2)]


def _spindles(P, V, length, width):
    """Needles centred on P (n x 3), pointing along V."""
    d = V / (np.linalg.norm(V, axis=1, keepdims=True) + 1e-9)
    a = np.cross(d, np.array([0.13, 0.31, 0.94]))
    a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-9
    b = np.cross(d, a)
    s = SPINDLE
    return (P[:, None] + d[:, None] * (s[:, 0] * length[:, None])[..., None]
            + a[:, None] * (s[:, 1] * width[:, None])[..., None] + b[:, None] * (s[:, 2] * width[:, None])[..., None])


def _cached(name, frames, F, mat, col, w0, tw):
    p = os.path.join(C.CACHE, name + ".pc2")
    os.makedirs(C.CACHE, exist_ok=True)
    write_pc2(p, frames)
    o = geo.add("FX_" + name, geo.quads("FX_" + name, frames[0], F, mat, True), col)
    mc = o.modifiers.new("path", "MESH_CACHE")
    mc.cache_format, mc.filepath, mc.play_mode, mc.time_mode = "PC2", p, "CUSTOM", "FRAME"
    mc.forward_axis, mc.up_axis = "POS_Y", "POS_Z"
    f = (tw - w0) * FPS_W
    geo.key_array(o, 'modifiers["path"].eval_frame', np.clip(f, 0, len(frames) - 1))
    on = np.where((f > 0) & (f < len(frames) - 1))[0]
    geo.key_step(o, "hide_render", [(int(on[0]) + 1, int(on[-1]) + 1)], 0.0, 1.0)
    return o


def _throw(rng, n, wa, wb, life, src, vel, size, keep, drag=0.0):
    """n slots that are born, fly and die again and again between world seconds wa and wb. Returns cache frames."""
    period = life[1] * 1.02
    K = int(np.ceil((wb - wa) / period)) + 2
    ph = rng.random(n) * period
    born = wa - period + ph[:, None] + period * np.arange(K)[None]              # n x K birth times
    L = rng.uniform(*life, (n, K))
    P0, V0 = src(rng, born), vel(rng, born)
    ln, wd = size(rng, (n, K))
    alive = (born >= wa) & (born <= wb)
    if keep is not None:                                                        # nothing may hang inside the travelling lens
        for wt in (W_FREEZE, W_FREEZE + 0.035, W_FREEZE + 0.07):
            a = wt - born
            q = P0 + V0 * a[..., None] + np.array([0, 0, -4.905]) * (a ** 2)[..., None]
            hit = np.zeros_like(alive)
            for c in keep:
                hit |= np.linalg.norm(q - c, axis=2) < 0.42
            alive &= ~(hit & (a > 0) & (a < L))
    frames = []
    for i in range(int((wb + life[1] - wa) * FPS_W) + 2):
        w = wa + i / FPS_W
        k = np.clip(np.floor((w - born[:, 0]) / period).astype(int), 0, K - 1)
        j = np.arange(n)
        a, l = w - born[j, k], L[j, k]
        on = alive[j, k] & (a >= 0) & (a < l)
        u = np.clip(a / l, 0, 1)
        slow = (1 - np.exp(-drag * a)) / drag if drag else a
        v = V0[j, k] * (np.exp(-drag * a) if drag else np.ones_like(a))[:, None] + np.array([0, 0, -9.81]) * a[:, None]
        p = P0[j, k] + V0[j, k] * slow[:, None] + np.array([0, 0, -4.905]) * (a ** 2)[:, None]
        g = np.where(on & (p[:, 2] > 0.0), np.minimum(1, (1 - u) * 2.2), 0)
        frames.append(_spindles(p, v, ln[j, k] * g, wd[j, k] * g).reshape(-1, 3))
    return frames


def _faces(n):
    return (np.array(SPINDLE_F)[None] + 5 * np.arange(n)[:, None, None]).reshape(-1, 3)


def materials():
    s, t = material("BrakeSpark")
    if t:
        t.out(t.node("ShaderNodeEmission", {"Color": (1.0, 0.36, 0.085, 1), "Strength": t.value("heat", 55.0)}).outputs[0])
    w, t = material("ThrownWater")
    if t:
        b = t.bsdf(color=(0.80, 0.86, 0.92), rough=0.10, spec=0.8, trans=0.35, ior=1.33)
        t.out(t.node("ShaderNodeMixShader", {0: 0.55, 1: t.node("ShaderNodeBsdfTransparent").outputs[0], 2: b}).outputs[0])
    return s, w


def build(col, lights, tw, keep):
    rng = np.random.default_rng(77)
    hot, wet = materials()
    wa, hit_w = W("head_turn") - 0.10, W_FREEZE + C.TRAIN_GAP / C.TRAIN_SPEED
    gone = hit_w + C.LOCO_LEN / C.TRAIN_SPEED + 0.25

    # ---- sparks: every locomotive wheel is locked and grinding
    def src(r, born):
        ax = AXLES[r.integers(0, 4, born.shape)]
        sd = np.where(r.random(born.shape) < 0.62, -1.0, 1.0)
        return np.stack([nose(born) + ax + r.uniform(-0.12, 0.05, born.shape), sd * (RAIL_Y + r.uniform(0.0, 0.10, born.shape)), r.uniform(0.02, 0.10, born.shape)], -1)

    def vel(r, born):
        side = np.where(r.random(born.shape) < 0.62, -1.0, 1.0)
        fan = r.gamma(2.2, 1.9, born.shape)
        return np.stack([-C.TRAIN_SPEED * r.uniform(0.45, 1.12, born.shape), side * fan, 0.5 + r.gamma(2.2, 0.95, born.shape)], -1)
    size = lambda r, s: (r.uniform(0.05, 0.26, s), r.uniform(0.0018, 0.0044, s))
    n = 1900
    _cached("arrival_sparks", _throw(rng, n, wa, gone, (0.14, 0.62), src, vel, size, keep), _faces(n), hot, col, wa, tw)
    # the same wheels from the second the driver sees her: far away, so fewer and larger
    lock, far = W("lock"), np.random.default_rng(78)
    n = 900
    _cached("arrival_sparks_far", _throw(far, n, lock, wa + 0.05, (0.14, 0.62), src, vel, lambda r, s: (r.uniform(0.07, 0.34, s), r.uniform(0.0030, 0.0080, s)), None),
            _faces(n), hot, col, lock, tw)

    # ---- rain thrown off the rails by the wheel flanges and squeezed out of the boards by the air in front
    def wsrc(r, born):
        ax = r.choice(np.r_[AXLES, -0.6, -0.3], born.shape)
        sd = np.where(r.random(born.shape) < 0.70, -1.0, 1.0)
        return np.stack([nose(born) + ax + r.uniform(-0.3, 0.3, born.shape), sd * (RAIL_Y + r.uniform(0.02, 0.75, born.shape)), r.uniform(0.01, 0.06, born.shape)], -1)

    def wvel(r, born):
        side = np.where(r.random(born.shape) < 0.70, -1.0, 1.0)
        return np.stack([-C.TRAIN_SPEED * r.uniform(0.20, 0.80, born.shape), side * r.gamma(2.2, 1.35, born.shape), 0.7 + r.gamma(2.4, 0.8, born.shape)], -1)
    wsize = lambda r, s: (r.uniform(0.010, 0.075, s), r.uniform(0.0020, 0.0070, s))
    n = 2600
    _cached("arrival_spray", _throw(rng, n, wa, hit_w + 2.5, (0.25, 0.75), wsrc, wvel, wsize, keep, drag=1.1), _faces(n), wet, col, wa, tw)

    # ---- grit on the crossing: it feels the train before she does
    n = 150
    hx, hy, _ = C.HOLE
    g0, tick = W("glow"), 6.30                                     # first tremor; the world second in which every stone starts its count of hops
    p = np.column_stack([hx + rng.normal(0, 0.55, n), hy + rng.normal(0.05, 0.50, n), np.zeros(n)])
    inhole = (np.abs(p[:, 0] - hx) < 0.10) & (np.abs(p[:, 1] - hy) < 0.40)
    p[inhole, 0] += 0.22 * np.sign(p[inhole, 0] - hx + 1e-6)
    r = rng.gamma(3.0, 0.0011, n) + 0.0016
    rock = np.array([(-1, -.7, -.6), (1, -.8, -.5), (.9, .8, -.6), (-.8, .9, -.5), (-.7, -.6, .6), (.8, -.6, .7), (.7, .7, .5), (-.8, .6, .6)])
    shape = rock[None] * rng.uniform(0.6, 1.25, (n, 8, 3)) * r[:, None, None]
    F = np.array([(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    per, ph = rng.uniform(0.075, 0.135, n), rng.random(n)
    steps = int((hit_w + 3.6 - g0) * FPS_W)
    H = 80
    hop, dx, spin = rng.uniform(0.25, 1.0, (n, H)), np.cumsum(rng.normal(0, 0.0045, (n, H, 2)), 1), np.cumsum(rng.normal(0, 1.2, (n, H)), 1)
    frames, j = [], np.arange(n)
    for i in range(steps):
        w = g0 + i / FPS_W
        amp = 0.050 * float(smoother(np.array([w]), W_JAM - 0.9, W_FREEZE)[0]) ** 1.2 * (1 - 0.95 * float(smoother(np.array([w]), hit_w + 2.4, hit_w + 3.3)[0]))
        c = (w - tick) / per + ph
        hop_n = np.floor(c).astype(int)
        k = np.clip(hop_n, 0, H - 2)
        u = c - hop_n
        lift = hop[j, np.where(hop_n < 0, -hop_n % H, k)]
        u_move = np.where(hop_n < 0, 0.0, u)                       # it dances on the spot first, then starts to wander
        z = amp * lift * 4 * u * (1 - u)
        go = min(1.0, amp / 0.01)
        q = p[:, :2] + go * (dx[j, k] * (1 - u_move)[:, None] + dx[j, k + 1] * u_move[:, None])
        an = go * (spin[j, k] * (1 - u_move) + spin[j, k + 1] * u_move)
        ca, sa = np.cos(an)[:, None], np.sin(an)[:, None]
        s = shape
        X = np.stack([s[..., 0] * ca - s[..., 1] * sa, s[..., 0] * sa + s[..., 1] * ca, s[..., 2]], -1)
        frames.append((X + np.column_stack([q, z + 0.6 * r + 0.002])[:, None]).reshape(-1, 3))
    st, t = material("DeckGrit")
    if t:
        t.out(t.bsdf(color=t.mix(t.noise(t.coord("Object"), 60, 2), (0.10, 0.095, 0.09), (0.36, 0.34, 0.32)), rough=0.45))
    _cached("arrival_grit", frames, (F[None] + 8 * np.arange(n)[:, None, None]).reshape(-1, 4), st, col, g0, tw)

    # ---- the glow of the sparks on sleepers, stones and wet steel
    w = tw
    on = smoother(w, lock, lock + 0.15) * (1 - smoother(w, gone - 0.2, gone + 0.2))
    flick = 0.70 + 0.30 * np.sin(w * 91) * np.sin(w * 57 + 1)
    for nm, dx_ in (("LGT_sparks_1", 2.6), ("LGT_sparks_2", 10.6)):
        l = bpy.data.lights.new(nm, "POINT")
        l.color, l.shadow_soft_size = (1.0, 0.40, 0.12), 0.18
        o = geo.add(nm, l, lights)
        geo.key_array(l, "energy", 70 * on * flick)
        geo.key_transform(o, loc=np.column_stack([nose(w) + dx_, np.full(len(w), -1.05), np.full(len(w), 0.16)]))
