"""Single source of truth for "3 a.m." - camera, robot, lamps, figure, door, voices and mix all read this file."""
import numpy as np
FPS = 30
# ---- a phone call at 3 a.m.: key, speaker, start, length, caption ----
LINES = [
    ('m1', 'man', .35, 3.07, "Babe, wake up. My vacuum|just left my apartment."),
    ('g1', 'gal', 3.55, 1.96, "What? It's 3 a.m."),
    ('m2', 'man', 5.62, 2.11, "The door's wide open.|And I locked it."),
    ('g2', 'gal', 7.95, 1.61, "Then... who opened it?"),
    ('v1', 'vac', 9.60, 1.51, "Obstacle detected."),
    ('g3', 'gal', 11.15, 1.71, "Is that you breathing?"),
    ('m3', 'man', 12.84, 1.08, "That's not me."),
    ('m8', 'man', 15.62, 1.75, "Oh God... oh God."),
    ('g4', 'gal', 16.70, 2.62, "Baby? What's happening?|Talk to me."),
    ('v2', 'vac', 19.15, 1.59, "Please move your feet."),
    ('m7', 'man', 21.45, 1.47, "No. No, no, no."),
    ('m4', 'man', 23.80, 1.63, "She's... she's gone."),
    ('g5', 'gal', 25.35, 1.19, "Who's gone?"),
    ('g6', 'gal', 26.60, 1.95, "Wait... I'm on your|door camera."),
    ('g7', 'gal', 28.75, 2.23, "Oh my God.|Don't turn around."),
    ('v1b', 'vac', 31.70, 1.51, "Obstacle detected."),
    ('g8', 'gal', 33.45, 1.64, "Baby? ...Baby?"),
    ('v3', 'vac', 37.50, 2.01, "Cleaning complete.|Returning home."),
]
HOOK = (0., 3.50, "It's 3 a.m. My vacuum|just left my apartment.")      # readable from the first frame; stands in for the first caption
AT = {k: t for k, _, t, _, _ in LINES}; LEN = {k: d for k, _, _, d, _ in LINES}
BUMP = 8.55                              # robot meets something that is not there
OUT_A = (13.35, 13.95)                   # "That's not me." - all tubes drop; when they return she is standing at the robot
SEEN = OUT_A[1]
TURN = AT['v2'] + LEN['v2'] + .05        # it has asked politely; now it turns away
J1, J2 = (AT['v2'] + 1.80, AT['v2'] + 1.92), (AT['v2'] + 2.45, AT['v2'] + 2.55)      # two flickers: each time she is closer
OUT_B = (AT['v2'] + 3.40, AT['v2'] + 4.30)       # long dark: nothing but his heart; when they return she is not there
C5 = AT['m4'] + 1.95
LOOK = AT['g6'] + 1.30                   # "...door camera": the phone whips round to it
BACK = AT['g7'] + 1.30                   # lights start to die: back to the corridor
_d = AT['g7'] + 1.35
DYING = [(4, _d), (3, _d + .22), (2, _d + .62), (1, _d + 1.02)]      # tubes go out one by one towards the camera
SHUT = (_d + .55, _d + 1.60)             # the door swings to and takes the last light with it
ROUND = AT['v1b'] + .55                  # he cannot help it: he starts to turn round
CUT = AT['v1b'] + 1.45                   # picture is black from here on
HANG = AT['g8'] + LEN['g8'] + 1.25                   # the call drops
DUR = AT['v3'] + 2.35; N = int(CUT * FPS); NT = int(round(DUR * FPS))
STEPS = [(t, a, i % 2) for i, (t, a) in enumerate(zip([.42, 1.20, 2.02, 2.78, 3.66, 4.52, 5.50, 6.34, 7.30, 8.12], [.80, .95, .72, .90, .70, .86, .62, .74, .55, .42]))]
# the fright: flinch (.2 s), four stumbling steps back, his back hits the railing, then he freezes and shakes
FLINCH = SEEN + .20; RAIL = SEEN + 1.46
STUMBLE = [(SEEN + .50, 1.7, 1), (SEEN + .79, 2.1, 0), (SEEN + 1.05, 1.8, 1), (SEEN + 1.30, 1.4, 0)]
SHUFFLE = [(J1[1] + .34, 1.0, 1), (J2[1] + .28, 1.2, 0), (J2[1] + .52, .8, 1)]
CREEP = [(AT['m4'] + 1.55, .50, 0), (C5 + .65, .55, 1)]
STEPS += STUMBLE + SHUFFLE + CREEP
# how afraid he is, 0..1: music, haunting sounds, heart, hands and breath all follow this one curve
_F = [(0, .30), (1.5, .22), (3.6, .12), (5.4, .20), (6.0, .32), (8.4, .36), (BUMP, .46), (9.6, .52), (11.2, .60), (12.7, .74), (13.3, .92), (SEEN, 1.), (SEEN + 1.6, .96), (AT['g4'], .80), (AT['v2'], .74), (J1[0], .84), (J1[1] + .1, .94), (J2[1] + .1, 1.), (OUT_B[0], 1.), (OUT_B[1], .50), (AT['m4'] + 1.5, .36), (C5, .38), (AT['g6'], .46), (LOOK, .60), (AT['g7'], .74), (AT['g7'] + 1.0, .86), (SHUT[1], 1.), (CUT, 1.), (CUT + .1, .30), (DUR, .20)]
def fear(t): return np.interp(t, [p[0] for p in _F], [p[1] for p in _F])
def _heart():
    """beats (time, strength 0..1). Fright: it misses a beat, one huge thud, then it races; in the dark it is all there is."""
    rate = [(BUMP - 1.2, 76), (BUMP, 88), (11.3, 98), (13.2, 122), (SEEN + .6, 118), (SEEN + 1.6, 158), (SEEN + 3.0, 166), (AT['v2'], 148), (J1[0], 152), (J2[1], 176), (OUT_B[1], 170), (AT['m4'] + 1.5, 122), (AT['g6'], 112), (LOOK, 128), (AT['g7'] + .6, 134), (AT['g7'] + 1.7, 172), (CUT, 184)]
    vol = [(BUMP - 1.2, .06), (BUMP, .16), (11.3, .30), (13.2, .52), (SEEN, .55), (SEEN + .6, 1.), (SEEN + 3., .92), (AT['v2'], .80), (J1[0], .80), (J2[1], .95), (OUT_B[0], 1.), (OUT_B[1], .95), (AT['m4'] + 1.5, .56), (AT['g6'], .44), (AT['g7'], .58), (AT['g7'] + 1.7, .92), (CUT, 1.)]
    f = lambda c, q: float(np.interp(q, [p[0] for p in c], [p[1] for p in c])); r = np.random.default_rng(3); out = []; t = BUMP - 1.2; skip = [(SEEN - .10, SEEN + .72), (AT['g7'] + .95, AT['g7'] + 1.62)]
    while t < CUT - .05:
        out.append((t, f(vol, t) * (1.25 if any(abs(t - b) < 1e-6 for _, b in skip) else 1.))); t += 60 / f(rate, t) * r.uniform(.97, 1.03)
        for a, b in skip:
            if a < t < b: t = b
    return out
HEART = _heart()
# breaths after the fright: (start of the breath in, depth). First he cannot breathe at all.
BREATHS = [(SEEN + 3.35, 1.), (SEEN + 4.15, .8), (SEEN + 4.95, .75), (SEEN + 5.8, .7), (AT['v2'] + 1.0, .7), (OUT_B[1] - .06, 1.), (AT['m4'] + 1.70, .7), (AT['m4'] + 2.6, .5), (AT['g6'] + .9, .4), (AT['g7'] + 1.0, .6)]
NW = 10; DCY = 11.165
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

Y0, WALK = 6.05, .505
_v = WALK * (1 - smooth(T, 6.6, 9.0))
_ph = np.interp(T, [s[0] for s in STEPS[:NW]], np.arange(NW), right=NW - 1)
_ph = np.where(T < STEPS[0][0], (T - STEPS[0][0]) / .8, _ph)
_v = _v * (1 + .30 * np.cos(2 * np.pi * (_ph - .35)))       # creeping: every step is a small push and a stop
_y = np.cumsum(_v) * (T[1] - T[0]); _y += Y0 - np.interp(0, T, _y)
_s = T - SEEN                                                # backwards, in bursts, one per step
_y -= .07 * smooth(_s, .18, .34) + .27 * smooth(_s, .34, .60) + .36 * smooth(_s, .60, .87) + .30 * smooth(_s, .87, 1.14) + .20 * smooth(_s, 1.14, 1.48) - .05 * smooth(_s, 1.50, 1.75)
_y += .22 * smooth(T, AT['m4'] + 1.05, AT['m4'] + 1.75) + .26 * smooth(T, C5 + .15, C5 + .85)      # she is gone: two careful steps towards his own door
_y -= .15 * smooth(T, J1[1] + .16, J1[1] + .50) + .24 * smooth(T, J2[1] + .12, J2[1] + .55)

def impulse(t, seed, freq, damp):
    """Damped ring started by every heel strike."""
    out = np.zeros_like(np.asarray(t, float)); r = np.random.default_rng(seed)
    for (ts, a, foot) in STEPS:
        d = np.asarray(t, float) - ts - .012
        g = np.where(d > 0, (1 - np.exp(-np.maximum(d, 0) * 45)) * np.exp(-np.maximum(d, 0) * damp) * np.sin(6.283 * freq * np.maximum(d, 0)), 0)
        out = out + a * r.uniform(.75, 1.25) * g
    return out

def jolt(t, t0, f, damp): d = np.maximum(np.asarray(t, float) - t0, 0); return np.exp(-d * damp) * np.sin(6.283 * f * d)
def heave(t):
    """chest: quick breath in, shaky breath out"""
    out = np.zeros_like(np.asarray(t, float))
    for a, k in BREATHS: out = out + k * smooth(t, a, a + .30) * (1 - smooth(t, a + .34, a + .95))
    return out
def pulse(t):
    """every heartbeat reaches the hands"""
    t = np.asarray(t, float); out = np.zeros_like(t)
    for b, k in HEART: d = np.maximum(t - b - .06, 0); out = out + np.where(d < .6, k * k * np.exp(-d * 13) * np.sin(6.283 * 4.6 * d), 0)
    return out
SHAKE = [(SEEN + .2, 0.), (SEEN + .5, .55), (SEEN + 1.8, 1.), (SEEN + 4.0, .62), (J1[0], .60), (J1[1] + .3, 1.), (OUT_B[0], 1.10), (OUT_B[1] + 1., .75), (AT['m4'] + 2., .40), (LOOK, .30), (AT['g7'] + .8, .32), (AT['g7'] + 1.8, .80), (CUT, 1.)]
DOORCAM = (.01, DCY, 1.41)
def _aims():
    """where the phone points after the fright: (time, pitch, yaw, speed, damping), absolute degrees"""
    def at(p, x, y, z=1.42): d = np.array(p, float) - (x, y, z); return float(np.degrees(np.arctan2(d[2], np.hypot(d[0], d[1])))), float(np.degrees(np.arctan2(-d[0], d[1])))
    y0 = float(np.interp(SEEN + 2.5, T, _y)); y1 = float(np.interp(OUT_B[1] + .4, T, _y)); y2 = float(np.interp(LOOK, T, _y)); q = []; add = lambda t, a, f, z, dp=0, dy=0: q.append((t, a[0] + dp, a[1] + dy, f, z))
    h = [figure(v)[:2] for v in (SEEN + 2, J1[1] + .05, J2[1] + .05)]
    add(FLINCH, (-4.5, -3.0), 3.2, .42); add(SEEN + .42, (-26., -9.), 1.9, .60); add(SEEN + .80, (-15., -19.), 1.8, .60); add(SEEN + 1.10, (-32., -8.), 2.0, .55); add(RAIL + .02, (-19., 5.), 2.4, .40)
    her = at((h[0][0], h[0][1], .82), 1.20, y0); add(SEEN + 1.84, her, 1.15, .40, 0, -.8); add(AT['v2'] + .35, her, .8, .7, -2.2, -.6)
    a = at((h[1][0], h[1][1], .95), 1.21, y0 - .1); add(J1[1] + .15, a, 3.0, .40, 5.5, -3.0); add(J1[1] + .42, a, 1.5, .50)
    a = at((h[2][0], h[2][1], 1.08), 1.22, y1); add(J2[1] + .13, a, 3.2, .38, 6.0, 3.5); add(J2[1] + .38, a, 1.7, .45, -1.5)
    b = OUT_B[1]; add(b + .22, at((.80, 15.5, .95), 1.15, y1), 1.5, .5); add(b + .72, (-9., -7.5), 1.1, .62); add(b + 1.35, (-13., 9.), 1.0, .62)
    for v in (AT['m4'] + .75, AT['m4'] + 1.5, C5 - .1): rx, ry, *_ = [float(k) for k in robot(v + .45)]; add(v, at((rx, ry, .10), 1.05, float(np.interp(v + .45, T, _y))), .9, .75, 10.)
    add(C5 + .85, at((.42, 12.0, 1.0), 1.04, y2), .85, .72)                                                        # his own door, still open
    add(LOOK, at(DOORCAM, 1.03, y2, 1.44), .85, .68, .5, -1.); add(AT['g7'] + .45, at(DOORCAM, 1.03, y2, 1.44), 2.2, .5, 0, 1.); add(BACK, at((.95, 17., 1.15), 1.03, y2), .95, .62)
    return q
def camera(t):
    t = np.asarray(t, float); ph = np.interp(t, T, _ph); y = np.interp(t, T, _y); D = np.pi / 180
    walk = 1 - smooth(t, 6.8, 8.6); lat = np.sin(np.pi * (ph + .1)); breath = np.sin(6.283 * (.31 * t + .02 * np.sin(t)))
    e = t - SEEN; fw = smooth(e, .15, .5); tr = np.interp(t, [p[0] for p in SHAKE], [p[1] for p in SHAKE]) * (.72 + .28 * wander(t, 30, .7, 2.2)); ht = pulse(t); ch = heave(t); br = breath * (1 - .8 * fw)
    x = .94 + .028 * lat * walk + .030 * wander(t, 1, .08, .35) - .10 * smooth(t, 7.5, 10) + .10 * smooth(e, .34, .62) - .05 * smooth(e, .62, .86) + .12 * smooth(e, .86, 1.12) + .16 * smooth(e, 1.12, 1.47) - .16 * smooth(t, OUT_B[1] + .8, OUT_B[1] + 2.6)
    x = x - .022 * jolt(t, RAIL, 4.2, 7) + tr * .0016 * wander(t, 31, 6, 10)
    y = y + .010 * jolt(t, RAIL, 5., 8)
    z = 1.46 - .014 * np.cos(2 * np.pi * (ph - .08)) * walk - .005 * impulse(t, 2, 6.5, 11) + .005 * wander(t, 3, .2, .9) + .0035 * br + .035 * smooth(e, .19, .30) - .085 * smooth(e, .32, 1.0) - .030 * jolt(t, SEEN + .60, 3.2, 5) + .045 * smooth(t, OUT_B[1] + .3, OUT_B[1] + 2.2) + .010 * ch + tr * .0016 * wander(t, 32, 6, 10)
    pitch = -(8.0 + 2.6 * settle(t, .9, .7) + 1.5 * settle(t, BUMP + .2, 1.)); yaw = -.6 - 2.0 * smooth(t, .8, 2.4) + 7.5 * settle(t, 5.45, .8, .7) - 5.6 * settle(t, 8.15, .8)
    p0, w0 = -12.1, -.7
    for ta, p1, w1, f, zt in AIMS: k = settle(t, ta, f, zt); pitch = pitch + (p1 - p0) * k; yaw = yaw + (w1 - w0) * k; p0, w0 = p1, w1
    pitch = pitch - .75 * impulse(t, 4, 5.2, 8) + .24 * np.cos(2 * np.pi * (ph + .1)) * walk + .50 * wander(t, 5, .25, 2.0) + .07 * wander(t, 6, 5, 11) + .16 * br
    yaw = yaw + .55 * lat * walk + .45 * impulse(t, 7, 4.3, 7) + .60 * wander(t, 8, .2, 1.8) + .07 * wander(t, 9, 5, 11)
    roll = .8 + .55 * np.sin(np.pi * (ph + .3)) * walk + .5 * impulse(t, 10, 4.7, 7) + .55 * wander(t, 11, .15, 1.3)
    # the fright in the hands: phone snatched to the chest, thrown about by every backward step, knocked by the railing, then a real tremor
    roll = roll + 6.5 * settle(e, .20, 2.8, .45) - 12.5 * settle(e, .46, 1.9, .5) + 9.0 * settle(e, .84, 1.8, .5) - 5.5 * settle(e, 1.14, 2.0, .5) + 4.5 * settle(e, 1.80, 1.1, .6) + 4.5 * jolt(t, RAIL, 5.2, 7) - 2.5 * jolt(t, J1[1] + .15, 3.4, 6) + 3.0 * jolt(t, J2[1] + .13, 3.6, 6) - 1.5 * settle(t, OUT_B[1] + 1., .8)
    pitch = pitch + 3.6 * jolt(t, RAIL, 5.6, 7) + tr * .34 * wander(t, 20, 6.2, 10.5) + .20 * ht + .95 * ch; yaw = yaw - 3.0 * jolt(t, RAIL, 4.8, 7) + tr * .30 * wander(t, 21, 6.2, 10.5) + .07 * ht; roll = roll + tr * .26 * wander(t, 22, 6.2, 10.5) + .35 * ch
    yaw = yaw + 62 * smooth(t, ROUND, ROUND + 1.5); pitch = pitch - 4 * smooth(t, ROUND, ROUND + 1.2)
    return x, y, z, pitch * D, yaw * D, roll * D

# ---- robot: waypoints (x, y) with arrival times; heading follows the path ----
RB_Y = 13.72
def _poly(pts, tt, t):
    """Smooth path through waypoints, softened corners."""
    s = 0; q = np.linspace(-.28, .28, 15); w = np.hanning(17)[1:-1]; w /= w.sum(); pts = np.array(pts, float)
    return [sum(wi * np.interp(t + qi, tt, pts[:, k]) for qi, wi in zip(q, w)) for k in (0, 1)]
_P1 = [(-.55, 11.66), (-.02, 11.60), (.62, 11.40), (1.05, 11.42), (1.11, 11.95), (.96, RB_Y)]
_T1 = [-1.2, .10, 1.95, 3.1, 4.4, BUMP]
_P2 = [(.96, RB_Y - .20), (1.06, 12.9), (1.16, 11.6), (.78, 10.3), (.50, 9.0), (.52, 7.4)]
_T2 = [OUT_B[1] - .5, OUT_B[1] + .45, AT['m4'] + 1.2, C5 + .15, C5 + 1.55, LOOK + 1.4]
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
BLACKOUTS = [OUT_A, J1, J2, OUT_B]
def _strike(d): return float(np.interp(d, [0, .02, .05, .07, .13, .16, .19, .22, .5], [0, .75, .5, .08, .05, .9, .6, .85, 1.]))
def lamp(t, u):
    """0..1 brightness of tube u at time t"""
    if t < SEEN - .1: lv = {-1: 1., 0: 1., 1: 1., 2: .20, 3: .75, 4: .8}[u]
    elif t < OUT_B[1] - .1: lv = {-1: 0., 0: .15, 1: .17 if t < J1[0] else .30, 2: .95, 3: .5, 4: .8}[u]          # only the tube behind her comes back
    else: lv = {-1: .5, 0: .55, 1: .80, 2: .75, 3: .8, 4: .8}[u]
    r = np.random.default_rng(int(t * 15) * 7 + u + 77)
    if u == 2 and t < SEEN: lv *= r.choice([.05, .2, .8, 1.5]) if np.sin(t * 2.1) + np.sin(t * 5.3 + 1) > .4 else .9 + .1 * r.random()
    if u == 1 and 11.35 < t < OUT_A[0]: lv *= r.choice([.35, .75, 1., 1.])          # warning
    if u == 2 and SEEN < t < OUT_B[0]: lv *= .94 + .06 * np.sin(t * 47) if (t - SEEN) % 1.9 < 1.72 and t > SEEN + 1 else r.choice([.35, .7, 1.])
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
    """x, y, turn, head tilt, visible. She breathes and sways, tilts her head when asked to move, and is closer after each flicker."""
    v = OUT_A[0] + .1 < t < OUT_B[0] + .35; s = t - SEEN; x, y = (.94, 14.22) if t < J1[0] + .04 else (.97, 12.95) if t < J2[0] + .04 else (1.05, 11.75)
    sway = .030 * np.sin(s * 1.15) + .012 * np.sin(s * 2.7 + 1); return x + .5 * sway, y, sway + .06, .05 + .34 * float(smooth(t, AT['v2'] + .7, AT['v2'] + 1.5)), v
AIMS = _aims()
def torch(t): return 0.
