"""Single source of truth for timing. Camera shake AND footstep audio both read STEPS."""
import numpy as np
FPS, DUR = 30, 12.0
N = int(FPS * DUR)
# (time of heel strike, loudness, foot) - hand-uneven cadence; slows down, then one startled step back
_t = [0.30, 0.84, 1.44, 1.97, 2.58, 3.10, 3.72, 4.23, 4.86, 5.38, 6.01, 6.57, 7.23, 7.92, 8.44]
_a = [.80, 1.05, .70, .98, .84, 1.1, .66, .92, .82, 1.0, .72, .95, .74, .58, .36]
STEPS = [(t, a, i % 2) for i, (t, a) in enumerate(zip(_t, _a))] + [(10.92, .75, 0), (11.30, .5, 1)]
WALL_BUMP = 8.40          # robot reaches the drain channel and stops
T = np.linspace(-0.5, DUR + 0.5, 13001)

def smooth(t, a, b):
    x = np.clip((np.asarray(t, float) - a) / (b - a), 0, 1)
    return x * x * x * (x * (6 * x - 15) + 10)

def wander(t, seed, f0, f1, n=14):
    r = np.random.default_rng(seed); t = np.asarray(t, float)
    f = np.exp(r.uniform(np.log(f0), np.log(f1), n)); p = r.uniform(0, 6.283, n); a = (f0 / f) ** .7
    return sum(ai * np.sin(6.283 * fi * t + pi) for ai, fi, pi in zip(a, f, p)) / np.sqrt((a**2).sum() / 2)

_v = 1.09 * (1 - smooth(T, 7.0, 8.75))
_ph = np.interp(T, [s[0] for s in STEPS[:15]], np.arange(15), left=None, right=14)
_ph = np.where(T < .30, (T - .30) / .56, _ph)
_v = _v * (1 + .13 * np.cos(2 * np.pi * (_ph - .35)))       # push-off / braking inside each step
_y = np.cumsum(_v) * (T[1] - T[0]); _y -= np.interp(0, T, _y)
_y -= .24 * smooth(T, 10.62, 11.25)

def impulse(t, seed, freq, damp):
    """Damped ring started by every heel strike."""
    out = np.zeros_like(np.asarray(t, float)); r = np.random.default_rng(seed)
    for (ts, a, foot) in STEPS:
        d = np.asarray(t, float) - ts - .012
        g = np.where(d > 0, (1 - np.exp(-np.maximum(d, 0) * 45)) * np.exp(-np.maximum(d, 0) * damp) * np.sin(6.283 * freq * np.maximum(d, 0)), 0)
        out = out + a * r.uniform(.75, 1.25) * g
    return out

def camera(t):
    t = np.asarray(t, float); ph = np.interp(t, T, _ph); y = np.interp(t, T, _y)
    walk = (1 - smooth(t, 7.3, 8.7)); D = np.pi / 180
    lat = np.sin(np.pi * (ph + .1))
    x = .90 + .030 * lat * walk + .035 * wander(t, 1, .08, .35) - .05 * smooth(t, 8, 10)
    z = 1.47 - .017 * np.cos(2 * np.pi * (ph - .08)) * walk - .006 * impulse(t, 2, 6.5, 11) + .006 * wander(t, 3, .2, .9)
    z = z - .05 * smooth(t, 9, 10.4)
    pitch = -(6.0 + 2 * smooth(t, 4.6, 6) + 5 * smooth(t, 6.2, 8.4) + 13 * smooth(t, 8.9, 10.7))
    pitch = pitch + .85 * impulse(t, 4, 5.2, 8) * -1 + .28 * np.cos(2 * np.pi * (ph + .1)) * walk + .42 * wander(t, 5, .25, 1.6) + .05 * wander(t, 6, 4, 10)
    yaw = -7.5 * smooth(t, 1.1, 2.3) + 10.5 * smooth(t, 3.4, 5.4) - 2.0 * smooth(t, 6.6, 8.6) - 2.6 * smooth(t, 8.6, 10)
    yaw = yaw + .62 * lat * walk + .50 * impulse(t, 7, 4.3, 7) + .55 * wander(t, 8, .2, 1.3) + .05 * wander(t, 9, 4, 10)
    roll = .8 + .62 * np.sin(np.pi * (ph + .3)) * walk + .55 * impulse(t, 10, 4.7, 7) + .45 * wander(t, 11, .15, .8)
    # startled flinch, a beat before the step back
    fl = np.where(t > 10.55, np.exp(-np.maximum(t - 10.55, 0) * 5) * np.sin(np.maximum(t - 10.55, 0) * 13), 0)
    return x, y, z, (pitch + 1.6 * fl) * D, (yaw + .8 * fl) * D, (roll + .7 * fl) * D

def robot(t):
    """x, y, heading (rad, 0 = +x across the corridor), pitch, distance driven"""
    t = np.asarray(t, float)
    x = -.62 + 1.80 * np.clip((t - 4.45) / 3.95, 0, 1) + 0
    x = x - .05 * smooth(t, WALL_BUMP + .12, WALL_BUMP + .5)          # backs off
    h = -np.pi / 2 * 1.06 * smooth(t, WALL_BUMP + .55, WALL_BUMP + 1.35)
    d = .55 * np.maximum(t - (WALL_BUMP + 1.5), 0)
    y = 11.66 + .012 * np.sin(t * 2.1) + d * np.sin(h); x = x + d * np.cos(h)
    sill = -.035 * np.exp(-((x + .20) / .05) ** 2) + .05 * np.exp(-((x - .06) / .05) ** 2)
    return x, y, h, np.where(t < 8, sill, 0)
