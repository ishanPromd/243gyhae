"""Soundtrack cut from real recordings, timed by motion.py. python audio_real.py SFXDIR OUT.wav
SFXDIR (licensed, keep out of git): steps wet night lamp tube robot cloth clunk handle wind drip breath .mp3"""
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
NIGHT_AT, ROBOT_AT, LAMP_AT, WIND_AT = 32.0, 24.0, 5.0, 89.0  # seconds into each recording; 32-44 s of the night bed has no faint chirps; a gust peaks at 101 s of the wind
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

def damp(d):
    """The thin film of water: only the hiss and peel of wet soles, tucked under the dry steps."""
    x = filt(load(d, 'wet').mean(1), [1300, 6500], 'band', zero=True); on = onsets(x, .10); on = on[(on > 5 * SR) & (on < 45 * SR)]; L = int(.36 * SR); pre = int(.006 * SR); c = []
    for a in on:                                                   # squeaky ones show up as a sharp spectral line; leave those out
        p = np.abs(np.fft.rfft(x[a:a + L] * np.hanning(L))) ** 2; p = uniform_filter1d(p, 9); f = np.arange(len(p)) * SR / L; b = p[(f > 1500) & (f < 6000)]
        c.append(b.max() / b.mean())
    pick = np.sort(np.argsort(c)[:len(M.STEPS)]); bus = np.zeros(n)
    for k, (ts, loud, _) in enumerate(M.STEPS):
        a = on[pick[k % len(pick)]]; s = x[a - pre:a - pre + L] * shape(L, .004, .15); s = limit((s / rms(s[pre:pre + int(.03 * SR)]))[:, None], 2.5)[:, 0]
        add(bus, int(round(ts * SR)) - pre, s, db(-36) * loud)
    return bus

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
    st = [s[0] for s in M.STEPS]; g = int(np.argmax(np.diff(st))); j[(q < max(st[g] + .5, M.BLACKOUTS[1][1] + .3)) | (q > min(st[g + 1], M.DUR - .6))] = 0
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

def tubes(d, rng):
    """Hum follows the brightness of every tube; each strike or drop-out ticks, with real distance and travel time."""
    q = np.arange(0, M.DUR, .002); cx, cy = M.camera(q)[:2]; hum = np.zeros(len(q)); bus = np.zeros(n); log = []
    x = filt(load(d, 'tube').mean(1), [500, 9000], 'band', zero=True); e = maximum_filter1d(np.abs(x), 96); e[:int(.5 * SR)] = 0
    pk, _ = find_peaks(e, height=12 * np.median(e), distance=int(.12 * SR)); pk = pk[(pk > SR) & (pk < len(x) - SR)]; ticks = []
    for p in pk: s = x[p - int(.003 * SR):p + int(.05 * SR)] * shape(int(.003 * SR) + int(.05 * SR), .002, .03); ticks.append(s / np.abs(s).max())
    for u, ly in M.LAMP_Y.items():
        b = np.array([M.lamp(v, u) for v in q]); hum += b * (.12 + .95 / (1 + ((cy - ly) / 1.3) ** 2)); dist = np.hypot(ly - cy, 1.0)
        w = 10; jump = np.r_[b[w:] - b[:-w], np.zeros(w)]
        for sg, thr, g0 in ((1, .28, 1.), (-1, .32, .45)):
            for i in find_peaks(sg * jump, height=thr, distance=25)[0]:
                at = q[i] + .012 + dist[i] / 343 + rng.uniform(-.006, .006); g = db(-22) * g0 * abs(jump[i]) * rng.uniform(.5, 1.1) * 2.6 / (dist[i] + 1.6)
                add(bus, int(at * SR), ticks[rng.integers(len(ticks))], g); log.append((round(float(q[i]), 3), u, sg))
    return uniform_filter1d(np.interp(t, q, hum), int(.012 * SR)), bus, sorted(log)

def wind(d):
    x = load(d, 'wind').mean(1); i = int(WIND_AT * SR); x = filt(x, [190, 2500], 'band')[i:i + n]; a = M.BLACKOUTS[1][0]
    return x / rms(x[-2 * SR:]) * db(-43) * M.smooth(t, a - .7, M.DUR + .5) ** .8

def drips(d):
    x = load(d, 'drip').mean(1); a = int(np.argmax(np.abs(x) > .1 * np.abs(x).max())); s = x[a - 96:a + int(.3 * SR)]; s = s * shape(len(s), .001, .12) / rms(s[:int(.05 * SR)]); bus = np.zeros(n)
    for (a, b), up, dn, g in zip(M.BLACKOUTS[1:], (10, 9), (9, 10), (-43, -41)): add(bus, int((a + .72 * (b - a)) * SR), resample_poly(s, up, dn), db(g))
    return bus

def breathing(d):
    """The person filming: a caught breath once the lights are back, held, let out in shivers, then in again."""
    x = filt(load(d, 'breath').mean(1), [150, 7500], 'band'); x = x / np.sqrt(uniform_filter1d(x ** 2, int(.08 * SR)) + 1e-8) ** .62      # near phone, so evened out
    q = np.arange(len(x)) / SR; x = x * db(np.interp(q, [2.21, 2.27, 2.9, 3.0], [0, 4, 4, 0]))      # the let-out is far weaker in the take
    ref = rms(x[int(1.95 * SR):int(2.15 * SR)]); bus = np.zeros(n); at = M.BLACKOUTS[1][1] + .41
    for a, b, w, g in ((1.76, 2.98, at, -35), (.10, .84, at + 1.27, -36.5)):
        s = x[int(a * SR):int(b * SR)]; add(bus, int(w * SR), s * shape(len(s), .03, .05) / ref, db(g))
    return bus, at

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
    glow, tick, strikes = tubes(d, np.random.default_rng(21)); hum = bed(d, 'lamp', LAMP_AT, -47).mean(1) * glow
    wetfoot = damp(d); moan = wind(d); drip = drips(d); breath, gasp = breathing(d)
    night = bed(d, 'night', NIGHT_AT, -42)
    send = (step + wetfoot) * .55 + (room + knock) * .9 + tick * .8 + drip * 1.6 + breath * .12
    wet = np.stack([fftconvolve(send, ir[:, c])[:n] for c in (0, 1)], 1)
    mono = step + wetfoot + cloth + hand + knock + hum + tick + drip * .5 + moan + breath
    pan = .30 * side; mix = np.stack([mono + direct * (1 - pan), mono + direct * (1 + pan)], 1) + wet + night
    stems = dict(step=step, cloth=cloth, hand=hand, robot=direct, knock=knock, hum=hum, night=night.mean(1), room=wet.mean(1), wetfoot=wetfoot, tick=tick, moan=moan, drip=drip, breath=breath)
    # one phone: narrow stereo, small-capsule band, slow gain riding
    mid = mix.mean(1, keepdims=True); mix = mid + (mix - mid) * .55
    mix = filt(filt(mix, 90, 'high'), 14000, 'low', 4)
    p = (mix ** 2).mean(1); p0 = p[:SR].mean(); env = np.sqrt(filt(np.r_[np.full(SR, p0), p], .5, 'low', 1)[SR:].clip(1e-9)); ref = np.exp(np.log(env).mean())
    mix = mix * np.clip((env / ref) ** -.32, db(-5), db(5))[:, None]
    g = db(LUFS - loudness(mix))
    for _ in range(6): out = limit(mix * g, db(CEIL)); g *= db(LUFS - loudness(out))
    e = int(.015 * SR); out[:e] *= np.linspace(0, 1, e)[:, None]; out[-e:] *= np.linspace(1, 0, e)[:, None]
    return out, stems, dict(order=order, flinch=flinch, gasp=gasp, strikes=strikes, limited=float(20 * np.log10(np.abs(mix * g).max()) - CEIL), **sc)

if __name__ == '__main__':
    out, _, info = render(sys.argv[1]); wavfile.write(sys.argv[2], SR, np.round(out * 32767).astype('<i2'))
    print(f"{loudness(out):.2f} LUFS, true peak {20 * np.log10(np.abs(resample_poly(out, 4, 1, axis=0)).max()):.2f} dBTP, step slices {info['order']}")
