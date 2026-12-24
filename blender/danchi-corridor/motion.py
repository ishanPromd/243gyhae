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

def settle(t, t0, f=1.05, z=.52):
    """A hand moving to a new aim: starts late, overshoots, corrects."""
    d = np.maximum(np.asarray(t, float) - t0, 0); w = 6.283 * f; wd = w * np.sqrt(1 - z * z)
    return 1 - np.exp(-z * w * d) * (np.cos(wd * d) + z * w / wd * np.sin(wd * d))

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
    pitch = -(6.0 + 2 * smooth(t, 4.6, 6) + 3 * smooth(t, 5.9, 7.3) + 5.5 * settle(t, 7.55, .9) + 4 * settle(t, 9.00, 1.2) - 9.0 * settle(t, 9.98, 1.35) + 1.6 * settle(t, 11.0, 1.1))
    pitch = pitch + .85 * impulse(t, 4, 5.2, 8) * -1 + .28 * np.cos(2 * np.pi * (ph + .1)) * walk + .55 * wander(t, 5, .25, 2.2) + .075 * wander(t, 6, 5, 11)
    yaw = -7.5 * smooth(t, 1.1, 2.3) + 10.5 * smooth(t, 3.4, 5.4) - 3.2 * settle(t, 7.2, .8) - 2.4 * settle(t, 9.3, 1.1) + .8 * settle(t, 10.0, 1.2)
    yaw = yaw + .62 * lat * walk + .50 * impulse(t, 7, 4.3, 7) + .72 * wander(t, 8, .2, 1.9) + .075 * wander(t, 9, 5, 11)
    roll = .8 + .62 * np.sin(np.pi * (ph + .3)) * walk + .55 * impulse(t, 10, 4.7, 7) + .6 * wander(t, 11, .15, 1.3)
    # startled flinch, a beat before the step back
    sh = smooth(t, 10.0, 10.5); pitch = pitch + sh * .16 * wander(t, 20, 5, 9); yaw = yaw + sh * .14 * wander(t, 21, 5, 9)      # the hand starts to tremble
    fl = np.where(t > 10.55, np.exp(-np.maximum(t - 10.55, 0) * 5) * np.sin(np.maximum(t - 10.55, 0) * 13), 0)
    return x, y, z, (pitch + 1.6 * fl) * D, (yaw + .8 * fl) * D, (roll + .7 * fl) * D

def robot(t):
    """x, y, heading (rad, 0 = +x across the corridor), pitch, distance driven"""
    t = np.asarray(t, float)
    # noses out, catches on the door sill, shoves over it, wanders across
    k = np.array([[4.0, -.60], [5.15, -.215], [5.35, -.20], [5.50, -.225], [5.72, -.205], [5.95, -.235], [6.25, -.13], [7.10, .22], [7.35, .27], [WALL_BUMP, 1.18]])
    x = np.interp(t, k[:, 0], k[:, 1]); x = sum(np.interp(t + q, k[:, 0], k[:, 1]) for q in np.linspace(-.05, .05, 9)) / 9
    x = x - .05 * smooth(t, WALL_BUMP + .12, WALL_BUMP + .42)
    h = .10 * np.sin((np.clip(t, 5.1, 6.3) - 5.1) * 9) * np.exp(-((t - 5.7) / .45) ** 2) + .07 * np.clip((t - 7.1) * 4, 0, 1) - .07 * smooth(t, WALL_BUMP - .5, WALL_BUMP)
    g = t - WALL_BUMP; h = h - np.pi / 2 * (.42 * smooth(g, .5, .85) + .72 * smooth(g, 1.02, 1.5) - .10 * smooth(g, 1.9, 2.15) + .07 * smooth(g, 2.6, 2.8))
    d = .47 * np.maximum(g - 1.55, 0); y = 11.62 + .07 * smooth(t, 7.1, WALL_BUMP) + .006 * np.sin(t * 5.1); y = y - d; x = x - .10 * np.sin(np.minimum(d, 1.2) * 1.5)
    sill = -.035 * np.exp(-((x + .20) / .05) ** 2) + .05 * np.exp(-((x - .06) / .05) ** 2)
    return x, y, h, np.where(t < 8, sill, 0) + .004 * np.sin(t * 31) * (t > 5)

# ---- lights and the figure -------------------------------------------------------------
LAMP_Y = {u: u * 6.4 + 3.4 for u in range(-1, 5)}
BLACKOUTS = [(6.92, 7.06), (9.62, 9.94), (11.36, 11.52)]        # every corridor tube drops out; the figure has moved when they return
def _strike(d):
    """Old tube re-striking after a cut: two false starts, then up to level."""
    return float(np.interp(d, [0, .02, .05, .07, .13, .16, .19, .22, .5], [0, .75, .5, .08, .05, .9, .6, .85, 1.]))
def lamp(t, u):
    """0..1 brightness of tube u at time t"""
    lv = {-1: 1., 0: 1., 1: .92, 2: 0., 3: .85, 4: .8}[u]
    if u == 3:                                                      # the bad one: irregular sputter all along
        r = np.random.default_rng(int(t * 15) + 77); bad = np.sin(t * 2.1) + np.sin(t * 5.3 + 1) > .55
        lv *= r.choice([.12, .3, .7, 1.]) if bad else .93 + .07 * r.random()
    for a, b in BLACKOUTS:
        if a <= t < b: return .0 if t > a + .035 else lv * .35
        if b <= t < b + .5: lv *= _strike(t - b)
    if t > 9.94 and u == 1: lv *= .55 + .06 * np.sin(t * 41)          # never fully recovers
    if t > 11.52 and u == 1: lv *= 1.25 if int(t * 30) % 5 else .45
    return float(lv)
def figure(t):
    """x, y, facing sway (rad), head tilt - only ever moves while the lights are out"""
    k = 0 if t < 6.98 else 1 if t < 9.78 else 2 if t < 11.44 else 3
    x, y = [(1.16, 25.2), (1.10, 19.6), (1.12, 15.4), (1.06, 13.35)][k]
    return x, y, .025 * np.sin(t * .9), (.03, .05, .09, .13)[k]

TORCH_ON = 10.50
def torch(t):
    """phone flashlight: thumbed on after the scare, browns out with the last blackout"""
    if t < TORCH_ON: return 0.
    for a, b in BLACKOUTS:
        if a <= t < b: return 0. if t > a + .03 else .4
        if b <= t < b + .3: return float(np.interp(t - b, [0, .03, .06, .10, .3], [0, .9, .25, .8, 1.]))
    return 1.
