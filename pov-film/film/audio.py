"""Sound direction for "Still on Duty": 48 kHz, three-dimensional, mixed in code from professional recordings.

Two masters come out of one session: a binaural stereo mix (the film's soundtrack; on headphones the world is
all around her) and a 5.1 mix for loudspeakers. The geometry lives in film/surround.py.

One idea carries the whole mix: we hear the world through a terrified girl's body. Rain on her hood,
her breath, her heart. Everything that belongs to the world is laid out in WORLD time and read back
through the TimeController, so when time brakes, the horn, the scream and the wheels really do slow
down, sink in pitch and stop - and later start again from the very same instant. Her heart runs on
screen time: it is the only clock left, and each beat drags the train one step closer.

Recordings are read from output/sfx/*.mp3 (see docs/SOUND.md for the list; they are licensed and are
not part of the project files). Any that is missing is replaced by a synthesised stand-in and named
in the log. Levels are given as the RMS of the loudest 0.4 s of a cue, in dBFS before mastering.
"""
import os
import subprocess
import wave
import numpy as np
from . import config as C
from .surround import Mix, SR
from .timeline import TC, W_FREEZE, W_JAM, smooth, smoother, pulse, beats

T = C.T
SFX = os.path.join(C.OUTPUT, "sfx")
rng = np.random.default_rng(1961)
W = lambda k: float(TC.local("audio", T[k] if isinstance(k, str) else k))      # screen second -> world second
missing = []


# ------------------------------------------------------------------ primitives
def filt(x, lo=None, hi=None, slope=2):
    """Zero-phase Butterworth-shaped band filter in the frequency domain (mono or 2 x n)."""
    n = x.shape[-1]
    m = 2 ** int(np.ceil(np.log2(n + 1)))
    X = np.fft.rfft(x, m)
    f = np.fft.rfftfreq(m, 1 / SR)
    g = np.ones_like(f)
    if lo:
        g *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * slope))
    if hi:
        g *= 1 / np.sqrt(1 + (f / hi) ** (2 * slope))
    return np.fft.irfft(X * g)[..., :n]


def noise(n):
    return rng.standard_normal(n)


def db(x):
    return 10 ** (x / 20)


def loud(x, win=0.4):
    """RMS of the loudest window."""
    y = (x if x.ndim == 1 else x.mean(0)) ** 2
    k = max(1, min(len(y), int(win * SR)))
    c = np.concatenate([[0], np.cumsum(y)])
    return float(np.sqrt(np.max(c[k:] - c[:-k]) / k)) + 1e-9


def lay(buf, x, at, g=1.0):
    i = int(round(at * SR))
    if i < 0:
        x, i = x[..., -i:], 0
    n = min(x.shape[-1], buf.shape[-1] - i)
    if n > 0:
        buf[..., i:i + n] += g * x[..., :n]


# ------------------------------------------------------------------ recordings
_files = {}


def _synth(name):
    """Stand-ins so the project still makes a complete soundtrack without the licensed recordings."""
    q = lambda s: np.arange(int(s * SR)) / SR
    e = q(12.0)
    n = len(e)
    puff = lambda f, d: np.exp(-((e % d) / (0.25 * d) - 1.4) ** 2 * 1.6) * filt(noise(n), f, f * 6, 1)
    if name in ("heart_fat", "heart_cine"):
        x = np.zeros(n)
        for k in range(6):
            for o, f in ((1.46, 46), (2.01, 58)):
                z = q(0.5)
                lay(x, np.sin(2 * np.pi * (f * np.exp(-z * 9) + 34) * z) * np.exp(-z * 14), k * 2 + o)
        return x
    if name in ("rain", "rain_hood"):
        return filt(noise(n), 700 if name == "rain" else 180, 8000 if name == "rain" else 2400, 1)
    if name in ("gust", "breath_panic", "sob", "gasp", "gasp_air", "ghost_breath", "suck"):
        return puff(420, {"breath_panic": 0.55, "sob": 0.9, "suck": 4.0}.get(name, 2.0))
    if name in ("horn_long", "horn_freight", "horn_diesel", "horn_close"):
        x = sum(2 * ((f * e) % 1) - 1 for f in (277.2, 311.1, 370.0, 415.3, 493.9))
        return np.tanh(filt(x, 230, 2600, 1) * 0.4) * (e < 4.2)
    if name in ("train_pass", "rumble", "drone", "bike_ride", "boom_dark", "boom_sub", "riser_strings", "cello", "ringing", "train_dark", "impact_heavy"):
        if name == "ringing":
            return np.sin(2 * np.pi * 5200 * e) * np.exp(-e / 3)
        if name in ("cello", "riser_strings", "drone"):
            return sum(filt(2 * ((f * e) % 1) - 1, 40, 700, 1) for f in (55, 55.3, 82.4)) * (0.2 + (e / 12 if name == "riser_strings" else 0.8))
        x = filt(noise(n), 26, 240, 2) * 3 + filt(noise(n), 200, 3000, 1) * (1.0 if name in ("train_pass", "bike_ride") else 0.05)
        return x * (np.exp(-e * 1.6) if name.startswith("boom") else np.clip(e / 8, 0.02, 1) ** 3 if name == "train_pass" else 1)
    if name in ("train_brake", "skid", "metal_groan", "scream"):
        f0 = {"train_brake": 2300, "skid": 900, "metal_groan": 130, "scream": 1150}[name]
        return np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.03 * np.sin(e * 37) + 0.05 * np.sin(e * 5))) / SR) * 0.6 + 0.4 * filt(noise(n), f0 * 0.7, f0 * 3, 1)
    x = np.zeros(n)                                        # everything else is a series of hits
    for k in range(12):
        z = q(0.6)
        lay(x, filt(noise(len(z)), 120, 5200, 1) * np.exp(-z * 22) + np.sin(2 * np.pi * 105 * z) * np.exp(-z * 14), k + 0.12)
    return x


def rec(name):
    """Whole recording as a 2 x n float array."""
    if name not in _files:
        p = os.path.join(SFX, name + ".mp3")
        if os.path.exists(p):
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
            _files[name] = np.frombuffer(raw, np.float32).reshape(-1, 2).T.astype(float)
        else:
            missing.append(name)
            x = np.tile(_synth(name), 14 if name in ("train_dark", "horn_close", "gust") else 1)
            _files[name] = np.array([x, x])
    return _files[name]


def clip(name, a=0.0, b=None, lvl=-20.0, fi=0.004, fo=0.05, rate=1.0, lo=None, hi=None, mono=True, rev=False):
    """Cut a recording from a to b seconds, set its level, fade, re-pitch (rate < 1 = slower and lower), filter."""
    x = rec(name)
    x = x[:, int(a * SR):int(b * SR) if b else None]
    if rate != 1.0:
        n = int(x.shape[1] / rate)
        idx = np.arange(n) * rate
        x = np.array([np.interp(idx, np.arange(x.shape[1]), c) for c in x])
    if rev:
        x = x[:, ::-1]
    if mono:
        x = x.mean(0)
    if lo or hi:
        x = filt(x, lo, hi)
    n = x.shape[-1]
    env = np.ones(n)
    k = min(n, max(1, int(fi * SR)))
    env[:k] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(k) / k)
    k = min(n, max(1, int(fo * SR)))
    env[-k:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(k) / k)
    x = x * env
    return x * db(lvl) / loud(x)


def loop(name, a, b, n, lvl, x=0.8, **kw):
    """Endless bed from the steady part of a recording, equal-power crossfaded."""
    s = clip(name, a, b, lvl, fi=0.0005, fo=0.0005, mono=False, **kw)
    k = int(x * SR)
    L = s.shape[1] - k
    env = np.ones(s.shape[1])
    env[:k] = np.sin(np.linspace(0, np.pi / 2, k))
    env[-k:] = np.cos(np.linspace(0, np.pi / 2, k))
    out = np.zeros((2, n + s.shape[1]))
    for i in range(0, n, L):
        out[:, i:i + s.shape[1]] += s * env
    return out[:, k:k + n] if n + k <= out.shape[1] else out[:, :n]


def heartbeat(gap, lvl, k=0, deep=1.0):
    """Close-miked lub-dub from the recording plus a tuned sub and enough harmonics to be heard on a phone."""
    x = np.zeros(int((gap + 0.75) * SR))
    base = 1.44 + 2.0 * (k % 6)
    for off, src, g, f in ((0.0, base, 1.0, 50), (gap, base + 0.55, 0.72, 62)):
        s = clip("heart_fat", src, src + 0.42, 0.0, fi=0.003, fo=0.20)
        z = np.arange(int(0.55 * SR)) / SR
        sub = np.sin(2 * np.pi * (f * 0.8 * z + 12 * (1 - np.exp(-z * 22)) / 22 * 2.2)) * np.exp(-z * 14.0) * np.clip(z / 0.004, 0, 1)
        lay(x, s / np.abs(s).max(), off, 0.9 * g)
        lay(x, sub, off, 0.75 * g * deep)
    x = np.tanh(1.9 * x) + 0.30 * filt(np.tanh(6 * x), 110, 900, 1)      # chest knock
    return x * db(lvl) / loud(x, 0.12)


# ------------------------------------------------------------------ mastering
def k_weight(x):
    f = np.fft.rfftfreq(x.shape[-1], 1 / SR)
    s = 1j * f
    hp = (s / 38.1) ** 2 / (1 + 2 * (s / 38.1) + (s / 38.1) ** 2)
    sh = (1.585 * (s / 1682) ** 2 + 1.78 * (s / 1682) + 1) / (1 + 1.414 * (s / 1682) + (s / 1682) ** 2)
    return np.fft.irfft(np.fft.rfft(x) * np.abs(hp * sh), x.shape[-1])


def lufs(x):
    """Integrated loudness, gated (ITU-R BS.1770)."""
    g = np.array([1, 1, 1, 0, 1.41, 1.41])[:, None] if len(x) == 6 else 1.0          # 5.1: the sub does not count, the rear pair counts more
    y = (g * k_weight(x) ** 2).sum(0)
    c = np.concatenate([[0], np.cumsum(y)])
    k, h = int(0.4 * SR), int(0.1 * SR)
    p = (c[k::h] - c[:-k:h][: len(c[k::h])]) / k
    l = -0.691 + 10 * np.log10(p + 1e-12)
    p = p[l > -70]
    rel = -0.691 + 10 * np.log10(p.mean()) - 10
    p = p[-0.691 + 10 * np.log10(p) > rel]
    return -0.691 + 10 * np.log10(p.mean())


def compress(x, thr=-9.0, ratio=1.6, att=0.012, rel=0.18):
    h = 96
    n = x.shape[1]
    y = np.sqrt((x ** 2).mean(0))
    e = np.array([np.sqrt((y[i:i + h] ** 2).mean()) for i in range(0, n, h)])
    lv = 20 * np.log10(e + 1e-6)
    a, r = np.exp(-h / SR / att), np.exp(-h / SR / rel)
    s = np.zeros(len(lv))
    c = -120.0
    for i, q in enumerate(lv):
        k = a if q > c else r
        c = k * c + (1 - k) * q
        s[i] = c
    g = -np.maximum(s - thr, 0) * (1 - 1 / ratio)
    return x * db(np.interp(np.arange(n), np.arange(len(g)) * h + h / 2, g))


def limit(x, ceil=-1.4):
    """Look-ahead peak limiter."""
    h = 48
    n = x.shape[1]
    m = int(np.ceil(n / h))
    pk = np.abs(np.pad(x, ((0, 0), (0, m * h - n)))).max(0).reshape(m, h).max(1)
    need = np.minimum(1.0, db(ceil) / np.maximum(pk, 1e-9))
    low = np.min([np.roll(need, k) for k in range(-5, 6)], 0)
    rel = low.copy()
    for i in range(1, m):                                  # quick down, slow up
        rel[i] = min(low[i], rel[i - 1] + (1 - rel[i - 1]) * 0.016)
    g = np.convolve(np.pad(rel, 4, mode="edge"), np.hanning(9) / np.hanning(9).sum(), "valid")
    return x * np.interp(np.arange(n), np.arange(m) * h + h / 2, np.minimum(g, 1))


# ------------------------------------------------------------------ the score
def master(x, target):
    glue = compress(x)
    # raise to target loudness; the limiter only touches the hits
    for _ in range(3):
        glue = glue * db(target - lufs(limit(glue)))
    out = limit(np.tanh(glue * 0.92) / 0.92 if np.abs(glue).max() > 1 else glue)
    n = out.shape[1]
    return out * np.minimum(1, np.minimum(np.arange(n) / (0.02 * SR), (n - np.arange(n)) / (0.12 * SR)))


def write(path, x):
    """24-bit PCM with triangular dither."""
    pcm = np.clip(x, -1, 1)
    d = (rng.random(pcm.shape) - rng.random(pcm.shape)) / 2 ** 23
    i32 = np.round((pcm + d).T * (2 ** 23 - 1)).astype("<i4")
    raw = i32.reshape(-1, 1).view(np.uint8)[:, :3].tobytes()
    with wave.open(path, "wb") as wv:
        wv.setnchannels(len(pcm))
        wv.setsampwidth(3)
        wv.setframerate(SR)
        wv.writeframes(raw)


def render(cam, motion, path, stems=None):
    m = Mix(cam)
    n, t = m.n, m.t
    S0 = C.START
    wn = int((W(C.END) - S0 + 0.6) * SR)

    def put(buf, x, at, g=1.0):                                          # a cue into a screen or world stem, both of which begin at C.START
        lay(buf, x, at - S0, g)

    def grown(times, levels):                                            # a gain on world time, drawn in decibels
        return db(np.interp(lowq, times, levels))
    world = lambda: np.zeros(wn)
    ft = S0 + np.arange(C.FRAMES) / C.FPS
    by = np.interp(t, ft, motion["y"])
    bx = np.interp(t, ft, motion["x"])
    bike = np.column_stack([bx, by + 0.25, np.full(n, 0.6)])
    front_wheel = np.column_stack([bx, by + 0.63, np.full(n, 0.1)])
    nose = np.interp(t, ft, motion["nose"])
    kp = np.column_stack([np.interp(t, ft, motion["keeper"][:, k]) for k in range(3)])
    inside = 1 - smoother(t, T["detach"], T["detach"] + 0.6) * (1 - smoother(t, T["back"] - 0.15, T["back"]))      # 1 while we are in her body
    wq, idx = np.unique(motion["w"], return_index=True)
    lowq = S0 + np.arange(wn) / SR                                       # world second of every sample of a world stem
    vel = np.interp(lowq, wq, motion["world_speed"][idx])
    hit_w = W_FREEZE + C.TRAIN_GAP / C.TRAIN_SPEED                        # world second at which the nose crosses her line
    hit = float(TC.screen("audio", hit_w))

    # just before the train reaches her the world goes silent; sound comes back as the sound of stopped time
    hush = 1 - smooth(t, *C.HUSH) * (1 - smooth(t, T["freeze_b"] + 0.50, T["freeze_b"] + 0.80))

    # ================================================= WORLD (laid out in world time, then read through the clock)
    # the storm stands all around her and over her: eight pieces of it, each from its own direction
    for k, (az, el) in enumerate(((20, 0), (80, 0), (140, 0), (200, 0), (260, 0), (320, 0), (60, 62), (240, 62))):
        q = loop("rain", 2 + 4 * k, 26 + 4 * k, wn, -41.0 if el == 0 else -39.0).mean(0)
        m.around(m.warp(q) * smooth(t, S0, S0 + 0.35), az, el, air=0.05)
    hood = loop("rain_hood", 1, 55, wn, -31.0, lo=130)
    m.bed(m.warp(hood) * smooth(t, S0, S0 + 0.35) * inside, "body")
    # the bicycle under her: louder and harsher as she flees
    ride = loop("bike_ride", 2, 34, wn, -23.0)
    k = np.clip(vel / C.FLEE_SPEED, 0, 1) ** 2.2 * (1 + 0.5 * smoother(lowq, W("flee"), W("brake")))
    m.bed(m.warp(ride * k) * smooth(t, S0, S0 + 0.35), "world", air=0.03)
    b = world()
    for at, a in ((W("flee") + 0.5, 1.05), (W("flee") + 1.35, 4.70), (W("flee") + 2.1, 2.05)):
        put(b, clip("bike_rattle", a, a + 0.75, -27, fo=0.3), at)
    # brakes, skid, the board, the blow
    put(b, clip("skid", 0.45, 1.75, -17, fi=0.05, fo=0.2), W("brake") + 0.02)
    put(b, clip("wood", 0.05, 0.38, -11), W_JAM - 0.02)
    put(b, clip("wood", 1.50, 2.6, -8, fo=0.5), W_JAM + 0.02)
    put(b, clip("bike_hit", 0.0, 1.2, -8, fo=0.4), W_JAM + 0.035)
    put(b, clip("boom_dark", 0.05, 1.8, -13, fo=0.9), W_JAM + 0.01)
    # she wrenches at a wheel that will not move, harder every time
    for at, a, g, r in zip(C.TUGS, (1.78, 1.78, 16.30, 1.78, 16.30, 1.78), (-15, -14, -13, -13, -10.5, -12), (1.0, 0.95, 1.0, 0.90, 0.94, 1.06)):
        put(b, clip("bike_rattle", a - 0.04, a + 0.62, g, fo=0.25, rate=r), W(at))
        put(b, clip("wood", 1.56, 2.0, g - 6, rate=0.8 * r, fo=0.2), W(at) + 0.10)
        put(b, clip("metal_groan", 0.42, 0.95, g - 5, fi=0.04, fo=0.2, rate=r), W(at) + 0.03)
    m.place(m.warp(b), front_wheel, ref=1.6, air=0.10)
    # crows burst off the roof of the hut
    x = world()
    put(x, clip("crows", 2.2, 5.0, -21, fi=0.03, fo=1.2), W("crows") - 0.1)
    u = np.clip((t - T["crows"]) / 2.6, 0, 1)[:, None]                    # they pass over her head and away
    m.place(m.warp(x), np.array([[C.HUT[0] + 1, C.HUT[1], 4.0]]) * (1 - u) + np.array([[4.5, 4.0, 7.5]]) * u, ref=6, air=0.45)

    # ---- the train: one real recording whose pass is pinned to the frame where the nose crosses her line
    P0 = 8.12                                                            # the nose passes the microphone here
    length = (C.LOCO_LEN + C.COACHES * (C.COACH_LEN + C.COUPLING)) / C.TRAIN_SPEED
    tr = np.zeros((2, wn))
    src = rec("train_pass") * db(-10) / loud(rec("train_pass")[:, int(8 * SR):int(13 * SR)])
    q = np.arange(src.shape[1]) / SR
    approach = 1 + (db(17) - 1) * smoother(q, P0 - 4.2, P0 - 1.3) * (1 - smoother(q, P0 - 0.35, P0 + 0.10))     # she hears it long before a microphone would
    approach = approach * np.where(q > P0 - 0.05, 1 + 1.9 * np.exp(-np.maximum(q - P0, 0) / 0.60), 1)            # the nose tears past
    head = src * approach * (1 - smooth(q, P0 + length - 0.25, P0 + length + 0.05))
    put(tr, head, hit_w - P0)
    tail = src[:, int(13.75 * SR):] * np.minimum(1, np.arange(src.shape[1] - int(13.75 * SR)) / (0.12 * SR))
    put(tr, tail, hit_w + length - 0.20)
    tr = m.warp(tr) * smooth(t, 1.5, 6.0) * hush
    # it is forty-four metres long: its nose, the flank next to her and its tail are three sources, so it rushes from right to left
    line = lambda x, z: np.column_stack([x, np.zeros(n), np.full(n, z)])
    near = line(np.clip(m.cam[:, 0], nose, nose + 45.4), 1.0)
    eng = line(nose + 1.5, 2.4)
    FULL = 1e9                                                           # the recording carries its own distance; only the direction is ours
    m.place(tr[0], line(nose + 2.0, 1.4), ref=FULL, air=0.12, lfe=0.35)
    m.place(tr[1], near, ref=FULL, air=0.06, lfe=0.35)
    m.place(0.55 * np.roll(tr[0], int(0.023 * SR)), line(nose + 43.0, 1.4), ref=FULL)
    m.at(clip("riser_strings", 0.6, 3.9, -17, fi=2.6, fo=0.05, mono=False), T["jam"] - 3.32, "music", hall=0.05)      # it all tightens toward the bad board
    q = clip("riser_strings", 0.6, 3.9, -15, fi=2.8, fo=0.03, mono=False, rate=0.70)
    m.at(q, C.HUSH[1] - q.shape[1] / SR, "music", hall=0.05)              # ... and again, longer, toward the lamps
    # felt in the ground first: the deep part for the chest, its overtones for small loudspeakers
    # (first a tremor from far away under the rain, plain to hear the moment her wheels stop; then it never stops growing)
    going = 1 - smoother(lowq, hit_w + length - 0.3, hit_w + length + 1.4)
    grow = lambda lift=0.0: grown([2.6, 3.6, 4.3, 5.4, 7.0, 8.2, 9.3, 9.8], [-46, -26, -15 + lift, -13 + lift, -9 + lift / 2, -5, -1, 0]) * going
    low = loop("rumble", 3, 38, wn, -13.0, hi=160)
    m.bed(m.warp(low * grow()) * hush, wide=0.8, lfe=0.9)
    m.bed(m.warp(filt(np.tanh(9 * low), 95, 420, 1) * 0.10 * grow(4.0)) * hush, wide=0.8)
    # the rails and the boards begin to rattle on both sides of her
    for k, az in enumerate((90, 270)):
        q = loop("rumble", 2 + 17 * k, 20 + 17 * k, wn, -17.0, lo=60).mean(0)
        m.around(m.warp(q * grow(3.0)) * hush, az, -10.0, air=0.05)
    # the engine: a big diesel under load, unbearable when it is close
    q = clip("train_dark", 56, 88, -11, fi=1.5, fo=2.0)
    x = world()
    put(x, q, W("glow") - 0.5)
    m.place(m.warp(np.tanh(1.5 * x) / 1.2 * smoother(lowq, W("glow") - 0.4, W("glow") + 1.2)) * hush, eng, ref=11.0, air=0.18, dull=0.003, roll=0.85, lfe=0.8)
    m.place(m.warp(np.roll(x, int(0.4 * SR)) * 0.6) * hush, line(nose + 24.0, 1.8), ref=9.0, air=0.10, dull=0.003, roll=0.85)
    x = world()                                                           # steel on steel, all brakes on, far too late
    put(x, clip("train_brake", 5.4, 12.4, -10, fi=0.35, fo=1.0, lo=500), W("lock") + 0.10)
    put(x, clip("train_brake", 5.9, 8.7, -13, fi=0.8, fo=0.6, lo=300, rate=0.82), W("horn_full") - 0.55)      # nearer, a second voice joins, lower
    m.place(m.warp(x) * hush, near, ref=15.0, air=0.40, dull=0.004, roll=0.80)

    # ---- the horn: four horns in one, an octave of weight underneath, and it never lets go
    x = world()
    put(x, clip("horn_diesel", 0.08, 1.95, -9, fi=0.05, fo=0.35, hi=1500), W("glow") - 0.05)      # far off in the rain: the first warning, the reason she brakes
    put(x, clip("horn_diesel", 0.08, 1.30, 0, fi=0.03, fo=0.40, hi=2600), W("horn_far"))          # it has seen something on the line: she looks up
    # then one long call. It starts far away as a single voice, others join, and nothing stops it before time does
    put(x, clip("horn_diesel", 3.10, 5.10, -6, fi=0.04, fo=0.60), W("horn"))
    put(x, clip("horn_long", 0.10, 1.90, -9, fi=0.10, fo=0.40), W("look2") + 0.10)
    put(x, clip("horn_diesel", 3.10, 4.90, -12, fi=0.15, fo=0.50, rate=0.5, lo=55, hi=700), W("look2"))
    h0 = W("horn_full")
    put(x, clip("horn_close", 15.66, 16.95, -5, fi=0.012, fo=0.45), h0)
    put(x, clip("horn_diesel", 3.10, 7.55, -5, fi=0.02, fo=0.30), h0 + 0.03)
    put(x, clip("horn_long", 0.10, 3.75, -7, fi=0.02, fo=0.10), h0 + 0.01)
    put(x, clip("horn_freight", 0.02, 1.9, -8, fi=0.03, fo=0.4), h0 + 0.05)
    put(x, clip("horn_diesel", 3.10, 5.5, -9, fi=0.03, fo=0.40, rate=0.5, lo=55, hi=700), h0 + 0.02)
    x = np.tanh(1.9 * x) / 1.35
    nx = C.TRAIN_GAP - C.TRAIN_SPEED * (lowq - W_FREEZE)
    x = np.interp(lowq - np.sqrt(nx ** 2 + 5) / 343.0, lowq, x, left=0)   # true Doppler shift from the closing speed
    hw = m.warp(x) * hush
    first = t < T["horn"] - 0.01
    m.place(hw * first, eng, ref=16.0, air=0.55, hall=0.14, dull=0.002, roll=0.70)
    # from here the horn owns the mix: it goes to the front bus and everything but her heart steps back
    blast = hw * (~first) * (t < T["ret"]) * 1.55
    m.place(blast, eng, "front", ref=15.0, air=0.50, hall=0.05, dull=0.002, roll=1.0, lfe=0.35)          # every metre it comes closer is heard
    m.around(blast * 0.26, 270, 8.0, "front", air=0.35)                   # thrown back by the trees on the other side
    m.place(hw * (t >= hit - 0.01), eng, ref=10.0, air=0.50, dull=0.002, roll=0.70)
    m.duck(T["horn"] + 0.10, 0.25, attack=0.20, hold=T["horn_full"] - T["horn"], release=0.3)
    m.duck(T["horn_full"] + 0.05, 0.52, attack=0.10, hold=C.HUSH[0] - T["horn_full"], release=0.1)
    # the storm it pushes in front of itself, over her head
    x = world()
    put(x, clip("gust", 3.2, 6.4, -17, fi=1.2, fo=1.2), W("horn") + 0.8)
    m.around(m.warp(x) * hush, 75, 35.0, air=0.05)
    # her scream: time seizes it in her throat and gives the rest back when the clock restarts
    x = world()
    put(x, clip("scream", 0.06, 1.25, -10, fo=0.25), C.HUSH[0] - 0.52)
    m.bed(m.warp(x) * hush, "body", air=0.35)

    # ================================================= THE MAN IN THE MIRROR
    m.at(clip("boom_dark", 0.05, 3.2, -24, fo=1.6, hi=300), T["mirror_hold"] - 0.05, hall=0.4)
    m.bed(loop("drone", 4, 30, n, -27.0) * (smoother(t, S0 + 0.7, S0 + 2.6) * (1 - smoother(t, S0 + 3.9, S0 + 5.2)))[None], "music", hall=0.2)
    x = np.zeros(n)                                                       # his lamp creaks, his boots run - behind her left shoulder
    put(x, clip("lantern", 3.38, 4.0, -29), S0 + 1.05)
    for a, at in ((0.45, 2.28), (1.14, 2.55), (1.86, 2.80), (3.30, 3.04), (4.94, 3.28), (5.76, 3.50)):
        put(x, clip("steps", a, a + 0.24, -25 + 5 * (at - 2.3), fo=0.1, rate=0.86), S0 + at)
    put(x, clip("lantern", 5.40, 6.1, -21), S0 + 2.72)
    m.place(x, kp, ref=2.2, air=0.12, hall=0.10)
    s1 = T["mirror2_hold"] + 0.02
    m.at(clip("suck", 2.35, 3.46, -20, mono=False), s1 - 1.11, hall=0.1)
    m.at(clip("stinger", 0.0, 2.3, -9.0, fo=1.9, mono=False), s1, hall=0.15)
    m.at(clip("boom_sub", 0.17, 2.4, -13, fo=1.6), s1, hall=0.05)
    m.at(clip("ghost_breath", 0.9, 3.4, -20, fi=0.1, fo=1.8, mono=False), s1 - 0.10, "body", hall=0.35)
    m.duck(s1, 0.55, release=0.6)
    m.at(clip("ghost_breath", 1.0, 3.2, -27, fi=0.3, fo=1.2, rate=0.8, mono=False), T["mirror3_hold"] - 0.1, "body", hall=0.5)     # the mirror is empty

    # ================================================= HER BODY
    br = np.zeros(n)
    put(br, clip("breath_panic", 0.05, 1.35, -37, fo=0.3), S0 + 0.35)
    put(br, clip("breath_panic", 1.35, 2.45, -35, fo=0.3), S0 + 1.75)
    put(br, clip("gasp", 0.0, 1.05, -17), s1 + 0.10)
    run = clip("breath_panic", 0.05, 7.9, -17, fi=0.1, fo=0.2)
    put(br, run * np.linspace(0.45, 1.6, len(run)), T["flee"] + 0.15)                  # she is running out of air
    put(br, clip("gasp_air", 1.52, 2.20, -14), T["jam"] + 0.13)
    put(br, clip("sob", 2.50, 3.45, -21, fi=0.05, fo=0.2), T["jam"] + 0.55)
    put(br, clip("gasp_air", 3.80, 4.35, -15), T["look1"] + 0.26)                      # she sees it
    put(br, clip("breath_panic", 1.35, 2.45, -23, fi=0.05, fo=0.3, rate=1.12), T["look1"] + 0.80)
    put(br, clip("sob", 0.02, 0.95, -17, fo=0.3, rate=1.06), C.TUGS[2] - 0.06)        # the effort is in her voice
    put(br, clip("gasp_air", 0.62, 1.40, -17), T["look2"] + 0.22)
    put(br, clip("sob", 2.50, 3.45, -15, fi=0.03, fo=0.25, rate=1.12), C.TUGS[4] - 0.08)
    put(br, clip("gasp_air", 3.80, 4.35, -14), T["head_turn"] + 0.26)
    put(br, clip("gasp_air", 0.62, 1.40, -11.5), T["back"] - 0.02)                    # slammed back into her lungs
    put(br, clip("sob", 0.02, 0.95, -20, fo=0.4), T["back"] + 0.62)
    mute = 1 - smooth(t, C.HUSH[0], C.HUSH[1]) * (1 - smooth(t, T["back"] - 0.12, T["back"] - 0.02))
    br *= mute * (1 - 0.6 * pulse(t, T["jam"] - 0.02, T["jam"], T["jam"] + 0.05, T["jam"] + 0.12))
    put(br, clip("gasp_air", 1.52, 3.0, -17, fo=0.4), T["restore_b"] + 1.30)
    put(br, clip("sob", 4.35, 6.9, -19, fo=0.3), 26.95)
    put(br, clip("sob", 7.80, 10.2, -23, fo=0.6), 29.45)
    put(br, clip("breath_panic", 3.5, 6.4, -30, fi=0.2, fo=0.8, rate=0.86), 31.3)
    m.bed(br, "body", air=0.05)

    # ---- heart: under everything from the moment she sees him, then the loudest thing in the world
    beat, k = [], 0
    s = T["mirror_hold"] + 0.15
    while s < S0 + 2.7:
        beat.append((s, 0.24, -24, 0.0)); s += 0.80
    s = s1 + 0.30
    while s < T["jam"] - 0.25:
        u = (s - s1) / (T["jam"] - s1)
        beat.append((s, 0.17, -20 + 8 * u, 0.12 + 0.2 * u)); s += 0.50 - 0.10 * u
    fear = C.BEATS_FEAR[:-1]
    beat += [(s, 0.16, -13.5 + 5.5 * i / len(fear), 0.30) for i, s in enumerate(fear)]
    beat.append((C.BEATS_FEAR[-1], 0.22, -6.0, 0.0))                                     # nothing else in the whole world
    held = C.BEATS_HELD
    beat += [(s, 0.27, -11.5 + 4.0 * i / len(held), 0.55) for i, s in enumerate(held)]
    beat += [(s, 0.21, l, 0.85) for s, l in zip(C.BEATS_BULLET, (-9.5, -8.5, -7.5, -6.5, -5.5))]
    s, d = 25.90, 0.44
    while s < T["lantern_out"] - 0.1:
        u = np.clip((s - 25.9) / 6.8, 0, 1)
        beat.append((s, 0.18 + 0.09 * u, -12.5 - 9.0 * u, 0.35 * (1 - u))); s += d; d = min(1.05, d * 1.075)
    beat.append((T["lantern_out"] + 0.62, 0.29, -17, 0.0))                              # one last beat in the dark
    for s, gap, lvl, dep in beat:
        x = heartbeat(gap, lvl, k)
        if s < C.HUSH[0]:                                                # even her heart is cut off: nothing may ring on into the silence
            x *= 1 - smooth(s + np.arange(len(x)) / SR, C.HUSH[0], C.HUSH[1])
        if s == C.BEATS_FEAR[-1]:                                        # the blow that stops the world: her heart and nothing else, felt in the chest
            lay(x, clip("boom_sub", 0.17, 1.0, lvl - 5, fo=0.6), 0.01)
        m.at(x, s, "front", hall=0.16 if T["freeze_b"] < s < T["back"] else 0.0)
        if dep:
            m.duck(s, dep, hold=0.10 + gap * 0.5, release=0.16)
        k += 1

    # ================================================= TIME STOPS
    fb = T["freeze_b"] + 0.55                                            # after that beat stopped time finds its own voice
    m.at(clip("suck", 9.6, 11.62, -14, mono=False), C.HUSH[1] - 2.02, "world", hall=0.15)
    m.at(clip("boom_sub", 0.17, 2.3, -15, fi=0.25, fo=1.6), fb - 0.10, hall=0.10, lfe=0.9)
    m.at(clip("stinger_horn", 0.72, 4.0, -19, fi=0.50, fo=2.2, mono=False), fb - 0.10, "front", hall=0.25)
    m.at(clip("ringing", 0.05, 9.0, -36, fi=0.40, fo=5.0, mono=False, rate=0.92), fb - 0.10, "music")
    # the held world: pressure, and somewhere inside it the horn, stretched to a groan
    env = smoother(t, fb + 0.2, fb + 2.4) * (1 - smoother(t, T["ret"], T["back"]))
    m.bed(loop("drone", 2, 36, n, -35.0) * env, "music", hall=0.25, wide=0.9)
    m.bed(loop("rumble", 14, 34, n, -36.0, rate=0.55, hi=110) * env, "music")
    dead = clip("horn_long", 0.15, 3.2, -31, fi=0.6, fo=1.0, rate=0.24, hi=700)
    m.place(np.concatenate([np.zeros(int((fb - S0) * SR)), dead, np.zeros(n)])[:n] * env, eng, ref=9.0, hall=0.5, roll=0.8)
    # every beat of her heart, the train lurches one hand closer
    g_src = [(0.40, 1.2), (5.05, 5.9), (11.87, 12.8), (7.3, 8.1), (2.2, 3.0)]
    x = np.zeros(n)
    for i, s in enumerate(held):
        u = i / (len(held) - 1)
        a, b2 = g_src[i % 5]
        put(x, clip("metal_groan", a, a + 0.42, -25 + 11 * u ** 1.5, fi=0.01, fo=0.34, rate=0.62, hi=2600), s - 0.03)
        put(x, clip("boom_dark", 0.05, 0.50, -23 + 9 * u, fo=0.36, rate=0.8, hi=240), s)
        put(x, clip("suck", 3.02, 3.46, -33 + 9 * u, rate=1.0, hi=1500), s - 0.44)
    m.place(x, np.column_stack([nose, np.zeros(n), np.full(n, 1.4)]), ref=5.0, air=0.05, hall=0.40, roll=0.7)
    # leaving her body; standing face to face with herself; the hand; the man
    x = np.zeros(n)                                                       # something breathes in a full circle around her
    put(x, clip("ghost_breath", 0.6, 7.5, -25, fi=0.5, fo=3.0), T["detach"] - 0.35)
    m.around(x, 100 + 420 * smoother(t, T["detach"] - 0.3, T["detach"] + 5.2), 15.0, "music", hall=0.5, turns=False)
    m.at(clip("whoosh_big", 0.2, 6.0, -31, fi=0.5, fo=2.0, mono=False, rate=0.6, hi=1800), T["detach"] - 0.2, "music", hall=0.3)
    m.at(clip("riser_strings", 0.6, 4.6, -30, fi=1.6, fo=1.0, mono=False, rate=0.8), T["face"] - 2.6, "music", hall=0.3)
    m.at(clip("boom_sub", 0.17, 2.0, -17, fo=1.5), T["face"] + 0.05, hall=0.25)
    m.at(clip("stinger", 8.35, 11.5, -17, fo=2.2, mono=False, hi=3500), T["hand_reveal"] - 0.10, "front", hall=0.30)
    x = np.zeros(n)
    put(x, clip("ghost_breath", 1.5, 6.5, -24, fi=0.4, fo=2.5, rate=0.75), T["hand_reveal"] - 0.2)
    m.around(x, 185.0, 5.0, "music", hall=0.4, turns=False)               # right behind her
    x = np.zeros(n)
    put(x, clip("lantern", 1.0, 2.9, -25, fi=0.02, fo=0.4), T["keeper_reveal"] - 0.2)
    put(x, clip("lantern", 5.05, 6.4, -27, fo=0.4), T["keeper_turn"] + 0.6)
    m.place(x, kp + np.array([0.4, 0.1, 1.2]), ref=1.2, hall=0.25)
    m.at(clip("cello", 0.05, 9.0, -27, fi=0.6, fo=2.4, mono=False), T["keeper_reveal"] - 0.1, "music", hall=0.30, g=1.0)
    # called back
    m.at(clip("riser_strings", 3.9, 7.0, -15, fi=2.6, fo=0.06, mono=False), hit - 0.62 - 3.1, "music", hall=0.10)
    m.at(clip("suck", 5.4, 7.62, -18, mono=False), T["back"] - 2.20, "world", hall=0.1)
    m.duck(T["back"], 0.6, release=0.3)

    # ================================================= THE LAST TWO METRES
    x = np.zeros(n)                                                       # the horn a hand's breadth away, dragged down to a howl
    put(x, clip("train_pass", 8.2, 9.2, -16, fi=1.2, fo=0.3, rate=0.40, lo=26, hi=900), T["back"] + 0.02)
    put(x, clip("train_brake", 9.0, 10.2, -22, fi=0.6, fo=0.25, rate=0.52, lo=200), T["back"] + 0.05)
    put(x, clip("horn_diesel", 3.3, 4.25, -13, fi=0.5, fo=0.2, rate=0.42, hi=1500), T["back"] + 0.1)
    put(x, clip("train_dark", 60, 62.0, -14, fi=0.5, fo=0.3, rate=0.60), T["back"] + 0.0)
    m.place(x, eng, ref=FULL, hall=0.08, lfe=0.6)
    m.around(x * 0.35, 270, 0.0)
    x = np.zeros(n)
    put(x, clip("bike_rattle", 1.78, 2.3, -16, fo=0.2, rate=0.7), 22.42)
    put(x, clip("metal_groan", 11.86, 12.7, -12, fo=0.3, rate=0.8), T["pull_a"] + 0.02)
    put(x, clip("wood", 1.50, 2.5, -10, fo=0.4, rate=0.75), T["pull_a"] + 0.12)
    m.place(x, front_wheel, ref=1.6, hall=0.12)
    # ... everything drops away. Only her heart. Then it hits.
    void = 1 - 0.965 * smooth(t, hit - 0.72, hit - 0.48) * (1 - smooth(t, hit - 0.035, hit - 0.005))
    void = void * (1 - 0.985 * (1 - hush))
    # the faders: the ride stays under her breath so that the train has somewhere to grow to
    ride = np.interp(t, [S0, S0 + 2.9, S0 + 3.7, S0 + 7.2, T["jam"], 21.8, 22.3, hit - 0.05, hit, 27.2, 28.2], [1, 1, 0.66, 0.66, 0.95, 0.95, 0.80, 0.80, 1.05, 1.0, 0.85])
    m.flush()
    for k2 in ("world", "body", "music"):
        m.bus[k2] *= void * ride
        m.sur[k2] *= (void * ride).astype(np.float32)
    m.air *= void
    m.at(clip("boom_sub", 0.17, 4.0, -7.0, fo=2.6), hit - 0.01, lfe=1.0)
    m.at(clip("impact_heavy", 0.0, 3.0, -9.0, fo=2.0, mono=False), hit - 0.01, lfe=0.6)
    # the clock is still catching up, her ears are not: the nose and the air it drags go from the right ear to the left
    sweep = 88 - 178 * smoother(t, hit - 0.12, hit + 0.62)
    x = np.zeros(n)
    put(x, clip("train_pass", 9.0, 10.5, -5.5, fi=0.004, fo=1.1, lo=120), hit - 0.02)
    m.around(x, sweep, 0.0, "front", air=0.12, lfe=0.3)
    x = np.zeros(n)
    put(x, clip("whoosh_big", 1.22, 5.5, -5, fi=0.004, fo=1.6), hit - 0.05)
    m.around(x, sweep - 15, 20.0, "front", air=0.12)
    m.at(clip("bike_hit", 0.0, 1.0, -16, fo=0.5, rate=0.7), hit + 0.01, "front")
    # the horn tears past from her right ear to her left; the fall in pitch is drawn larger than life
    x = np.zeros(n)
    put(x, clip("horn_diesel", 4.0, 7.5, -3, fi=0.004, fo=1.6), hit - 0.02)
    put(x, clip("horn_close", 15.75, 16.95, -3, fi=0.004, fo=0.7), hit - 0.02)
    put(x, clip("horn_diesel", 4.0, 5.5, -9, fi=0.004, fo=1.2, rate=0.5, lo=55, hi=700), hit - 0.02)
    x = np.tanh(1.9 * x) / 1.35
    x = np.interp(t - 2.2 * np.sqrt((nose + 1.5 - C.LANE_X) ** 2 + 6.0) / 343.0, t, x, left=0)
    m.place(x, eng, "front", ref=9.0, air=0.45, dull=0.003, roll=0.85, lfe=0.3)
    # the wall of air: up the line, over her head, down the line
    x = np.zeros(n)
    put(x, clip("gust", 6.6, 9.6, -12, fi=0.05, fo=1.8), hit - 0.10)
    m.around(x, 95 - 200 * smoother(t, hit - 0.10, hit + 0.75), 10 + 45 * pulse(t, hit - 0.1, hit + 0.2, hit + 0.3, hit + 0.8), "front", air=0.10)
    # the wheels, bogie by bogie, a hand's breadth away: three rail joints, right, in front of her, left
    ax, s0 = [1.95, 4.25, 9.85, 12.15], C.LOCO_LEN + C.COUPLING
    for _ in range(C.COACHES):
        ax += [s0 + 1.55, s0 + 3.65, s0 + C.COACH_LEN - 3.65, s0 + C.COACH_LEN - 1.55]
        s0 += C.COACH_LEN + C.COUPLING
    c1, c2 = clip("gate", 4.62, 4.95, -15, fo=0.2, rate=0.62, hi=2600), clip("gate", 4.62, 4.90, -18, fo=0.2, rate=0.66, hi=2600)
    for dx in (5.0, 0.0, -5.0):
        x = world()
        for a in ax:
            w = hit_w + (a - dx) / C.TRAIN_SPEED
            put(x, c1, w)
            put(x, c2, w + 0.032)
        m.place(m.warp(x), (C.LANE_X + dx, 0, 0.0), ref=3.4, air=0.15, lfe=0.3)
    x = world()                                                           # and one last call, already far down the line
    put(x, clip("horn_diesel", 0.08, 1.95, -13, fi=0.05, fo=0.4, hi=1600), hit_w + length + 1.5)
    m.place(m.warp(x), eng, ref=11.0, air=0.8, hall=0.35, dull=0.004, roll=0.8)

    # ================================================= AFTER
    m.at(clip("ringing", 0.3, 8.0, -37, fi=0.6, fo=4.0, mono=False), float(TC.screen("audio", hit_w + length)) - 0.2, "music")
    x = np.zeros(n)                                                       # his lantern is lit and swinging
    for i, a in enumerate((3.38, 0.98, 5.40, 1.72, 6.12)):
        put(x, clip("lantern", a, a + 0.62, -24 - 1.0 * i, fo=0.25), T["lamp_lit"] + 0.35 + 1.05 * i)
    m.place(x, C.LANTERN, ref=2.2, air=0.15, hall=0.05)
    # the barrier: a motor wakes, the arm falls, much too late
    bh = T["barrier"] + 0.62
    x = np.zeros(n)
    put(x, clip("gate", 7.0, 7.8, -26, fi=0.05, fo=0.2), T["barrier"] - 0.10)
    put(x, clip("gate", 4.60, 7.1, -13, fo=1.2), bh - 0.03)
    put(x, clip("gate", 7.86, 8.3, -20, fo=0.2), bh + 0.36)
    m.place(x, (C.BARRIER[0] + 1.2, C.BARRIER[1], 1.2), ref=4.0, air=0.45)
    m.duck(bh, 0.4)
    x = np.zeros(n)
    for i, a in enumerate((0.45, 1.86, 3.30, 5.76)):
        put(x, clip("steps", a, a + 0.36, -22, fo=0.15), T["walk_a"] + (T["walk_b"] - T["walk_a"]) * (0.18 + 0.22 * i))
    m.bed(x, "body", air=0.10)
    m.at(clip("cello", 0.05, 6.5, -23, fi=0.8, fo=2.2, mono=False), T["look_left"] + 0.5, "music", hall=0.35)
    m.place(np.concatenate([np.zeros(int((T["lantern_out"] - 0.05 - S0) * SR)), clip("ghost_breath", 2.0, 3.6, -20, fi=0.05, fo=1.1, lo=300), np.zeros(n)])[:n], C.LANTERN, ref=2.0, hall=0.3)

    # ================================================= MASTER
    out_fade = 1 - smooth(t, T["lantern_out"] + 0.10, T["lantern_out"] + 0.60) * 0.93       # with the lamp the world goes too
    key = 1 - np.clip(m.key, 0, 1)
    m.flush()
    wet, wet6 = m.rooms(rng, void)
    depth = dict(world=0.78, body=0.55, music=0.60)

    def fold(bus, room):
        x = sum(bus[k] * (1 - d + d * key) for k, d in depth.items()) + room * (0.5 + 0.5 * key)
        return x * out_fade + bus["front"]
    mix, mix6 = filt(fold(m.bus, wet), 24, None, 2), fold(m.sur, wet6).astype(float)
    if stems is not None:                                  # for checks: every layer before mastering
        stems.update(m.bus, reverb=wet, mix=mix, six=mix6, duck=np.array([key, key]))
    out, out6 = master(mix, -14.4), master(mix6, -16.0)
    write(path, out)
    write(path.replace(".wav", "_51.wav"), out6)
    if missing:
        print("SYNTHESISED STAND-INS (recording not found in output/sfx):", ", ".join(sorted(set(missing))))
    return dict(lufs=lufs(out), lufs6=lufs(out6), peak=20 * np.log10(np.abs(out).max()), hit=hit, beats=[b[0] for b in beat])
