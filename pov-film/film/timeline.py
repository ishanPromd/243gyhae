"""Time-manipulation controller.

Every subsystem owns a *channel*. A channel is a rate curve r(t) (local seconds per
screen second); local time is its integral. A rate of 0 freezes that subsystem while
other channels keep running, 0 < r < 1 is bullet time, 1 is real time. Because local
time is integrated (never jumped) motion always continues from exactly where it stopped.
"""
import numpy as np
from . import config as C

T = C.T
CRAWL = 0.0552             # world rate while the train creeps the last two metres
_WORLD = [(C.START - 1, 1), (T["freeze_a"], 1), (T["freeze_b"], 0), (T["restore_a"], 0),
          (T["bullet_a"], CRAWL), (T["bullet_b"], CRAWL), (T["restore_b"], 1), (C.END + 5, 1)]
SLIP_W = 0.13            # seconds one heartbeat lets the world move
_ONE = [(C.START - 1, 1), (C.END + 5, 1)]

CHANNELS = {
    "world": _WORLD,          # rain, fog drift, clouds, foliage, leaves
    "characters": _WORLD,     # rider's physical body
    "vehicles": _WORLD,       # train, bicycle
    "simulation": _WORLD,     # cloth, splashes, ripples
    "camera": _ONE,           # consciousness never stops
    "supernatural": _ONE,     # the keeper, his lantern, the rider's spirit
    "audio": _WORLD,          # drives pitch / filtering of diegetic sound
}


class TimeController:
    SUB = 40  # integration sub-steps per frame

    def __init__(self, channels=None):
        self.channels = dict(channels or CHANNELS)
        self._lut = {}
        n = int((C.DURATION + 2) * C.FPS * self.SUB)
        self._t = np.linspace(C.START, C.END + 2, n + 1)
        for name in self.channels:
            r = self.rate(name, self._t)
            self._lut[name] = C.START + np.concatenate([[0], np.cumsum((r[1:] + r[:-1]) / 2 * np.diff(self._t))])

    def rate(self, channel, t):
        k = self.channels[channel]
        t = np.asarray(t, float)
        out = np.full(t.shape, float(k[-1][1]))
        for (t0, r0), (t1, r1) in zip(k[:-1], k[1:]):
            m = (t >= t0) & (t < t1)
            u = (t[m] - t0) / max(t1 - t0, 1e-9)
            out[m] = r0 + (r1 - r0) * (u * u * (3 - 2 * u))
        if k is _WORLD:                              # time slips on every beat of her heart
            for b in C.BEATS_HELD:
                out += np.where(np.abs(t - b) < SLIP_W / 2, C.SLIP / SLIP_W * (1 + np.cos(2 * np.pi * (t - b) / SLIP_W)), 0)
        return out if out.shape else float(out)

    def local(self, channel, t):
        return np.interp(t, self._t, self._lut[channel])

    def screen(self, channel, local):
        """First screen time at which a channel reaches a local time."""
        lut = self._lut[channel]
        return float(self._t[min(np.searchsorted(lut, local), len(lut) - 1)])


TC = TimeController()
W_FREEZE = float(TC.local("world", T["back"]))       # world clock when she is back in her body
PASS_A = 23.80                                        # from here the train tears past her: nothing about it may stutter
W_JAM = float(TC.local("world", T["jam"]))            # world clock when the board breaks under her wheel


# ------------------------------------------------------------------- easing
def smooth(t, a, b):
    u = np.clip((np.asarray(t, float) - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def smoother(t, a, b):
    u = np.clip((np.asarray(t, float) - a) / (b - a), 0, 1)
    return u ** 3 * (u * (6 * u - 15) + 10)


def beats(t, times, rise=0.05, fall=0.22):
    """Sum of short thumps (0..1) at the given times."""
    t = np.asarray(t, float)
    out = np.zeros(t.shape)
    for b in times:
        u = t - b
        out = np.maximum(out, np.where(u < 0, np.exp(-(u / rise) ** 2), np.exp(-u / fall)))
    return out


def pulse(t, a, b, c, d):
    """0 before a, eases to 1 at b, holds to c, eases back to 0 at d."""
    return smoother(t, a, b) * (1 - smoother(t, c, d))


def fbm1(t, seed=0, octaves=3, gain=0.5):
    """Band-limited 1-D value noise, C1 continuous, range about -1..1."""
    t = np.asarray(t, float)
    out, amp, tot = np.zeros(t.shape), 1.0, 0.0
    rng = np.random.default_rng(seed)
    for o in range(octaves):
        tab = rng.uniform(-1, 1, 4096)
        x = t * 2 ** o + rng.uniform(0, 1000)
        i = np.floor(x).astype(int)
        u = x - i
        u = u * u * (3 - 2 * u)
        out += amp * (tab[i % 4096] * (1 - u) + tab[(i + 1) % 4096] * u)
        tot += amp
        amp *= gain
    return out / tot


def spring(target, dt, freq, damp=0.9):
    """Critically-ish damped second-order follower: gives rigs inertia and settling."""
    target = np.asarray(target, float)
    w = 2 * np.pi * freq
    y, v = target[0].copy() if target.ndim > 1 else float(target[0]), 0.0
    out = np.empty_like(target)
    n = 8
    h = dt / n
    for i, g in enumerate(target):
        for _ in range(n):
            a = w * w * (g - y) - 2 * damp * w * v
            v = v + a * h
            y = y + v * h
        out[i] = y
    return out
