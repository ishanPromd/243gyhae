"""Everything synthesised; footsteps read the same STEPS list as the camera. python audio.py out.wav"""
import numpy as np, sys
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
import motion as M
SR = 48000; n = int(SR * M.DUR); rng = np.random.default_rng(12); t = np.arange(n) / SR
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def nz(k): return rng.normal(size=k)
dry = np.zeros((n + SR, 2)); near = np.zeros((n + SR, 2))
def put(b, at, s, pan=0., g=1.):
    i = int(at * SR); s = s[:max(0, len(b) - i)]; b[i:i + len(s), 0] += s * g * (1 - max(0, pan) * .5); b[i:i + len(s), 1] += s * g * (1 + min(0, pan) * .5)
def step(a, foot):
    k = int(.34 * SR); q = np.arange(k) / SR; f = rng.uniform(.9, 1.12)
    heel = np.sin(6.283 * (88 * f * q - 60 * q * q)) * np.exp(-q * 42) * .9 + bp(nz(k), 180 * f, 900 * f) * np.exp(-q * 75) * 1.5 + bp(nz(k), 1500, 5200) * np.exp(-q * 190) * .55
    d = rng.uniform(.085, .115); q2 = np.maximum(q - d, 0); on = q > d                                   # ball of the foot rolls down
    toe = (bp(nz(k), 260, 1600) * np.exp(-q2 * 60) * .55 + bp(nz(k), 2200, 7000) * np.exp(-q2 * 48) * .16) * on
    grit = bp(nz(k), 2800, 9000) * np.exp(-((q - d * .7) / .05)**2) * .07 * rng.uniform(.4, 1.5) * (rng.random(k) > .6)
    return (heel + toe + grit) * a
for ts, a, foot in M.STEPS:
    put(dry, ts, step(a, foot), .25 if foot else -.25, .34)
    k = int(.4 * SR); q = np.arange(k) / SR; put(near, ts - .16, bp(nz(k), 500, 3800) * np.sin(np.pi * q / .4)**3, 0, .010 * a * rng.uniform(.6, 1.4))   # clothes
    k = int(.09 * SR); q = np.arange(k) / SR; put(near, ts + .012, np.sin(6.283 * 140 * q) * np.exp(-q * 60), 0, .035 * a)                                   # hand/phone thump
# robot vacuum: gears + blower, louder outside the door and as it comes closer
rx, ry, rh, rp = M.robot(t); cx, cy = M.camera(t)[:2]; d = np.hypot(rx - cx, ry - cy); inside = 1 - M.smooth(rx, -.35, .15)
move = np.clip(np.abs(np.gradient(rx, t)) / .3 + np.abs(np.gradient(ry, t)) / .3 + np.abs(np.gradient(rh, t)) / 2, 0, 1); move = lp(move, 12)
wob = 1 + .012 * M.wander(t, 40, .4, 3); ph = np.cumsum(wob) / SR; mt = sum(np.sin(6.283 * f * ph * (1 + 0) + i) * g for i, (f, g) in enumerate(((212, .35), (424, .5), (637, .22), (1270, .16), (2310, .07))))
phm = np.cumsum(300 + 210 * move) / SR; whirr = np.sin(6.283 * phm) * .4 + np.sin(6.283 * 3.02 * phm) * .2
v = (mt * .24 + bp(nz(n), 350, 5200) * .75 + whirr * move * .5) * .10 / (d + .5) * (1 - .72 * inside); dry[:n] += v[:, None]
def click(at, f, g):
    k = int(.12 * SR); q = np.arange(k) / SR; put(dry, at, (np.sin(6.283 * f * q) * np.exp(-q * 55) + bp(nz(k), 600, 4000) * np.exp(-q * 110) * .8), .3, g)
sill = np.interp([-.17, .07], rx[:int(8 * SR)], t[:int(8 * SR)]); click(sill[0], 190, .035); click(sill[1], 160, .05); click(M.WALL_BUMP, 130, .11)
# short concrete gallery: open on one side, so early slaps and a quick tail
k = int(.75 * SR); q = np.arange(k) / SR; ir = np.stack([lp(nz(k) * np.exp(-q * 9.5), 3400) * .017 for _ in 'lr'], 1); ir[0] = 1
for ms, g in ((5.1, .32), (9.4, .26), (14.8, .20), (23, .15), (37, .10), (61, .07)):
    for c in (0, 1): ir[int((ms + rng.uniform(-.6, .6)) * SR / 1000), c] += g * rng.choice([-1, 1])
wet = np.stack([fftconvolve(dry[:, c], ir[:, c])[:n] for c in (0, 1)], 1) + near[:n]
# 50 Hz mains ballast buzz (strongest under each lamp), night air, distant road
y = M.camera(t)[1]; u = np.abs((y - 3.4 + 3.2) % 6.4 - 3.2); hum = sum(np.sin(6.283 * 100 * h * t + h) * g for h, g in ((1, .5), (2, .35), (3, .3), (5, .16), (7, .12), (11, .06))); wet += (hum * .0055 / (1 + u))[:, None]
air = np.stack([lp(nz(n), 420) * .055 + bp(nz(n), 60, 240) * .06 + bp(nz(n), 1500, 7000) * .0016 for _ in 'lr'], 1) * (1 + .25 * M.wander(t, 41, .07, .3))[:, None]
car = bp(nz(n), 150, 900) * np.exp(-((t - 3.4) / 1.5)**2) * .014; wet += air * .45 + car[:, None]
wet += nz(n)[:, None] * .0011
# phone mic: narrow, slightly squashed, slow gain riding
wet = np.stack([sosfilt(butter(2, [75, 13500], 'band', fs=SR, output='sos'), wet[:, c]) for c in (0, 1)], 1); env = np.sqrt(lp((wet**2).mean(1), 1.2) + 1e-7).clip(.004); g = (env / .05)**-.34; wet = np.tanh(wet * g[:, None] * 2.3) / 1.25
f = int(.02 * SR); wet[:f] *= np.linspace(0, 1, f)[:, None]; wet *= .72 / np.abs(wet).max(); wavfile.write(sys.argv[1], SR, (wet * 32767).astype('int16'))
