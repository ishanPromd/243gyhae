"""Single source of truth for "3 a.m." - camera, robot, lamps, figure, door, voices and mix all read this file."""
import numpy as np
FPS = 30
# ---- voices: key -> (file, speaker, start, length, caption) ----
LINES = [
    ('m1', 'man', .55, 3.14, "It's 3 a.m., and my vacuum|just left my apartment."),
    ('g1', 'gal', 3.90, 1.47, "What do you mean, left?"),
    ('m2', 'man', 5.60, 1.47, "The door's open.|I locked it."),
    ('g2', 'gal', 7.40, 1.60, "Then who opened it?"),
    ('v1', 'vac', 9.30, 1.50, "Obstacle detected."),
    ('m3', 'man', 11.00, .90, "There's nothing there."),
    ('v2', 'vac', 13.95, 1.57, "Please move your feet."),
    ('m4', 'man', 18.35, 1.70, "Okay... okay, she's gone."),
    ('g3', 'gal', 20.70, 1.95, "Babe? I'm on your|door camera."),
    ('g4', 'gal', 23.10, 1.02, "Don't turn around."),
    ('v1b', 'vac', 26.00, 1.50, "Obstacle detected."),
    ('v3', 'vac', 27.95, 1.98, "Cleaning complete.|Returning home."),
]
HOOK = (0., 3.78, "It's 3 a.m. My vacuum|just left my apartment.")      # readable from the first frame; stands in for the first caption
AT = {k: t for k, _, t, _, _ in LINES}
BUMP = AT['v1'] - .75                    # robot meets something that is not there
OUT_A = (AT['m3'] + 1.45, AT['m3'] + 1.95)      # all tubes drop; when they return she is standing at the robot
SEEN = OUT_A[1]
OUT_B = (AT['m4'] - 1.65, AT['m4'] - .75)       # longer dark, dead silence; when they return she is not there
DYING = [(4, AT['g4'] + 1.25), (3, AT['g4'] + 1.45), (2, AT['g4'] + 1.85), (1, AT['g4'] + 2.25)]      # tubes go out one by one towards the camera
SHUT = (AT['g4'] + 1.75, AT['g4'] + 2.80)       # the door swings to and takes the last light with it
CUT = AT['v1b'] + 1.42                          # picture is black from here on
DUR = AT['v3'] + 2.45; N = int(CUT * FPS); NT = int(round(DUR * FPS))
STEPS = [(t, a, i % 2) for i, (t, a) in enumerate(zip([.42, 1.20, 2.02, 2.78, 3.66, 4.52, 5.50, 6.34, 7.30, 8.12], [.80, .95, .72, .90, .70, .86, .62, .74, .55, .42]))] + [(SEEN + .52, .8, 0), (SEEN + .86, .5, 1)]
NW = 10
T = np.linspace(-0.5, DUR + 0.5, 20001)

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

LOOK = AT['g3'] + 1.55                    # "...door camera": the phone whips round to it
BACK = AT['g4'] + 1.22                    # lights start to die: back to the corridor
Y0, WALK = 6.05, .505
_v = WALK * (1 - smooth(T, 6.6, 9.0))
_ph = np.interp(T, [s[0] for s in STEPS[:NW]], np.arange(NW), right=NW - 1)
_ph = np.where(T < STEPS[0][0], (T - STEPS[0][0]) / .8, _ph)
_v = _v * (1 + .30 * np.cos(2 * np.pi * (_ph - .35)))       # creeping: every step is a small push and a stop
_y = np.cumsum(_v) * (T[1] - T[0]); _y += Y0 - np.interp(0, T, _y)
_y -= .26 * smooth(T, SEEN + .22, SEEN + .85)

def impulse(t, seed, freq, damp):
    """Damped ring started by every heel strike."""
    out = np.zeros_like(np.asarray(t, float)); r = np.random.default_rng(seed)
    for (ts, a, foot) in STEPS:
        d = np.asarray(t, float) - ts - .012
        g = np.where(d > 0, (1 - np.exp(-np.maximum(d, 0) * 45)) * np.exp(-np.maximum(d, 0) * damp) * np.sin(6.283 * freq * np.maximum(d, 0)), 0)
        out = out + a * r.uniform(.75, 1.25) * g
    return out

def camera(t):
    t = np.asarray(t, float); ph = np.interp(t, T, _ph); y = np.interp(t, T, _y); D = np.pi / 180
    walk = 1 - smooth(t, 6.8, 8.6); lat = np.sin(np.pi * (ph + .1)); breath = np.sin(6.283 * (.31 * t + .02 * np.sin(t)))
    x = .94 + .028 * lat * walk + .030 * wander(t, 1, .08, .35) - .10 * smooth(t, 7.5, 10)
    z = 1.46 - .014 * np.cos(2 * np.pi * (ph - .08)) * walk - .005 * impulse(t, 2, 6.5, 11) + .005 * wander(t, 3, .2, .9) + .0035 * breath
    bk = AT['m4'] - .2                                                   # the robot comes back: the phone follows it down, then loses it
    pitch = -(8.0 + 2.6 * settle(t, .9, .7) + 1.5 * settle(t, BUMP + .2, 1.) - 4.6 * settle(t, SEEN + .10, 1.5) + 2.0 * settle(t, AT['v2'] + .4, 1.0) + 6 * settle(t, bk + .2, .8) + 6 * smooth(t, bk + .8, bk + 3.0) + 13 * smooth(t, bk + 2.4, bk + 4.1) - 27.5 * settle(t, LOOK, .80, .70) + 5.0 * settle(t, BACK, .9))
    pitch = pitch - .75 * impulse(t, 4, 5.2, 8) + .24 * np.cos(2 * np.pi * (ph + .1)) * walk + .50 * wander(t, 5, .25, 2.0) + .07 * wander(t, 6, 5, 11) + .16 * breath
    yaw = -.6 - 2.0 * smooth(t, .8, 2.4) + 7.5 * settle(t, AT['m2'] - .15, .8, .7) - 5.6 * settle(t, AT['g2'] + .75, .8) - 2.0 * settle(t, SEEN + .06, 1.4) + 1.2 * settle(t, OUT_B[1] + .3, .9) - 4.0 * smooth(t, bk + 1.8, bk + 4.0) + 29.5 * settle(t, LOOK, .80, .72) + 1.2 * settle(t, AT['g4'] + .3, 1.6) - 28.0 * settle(t, BACK, .80, .74)
    yaw = yaw + .55 * lat * walk + .45 * impulse(t, 7, 4.3, 7) + .60 * wander(t, 8, .2, 1.8) + .07 * wander(t, 9, 5, 11)
    roll = .8 + .55 * np.sin(np.pi * (ph + .3)) * walk + .5 * impulse(t, 10, 4.7, 7) + .55 * wander(t, 11, .15, 1.3)
    sh = smooth(t, SEEN, SEEN + .5) * (1 - .55 * smooth(t, AT['m4'], AT['m4'] + 1.5)) + .7 * smooth(t, AT['g4'], AT['g4'] + .8)      # the hand trembles
    pitch = pitch + sh * .17 * wander(t, 20, 5, 9); yaw = yaw + sh * .15 * wander(t, 21, 5, 9)
    d = np.maximum(t - SEEN - .10, 0); fl = np.where(t > SEEN + .10, np.exp(-d * 5) * np.sin(d * 13), 0)
    return x, y, z, (pitch + 1.9 * fl) * D, (yaw + .9 * fl) * D, (roll + .8 * fl) * D

# ---- robot: waypoints (x, y) with arrival times; heading follows the path ----
RB_Y = 13.72
def _poly(pts, tt, t):
    """Smooth path through waypoints, softened corners."""
    s = 0; q = np.linspace(-.28, .28, 15); w = np.hanning(17)[1:-1]; w /= w.sum(); pts = np.array(pts, float)
    return [sum(wi * np.interp(t + qi, tt, pts[:, k]) for qi, wi in zip(q, w)) for k in (0, 1)]
_P1 = [(-.55, 11.66), (-.02, 11.60), (.62, 11.40), (1.05, 11.42), (1.12, 11.95), (1.12, RB_Y)]
_T1 = [-1.2, .10, 1.95, 3.1, 4.4, BUMP]
TURN = AT['v2'] + 1.75                         # it has asked politely; now it leaves
_P2 = [(1.10, RB_Y - .20), (1.15, 12.9), (1.24, 11.6), (1.30, 10.3), (1.30, 9.0), (1.22, 7.9)]
_T2 = [TURN + 1.15, TURN + 2.5, AT['m4'] + 1.2, AT['g3'] + .75, AT['g4'] - .25, AT['g4'] + 1.9]
def robot(t):
    """x, y, heading (0 = +x across the corridor), pitch"""
    t = np.asarray(t, float); e = .02
    x1, y1 = _poly(_P1, _T1, t); x1b, y1b = _poly(_P1, _T1, t + e); h1 = np.arctan2(y1b - y1, x1b - x1 + 1e-5 * (t < 0))
    h1 = h1 + .10 * np.sin(t * 14) * np.exp(-((t - .25) / .25) ** 2)
    # nudges against nothing: forward, back, forward, back
    g = t - BUMP; nud = -.10 * smooth(g, .02, .30) + .10 * smooth(g, .62, .95) - .11 * smooth(g, 1.0, 1.35) + .06 * smooth(g, 3.0, 3.6)
    y1 = np.where(t > BUMP - .3, y1 + nud, y1); h1 = np.where(t > BUMP - .30, np.pi / 2 + .10 * np.sin(g * 5) * np.exp(-((g - 1.6) / .5) ** 2), h1)
    y1 = y1 - .15 * smooth(t, TURN, TURN + .55)
    x2, y2 = _poly(_P2, _T2, t); x2b, y2b = _poly(_P2, _T2, t + e); h2 = np.where(t > _T2[-1] - .3, -np.pi / 2, np.arctan2(y2b - y2, x2b - x2 + 1e-6))
    k = smooth(t, TURN + .45, TURN + 1.25); a0, a1 = np.pi / 2, np.where(t < TURN + 1.6, -np.pi / 2 + .09, h2)      # turns clockwise on the spot
    m = smooth(t, TURN + .55, TURN + 1.3); x = np.where(t < TURN, x1, x1 * (1 - m) + x2 * m); y = np.where(t < TURN, y1, y1 * (1 - m) + y2 * m); h = np.where(t < TURN + .4, h1, a0 + (a1 - a0) * k)
    sill = -.035 * np.exp(-((x + .20) / .05) ** 2) + .05 * np.exp(-((x - .06) / .05) ** 2)
    return x, y, h, np.where(t < 3, sill, 0) + .004 * np.sin(t * 31)
def robot_led(t):
    """status light: 0 white, 1 red (blocked)"""
    r = BUMP < t < TURN + .5 or t > AT['v1b'] - .5
    return (1., .28 + .72 * float(np.clip(.5 + 1.6 * np.sin(t * 6.283 * 1.15), 0, 1))) if r else (0., 1.)

# ---- lights, door and the figure ----
LAMP_Y = {u: u * 6.4 + 3.4 for u in range(-1, 5)}
BLACKOUTS = [OUT_A, OUT_B]
def _strike(d): return float(np.interp(d, [0, .02, .05, .07, .13, .16, .19, .22, .5], [0, .75, .5, .08, .05, .9, .6, .85, 1.]))
def lamp(t, u):
    """0..1 brightness of tube u at time t"""
    if t < SEEN - .1: lv = {-1: 1., 0: 1., 1: 1., 2: .20, 3: .75, 4: .8}[u]
    elif t < OUT_B[1] - .1: lv = {-1: 0., 0: .10, 1: .035, 2: .95, 3: .5, 4: .8}[u]          # only the tube behind her comes back
    else: lv = {-1: .5, 0: .55, 1: .80, 2: .75, 3: .8, 4: .8}[u]
    r = np.random.default_rng(int(t * 15) * 7 + u + 77)
    if u == 2 and t < SEEN: lv *= r.choice([.05, .2, .8, 1.5]) if np.sin(t * 2.1) + np.sin(t * 5.3 + 1) > .4 else .9 + .1 * r.random()
    if u == 1 and OUT_A[0] - 1.1 < t < OUT_A[0]: lv *= r.choice([.35, .75, 1., 1.])          # warning
    if u == 2 and SEEN < t < OUT_B[0]: lv *= .94 + .06 * np.sin(t * 47) if (t - SEEN) % 1.9 < 1.72 else r.choice([.35, .7, 1.])
    for a, b in BLACKOUTS:
        if a <= t < b: return .0 if t > a + .035 else lv * .35
        if b <= t < b + .5: lv *= _strike(t - b)
    for k, td in DYING:
        if u == k and t > td: lv *= 0. if t > td + .16 else r.choice([.1, .9])
        if u < 1 and t > DYING[-1][1]: lv = 0.
    return float(lv)
def door(t):
    """door angle in degrees (68 = as found open); swings to at the end, slowing on the closer, then shuts"""
    a, b = SHUT; x = np.clip((np.asarray(t, float) - a) / (b - a), 0, 1); return 68. * (1 - x ** 1.7)
def figure(t):
    """x, y, turn, head tilt, visible. She breathes and sways, and tilts her head when asked to move."""
    v = OUT_A[0] + .1 < t < OUT_B[0] + .35; s = t - SEEN
    sway = .030 * np.sin(s * 1.15) + .012 * np.sin(s * 2.7 + 1); return 1.13 + .5 * sway, 14.22, sway + .06, .05 + .34 * float(smooth(t, AT['v2'] + .9, AT['v2'] + 2.6)), v
def torch(t): return 0.
