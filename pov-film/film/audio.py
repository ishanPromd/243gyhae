"""Original procedural sound design, 48 kHz stereo. No samples, no libraries.

Diegetic stems are synthesised in WORLD time and then read back through the TimeController
(variable-rate playback), so when time brakes the horn, rain and rails physically slow,
drop in pitch and stop - and later resume from the same instant. The supernatural layer
lives on screen time. Every source is placed in 3-D against the animated camera.
"""
import os
import wave
import numpy as np
from . import config as C
from .timeline import TC, W_FREEZE, smooth, smoother, pulse

SR = 48000
T = C.T
rng = np.random.default_rng(1961)


# ------------------------------------------------------------------ primitives
def filt(x, lo=None, hi=None, slope=2):
    """Zero-phase Butterworth-shaped band filter in the frequency domain."""
    n = len(x)
    X = np.fft.rfft(x, 2 ** int(np.ceil(np.log2(n + 1))))
    f = np.fft.rfftfreq((len(X) - 1) * 2, 1 / SR)
    g = np.ones_like(f)
    if lo:
        g *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * slope))
    if hi:
        g *= 1 / np.sqrt(1 + (f / hi) ** (2 * slope))
    return np.fft.irfft(X * g)[:n]


def noise(n):
    return rng.standard_normal(n)


def adsr(n, a, d):
    t = np.arange(n) / SR
    return np.clip(t / a, 0, 1) * np.exp(-np.maximum(t - a, 0) / d)


def put(buf, x, at, g=1.0):
    i = int(at * SR)
    if i < 0:
        x, i = x[-i:], 0
    n = min(len(x), len(buf) - i)
    if n > 0:
        buf[i:i + n] += g * x[:n]


def reverb(x, secs, lo=150, hi=6000, pre=0.012):
    n = int(secs * SR)
    t = np.arange(n) / SR
    out = []
    for ch in range(2):
        ir = filt(noise(n) * np.exp(-6.9 * t / secs), lo, hi)
        ir = np.concatenate([np.zeros(int(pre * SR)), ir / np.sqrt(np.sum(ir ** 2))])
        s = x[ch] if x.ndim == 2 else x
        m = 2 ** int(np.ceil(np.log2(len(s) + len(ir))))
        out.append(np.fft.irfft(np.fft.rfft(s, m) * np.fft.rfft(ir, m))[: len(s)])
    return np.array(out)


# ------------------------------------------------------------------ mixer
class Mix:
    def __init__(self, cam):
        self.n = int(C.DURATION * SR)
        self.t = np.arange(self.n) / SR
        self.w = TC.local("audio", self.t)
        self.r = TC.rate("audio", self.t)
        ft = np.arange(C.FRAMES) / C.FPS
        self.cam = np.column_stack([np.interp(self.t, ft, cam["pos"][:, i]) for i in range(3)])
        self.yaw = np.interp(self.t, ft, np.unwrap(cam["yaw"]))
        self.dry = np.zeros((2, self.n))
        self.wet_air = np.zeros((2, self.n))        # short outdoor reflections
        self.wet_spirit = np.zeros((2, self.n))     # long unreal space

    def warp(self, stem):
        """Read a world-time stem at the controller's rate; muffle it as it slows."""
        x = np.interp(self.w * SR, np.arange(len(stem)), stem, right=0.0)
        dull = filt(x, None, 420, 1)
        k = np.clip(self.r, 0, 1) ** 0.6
        return (x * k + dull * (1 - k)) * np.clip(self.r * 3.2, 0, 1) ** 0.7

    def place(self, x, pos, g=1.0, ref=2.5, air=0.12, spirit=0.0, dull=0.012, roll=1.0):
        """3-D placement: distance law, air absorption, level and arrival-time difference."""
        P = np.asarray(pos, float)
        d = (P if P.ndim == 2 else P[None, :]) - self.cam
        dist = np.sqrt((d ** 2).sum(1)) + 0.05
        az = np.arctan2(d[:, 0], d[:, 1]) - self.yaw
        s = np.sin(az)
        front = 0.5 + 0.5 * np.cos(az)
        att = g * (ref / np.maximum(dist, ref)) ** roll
        lp = filt(x, None, 1400, 1)
        k = np.clip(np.exp(-dist * dull) * (0.72 + 0.28 * front), 0, 1)
        y = (x * k + lp * (1 - k)) * att
        itd = 0.00030 * s * SR
        idx = np.arange(self.n)
        L = np.interp(idx - np.maximum(itd, 0), idx, y) * np.sqrt(np.clip(0.5 - 0.40 * s, 0, 1))
        R = np.interp(idx + np.minimum(itd, 0), idx, y) * np.sqrt(np.clip(0.5 + 0.40 * s, 0, 1))
        S = np.array([L, R])
        self.dry += S
        self.wet_air += air * S
        self.wet_spirit += spirit * S

    def bed(self, xs, g=1.0, air=0.0, spirit=0.0):
        S = np.array(xs) if np.ndim(xs) == 2 else np.array([xs, xs])
        self.dry += g * S
        self.wet_air += air * S
        self.wet_spirit += spirit * S


# ------------------------------------------------------------------ world-time stems
def world_len():
    return int((float(TC.local("audio", C.DURATION)) + 0.5) * SR)


def stem_rain(n):
    out = []
    for ch in range(2):
        base = filt(noise(n), 900, 9000, 1) * 0.050 + filt(noise(n), 250, 1200, 1) * 0.030
        drops = np.zeros(n)
        k = rng.integers(0, n - 2000, int(n / SR * 260))
        amp = rng.random(len(k)) ** 5
        for i, a in zip(k, amp):
            m = int(rng.uniform(80, 420))
            f = rng.uniform(1400, 6500)
            q = np.arange(m) / SR
            drops[i:i + m] += a * np.sin(2 * np.pi * f * q) * np.exp(-q * rng.uniform(300, 900))
        out.append(base + 0.20 * drops)
    return out


def stem_hood_rain(n):
    """Dull patter on the raincoat hood, right on the ears."""
    x = np.zeros(n)
    for i in rng.integers(0, n - 3000, int(n / SR * 34)):
        m = 1600
        q = np.arange(m) / SR
        x[i:i + m] += rng.random() ** 2 * np.exp(-q * 160) * np.sin(2 * np.pi * rng.uniform(170, 420) * q + 6 * np.exp(-q * 300))
    return filt(x, 120, 2200)


def stem_bike(n, speed_w):
    q = np.arange(n) / SR
    v = np.interp(q, speed_w[0], speed_w[1])
    k = np.clip(v / 6.2, 0, 1.2)
    hiss = filt(noise(n), 1800, 9500, 1) * 0.085 * k ** 1.4 * (1 + 0.25 * np.interp(q, np.arange(0, q[-1] + 1, 0.05), rng.normal(0, 1, len(np.arange(0, q[-1] + 1, 0.05)))))
    wind = filt(noise(n), 70, 520, 1) * 0.36 * k ** 1.8
    dist = np.cumsum(v) / SR
    x = hiss + wind
    # chain and pedal creak each half revolution while pedalling, freewheel ticks when coasting
    half = np.floor(dist / 2.5)
    for i in np.where(np.diff(half) > 0)[0]:
        if q[i] < 6.9:
            m = 5200
            e = np.arange(m) / SR
            put(x, 0.045 * np.sin(2 * np.pi * (310 + 60 * np.sin(e * 40)) * e) * np.exp(-e * 38) + 0.03 * filt(noise(m), 1500, 5000) * np.exp(-e * 60), q[i])
    tick = np.floor(dist / 0.085)
    for i in np.where(np.diff(tick) > 0)[0]:
        if 6.9 < q[i] < W_FREEZE:
            m = 260
            e = np.arange(m) / SR
            put(x, 0.11 * noise(m) * np.exp(-e * 2300), q[i])
    # brakes: wet rim squeal
    b = float(TC.local("audio", T["brake"]))
    e = np.maximum(q - b, 0)
    env = smooth(q, b, b + 0.12) * (1 - smooth(q, W_FREEZE - 0.02, W_FREEZE + 0.05))
    x += 0.075 * env * np.sin(2 * np.pi * np.cumsum(1720 - 190 * e + 25 * np.sin(e * 90)) / SR) * (0.7 + 0.3 * np.sin(e * 210))
    return x


def stem_horn(n):
    """Five-chime air horn: detuned saws through a brassy band, with breathy onset."""
    q = np.arange(n) / SR
    a = float(TC.local("audio", T["horn"]))
    x = np.zeros(n)
    for f in (277.2, 311.1, 370.0, 415.3, 493.9):
        for d in (-0.0025, 0.002):
            p = np.cumsum(np.full(n, f * (1 + d))) / SR
            x += 2 * (p % 1) - 1
    x = filt(x, 230, 2600, 1) + 0.8 * filt(noise(n), 400, 2500)
    x = np.tanh(x * 0.35)
    e1 = smooth(q, a, a + 0.09) * (1 - smooth(q, a + 0.42, a + 0.50))
    e2 = smooth(q, a + 0.56, a + 0.64) * (1 - smooth(q, W_FREEZE + 0.95, W_FREEZE + 1.25))
    return x * (0.75 * e1 + e2)


def stem_train(n):
    q = np.arange(n) / SR
    low = filt(noise(n), 28, 130, 2) * 2.6
    eng = np.zeros(n)
    for k, f in enumerate((41, 61.5, 82, 123, 164)):
        eng += np.sin(2 * np.pi * f * q + 0.6 * np.sin(2 * np.pi * 5.1 * q + k)) / (k + 1)
    body = filt(noise(n), 200, 1500, 1) * 0.55 + filt(noise(n), 1500, 7000, 1) * 0.28
    return low * 0.45 + eng * 0.32 + body * (0.8 + 0.2 * np.sin(2 * np.pi * 9.3 * q))


def stem_clack(n):
    """Wheelsets crossing the deck joint in front of the rider: timed from real axle positions."""
    x = np.zeros(n)
    ax = [1.95, 4.25, 9.85, 12.15]
    s = C.LOCO_LEN + C.COUPLING
    for _ in range(C.COACHES):
        ax += [s + 1.55, s + 3.65, s + C.COACH_LEN - 3.65, s + C.COACH_LEN - 1.55]
        s += C.COACH_LEN + C.COUPLING
    for a in ax:
        w = W_FREEZE + (C.TRAIN_GAP + a) / C.TRAIN_SPEED
        for dw, g in ((0, 1.0), (0.032, 0.65)):
            m = 9000
            e = np.arange(m) / SR
            hit = np.sin(2 * np.pi * (92 * np.exp(-e * 16) + 44) * e) * np.exp(-e * 22) + 0.45 * filt(noise(m), 900, 5200) * np.exp(-e * 60) \
                + 0.25 * np.sin(2 * np.pi * 1310 * e) * np.exp(-e * 30)
            put(x, hit, w + dw, g)
    return x


def caw(f0, dur):
    n = int(dur * SR)
    e = np.arange(n) / SR
    f = f0 * (1 + 0.22 * np.sin(np.pi * e / dur)) * (1 - 0.18 * e / dur)
    p = np.cumsum(f) / SR
    s = sum(np.sin(2 * np.pi * k * p) / k ** 0.6 for k in range(1, 12))
    s *= 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 74 * e))
    return filt(s + 1.2 * noise(n), 700, 3600) * np.sin(np.pi * np.clip(e / dur, 0, 1)) ** 0.5


def stem_crows(n):
    x = np.zeros(n)
    t0 = float(TC.local("audio", T["crows"]))
    for i in range(9):
        put(x, caw(rng.uniform(430, 610), rng.uniform(0.16, 0.30)), t0 - 0.05 + rng.uniform(0, 1.3), rng.uniform(0.10, 0.26))
    for b in range(8):
        f, st = rng.uniform(9, 12), t0 + rng.uniform(0, 0.4)
        for k in range(12):
            m = 2600
            e = np.arange(m) / SR
            put(x, filt(noise(m), 180, 1500) * np.sin(np.pi * np.arange(m) / m) ** 2, st + k / f, 0.20 * 0.86 ** k)
    return x


# ------------------------------------------------------------------ screen-time elements
def breath(dur, bright, inhale):
    n = int(dur * SR)
    u = np.arange(n) / n
    env = np.sin(np.pi * u ** (0.8 if inhale else 0.55)) ** 1.5
    x = filt(noise(n), 500 if inhale else 260, 2600 * bright, 1) + 0.6 * filt(noise(n), 900, 1500)
    return x * env


def heart(n=26000):
    e = np.arange(n) / SR
    th = lambda f, d: np.sin(2 * np.pi * (f * np.exp(-e * 9) + 34) * e) * np.exp(-e * d)
    x = th(46, 17)
    y = np.zeros(n)
    k = int(0.19 * SR)
    y[k:] = th(58, 22)[: n - k] * 0.62
    return x + y


def bell(f, dur=2.6, g=1.0):
    n = int(dur * SR)
    e = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * r * e + r) * np.exp(-e * d) for r, a, d in
            ((0.5, 0.35, 1.6), (1, 1, 2.2), (1.19, 0.55, 2.8), (1.5, 0.35, 3.6), (2.0, 0.55, 4.0), (2.74, 0.32, 6.5), (4.07, 0.2, 11)))
    x += 0.6 * filt(noise(n), 2500, 9000) * np.exp(-e * 240)
    return g * x * 0.3


def render(cam, motion, path):
    m = Mix(cam)
    n, t, r = m.n, m.t, m.r
    wn = world_len()
    ft = np.arange(C.FRAMES) / C.FPS
    rider = np.array([C.LANE_X, 0, 1.0])
    by = np.interp(t, ft, motion["y"])
    bike_pos = np.column_stack([np.full(n, C.LANE_X), by + 0.35, np.full(n, 0.7)])
    nose = np.interp(t, ft, motion["nose"])
    before = smooth(t, 0.0, 0.25)

    # --- weather bed (world time)
    ra = [m.warp(s) for s in stem_rain(wn)]
    m.bed(np.array(ra) * before, 1.15, air=0.10)
    m.bed(m.warp(stem_hood_rain(wn)) * np.where((t < T["detach"]) | (t > T["back"]), 1.0, 0.25), 0.16)
    # --- bicycle
    wgrid, idx = np.unique(motion["w"], return_index=True)
    m.place(m.warp(stem_bike(wn, (wgrid, motion["world_speed"][idx]))) * before, bike_pos, 0.80, ref=1.0, air=0.05)
    # --- crows from the hut roof
    m.place(m.warp(stem_crows(wn)), (C.HUT[0] + 1, C.HUT[1], 5.0), 0.85, ref=6, air=0.5)
    # --- train: engine at the nose, bogies distributed, Doppler from closing speed
    cx = np.clip(m.cam[:, 0], nose, nose + 45.4)
    near = np.column_stack([cx, np.zeros(n), np.full(n, 1.0)])
    eng = np.column_stack([nose + 4, np.zeros(n), np.full(n, 2.2)])
    tr = m.warp(stem_train(wn))
    level = np.clip(smoother(m.w, 5.6, 8.5) ** 1.4, 0, 1)
    m.place(tr * level, near, 1.55, ref=3.0, air=0.22, dull=0.006, roll=1.15)
    m.place(m.warp(stem_clack(wn)), (C.LANE_X, 0, 0), 1.35, ref=2.5, air=0.25)
    # horn with true Doppler: resample world-time stem by the closing speed
    horn = stem_horn(wn)
    qx = np.arange(wn) / SR
    noseW = C.LANE_X + C.TRAIN_GAP - C.TRAIN_SPEED * (qx - W_FREEZE)
    dly = np.sqrt((noseW - C.LANE_X) ** 2 + 4) / 343.0
    horn = np.interp(qx - dly, qx, horn, left=0)
    m.place(m.warp(horn), eng, 1.35, ref=9.0, air=0.55, dull=0.004, roll=0.8)
    # --- singing rails: first warning, felt before it is understood
    env = smoother(t, 5.9, 8.1) * (1 - smooth(t, T["freeze_a"], T["freeze_b"]))
    sing = sum(np.sin(2 * np.pi * f * m.w + 2.0 * np.sin(2 * np.pi * d * m.w)) for f, d in ((1180, 5.1), (1187, 3.7), (1762, 6.3), (2350, 4.4)))
    m.place(sing * env ** 2 * 0.035, (0.5, 0, 0), 1.0, ref=6, air=0.4)

    # --- time stops: sub drop, reverse swell, then nothing
    f0 = T["freeze_a"]
    e = np.maximum(t - f0, 0)
    m.bed(np.sin(2 * np.pi * np.cumsum(26 + 88 * np.exp(-e * 2.6)) / SR) * smooth(t, f0, f0 + 0.04) * np.exp(-e * 2.1), 0.50)
    k = int(1.0 * SR)
    sw = filt(noise(k), 300, 5200, 1) * (np.arange(k) / k) ** 3.2
    x = np.zeros(n)
    put(x, sw, T["freeze_b"] - 1.0)
    m.bed(x, 0.14, spirit=0.30)
    # the held world: one glassy, barely moving chord and suspended water
    env = smoother(t, T["freeze_b"] + 0.35, T["freeze_b"] + 2.2) * (1 - smoother(t, T["back"] - 0.4, T["back"] + 0.1))
    for j, (f, g) in enumerate(((110.0, 0.9), (164.8, 0.55), (220.4, 0.40), (293.7, 0.26), (440.9, 0.12))):
        for ch in range(2):
            am = 0.6 + 0.4 * np.sin(2 * np.pi * (0.07 + 0.013 * j) * t + ch * 1.4 + j)
            s = np.sin(2 * np.pi * f * (1 + 0.0009 * (ch - 0.5)) * t + 0.7 * np.sin(2 * np.pi * 0.21 * t + j))
            m.dry[ch] += 0.020 * g * am * env * s
            m.wet_spirit[ch] += 0.045 * g * am * env * s
    x = np.zeros(n)
    for at in np.cumsum(rng.uniform(0.22, 0.75, 40)) + T["freeze_b"] + 0.7:
        if at < T["back"] - 0.6:
            q = np.arange(int(0.5 * SR)) / SR
            fz = rng.choice([1760, 2093, 2637, 3136, 3520])
            put(x, np.sin(2 * np.pi * fz * q) * np.exp(-q * 14), at, rng.uniform(0.004, 0.018))
    m.bed(x, 1.0, spirit=1.6)
    # heart: slows as she leaves her body, hammers when she returns
    x = np.zeros(n)
    tt = T["freeze_b"] + 0.35
    while tt < 27.6:
        g = 0.36 if tt < T["detach"] else 0.34 if tt < T["back"] else 0.9
        put(x, heart(), tt, g)
        tt += 0.86 if tt < T["detach"] else 1.18 if tt < 16.0 else 1.34 if tt < T["ret"] else 0.52
    m.bed(x * (1 - 0.75 * smoother(t, 23.7, 24.3)), 0.55)
    # leaving and re-entering the body
    for at, d, g, rev in ((T["detach"] - 0.1, 1.3, 0.16, False), (T["ret"] - 0.15, 1.15, 0.24, True)):
        q = int(d * SR)
        u = np.arange(q) / q
        w = filt(noise(q), 250, 1800, 1) * (np.sin(np.pi * u) ** 2 if not rev else u ** 2.6 * (1 - smooth(u, 0.94, 1.0)))
        x = np.zeros(n)
        put(x, w, at)
        m.bed(x, g, spirit=0.6)
    # the keeper: a low cluster that resolves to a warm fifth when he nods
    env = smoother(t, T["hand_reveal"], T["keeper_reveal"] + 0.8) * (1 - smoother(t, T["keeper_nod"], T["keeper_nod"] + 0.9))
    for f in (55.0, 58.3, 77.8, 82.4):
        s = np.sin(2 * np.pi * f * t + 1.5 * np.sin(2 * np.pi * 0.13 * t + f))
        m.bed(s * env * 0.055, 1.0, spirit=0.5)
    env = smoother(t, T["keeper_nod"], T["keeper_nod"] + 0.7) * (1 - smoother(t, T["ret"], T["back"] - 0.2))
    for f, g in ((110, 1), (165, 0.8), (220, 0.6), (277.2, 0.5), (330, 0.35)):
        m.bed(np.sin(2 * np.pi * f * t) * env * 0.030 * g, 1.0, spirit=0.8)
    hit = np.zeros(n)
    q = np.arange(int(1.6 * SR)) / SR
    put(hit, np.sin(2 * np.pi * (30 + 50 * np.exp(-q * 7)) * q) * np.exp(-q * 3.2), T["keeper_reveal"] + 0.55)
    m.bed(hit, 0.42, spirit=0.4)
    # lantern: flame flutter and the creak of its bail
    kp = np.column_stack([np.full(n, C.LANE_X + 0.42), by - 1.35, np.full(n, 1.2)])
    fl = filt(noise(n), 60, 420, 1) * (0.6 + 0.4 * np.interp(t, np.arange(0, 34, 0.06), rng.random(len(np.arange(0, 34, 0.06)))))
    m.place(fl * smoother(t, 15.5, 17.5) * (1 - smooth(t, 21.2, 21.8)), kp, 0.16, ref=1.0, spirit=0.2)

    # --- the pull: tyre skidding backward, stretched by bullet time
    env = pulse(t, 22.5, 22.8, 23.5, 23.8)
    drag = filt(noise(n), 120, 900, 1) * (0.7 + 0.3 * np.sin(2 * np.pi * 17 * t)) + 0.4 * np.sin(2 * np.pi * (74 + 9 * np.sin(2 * np.pi * 3 * t)) * t)
    m.place(drag * env, bike_pos, 0.30, ref=1.0, air=0.2)
    growl = np.tanh(2.0 * sum(np.sin(2 * np.pi * f * t + 0.8 * np.sin(2 * np.pi * 2.3 * t)) for f in (33, 49.5, 66.4))) * 0.5 + filt(noise(n), 30, 170, 1) * 1.3
    m.place(growl * smoother(t, 22.05, 23.3) * (1 - smooth(t, 23.85, 24.3)), near, 0.62, ref=3.0, air=0.2)
    k = int(0.55 * SR)
    x = np.zeros(n)
    put(x, filt(noise(k), 120, 6500, 1) * np.sin(np.pi * np.arange(k) / k) ** 1.2, 23.72)
    m.place(x, near, 0.95, ref=2.0, air=0.3)
    put(x := np.zeros(n), np.sin(2 * np.pi * (32 + 60 * np.exp(-q * 9)) * q) * np.exp(-q * 3.6), 23.86)
    m.bed(x, 0.75)

    # --- three wet steps to the hut
    x = np.zeros(n)
    k = int(0.22 * SR)
    u = np.arange(k) / k
    for i in range(3):
        at = T["walk_a"] + (T["walk_b"] - T["walk_a"]) * (0.24 + 0.27 * i)
        put(x, filt(noise(k), 180, 2600, 1) * np.exp(-u * 9) + 0.5 * filt(noise(k), 1500, 7000, 1) * np.exp(-u * 5) * (u > 0.08), at, 0.8 + 0.15 * (i % 2))
        put(x, np.sin(2 * np.pi * 72 * u * 0.22) * np.exp(-u * 11), at, 0.5)
    m.bed(x, 0.10, air=0.10)

    # --- breath
    x = np.zeros(n)
    for at, d, b, inh, g in ((0.55, 1.0, 1.0, True, .30), (1.75, 1.2, .8, False, .26), (3.6, 1.0, 1.0, True, .24), (4.8, 1.3, .8, False, .22), (7.52, 0.38, 1.6, True, .95),
                             (9.2, 1.1, .7, False, .36), (22.02, 0.45, 1.7, True, 1.0), (24.15, 0.6, 1.0, False, .6)):
        put(x, breath(d, b, inh), at, g)
    tt, d = 26.95, 0.52
    while tt < 32.2:
        put(x, breath(d, 1.2, True), tt, 0.78 * np.exp(-(tt - 27) * 0.17))
        put(x, breath(d * 1.35, 0.9, False), tt + d * 1.05, 0.72 * np.exp(-(tt - 27) * 0.17))
        tt += d * 2.75
        d *= 1.17
    m.bed(x, 0.22, air=0.05)

    # --- the barrier, late
    b0, hit_t = T["barrier"], T["barrier"] + 0.62
    bp = (C.BARRIER[0] + 1.2, C.BARRIER[1], 1.2)
    x = np.zeros(n)
    k = int(0.62 * SR)
    u = np.arange(k) / k
    put(x, (np.sin(2 * np.pi * np.cumsum(190 + 320 * u) / SR) * 0.20 + filt(noise(k), 700, 3000) * 0.18) * np.sin(np.pi * u) ** 0.5, b0)
    q = np.arange(int(0.12 * SR)) / SR
    put(x, filt(noise(len(q)), 500, 3000) * np.exp(-q * 60), b0 - 0.02, 0.8)
    for at, g in ((hit_t, 1.0), (hit_t + 0.35, 0.40), (hit_t + 0.69, 0.16)):
        q = np.arange(int(0.6 * SR)) / SR
        put(x, (np.sin(2 * np.pi * (118 + 50 * np.exp(-q * 30)) * q) * np.exp(-q * 13) + 0.45 * np.sin(2 * np.pi * 437 * q) * np.exp(-q * 9)
                + 0.5 * filt(noise(len(q)), 600, 4200) * np.exp(-q * 55)), at, g)
    m.place(x, bp, 1.0, ref=2.5, air=0.35)
    x = np.zeros(n)
    at = hit_t + 0.10
    while at < T["lantern_out"] - 0.35:
        put(x, bell(1046, 1.6), at)
        at += 0.3846
    m.place(x, (C.BARRIER[0] - 0.5, C.BARRIER[1], 2.9), 0.46, ref=2.5, air=0.35)

    # --- the lantern is lit again
    lp = np.array(C.LANTERN)
    x = np.zeros(n)
    for j in range(7):
        at = 28.9 + j / 0.95 / 2 * 1.0
        k = int(0.34 * SR)
        u = np.arange(k) / k
        s = np.sin(2 * np.pi * np.cumsum(820 + 240 * np.sin(np.pi * u) + rng.normal(0, 9, k).cumsum() * 0.05) / SR)
        put(x, np.tanh(2 * s) * np.sin(np.pi * u) ** 1.5 * (0.5 + 0.5 * np.sin(2 * np.pi * 46 * u)), at, 0.55 * 0.86 ** j)
    m.place(filt(x, 500, 3200), lp, 0.16, ref=1.2, air=0.4)
    m.place(fl * smoother(t, 29.6, 30.6) * (1 - smooth(t, T["lantern_out"], T["lantern_out"] + 0.1)), lp, 0.20, ref=1.5)
    env = smoother(t, 29.8, 31.0) * (1 - smoother(t, 31.9, 32.9))
    for f, g in ((110, 1), (165, 0.8), (220, 0.6), (277.2, 0.45)):
        m.bed(np.sin(2 * np.pi * f * t) * env * 0.022 * g, 1.0, spirit=0.7)
    x = np.zeros(n)
    k = int(0.30 * SR)
    put(x, filt(noise(k), 300, 3400, 1) * np.sin(np.pi * np.arange(k) / k) ** 0.8, T["lantern_out"] - 0.12)
    m.place(x, lp, 0.55, ref=1.5, air=0.3, spirit=0.2)
    x = np.zeros(n)
    put(x, bell(1046, 1.2, 1.0), T["lantern_out"] + 0.42)
    m.place(x, (C.BARRIER[0] - 0.5, C.BARRIER[1], 2.9), 0.30, ref=2.5, air=0.5, spirit=0.6)

    # --- master
    out = m.dry + reverb(m.wet_air, 1.1, 200, 5200) * 0.55 + reverb(m.wet_spirit, 4.2, 180, 7500, 0.03) * 0.60
    out *= (1 - smooth(t, C.DURATION - 0.35, C.DURATION - 0.01))
    out = np.array([filt(c, 24, None) for c in out])
    env = np.sqrt(np.convolve((out ** 2).mean(0), np.ones(4800) / 4800, "same") + 1e-9)
    out *= np.minimum(1.0, (0.21 / env) ** 0.55)[None, :]             # gentle bus compression
    out = np.tanh(out * 1.35) / np.tanh(1.35)
    out *= 0.891 / np.abs(out).max()                                  # -1 dBFS peak
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pcm = (np.clip(out.T, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return out
