"""Action-camera rig. In the body it is a damped head on a moving bicycle; out of the body
it is a free consciousness on a hand-keyed 3-D path. One unbroken camera, no cuts."""
import math
import numpy as np
import bpy
from mathutils import Matrix, Vector, Euler
from . import geo, config as C
from .timeline import TC, W_FREEZE, PASS_A, smooth, smoother, pulse, beats, fbm1, spring

T = C.T
HIT = float(TC.screen("vehicles", W_FREEZE + C.TRAIN_GAP / C.TRAIN_SPEED))      # screen second at which the nose crosses her line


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


def body_or_back(t):
    return np.where((t < T["detach"]) | (t > T["back"]), 1.0, 0.0)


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
        (12.05, (-1.72, -1.42, 1.98), (0.9, 0.15, 1.35)),
        (12.95, (-2.50, -2.20, 2.32), (-1.05, -0.30, 1.05)),
        (13.75, (-3.00, -0.70, 1.92), (-0.85, -0.42, 1.20)),
        (14.35, (-2.05, 0.46, 1.70), (-1.30, -0.55, 1.46)),
        (14.80, (-1.00, -0.34, 1.555), (-1.45, -0.507, 1.565)),       # between her and the train: she meets her own eyes
        (15.30, (-1.035, -0.375, 1.565), (-1.455, -0.507, 1.572)),
        (15.85, (-1.045, -0.385, 1.565), (-1.455, -0.507, 1.572)),
        (16.50, (-0.16, -0.40, 1.24), (-1.38, -0.90, 1.12)),
        (17.15, (0.02, -0.62, 1.05), (-1.44, -1.38, 0.86)),
        (17.75, (-0.18, -0.92, 1.12), (-1.42, -1.55, 0.98)),
        (18.60, (-0.26, -1.06, 1.38), (-1.30, -1.86, 1.40)),
        (19.75, (-0.50, -1.25, 1.50), (-1.26, -1.83, 1.48)),
        (T["ret"], (-0.57, -1.30, 1.53), (-1.29, -1.80, 1.50)),
        (21.35, (-0.78, -1.22, 1.72), (-1.55, -0.90, 1.50)),
        (T["back"], (ex, ey, ez), (0.9, 0.60, 1.50)),
    ]


def animate(cam, t, bike):
    """bike: dict of per-frame arrays from vehicles.animate (y, x, lean, pitch, bounce, steer)."""
    n = len(t)
    dt = 1 / C.FPS
    world = TC.rate("world", t)
    # ------------------------------------------------------------- in-body gaze (degrees)
    M_ = lambda k: T[k]
    yaw = track(t, [(C.START, 0), (M_("mirror_in"), 0), (M_("mirror_hold"), -21), (M_("mirror_out") - .35, -22), (M_("mirror_out") + .30, 1.5),
                    (M_("mirror2_in"), 0), (M_("mirror2_hold"), -21), (M_("mirror2_out") - .22, -22), (M_("mirror2_out") + .20, 2),
                    (M_("mirror3_in"), 0), (M_("mirror3_hold"), -21), (M_("mirror3_out") - .12, -22),
                    (M_("hut_hold"), -30), (M_("hut_out"), -41), (M_("brake") + .07, -2), (M_("jam"), 0),
                    (M_("jam") + .42, 9), (M_("look1") + .05, 8), (M_("look1") + .44, 88), (M_("down1"), 89), (M_("down1") + .38, 10),
                    (M_("look2") + .04, 9), (M_("look2") + .42, 88), (M_("down2"), 89), (M_("down2") + .36, 20), (M_("head_turn") + .04, 21), (M_("head_turn") + .42, 87), (M_("freeze_a"), 80), (10.45, 83), (M_("detach"), 74)])
    pit = track(t, [(C.START, -21), (M_("mirror_in"), -22), (M_("mirror_hold"), -31), (M_("mirror_out") - .35, -31), (M_("mirror_out") + .30, -20),
                    (M_("mirror2_in"), -21), (M_("mirror2_hold"), -31), (M_("mirror2_out") - .22, -31), (M_("mirror2_out") + .20, -15),
                    (M_("mirror3_in"), -19), (M_("mirror3_hold"), -31), (M_("mirror3_out") - .12, -31),
                    (M_("hut_hold"), -7), (M_("hut_out"), -5), (M_("brake") + .07, -23), (M_("brake") + .60, -27), (M_("jam"), -30),
                    (M_("jam") + .42, -76), (M_("look1"), -75), (M_("look1") + .38, -3), (M_("down1") + .06, -2), (M_("down1") + .44, -71),
                    (M_("look2"), -70), (M_("look2") + .36, -3), (M_("down2") + .06, -2), (M_("down2") + .42, -65), (M_("head_turn"), -64), (M_("head_turn") + .38, -2), (M_("freeze_a"), 3), (10.45, 7), (M_("detach"), 4)])
    lean_in = (pulse(t, T["mirror_in"], T["mirror_hold"], T["mirror_out"] - .35, T["mirror_out"] + .15)
               + pulse(t, T["mirror2_in"], T["mirror2_hold"], T["mirror2_out"] - .25, T["mirror2_out"] + .10)
               + pulse(t, T["mirror3_in"], T["mirror3_hold"], T["mirror3_out"] - .12, T["mirror3_out"] + .20))
    # over the bars, looking at the wheel; her eyes snap up before her body does. The third time there is only a glance left for the wheel
    down = (pulse(t, T["jam"] + 0.05, T["jam"] + 0.45, T["look1"] + 0.10, T["look1"] + 0.66)
            + 0.78 * pulse(t, T["down1"] + 0.02, T["down1"] + 0.44, T["look2"] + 0.06, T["look2"] + 0.56)
            + 0.72 * pulse(t, T["down2"] + 0.02, T["down2"] + 0.42, T["head_turn"] + 0.05, T["head_turn"] + 0.52))
    # after the return: the train fills her eyes, she wrenches at the bars, then she is torn away
    yaw2 = track(t, [(T["back"], 68), (22.35, 66), (22.60, 58), (22.95, 64), (23.30, 56), (23.95, 8), (24.5, -4), (27.1, -8), (27.80, -30), (28.20, -23), (28.75, 0),
                     (T["look_left"], 0), (T["look_left"] + 1.25, -103), (C.END, -101)])
    pit2 = track(t, [(T["back"], -2), (22.35, 0), (22.60, -14), (22.95, 2), (23.3, 4), (23.9, 7), (25.0, 0), (27.0, -2), (28.1, -10), (28.95, -17), (T["look_left"], -13),
                     (T["look_left"] + 1.25, 2), (T["walk_b"], 5), (C.END, 5)])
    body = t < T["detach"]
    after = t >= T["back"]
    yaw = np.where(after, yaw2, yaw)
    pit = np.where(after, pit2, pit)
    # ------------------------------------------------------------- vibration and inertia
    speed = np.gradient(bike["y"], dt)
    acc = np.gradient(speed, dt)
    acc = np.clip(acc, -30, 16)
    ds = np.cumsum(np.abs(speed)) * dt                         # road texture is a function of distance
    k_v = np.clip(np.abs(speed) / 6.2, 0, 1)
    vib = lambda seed, f: fbm1(ds * f, seed, 3)
    pass_env = smoother(t, 23.8, 24.2) * (1 - smoother(t, 27.6, 28.3))     # the train beside you
    world_r = TC.rate("world", t)
    near = smoother(t, T["jam"] + 0.4, T["freeze_a"]) * np.clip(world_r, 0, 1) * (t < T["detach"])      # the ground shakes before she looks up
    shiver = smoother(t, T["back"], T["back"] + 0.2) * (1 - smoother(t, 24.6, 25.4)) + 0.6 * smoother(t, 27.0, 27.6) * (1 - smoother(t, 28.6, 29.8))
    by = smoother(t, PASS_A, PASS_A + 0.35)      # the train fills the picture: any quick shake of the lens would read as the train hopping on its rails
    thump = beats(t, C.BEATS_FEAR + C.BEATS_BULLET, 0.04, 0.16) + 0.5 * beats(t, C.BEATS_HELD, 0.05, 0.20)
    rumble = np.column_stack([fbm1(t * 13, 60 + i, 2) for i in range(3)])
    heave = np.column_stack([fbm1(t * 2.4, 80 + i, 1) for i in range(3)])         # what a body makes of the shaking ground: slow, and rounded off
    step = 0.010 * np.sin(2 * np.pi * bike["crank"] * 2) * bike["pedal"]      # pedalling sway
    breath = 0.0035 * np.sin(2 * np.pi * (0.30 * t + 0.05 * np.sin(t))) * (1 + 1.6 * smoother(t, 24, 27))
    off = np.column_stack([
        0.004 * vib(1, 1.1) * k_v + step * 0.8 + C.LEAN_IN[0] * lean_in,
        spring(-0.0085 * acc, dt, 2.2, 0.55) + C.LEAN_IN[1] * lean_in,
        0.0065 * vib(2, 1.6) * k_v + 0.004 * vib(3, 6.0) * k_v + breath + C.LEAN_IN[2] * lean_in + 0.35 * step,
    ])
    slam = np.where(t >= HIT, np.exp(-np.maximum(t - HIT, 0) / 0.75), 0)                       # the blow of air when the nose tears past
    quake = 0.95 * near
    off += rumble * np.array([0.013, 0.008, 0.017]) * quake[:, None]
    off += heave * np.array([0.012, 0.007, 0.010]) * (pass_env * (1 + 0.8 * slam))[:, None]
    kick = np.where(t >= HIT, np.exp(-np.maximum(t - HIT, 0) / 0.26) * np.sin(2 * np.pi * 2.6 * np.maximum(t - HIT, 0)), 0)
    kick *= smooth(t, HIT, HIT + 0.13)                                                          # a push, not a jump cut
    off += np.column_stack([-0.045 * kick, -0.075 * kick, 0.020 * kick])
    # flight: she stands on the pedals and her weight swings from side to side
    fear = np.array(bike["fear"])
    ph = 2 * np.pi * np.array(bike["crank"])
    off += np.column_stack([0.034 * np.sin(ph) * fear, 0.05 * fear, (0.022 * np.sin(2 * ph) + 0.035) * fear])
    # braking throws her weight over the bars; trapped, she cranes at the train and cannot get away from it
    brace = smoother(t, T["look1"], T["look1"] + 0.4) * (1 - smoother(t, T["walk_a"], T["walk_a"] + 0.6))      # standing astride until she walks
    off += np.column_stack([0.025 * brace, 0.105 * brace, 0.0 * brace])
    recoil = smoother(t, 8.91, T["freeze_b"]) * (1 - smoother(t, T["pull_a"], T["pull_b"]))
    off += np.column_stack([-0.045 * recoil, 0.01 * recoil, 0.0 * recoil])
    off += np.column_stack([-0.21 * down, 0.555 * down, -0.265 * down])
    snap = np.exp(-((t - (T["pull_a"] + 0.26)) / 0.13) ** 2)                 # her head whips forward as she is torn back
    off += np.column_stack([0 * snap, 0.09 * snap, -0.03 * snap])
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
    rot += rumble[:, ::-1] * np.array([1.15, 0.6, 1.25]) * quake[:, None]
    rot += heave[:, ::-1] * np.array([0.55, 0.60, 0.80]) * (pass_env * (1 + 0.8 * slam))[:, None]
    rot += np.column_stack([2.2 * kick, -3.0 * kick, 5.0 * kick])
    tremble = np.column_stack([fbm1(t * 7.5, 70 + i, 2) for i in range(3)])                      # she cannot stop shaking
    tremble = tremble * (1 - by)[:, None] + 0.6 * np.column_stack([fbm1(t * 3.0, 90 + i, 1) for i in range(3)]) * by[:, None]
    rot += tremble * np.array([0.42, 0.42, 0.55]) * shiver[:, None]
    rot += np.column_stack([-0.55 * thump, 0 * thump, 0.35 * thump]) * (body_or_back(t))[:, None]
    rot += np.column_stack([0 * fear, 1.1 * np.sin(ph) * fear, 1.7 * np.sin(ph) * fear])
    # soft neck: gaze follows its targets with inertia
    ys = spring(yaw, dt, 2.6, 0.80)
    ps = spring(pit, dt, 2.6, 0.85)
    ys = np.where(t < T["detach"], ys, np.where(after, spring(np.where(after, yaw, 68.0), dt, 2.6, 0.82), 0))
    ps = np.where(t < T["detach"], ps, np.where(after, spring(np.where(after, pit, -2.0), dt, 2.6, 0.85), 0))
    # her attention: eyes lock on the glass and everything else falls away
    lock = (0.70 * pulse(t, T["mirror_hold"] - 0.25, T["mirror_hold"] + 0.15, T["mirror_out"] - 0.40, T["mirror_out"] + 0.10)
            + 1.00 * pulse(t, T["mirror2_hold"] - 0.30, T["mirror2_hold"] + 0.02, T["mirror2_out"] - 0.26, T["mirror2_out"] + 0.04)
            + 0.60 * pulse(t, T["mirror3_hold"] - 0.20, T["mirror3_hold"] + 0.10, T["mirror3_out"] - 0.20, T["mirror3_out"] + 0.10))
    push = (9.0 * pulse(t, T["mirror_hold"] - 0.20, T["mirror_hold"] + 0.45, T["mirror_out"] - 0.40, T["mirror_out"])
            + 21.0 * pulse(t, T["mirror2_hold"] - 0.22, T["mirror2_hold"] + 0.10, T["mirror2_out"] - 0.28, T["mirror2_out"] + 0.02)
            + 6.0 * pulse(t, T["mirror3_hold"] - 0.20, T["mirror3_hold"] + 0.20, T["mirror3_out"] - 0.20, T["mirror3_out"]) + 5.5 * down
            # her eyes lock on the train: nothing else exists, so it stands large in the picture long before it is near
            + 33.0 * pulse(t, T["look1"] + 0.02, T["look1"] + 0.50, T["down1"], T["down1"] + 0.34)
            + 31.0 * pulse(t, T["look2"] + 0.02, T["look2"] + 0.48, T["down2"], T["down2"] + 0.32)
            # the last look: at the very end the eyes open wide, the road falls away and the train alone keeps growing
            # until it no longer fits into the picture; only when time has stopped can she take it in
            + 8.5 * pulse(t, T["head_turn"] + 0.05, T["head_turn"] + 0.48, 9.36, T["freeze_a"] + 0.10)
            + 5.0 * pulse(t, T["head_turn"] + 0.05, T["head_turn"] + 0.48, T["freeze_b"] + 0.15, T["detach"] + 0.2))
    rot *= (14.5 / (14.5 + push))[:, None]
    # ------------------------------------------------------------- assemble
    pos, quat = np.zeros((n, 3)), np.zeros((n, 4))
    eye_f = None
    fz = int(np.where(t < T["detach"])[0][-1])              # last frame inside the body
    for i in range(n):
        M = (Matrix.Translation((bike["x"][i], bike["y"][i], bike["bounce"][i])) @ Euler((bike["pitch"][i], bike["lean"][i], bike["heading"][i])).to_matrix().to_4x4())
        pos[i] = M @ (Vector(C.EYE) + Vector(off[i]))
        if lock[i] > 0:
            a, b = look_angles(np.array(M @ Vector(C.MIRROR)) - pos[i])
            ys[i] += (np.degrees(a[0]) - ys[i]) * lock[i]
            ps[i] += (np.degrees(b[0]) - ps[i]) * lock[i]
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
    yb = np.radians(68.0)
    end_y = sy[int(round((T["ret"] - 0.15 - C.START) * C.FPS))]
    yb = yb + np.round((end_y - yb) / (2 * np.pi)) * 2 * np.pi
    # the snap home is one eased whip-pan, not a look-at (which would spin as the target passes the lens)
    ir = int(round((T["ret"] - 0.15 - C.START) * C.FPS))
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
    lens = (14.5 + 1.5 * smoother(t, 10.2, 12.2) + 2.6 * smoother(t, 9.2, 9.7) * (1 - smoother(t, T["detach"], T["detach"] + 0.9)) + 1.6 * smoother(t, 10.1, 11.2) * (1 - smoother(t, T["detach"], T["detach"] + 0.9)) + 8.5 * pulse(t, 14.2, 14.95, 15.8, 16.5) + 3.4 * smoother(t, 17.7, 19.3) * (1 - smoother(t, 20.9, 21.7))
            + 4.5 * smoother(t, T["back"] + 0.1, T["pull_a"]) * (1 - smoother(t, T["pull_a"], T["pull_a"] + 0.35)) + 3.8 * smoother(t, T["look_left"] + 0.8, C.END))
    lens = lens + 0.55 * beats(t, C.BEATS_HELD, 0.05, 0.22) + 0.9 * beats(t, C.BEATS_BULLET, 0.05, 0.20)         # sight pulses with the heart
    lens = lens + push
    geo.key_array(cam.data, "lens", lens)
    return dict(pos=pos, quat=quat, yaw=Y, pitch=Pt, eye=eye_f, out=out, S=S)
