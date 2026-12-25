"""Action-camera rig. In the body it is a damped head on a moving bicycle; out of the body
it is a free consciousness on a hand-keyed 3-D path. One unbroken camera, no cuts."""
import math
import numpy as np
import bpy
from mathutils import Matrix, Vector, Euler
from . import geo, config as C
from .timeline import TC, smooth, smoother, pulse, fbm1, spring

T = C.T


def build(col):
    cd = bpy.data.cameras.new("POV")
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height, cd.sensor_width = 36.0, 20.25     # full frame, held vertically
    cd.lens = 16.0
    cd.clip_start, cd.clip_end = 0.03, 600
    cam = geo.add("CAM_consciousness", cd, col)
    cam.rotation_mode = "QUATERNION"
    bpy.context.scene.camera = cam
    return cam


def hermite(t, keys):
    """Non-uniform Catmull-Rom through (time, vec...) keys: smooth velocity, no overshoot spikes."""
    k = np.array([a[0] for a in keys], float)
    P = np.array([np.concatenate([np.ravel(v) for v in a[1:]]) for a in keys], float)
    m = np.zeros_like(P)
    m[1:-1] = (P[2:] - P[:-2]) / (k[2:] - k[:-2])[:, None]
    t = np.clip(t, k[0], k[-1])
    i = np.clip(np.searchsorted(k, t, side="right") - 1, 0, len(k) - 2)
    h = (k[i + 1] - k[i])[:, None]
    u = ((t - k[i]) / (k[i + 1] - k[i]))[:, None]
    return ((2 * u ** 3 - 3 * u ** 2 + 1) * P[i] + (u ** 3 - 2 * u ** 2 + u) * h * m[i]
            + (-2 * u ** 3 + 3 * u ** 2) * P[i + 1] + (u ** 3 - u ** 2) * h * m[i + 1])


def look_angles(d):
    """Direction vector(s) -> (yaw to the right of +Y, pitch up), radians."""
    d = np.atleast_2d(d)
    return np.arctan2(d[:, 0], d[:, 1]), np.arctan2(d[:, 2], np.hypot(d[:, 0], d[:, 1]))


def track(t, keys):
    """Eased scalar track through (time, value) keys."""
    k = np.array(keys, float)
    out = np.full(len(t), k[-1, 1])
    out[t <= k[0, 0]] = k[0, 1]
    for (a, x), (b, y) in zip(k[:-1], k[1:]):
        m = (t >= a) & (t < b)
        out[m] = x + (y - x) * smoother(t[m], a, b)
    return out


# spirit path: time, camera position, look-at point (world space)
def spirit_keys(eye):
    ex, ey, ez = eye
    return [
        (T["detach"], (ex, ey, ez), (3.6, 0.05, 1.75)),
        (11.10, (-1.72, -1.42, 1.98), (0.9, 0.15, 1.35)),
        (12.20, (-2.50, -2.30, 2.32), (-1.05, -0.30, 1.05)),
        (13.35, (-3.15, -0.95, 1.92), (-0.75, -0.35, 1.18)),
        (14.55, (-2.55, 1.10, 1.45), (-0.95, -0.50, 1.22)),
        (15.50, (-0.80, 1.50, 1.24), (-1.30, -0.58, 1.18)),
        (16.35, (0.42, 0.42, 1.16), (-1.38, -0.86, 1.04)),
        (17.15, (0.02, -0.62, 1.05), (-1.44, -1.38, 0.86)),
        (17.75, (-0.18, -0.92, 1.12), (-1.42, -1.55, 0.98)),
        (18.75, (-0.26, -1.06, 1.38), (-1.30, -1.86, 1.40)),
        (19.90, (-0.50, -1.25, 1.50), (-1.26, -1.83, 1.48)),
        (T["ret"], (-0.57, -1.30, 1.53), (-1.29, -1.80, 1.50)),
        (21.42, (-0.78, -1.22, 1.72), (-1.55, -0.90, 1.50)),
        (T["back"], (ex, ey, ez), (0.9, 0.60, 1.50)),
    ]


def animate(cam, t, bike):
    """bike: dict of per-frame arrays from vehicles.animate (y, x, lean, pitch, bounce, steer)."""
    n = len(t)
    dt = 1 / C.FPS
    world = TC.rate("world", t)
    # ------------------------------------------------------------- in-body gaze (degrees)
    f2 = lambda a: a
    yaw = track(t, [(0, 0), (T["mirror_in"], 0), (T["mirror_hold"], -21), (T["mirror_out"] - .45, -22), (T["mirror_out"] + .25, 1.5),
                    (3.4, 0), (4.3, 5), (T["hut_in"], 3), (6.2, -17), (T["hut_out"] + .30, -36), (7.38, -34),
                    (7.95, 74), (T["freeze_a"] + .5, 80), (9.6, 74), (T["detach"], 73)])
    pit = track(t, [(0, -21), (T["mirror_in"], -22), (T["mirror_hold"], -31), (T["mirror_out"] - .45, -31), (T["mirror_out"] + .25, -20),
                    (3.4, -21), (T["hut_in"], -19), (6.2, -8), (7.38, -5), (7.95, -3), (9.0, 2), (T["detach"], 3)])
    lean_in = pulse(t, T["mirror_in"], T["mirror_hold"], T["mirror_out"] - .45, T["mirror_out"] + .1)
    # after the return
    yaw2 = track(t, [(T["back"], 62), (22.6, 58), (23.45, 38), (23.95, 4), (24.5, -4), (26.3, -7), (26.95, -30), (27.45, -22), (28.0, 0),
                     (T["look_left"], 0), (T["look_left"] + 1.35, -103), (C.DURATION, -101)])
    pit2 = track(t, [(T["back"], -2), (23.0, 2), (23.9, 6), (25.0, 0), (26.9, -2), (27.9, -8), (28.35, -17), (T["look_left"], -13),
                     (T["look_left"] + 1.35, 2), (T["walk_b"], 5), (C.DURATION, 5)])
    body = t < T["detach"]
    after = t >= T["back"]
    yaw = np.where(after, yaw2, yaw)
    pit = np.where(after, pit2, pit)
    # ------------------------------------------------------------- vibration and inertia
    speed = np.gradient(bike["y"], dt)
    acc = np.gradient(speed, dt)
    acc = np.clip(acc, -14, 14)
    ds = np.cumsum(np.abs(speed)) * dt                         # road texture is a function of distance
    k_v = np.clip(np.abs(speed) / 6.2, 0, 1)
    vib = lambda seed, f: fbm1(ds * f, seed, 3)
    pass_env = smoother(t, 23.75, 24.25) * (1 - smoother(t, 26.7, 27.4))     # the train beside you
    rumble = np.column_stack([fbm1(t * 13, 60 + i, 2) for i in range(3)])
    step = 0.010 * np.sin(2 * np.pi * bike["crank"] * 2) * bike["pedal"]      # pedalling sway
    breath = 0.0035 * np.sin(2 * np.pi * (0.30 * t + 0.05 * np.sin(t))) * (1 + 1.6 * smoother(t, 24, 27))
    off = np.column_stack([
        0.004 * vib(1, 1.1) * k_v + step * 0.8 + C.LEAN_IN[0] * lean_in,
        spring(-0.0085 * acc, dt, 2.2, 0.55) + C.LEAN_IN[1] * lean_in,
        0.0065 * vib(2, 1.6) * k_v + 0.004 * vib(3, 6.0) * k_v + breath + C.LEAN_IN[2] * lean_in + 0.35 * step,
    ])
    off += rumble * np.array([0.010, 0.006, 0.013]) * pass_env[:, None]
    # braking throws her weight over the bars and she cranes toward the noise; she sits back once it has passed
    brace = smoother(t, T["head_turn"], T["brake"] + 0.45) * (1 - smoother(t, 23.25, 24.05))
    off += np.column_stack([0.03 * brace, 0.185 * brace, 0.02 * brace])
    look = smoother(t, T["look_left"], T["look_left"] + 1.8)
    off += np.column_stack([-0.10 * look, -0.02 * look, 0.02 * look])
    # she leaves the bicycle and takes three steps to the hut
    walk = smooth(t, T["walk_a"], T["walk_b"])
    stride = np.pi * 3 * walk
    gait = np.sin(np.pi * np.clip((t - T["walk_a"]) / (T["walk_b"] - T["walk_a"]), 0, 1)) ** 0.5
    off += np.column_stack([C.WALK[0] * walk, C.WALK[1] * walk + 0.018 * np.sin(stride) * gait, -0.03 * walk + 0.020 * np.abs(np.sin(stride)) * gait])
    rot = np.column_stack([                                      # degrees: pitch, yaw, roll
        0.55 * vib(4, 1.4) * k_v + 0.28 * vib(5, 5.0) * k_v + 0.25 * fbm1(t * 0.6, 6),
        0.70 * fbm1(t * 0.7, 7) + 0.18 * vib(8, 3.0) * k_v,
        0.9 * fbm1(t * 0.5, 9) + 0.35 * vib(10, 2.0) * k_v,
    ])
    rot += rumble[:, ::-1] * np.array([0.85, 0.45, 0.95]) * pass_env[:, None]
    # soft neck: gaze follows its targets with inertia
    ys = spring(yaw, dt, 2.6, 0.80)
    ps = spring(pit, dt, 2.6, 0.85)
    ys = np.where(t < T["detach"], ys, np.where(after, spring(np.where(after, yaw, 62.0), dt, 2.6, 0.82), 0))
    ps = np.where(t < T["detach"], ps, np.where(after, spring(np.where(after, pit, -2.0), dt, 2.6, 0.85), 0))
    # ------------------------------------------------------------- assemble
    pos, quat = np.zeros((n, 3)), np.zeros((n, 4))
    eye_f = None
    fz = int(np.where(t < T["detach"])[0][-1])              # last frame inside the body
    for i in range(n):
        M = (Matrix.Translation((bike["x"][i], bike["y"][i], bike["bounce"][i])) @ Euler((bike["pitch"][i], bike["lean"][i], bike["heading"][i])).to_matrix().to_4x4())
        pos[i] = M @ (Vector(C.EYE) + Vector(off[i]))
        if i == fz:
            eye_f = pos[i].copy()
    Y = np.radians(ys + rot[:, 1])
    Pt = np.radians(ps + rot[:, 0])
    Rl = np.radians(rot[:, 2]) + np.array(bike["lean"]) * 0.55
    out = ~(body | after)
    S = hermite(t, spirit_keys(eye_f))
    d = S[:, 3:] - S[:, :3]
    sy, sp = look_angles(d)
    sy = np.unwrap(sy)
    drift = np.column_stack([0.018 * fbm1(t * 0.45, 20 + i) for i in range(3)])
    # blend out/in so there is no seam in position, angle or velocity
    y0 = Y[fz]
    sy = sy + (np.round((y0 - sy[fz]) / (2 * np.pi)) * 2 * np.pi)
    w_out = smoother(t, T["detach"], T["detach"] + 0.9)
    w_in = 1 - smoother(t, T["back"] - 0.45, T["back"])
    w = w_out * w_in
    yb = np.radians(62.0)
    end_y = sy[int(round((T["ret"] - 0.15) * C.FPS))]
    yb = yb + np.round((end_y - yb) / (2 * np.pi)) * 2 * np.pi
    # the snap home is one eased whip-pan, not a look-at (which would spin as the target passes the lens)
    ir = int(round((T["ret"] - 0.15) * C.FPS))
    sy, sp = np.where(t > t[ir], sy[ir], sy), np.where(t > t[ir], sp[ir], sp)
    w_in = 1 - smoother(t, t[ir], T["back"])
    yy = np.where(t < 15, y0 + (sy - y0) * w_out, yb + (sy - yb) * w_in)
    pp = np.where(t < 15, Pt[fz] + (sp - Pt[fz]) * w_out, np.radians(-2.0) + (sp - np.radians(-2.0)) * w_in)
    rr = Rl[fz] * (1 - w_out) + np.radians(1.6) * np.array(fbm1(t * 0.35, 25)) * w
    pos[out] = S[out, :3] + (drift * w[:, None])[out]
    Y[out], Pt[out], Rl[out] = yy[out], pp[out], rr[out]
    for i in range(n):
        # camera looks down -Z: build from yaw (right positive), pitch, roll
        R = Euler((math.pi / 2 + Pt[i], 0, -Y[i])).to_matrix() @ Matrix.Rotation(-Rl[i], 3, "Z")
        quat[i] = R.to_quaternion()
    geo.key_transform(cam, loc=pos, quat=quat)
    lens = 14.5 + 1.5 * smoother(t, 9.2, 11.2) + 3.4 * smoother(t, 17.6, 19.4) * (1 - smoother(t, 20.9, 21.8)) + 3.8 * smoother(t, T["look_left"] + 0.8, C.DURATION)
    geo.key_array(cam.data, "lens", lens)
    return dict(pos=pos, quat=quat, yaw=Y, pitch=Pt, eye=eye_f, out=out, S=S)
