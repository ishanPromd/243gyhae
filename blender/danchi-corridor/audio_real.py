"""Soundtrack cut from real recordings, timed by motion.py. python audio_real.py SFXDIR OUT.wav
SFXDIR (licensed, keep out of git): steps night lamp robot cloth clunk handle .mp3"""
import os, subprocess, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, find_peaks, lfilter, resample_poly, sosfilt, sosfiltfilt
from scipy.ndimage import maximum_filter1d, uniform_filter1d
import motion as M

SR = 48000; n = int(SR * M.DUR); t = np.arange(n) / SR
LUFS, CEIL = -20.0, -3.0                     # integrated target; sample-peak ceiling (true peak ends under -2)
LAMP_Y0, LAMP_DY = 3.4, 6.4
NIGHT_AT, ROBOT_AT, LAMP_AT = 32.0, 24.0, 5.0  # seconds into each recording; 32-44 s of the night bed has no faint chirps
db = lambda x: 10 ** (np.asarray(x, float) / 20)
rms = lambda x: np.sqrt(np.mean(np.square(x)) + 1e-15)
def filt(x, f, kind, o=2, zero=False):
    s = butter(o, f, kind, fs=SR, output='sos'); return (sosfiltfilt if zero else sosfilt)(s, x, axis=0)

def load(d, name):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(d, name + '.mp3'), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, '<f4').reshape(-1, 2).astype(float)

def onsets(x, rel=.12, gap=.40, back=.03):
    """Sample index of each heel transient: envelope peak, walked back to where it first rises."""
    e = maximum_filter1d(np.abs(filt(x, [150, 9000], 'band', zero=True)), 48)
    pk, _ = find_peaks(e, height=rel * np.percentile(e, 99.9), distance=int(gap * SR)); out = []
    for p in pk:
        a = max(0, p - int(back * SR)); out.append(a + int(np.argmax(e[a:p + 1] > .25 * e[p])) + 24)
    return np.array(out)

def shape(k, a, b):
    """Raised-cosine edges, a and b in seconds."""
    a, b = int(a * SR), int(b * SR); w = np.ones(k)
    w[:a] = .5 - .5 * np.cos(np.pi * np.arange(a) / a); w[k - b:] = .5 + .5 * np.cos(np.pi * (np.arange(b) + 1) / b); return w

def add(bus, i, s, g=1.):
    a, b = max(0, i), min(len(bus), i + len(s))
    if b > a: bus[a:b] += s[a - i:b - i] * g

def footsteps(d, rng):
    x = load(d, 'steps').mean(1); on = onsets(x); on = on[(on > 1.6 * SR) & (on < 27.4 * SR)]    # settled part of the take
    pre = int(.010 * SR); cuts = []
    for k, (a, b) in enumerate(zip(on[:-1], on[1:])):
        s = x[a - pre:min(b - int(.05 * SR), a + int(.52 * SR))]; cuts.append((k % 2, 20 * np.log10(rms(x[a:a + int(.03 * SR)])), s * shape(len(s), .006, .08)))
    mid = np.median([c[1] for c in cuts]); ref = np.median([s[1] for s in M.STEPS]); left = list(range(len(cuts))); bus = np.zeros(n); log = []
    for ts, loud, foot in M.STEPS:
        want = mid + 20 * np.log10(loud / ref); i = int(round(ts * SR)); y = M.camera(np.array([ts - .1, ts + .2]))[1]
        if len(left) < 3: left = [k for k in range(len(cuts)) if k != log[-1]]
        k = min([k for k in left if cuts[k][0] == foot] or left, key=lambda k: abs(cuts[k][1] - want)); left.remove(k); log.append(k)
        g = db(want - cuts[k][1] + rng.uniform(-.7, .7) - mid - 22)
        add(bus, i - pre, cuts[k][2], g)
        if y[1] < y[0] - .015:                                     # stepping back: the sole drags before it lands
            L = int(.17 * SR); drag = np.zeros(L); h = int(.034 * SR)
            for q in range(6):                                     # toe-roll textures from other steps, overlapped
                src = cuts[rng.integers(len(cuts))][2]; o = pre + int(rng.uniform(.06, .16) * SR); gr = src[o:o + int(.055 * SR)]
                add(drag, q * int(.022 * SR), gr * shape(len(gr), .02, .02) / rms(gr))
            add(bus, i - L - int(.004 * SR), filt(drag, [500, 6000], 'band') * shape(L, .07, .03), db(-43) * loud / ref)
    return limit(bus[:, None], db(-11.5))[:, 0], log                # the small capsule rounds off the heel peaks

def clothes(d, rng):
    x = load(d, 'cloth').mean(1); x = filt(x, [350, 4500], 'band'); e = uniform_filter1d(np.abs(x), int(.12 * SR))
    pk, _ = find_peaks(e, distance=int(.38 * SR), height=.5 * e.max()); pk = pk[(pk > .4 * SR) & (pk < len(x) - .4 * SR)]
    h = int(.27 * SR); order = rng.permutation(len(pk)); bus = np.zeros(n); st = [s[0] for s in M.STEPS]
    for k, (ts, loud, _) in enumerate(M.STEPS):                    # each arm/leg swing sits between two strikes
        gap = min(st[k + 1] - ts if k + 1 < len(st) else .5, .6); p = pk[order[k % len(pk)]]
        s = x[p - h:p + h] * shape(2 * h, .2, .22); add(bus, int((ts + gap / 2) * SR) - h, s / rms(s), db(-54) * (.5 + .5 * loud) * rng.uniform(.6, 1.3))
    return bus

def handling(d):
    """Fingers on the phone, only when the hand jolts after the walk has stopped (the flinch)."""
    q = np.arange(0, M.DUR, .01); a = np.stack(M.camera(q)[3:5]); j = np.sqrt((np.gradient(np.gradient(a, .01, axis=1), .01, axis=1) ** 2).sum(0))
    st = [s[0] for s in M.STEPS]; g = int(np.argmax(np.diff(st))); j[(q < st[g] + .5) | (q > M.DUR - .6)] = 0
    x = filt(load(d, 'handle').mean(1), [120, 5000], 'band'); s = x[int(3.85 * SR):int(4.35 * SR)]; bus = np.zeros(n)
    at = float(q[np.argmax(j)]); add(bus, int((at - .10) * SR), s * shape(len(s), .05, .15) / rms(s), db(-48)); return bus, at

def vacuum(d):
    q = np.arange(0, M.DUR, .005); rx, ry, rh, _ = M.robot(q); cx, cy, cz, _, yaw, _ = M.camera(q)
    dist = np.sqrt((rx - cx) ** 2 + (ry - cy) ** 2 + (cz - .05) ** 2)
    v = np.hypot(np.gradient(rx, q), np.gradient(ry, q)) + .12 * np.abs(np.gradient(rh, q)); move = uniform_filter1d(np.clip(v / .3, 0, 1), 41)
    out = M.smooth(rx, -.20, .20)                                  # 0 = still behind the door frame
    side = np.sin(np.arctan2(rx - cx, ry - cy) + yaw) * np.clip(dist / 1.5, 0, 1)
    up = lambda a: np.interp(t, q, a)
    x = load(d, 'robot').mean(1); i = int(ROBOT_AT * SR); x = x[i:i + n]; x = x / rms(x)
    x = x / np.sqrt(filt(x ** 2, .6, 'low', 1, True).clip(.1)) ** .6   # level the recordist's own moves
    far, shut, idle = filt(x, 3800, 'low'), filt(x, 900, 'low'), filt(x, 1900, 'low')
    near = up(np.clip((6.5 - dist) / 5, 0, 1)); m = up(move)
    body = x * near + far * (1 - near); body = body * (.30 + .70 * m) + idle * .20 * (1 - m)
    o = up(out); s = (body * o + shut * .95 * (1 - o)) * db(-27)
    return s * up(1 / (dist + .25)), s * up(1 / (dist + 2.5)), up(side), dict(q=q, x=rx, dist=dist, move=move, out=out)

def knocks(d, sc):
    x = filt(load(d, 'clunk').mean(1), 1800, 'low'); e = np.abs(x); a = max(0, int(np.argmax(e > .2 * e.max())) - 48)
    s = x[a:a + int(.22 * SR)]; s = s * shape(len(s), .001, .12) / rms(s[:int(.05 * SR)]); bus = np.zeros(n)
    add(bus, int(M.WALL_BUMP * SR) - 48, s, db(-39))
    c = int(np.argmax(sc['x'] > .04)); add(bus, int(sc['q'][c] * SR) - 48, resample_poly(s, 10, 9), db(-46))     # wheels drop off the sill
    return bus

def corridor(rng):
    """Early slaps of a 1.8 x 2.4 m concrete gallery open on one side, then a very short tail."""
    k = int(.32 * SR); q = np.arange(k) / SR; ir = np.zeros((k, 2))
    for ms, g in ((4.6, .30), (7.9, .24), (11.8, .19), (16.5, .14), (23.1, .11), (31.7, .075), (44.0, .05)):
        for c in (0, 1): ir[int((ms + rng.uniform(-.35, .35)) * SR / 1000), c] += g * rng.choice([-1, 1])
    tail = rng.normal(size=(k, 2)) * np.exp(-q * 19)[:, None] * np.clip(q / .012, 0, 1)[:, None] * .011
    return filt(ir + tail, [180, 4200], 'band', 1)

def bed(d, name, at, level):
    x = load(d, name); i = int(at * SR); x = filt(x, 90, 'high')[i:i + n]; return x / rms(x) * db(level)

def loudness(x):
    """BS.1770 integrated loudness at 48 kHz."""
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0)
    y = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0) ** 2
    w = int(.4 * SR); p = np.array([y[i:i + w].mean(0).sum() for i in range(0, len(y) - w + 1, w // 4)]); L = lambda v: -.691 + 10 * np.log10(v.mean() + 1e-15)
    p = p[-.691 + 10 * np.log10(p + 1e-15) > -70]; return L(p[-.691 + 10 * np.log10(p) > L(p) - 10])

def limit(x, c):
    pk = np.abs(x).max(1); need = np.minimum(1, c / np.maximum(pk, 1e-9)); w = int(.004 * SR) | 1
    return x * uniform_filter1d(-maximum_filter1d(-need, 2 * w + 1), w)[:, None]

def render(d):
    rng = np.random.default_rng(5)
    step, order = footsteps(d, rng); cloth = clothes(d, rng); hand, flinch = handling(d); direct, room, side, sc = vacuum(d); knock = knocks(d, sc); ir = corridor(rng)
    y = M.camera(t)[1]; u = np.abs((y - LAMP_Y0 + LAMP_DY / 2) % LAMP_DY - LAMP_DY / 2)
    hum = bed(d, 'lamp', LAMP_AT, -52).mean(1) * (.75 + .75 / (1 + (u / 1.1) ** 2))
    night = bed(d, 'night', NIGHT_AT, -42)
    send = step * .55 + (room + knock) * .9
    wet = np.stack([fftconvolve(send, ir[:, c])[:n] for c in (0, 1)], 1)
    mono = step + cloth + hand + knock + hum
    pan = .30 * side; mix = np.stack([mono + direct * (1 - pan), mono + direct * (1 + pan)], 1) + wet + night
    stems = dict(step=step, cloth=cloth, hand=hand, robot=direct, knock=knock, hum=hum, night=night.mean(1), wet=wet.mean(1))
    # one phone: narrow stereo, small-capsule band, slow gain riding
    mid = mix.mean(1, keepdims=True); mix = mid + (mix - mid) * .55
    mix = filt(filt(mix, 90, 'high'), 14000, 'low', 4)
    p = (mix ** 2).mean(1); p0 = p[:SR].mean(); env = np.sqrt(filt(np.r_[np.full(SR, p0), p], .5, 'low', 1)[SR:].clip(1e-9)); ref = np.exp(np.log(env).mean())
    mix = mix * np.clip((env / ref) ** -.32, db(-5), db(5))[:, None]
    g = db(LUFS - loudness(mix))
    for _ in range(6): out = limit(mix * g, db(CEIL)); g *= db(LUFS - loudness(out))
    e = int(.015 * SR); out[:e] *= np.linspace(0, 1, e)[:, None]; out[-e:] *= np.linspace(1, 0, e)[:, None]
    return out, stems, dict(order=order, flinch=flinch, limited=float(20 * np.log10(np.abs(mix * g).max()) - CEIL), **sc)

if __name__ == '__main__':
    out, _, info = render(sys.argv[1]); wavfile.write(sys.argv[2], SR, np.round(out * 32767).astype('<i2'))
    print(f"{loudness(out):.2f} LUFS, true peak {20 * np.log10(np.abs(resample_poly(out, 4, 1, axis=0)).max()):.2f} dBTP, step slices {info['order']}")
