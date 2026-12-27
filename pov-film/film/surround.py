"""Sound in three dimensions, written from first principles so that nothing licensed is needed.

Every positioned sound is rendered twice from the same geometry:
  * binaural, for headphones: a spherical head (interaural delay after Woodworth, head shadow after Brown and Duda)
    plus Blauert's directional bands, which are what tells an ear front from back and above from level;
  * 5.1, for loudspeakers: constant-power panning between neighbouring speakers of the ITU layout.
The listener's head is the camera: when she turns, the world turns around her ears.
"""
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
import numpy as np
from . import config as C
from .timeline import TC

SR = 48000
HEAD, SOUND = 0.0875, 343.0                       # head radius (m), speed of sound (m/s)
SPK = np.radians([-30, 30, 0, -110, 110])         # L R C Ls Rs, positive to the right
SIX = (0, 1, 2, 4, 5)                             # their places in a FL FR FC LFE SL SR file


def fast_len(n):
    """Smallest 2^a 3^b >= n: keeps the transforms short."""
    best = 2 ** int(np.ceil(np.log2(n)))
    k = 3
    while k < best:
        best = min(best, k * 2 ** max(0, int(np.ceil(np.log2(n / k)))))
        k *= 3
    return best


def bands(x, curves):
    """Several zero-phase filters of one signal with a single forward transform."""
    n = x.shape[-1]
    m = fast_len(n + 2048)
    X = np.fft.rfft(x, m)
    f = np.fft.rfftfreq(m, 1 / SR)
    return [np.fft.irfft(X * c(f), m)[..., :n] for c in curves]


low = lambda fc, s=1: (lambda f: 1 / np.sqrt(1 + (f / fc) ** (2 * s)))
bell = lambda fc, w: (lambda f: np.exp(-0.5 * (np.log2(np.maximum(f, 1) / fc) / w) ** 2))
_f0 = SOUND / (2 * np.pi * HEAD)                  # corner of the head's shadow, about 620 Hz
shadow_lp = lambda f: 1 / (1 + 1j * f / (2 * _f0))
shadow_hp = lambda f: (1j * f / (2 * _f0)) / (1 + 1j * f / (2 * _f0))
wrap = lambda a: (a + np.pi) % (2 * np.pi) - np.pi


def pan5(az):
    """Constant-power gains of the five main speakers for azimuth(s) az."""
    az = np.atleast_1d(az)
    order = np.argsort(SPK)
    s = SPK[order]
    g = np.zeros((5, len(az)))
    for i in range(5):
        a, b = s[i], s[(i + 1) % 5]
        span = (b - a) % (2 * np.pi)
        u = ((az - a) % (2 * np.pi)) / span
        m = u < 1
        g[order[i], m] = np.cos(u[m] * np.pi / 2)
        g[order[(i + 1) % 5], m] = np.sin(u[m] * np.pi / 2)
    return g


class Mix:
    """Four buses in two formats. `world`, `body` and `music` get out of the way of `front` (heart, impacts)."""
    QUAD = np.radians([-45, 45, -135, 135])        # where the reverberation comes back from

    def __init__(self, cam):
        self.n = int(round(C.DURATION * SR))
        self.t = C.START + np.arange(self.n) / SR                 # story seconds
        self.w = TC.local("audio", self.t)
        self.r = np.clip(TC.rate("audio", self.t), 0, 1)
        ft = C.START + np.arange(C.FRAMES) / C.FPS
        self.cam = np.column_stack([np.interp(self.t, ft, cam["pos"][:, i]) for i in range(3)])
        self.yaw = np.interp(self.t, ft, np.unwrap(cam["yaw"]))
        self.bus = {k: np.zeros((2, self.n)) for k in ("world", "body", "front", "music")}
        self.sur = {k: np.zeros((6, self.n), np.float32) for k in self.bus}
        self.air, self.hall = np.zeros((4, self.n), np.float32), np.zeros((4, self.n), np.float32)      # outdoor slap; long unreal space
        self.key = np.zeros(self.n)                # what the other buses duck under
        self.pool, self.lock, self.jobs = ThreadPoolExecutor(4), Lock(), []

    def flush(self):
        """Wait until every positioned sound has reached its bus."""
        for j in self.jobs:
            j.result()
        self.jobs.clear()

    def warp(self, stem):
        """Read a world-time stem at the controller's rate; muffle it as it slows."""
        if stem.ndim == 2:
            return np.array([self.warp(s) for s in stem])
        x = np.interp((self.w - C.START) * SR, np.arange(len(stem)), stem, right=0.0)
        dull, = bands(x, [low(520)])
        k = self.r ** 0.5
        return (x * k + dull * (1 - k)) * np.clip(self.r * 5.0, 0, 1) ** 0.6

    # ------------------------------------------------------------- positioned sound
    def place(self, x, pos, bus="world", ref=2.5, air=0.12, hall=0.0, dull=0.010, roll=1.0, lfe=0.0):
        """A mono sound at a point (or a path, one row per sample) of the world."""
        x = np.asarray(x, float)[: self.n]
        on = np.flatnonzero(np.abs(x) > 1e-7)
        if not len(on):
            return
        a, b = max(0, on[0] - 64), min(self.n, on[-1] + 2048)
        P = np.asarray(pos, float)
        d = (P[a:b] if P.ndim == 2 else P[None, :]) - self.cam[a:b]
        dist = np.sqrt((d ** 2).sum(1)) + 0.05
        az = np.arctan2(d[:, 0], d[:, 1]) - self.yaw[a:b]
        el = np.arcsin(np.clip(d[:, 2] / dist, -1, 1))
        far = np.exp(-dist * dull)
        y = np.pad(x[a:b], (0, max(0, b - a - len(x[a:b]))))
        self.render(y * (ref / np.maximum(dist, ref)) ** roll, a, az, el, bus, air, hall, far, np.clip((dist - 0.3) / 1.2, 0.35, 1), lfe)

    def around(self, x, az, el=0.0, bus="world", air=0.0, hall=0.0, lfe=0.0, turns=True):
        """A sound from a direction, far away. az in degrees, world-fixed (0 = up the road, 90 = up the line) or,
        with turns=False, fixed to her head; it may be an array to make a sound travel."""
        x = np.asarray(x, float)[: self.n]
        on = np.flatnonzero(np.abs(x) > 1e-7)
        if not len(on):
            return
        a, b = max(0, on[0] - 64), min(self.n, on[-1] + 2048)
        az, el = np.radians(np.broadcast_to(az, self.n)[a:b]), np.radians(np.broadcast_to(el, self.n)[a:b])
        if turns:
            az = az - self.yaw[a:b]
        y = np.pad(x[a:b], (0, max(0, b - a - len(x[a:b]))))
        self.render(y, a, az, el, bus, air, hall, 1.0, 1.0, lfe)

    def render(self, *a):
        self.jobs.append(self.pool.submit(self._render, *a))

    def _render(self, y, a, az, el, bus, air, hall, far, near, lfe):
        n = len(y)
        c, s = np.cos(az) * np.cos(el), np.sin(az) * np.cos(el)               # toward the nose, toward the right ear
        back, up = np.clip(-c, 0, 1), np.clip(np.sin(el), 0, 1)
        # directional bands: the ear flap brightens the front (4 kHz), hollows it from behind, lifts 8 kHz from above
        full, dullx, b1, b4, b8, b12 = bands(y, [lambda f: 1.0, low(1500), bell(1100, 0.55), bell(4000, 0.55), bell(8000, 0.35), lambda f: 1 - low(9000, 2)(f)])
        z = (full * far + dullx * (1 - far) + b1 * 0.35 * back * far + b4 * (0.25 * np.clip(c, 0, 1) - 0.50 * back) * far
             + b8 * (0.80 * up - 0.25 * back) * far - b12 * 0.55 * back * far)
        lo, hi = bands(z, [shadow_lp, shadow_hp])
        out = np.empty((2, n))
        i = np.arange(n)
        for ear, sg in ((0, -1), (1, 1)):
            q = np.clip(sg * s, -1, 1)
            inc = np.arccos(q)                                                 # angle between the sound and this ear's axis
            alpha = 1.05 + 0.95 * np.cos(np.clip(inc / np.radians(150), 0, 1) * np.pi)
            delay = HEAD / SOUND * np.where(inc < np.pi / 2, 1 - np.cos(inc), 1 + inc - np.pi / 2) * SR
            g = 1 - 0.16 * near * np.clip(-q, 0, 1)
            out[ear] = np.interp(i - delay, i, lo * g + hi * alpha * g, left=0.0)
        G = pan5(az)
        spread = 0.25 * up                                                     # overhead: into all speakers
        six = [(ch, (z * np.sqrt(np.clip(G[k] ** 2 * (1 - np.minimum(up, 0.9)) + spread, 0, 1))).astype(np.float32))
               for k, ch in enumerate(SIX) if G[k].max() > 0 or np.max(up) > 0]
        if lfe:
            six.append((3, (lfe * bands(y, [low(85, 3)])[0]).astype(np.float32)))
        rooms = [(send, k, (amt * z * (0.62 + 0.38 * np.cos(az - qa))).astype(np.float32))
                 for send, amt in ((self.air, air), (self.hall, hall)) if amt for k, qa in enumerate(self.QUAD)]
        with self.lock:
            self.bus[bus][:, a:a + n] += out * 0.80
            for ch, q in six:
                self.sur[bus][ch, a:a + n] += q
            for send, k, q in rooms:
                send[k, a:a + n] += q

    # ------------------------------------------------------------- unpositioned sound (inside her head, score)
    def bed(self, x, bus="world", air=0.0, hall=0.0, wide=0.35, lfe=0.0):
        S = x if x.ndim == 2 else np.array([x, x])
        self.bus[bus] += S
        k = int(0.011 * SR)
        s6 = self.sur[bus]
        s6[0:2] += S.astype(np.float32)
        if wide:
            s6[4:6, k:] += (wide * S[:, :-k]).astype(np.float32)               # the rear pair a breath later
        if lfe:
            s6[3] += (lfe * bands(S.mean(0), [low(85, 3)])[0]).astype(np.float32)
        for send, amt in ((self.air, air), (self.hall, hall)):
            if amt:
                send[0] += (amt * S[0]).astype(np.float32); send[2] += (amt * 0.8 * S[0]).astype(np.float32)
                send[1] += (amt * S[1]).astype(np.float32); send[3] += (amt * 0.8 * S[1]).astype(np.float32)

    def at(self, x, sec, bus="front", air=0.0, hall=0.0, g=1.0, wide=0.35, lfe=0.0):
        """Place a finished cue at a story second."""
        b = np.zeros((2, self.n))
        i = int(round((sec - C.START) * SR))
        X = x if x.ndim == 2 else np.array([x, x])
        if i < 0:
            X, i = X[:, -i:], 0
        k = min(X.shape[1], self.n - i)
        if k > 0:
            b[:, i:i + k] = g * X[:, :k]
        self.bed(b, bus, air, hall, wide, lfe)

    def duck(self, sec, depth, attack=0.012, hold=0.05, release=0.25):
        u = self.t - sec
        e = np.where(u < 0, np.exp(np.minimum(u, 0) / attack), np.exp(-np.maximum(u - hold, 0) / release))
        self.key = np.maximum(self.key, depth * e)

    def rooms(self, rng, void):
        """Return both reverberations as (binaural, 5.1): four independent tails, one from each corner."""
        ear, six = np.zeros((2, self.n)), np.zeros((6, self.n), np.float32)
        i = np.arange(self.n)
        for src, secs, lo_, hi_, pre, lvl in ((self.air, 1.1, 180, 5200, 0.012, 0.44), (self.hall, 4.2, 90, 4200, 0.03, 0.58)):
            for k, qa in enumerate(self.QUAD):
                m = int(secs * SR)
                ir = rng.standard_normal(m) * np.exp(-6.9 * np.arange(m) / SR / secs)
                M = fast_len(self.n + m + 4096)
                f = np.fft.rfftfreq(M, 1 / SR)
                H = np.fft.rfft(ir, M) * low(hi_, 2)(f) / np.sqrt(1 + (lo_ / np.maximum(f, 1e-3)) ** 4)
                H /= np.sqrt(np.mean(np.abs(H) ** 2))
                y = np.fft.irfft(np.fft.rfft(src[k].astype(float), M) * H * np.exp(-2j * np.pi * f * pre * (1 + 0.23 * k)), M)[: self.n] * lvl * void
                lo2, hi2 = bands(y, [shadow_lp, shadow_hp])
                for e, sg in ((0, -1), (1, 1)):
                    inc = np.arccos(sg * np.sin(qa))
                    al = 1.05 + 0.95 * np.cos(min(1, inc / np.radians(150)) * np.pi)
                    dl = int(HEAD / SOUND * ((1 - np.cos(inc)) if inc < np.pi / 2 else (1 + inc - np.pi / 2)) * SR)
                    v = lo2 + hi2 * al * (0.8 if abs(qa) > np.pi / 2 else 1.0)
                    ear[e, dl:] += v[: self.n - dl]
                six[(0, 1, 4, 5)[k]] += y.astype(np.float32)
        return ear, six
