"""3D (binaural) soundtrack: every source sits at its real place around the phone, timed by motion.py.
python audio3d.py SFXDIR VOXDIR KEMAR.npz OUT.wav [STEMDIR]
SFXDIR: licensed library recordings (keep out of git). VOXDIR: output of voices.py. KEMAR.npz: pos (az, el), ir (n, taps, 2), sr."""
import os, subprocess, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, find_peaks, lfilter, resample_poly, sosfilt, sosfiltfilt
from scipy.ndimage import maximum_filter1d, uniform_filter1d
import motion as M

SR = 48000; n = int(SR * M.DUR); t = np.arange(n) / SR; LUFS, CEIL = -14.0, -2.2; AT = M.AT
SFX, VOX, KEM = sys.argv[1:4]
db = lambda x: 10 ** (np.asarray(x, float) / 20)
rms = lambda x: np.sqrt(np.mean(np.square(x)) + 1e-15)
def filt(x, f, kind, o=2, zero=False): s = butter(o, f, kind, fs=SR, output='sos'); return (sosfiltfilt if zero else sosfilt)(s, x, axis=0)
def load(name, mono=True):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(SFX, name + '.mp3'), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    x = np.frombuffer(r.stdout, '<f4').reshape(-1, 2).astype(float); return x.mean(1) if mono else x
def bedcut(x, at, fade=1.5):
    """n samples from `at` seconds; a short recording is continued with an equal-power crossfade back to `at`"""
    a, f = int(at * SR), int(fade * SR); s = x[a:]; w = np.sin(np.linspace(0, np.pi / 2, f)); w = w if x.ndim == 1 else w[:, None]; y = s.copy()
    while len(y) < n: q = s.copy(); q[:f] = q[:f] * w + y[-f:] * w[::-1]; y = np.concatenate([y[:-f], q])
    return y[:n]
def shape(k, a, b):
    a, b = max(1, int(a * SR)), max(1, int(b * SR)); w = np.ones(k); w[:a] = .5 - .5 * np.cos(np.pi * np.arange(a) / a); w[k - b:] *= .5 + .5 * np.cos(np.pi * (np.arange(b) + 1) / b); return w
def add(bus, at, s, g=1.):
    i = int(round(at * SR)); a, b = max(0, i), min(len(bus), i + len(s))
    if b > a: bus[a:b] += s[a - i:b - i] * g
def cut(x, a, b, fi=.01, fo=.05): s = x[int(a * SR):int(b * SR)].copy(); w = shape(len(s), fi, fo); return s * (w if s.ndim == 1 else w[:, None])
def env(pts): p = np.array(pts, float); return db(np.interp(t, p[:, 0], p[:, 1]))          # (time, dB) breakpoints
def limit(x, c, ms=4):
    pk = np.abs(x).max(1); need = np.minimum(1, c / np.maximum(pk, 1e-9)); w = int(ms / 1000 * SR) | 1; return x * uniform_filter1d(-maximum_filter1d(-need, 2 * w + 1), w)[:, None]
def loudness(x, full=False):
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0)
    y = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0) ** 2
    w = int(.4 * SR); p = np.array([y[i:i + w].mean(0).sum() for i in range(0, len(y) - w + 1, w // 4)]); L = lambda v: -.691 + 10 * np.log10(v.mean() + 1e-15)
    if full: return -.691 + 10 * np.log10(p + 1e-15)
    p = p[-.691 + 10 * np.log10(p + 1e-15) > -70]; return L(p[-.691 + 10 * np.log10(p) > L(p) - 10])
def body(x, amt=1.):
    """Phone speakers cannot play a 50 Hz boom: add the 2nd-5th harmonics of the low band so it is still felt there."""
    lo = filt(x, 110, 'low', 3); p = np.abs(lo).max() + 1e-9; h = np.tanh(lo / p * 3.5) + .5 * (lo / p) ** 2 * 2; return x + amt * p * .55 * filt(h, [120, 420], 'band', 2)

# ---------------- listener: measured ears, equalised so the overall tone stays neutral ----------------
class Ears:
    N, H = 1024, 512
    def __init__(s, path):
        k = np.load(path); pos, ir = k['pos'], resample_poly(k['ir'].astype(float), SR, int(k['sr']), axis=1)[:, :460]; s.F = 2048; s.el = np.arange(-40, 91, 10); s.az = np.arange(0, 360, 5)
        X = np.abs(np.fft.rfft(ir, s.F, axis=1)) ** 2; w = np.cos(np.radians(pos[:, 1]))[:, None, None] + .02; df = np.sqrt((X * w).sum((0, 2)) / w.sum() / 2)
        f = np.fft.rfftfreq(s.F, 1 / SR); q = np.array([np.exp(np.log(df[(f >= a / 1.12) & (f <= a * 1.12 + 25)] + 1e-9).mean()) for a in f]); g = np.clip(q[(f > 400) & (f < 1500)].mean() / q, db(-14), db(12)); g[f > 16000] = g[np.argmin(abs(f - 16000))]; g[f < 120] = 1.6
        c = np.fft.irfft(np.log(g), s.F); c[1:s.F // 2] *= 2; c[s.F // 2 + 1:] = 0; eq = np.exp(np.fft.rfft(c, s.F)); nm = 1 / q[(f > 400) & (f < 1500)].mean()             # minimum-phase inverse of the diffuse-field response
        T = np.zeros((len(s.el), len(s.az), s.F // 2 + 1, 2), complex)
        for i, e in enumerate(s.el):
            for j, a in enumerate(s.az):
                d = np.abs((pos[:, 0] - a + 180) % 360 - 180) * np.cos(np.radians(pos[:, 1])) + 3 * np.abs(pos[:, 1] - e); T[i, j] = np.fft.rfft(ir[np.argmin(d)], s.F, axis=0) * eq[:, None] * nm
        s.T = T
    def __call__(s, x, az, el):
        """x mono; az (deg, + = left), el (deg): scalars or per-sample arrays"""
        az = np.broadcast_to(np.asarray(az, float), x.shape); el = np.broadcast_to(np.asarray(el, float), x.shape); w = np.sin(np.pi * (np.arange(s.N) + .5) / s.N) ** 2; y = np.zeros((len(x) + s.F + s.N, 2)); xp = np.r_[np.zeros(s.H), x, np.zeros(s.N)]
        for i in range(0, len(x) + s.H, s.H):
            b = xp[i:i + s.N]
            if len(b) < s.N or not b.any(): continue
            k = min(i, len(x) - 1); a = (az[k] % 360) / 5; j = int(a); fa = a - j; e = np.clip((el[k] + 40) / 10, 0, 12.999); q = int(e); fe = e - q; T = s.T
            h = (1 - fe) * ((1 - fa) * T[q, j % 72] + fa * T[q, (j + 1) % 72]) + fe * ((1 - fa) * T[q + 1, j % 72] + fa * T[q + 1, (j + 1) % 72])
            y[i:i + s.F] += np.fft.irfft(np.fft.rfft(b * w, s.F)[:, None] * h, s.F, axis=0)
        return y[s.H:s.H + len(x)]
ears = Ears(KEM)
Q = np.arange(0, M.DUR + .01, .01); CX, CY, CZ, CP, CW, _ = M.camera(Q); up = lambda a: np.interp(t, Q, a)
def where(px, py, pz):
    """direction and distance of a world point, seen from the phone"""
    dx, dy, dz = px - CX, py - CY, pz - CZ; az = np.unwrap(np.arctan2(-dx, dy) - CW); return up(np.degrees(az)), up(np.degrees(np.arctan2(dz, np.hypot(dx, dy)))), up(np.sqrt(dx ** 2 + dy ** 2 + dz ** 2))
def corridor(seed=4):
    """concrete gallery, open on the right: early slaps from wall, floor, ceiling, parapet, far end; then a smooth, darkening tail"""
    r = np.random.default_rng(seed); k = int(1.5 * SR); q = np.arange(k) / SR; ir = np.zeros((k, 2)); imp = np.zeros(64); imp[0] = 1
    for ms, az, el, g in ((5.1, 90, 0, .34), (4.0, -80, -25, .22), (6.4, 10, 60, .26), (9.3, 95, 10, .20), (13.0, 170, 0, .16), (17.5, 60, 35, .13), (23.0, -20, 0, .12), (31.0, 140, 10, .10), (47.0, 0, 0, .09), (62.0, 180, 0, .06)):
        h = ears(np.r_[np.zeros(600), 1., np.zeros(1400)], az, el)[600:1600]; i = int(ms * SR / 1000); ir[i:i + 1000] += g * h
    for f, rt, g in (((150, 500), 1.05, .8), ((500, 1600), .90, .7), ((1600, 4500), .62, .5), ((4500, 9500), .36, .3)): ir += filt(r.normal(size=(k, 2)), f, 'band') * (np.exp(-6.9 * q / rt) * np.clip((q - .012) / .03, 0, 1))[:, None] * .020 * g
    return filt(ir, 160, 'high', 1)
IR = corridor(); verb = lambda x: np.stack([fftconvolve(x, IR[:, c])[:len(x)] for c in (0, 1)], 1)
FEAR = filt(M.fear(t), 2.5, 'low', 1, True)
def lay(lo, hi, g0, g1):
    """gain of an adaptive layer: silent below fear `lo`, g0 dB when it enters, g1 dB at fear `hi`"""
    f = np.clip((FEAR - lo) / (hi - lo), 0, 1); return db(g0 + (g1 - g0) * f * f * (3 - 2 * f)) * np.clip((FEAR - lo) / .05, 0, 1) ** 1.5
wide = lambda x, w=1.: x.mean(1, keepdims=True) + (x - x.mean(1, keepdims=True)) * w

def render():
    rng = np.random.default_rng(5); B = {}; send = np.zeros(n); Z = lambda: np.zeros(n)
    A0, A1 = M.OUT_A; B0, B1 = M.OUT_B; SEEN = M.SEEN; SH0, SH1 = M.SHUT
    # ---- voices ----
    vb = {k: Z() for k in ('man', 'gal', 'vac')}; act = Z(); far_ = Z()
    for key, who, at, _, _ in M.LINES:
        x = wavfile.read(os.path.join(VOX, key.replace('v1b', 'v1') + '.wav')); x = x[1].astype(float) / (32768 if x[1].dtype.kind == 'i' else 1); g = {'m1': 0, 'm2': -.5, 'm3': 3.5, 'g1': 0, 'g2': .5, 'g3': 1.5, 'g4': 2.0, 'g5': 1.5, 'g6': 1.5, 'g7': 2.5, 'g8': .5, 'v1': .5, 'v2': 1.5, 'v1b': 2.0, 'v3': 0}[key]; add(far_ if key == 'g8' else vb[who], at, x, db(g)); i = int(at * SR); act[i:i + len(x)] = 1
    man = vb['man']; B['man'] = np.stack([man, man], 1) * .92 + ears(man, 0, -30) * .10; send += man * .055                                  # right at the microphone
    st = load('static'); hiss = filt(bedcut(st, 2), [500, 4200], 'band'); hiss /= rms(hiss)
    on = Z()
    for L in [l for l in M.LINES if l[1] == 'gal' and l[0] != 'g8']: on = np.maximum(on, M.smooth(t, L[2] - .16, L[2] - .10) * (1 - M.smooth(t, L[2] + L[3] + .06, L[2] + L[3] + .22)))
    gl = filt(load('glitch'), [500, 4500], 'band'); gl /= np.abs(gl).max(); ix = Z()                                          # the line breaks up when she is near
    for at, a, L, g in ((M.OUT_A[0] + .05, .75, .35, -24), (SEEN + .02, 5.85, .60, -21), (SEEN + 3.35, 2.4, .5, -29), (M.J1[0], 5.9, .35, -23), (M.J2[0], 6.1, .40, -21), (B0 - .30, .9, .30, -21), (AT['g6'] - .5, 1.2, .40, -29), (AT['g7'] + M.LEN['g7'], .75, .9, -23), (M.HANG - .55, .8, .60, -23)): c = gl[int(a * SR):int((a + L) * SR)]; add(ix, at, c * shape(len(c), .01, .08), db(g))
    gal = vb['gal'] + hiss * on * db(-47) + ix; far_ = filt(far_, 520, 'high', 1); B['gal'] = ears(gal, -14, -18) * .62 + np.stack([gal, gal], 1) * .42; B['gal'] += ears(far_, 38, -40) * .95 + far_[:, None] * .22; send += gal * .035 + far_ * .12             # the phone's own speaker; at the end it lies on the floor
    # ---- the vacuum ----
    rx, ry, rh, _ = M.robot(Q); az, el, dist = where(rx, ry, .07); v = np.hypot(np.gradient(rx, Q), np.gradient(ry, Q)) + .10 * np.abs(np.gradient(np.unwrap(rh), Q)); mv = up(uniform_filter1d(np.clip(v / .28, 0, 1), 15)); ins = 1 - up(M.smooth(rx, -.25, .15))
    x = bedcut(load('robot'), 24); x = x / np.sqrt(filt(x ** 2, .6, 'low', 1, True).clip(1e-9)) ** .7; x /= rms(x); low = filt(x, 1300, 'low'); far = filt(x, 4200, 'low'); nr = np.clip((4.5 - dist) / 3.5, 0, 1)
    mo = (x * nr + far * (1 - nr)) * (.34 + .66 * mv); mo = mo * (1 - ins) + low * ins * .8; mo *= db(-23.5) * 1.9 / (dist + .55) * (1 - M.smooth(t, M.CUT - .02, M.CUT + .03)); B['robot'] = ears(mo, az, el); send += mo * (dist + .55) / 1.9 * .42
    vv = vb['vac'].copy(); cutv = int((AT['v3'] - .1) * SR); near = vv.copy(); near[:cutv] = 0; vv[cutv:] = 0; dg = 1.35 / (dist * .30 + .95)
    bp_ = load('beep')[int(2.235 * SR):int(2.70 * SR)]; bp_ = np.interp(np.arange(int(len(bp_) / .60)) * .60, np.arange(len(bp_)), bp_); bp_ = filt(bp_, [700, 9000], 'band'); bp_ = bp_ * shape(len(bp_), .004, .12) / np.abs(bp_).max()            # two short tones, taken down to a small speaker's pitch
    for k in ('v1', 'v2', 'v1b'): add(vv, AT[k] - M.BEEP - .16, bp_, db(-13.5))
    add(near, AT['v3'] - M.BEEP - .16, bp_, db(-14.5))
    B['vac'] = ears(vv * dg, az, el) * 1.08 + near[:, None] * .80; send += vv * .30 + near * .02; B['vac'] += .22 * (vv * dg)[:, None]
    ck = load('clunk'); ck = ck[int(np.argmax(np.abs(ck) > .15 * np.abs(ck).max())) - 60:][:int(.22 * SR)]; ck = ck * shape(len(ck), .001, .1) / rms(ck); kn = Z()
    for at, g in ((float(Q[np.argmax(rx > -.02)]), -31), (float(Q[np.argmax(rx > .14)]), -35), (M.BUMP + .02, -30), (M.BUMP + 1.06, -31)): add(kn, at, ck, db(g))
    B['robot'] += ears(kn, az, el); send += kn * .7
    # ---- person filming ----
    s = load('steps'); e = maximum_filter1d(np.abs(filt(s, [150, 9000], 'band', zero=True)), 48); pk, _ = find_peaks(e, height=.12 * np.percentile(e, 99.9), distance=int(.4 * SR)); pk = pk[(pk > 1.6 * SR) & (pk < 27 * SR)]; stp = Z()
    for i, (ts, a, foot) in enumerate(M.STEPS):
        p = pk[(i * 3 + foot) % len(pk)]; b0 = max(0, p - int(.03 * SR)); o = b0 + int(np.argmax(e[b0:p + 1] > .25 * e[p])); c = s[o - 300:o + int(.46 * SR)]; c = c * shape(len(c), .005, .10) / np.abs(c).max(); add(stp, ts - 300 / SR, c, db(-13) * min(a, 1.35))
    wt = filt(load('wet'), [1300, 6500], 'band'); ew = maximum_filter1d(np.abs(wt), 48); pw, _ = find_peaks(ew, height=.15 * np.percentile(ew, 99.9), distance=int(.4 * SR)); pw = pw[pw > 5 * SR]
    for i, (ts, a, _) in enumerate(M.STEPS): p = pw[(i * 5 + 2) % len(pw)]; c = wt[p - 500:p + int(.26 * SR)]; add(stp, ts - 500 / SR, c * shape(len(c), .004, .14) / np.abs(c).max(), db(-24) * min(a, 1.35))
    B['steps'] = ears(stp, 0, -40) * .9; send += stp * .8
    bb = Z(); gs = filt(load('gasp'), [150, 9500], 'band'); ye = filt(load('yell'), [140, 5200], 'band'); pn_ = filt(load('panic'), [140, 8000], 'band')
    c = gs[int(.385 * SR):int(.62 * SR)]; c = c * shape(len(c), .008, .07) / np.abs(c).max(); add(bb, SEEN + .06, c, db(-8.5)); add(bb, M.J1[1] + .05, c, db(-14)); add(bb, M.J2[1] + .05, gs[int(4.65 * SR):int(4.98 * SR)] * shape(int(4.98 * SR) - int(4.65 * SR), .012, .06) / np.abs(gs[int(4.65 * SR):int(4.98 * SR)]).max(), db(-12))        # air pulled in
    c = ye[int(.80 * SR):int(1.10 * SR)]; c = c * shape(len(c), .02, .10) / np.abs(c).max(); add(bb, M.RAIL + .02, c, db(-14))                                                            # knocked out of him by the railing
    def seg(x, a_, b_): c = x[int(a_ * SR):int(b_ * SR)]; return c * shape(len(c), .04, .10) / rms(c)
    IN = [seg(gs, *q) for q in ((1.12, 1.33), (1.65, 1.94), (2.45, 2.72), (3.24, 3.50), (4.64, 4.96))] + [seg(pn_, .06, .42), seg(pn_, 1.16, 1.50)]; EX = [seg(pn_, *q) for q in ((.63, 1.08), (1.66, 2.10), (2.68, 3.12), (3.88, 4.40), (5.15, 5.60))]
    for i, (at, k) in enumerate(M.BREATHS): add(bb, at, filt(IN[(i * 3) % 7], 5200, 'low'), db(-31 + 9 * k)); add(bb, at + .30, EX[(i * 2) % 5], db(-29 + 9 * k))
    sf = filt(load('scuff'), [110, 11000], 'band'); es = maximum_filter1d(np.abs(sf), 96); ps, _ = find_peaks(es, height=.30 * es.max(), distance=int(.35 * SR)); ps = ps[ps > int(.3 * SR)]; sc = Z()
    for i, (ts, a, _) in enumerate(M.STUMBLE + M.SHUFFLE): p = ps[(i * 2 + 1) % len(ps)]; c = sf[p - int(.10 * SR):p + int(.26 * SR)]; add(sc, ts - .10, body(c * shape(len(c), .03, .10) / np.abs(c).max(), .5), db(-11.5) * min(a, 1.7))
    B['steps'] += ears(sc, 5, -55) * 1.05; send += sc * .7
    rl = load('rail'); c = rl[int(6.755 * SR):int(8.9 * SR)]; c = c * shape(len(c), .002, .9) / np.abs(c).max(); hit = Z(); add(hit, M.RAIL, body(c, .8), db(-9)); th_ = filt(load('slam'), [55, 420], 'band'); i = int(np.argmax(np.abs(th_))); c = th_[max(0, i - 400):i + int(.35 * SR)]; add(hit, M.RAIL - .005, c * shape(len(c), .004, .2) / np.abs(c).max(), db(-9.5)); B['rail'] = ears(hit, -148, -14) * 1.1; send += hit * .45          # his back against the railing
    hd = filt(load('handle'), [140, 6000], 'band'); hs = cut(hd, 3.85, 4.35, .03, .15); hs /= rms(hs)
    for at, g in ((SEEN + .09, -25), (SEEN + .40, -29), (M.RAIL, -27), (M.J1[1] + .12, -32), (M.J2[1] + .10, -30), (M.LOOK + .15, -38)): add(bb, at, hs, db(g))
    cl = filt(load('cloth'), [350, 5000], 'band'); cl = bedcut(cl, 3); cl /= rms(cl); wk = Z(); [add(wk, ts - .2, shape(int(.5 * SR), .2, .25), a * (2.2 if a > 1.3 else 1)) for ts, a, _ in M.STEPS]; bb += cl * wk * db(-46)
    B['self'] = np.stack([bb, bb], 1) * .75 + ears(bb, 0, -40) * .35; send += bb * .03
    # ---- behind you ----
    hb = filt(load('herbreath'), [160, 9000], 'band'); c = cut(hb, 1.45, 2.75, .06, .25); c /= np.abs(c).max(); w = Z(); add(w, AT['g7'] + M.LEN['g7'] + .45, c, db(-13)); B['her'] = ears(w, 158, 5) * 1.25; send += w * .05                    # one breath, just behind the left ear
    fx_, fy_ = np.array([M.figure(q)[:2] for q in Q]).T; haz, hel, hd_ = where(fx_, fy_, 1.35)
    gh = filt(load('ghost'), [120, 7000], 'band'); gh /= rms(gh[int(2 * SR):int(6 * SR)]); 
    w = Z(); c = gh[int(1.2 * SR):]; L_ = min(len(c), int((B0 - SEEN - 2.6) * SR)); add(w, SEEN + 2.6, c[:L_] * shape(L_, 1.4, .03)); w *= lay(.6, 1., -33, -21) * 2.6 / (hd_ * .5 + .6); B['ghost'] = ears(w, haz, hel); send += w * .5                          # her long breath, where she stands, louder as she comes nearer
    ck_ = filt(load('crack'), [200, 9000], 'band'); w = Z(); [add(w, at, (lambda c: c * shape(len(c), .004, .10) / np.abs(c).max())(ck_[int(a_ * SR):int(b_ * SR)]), db(g)) for at, a_, b_, g in ((AT['v2'] + .78, 2.52, 2.86, -17), (AT['v2'] + 1.22, 3.72, 3.98, -15), (M.J2[1] + .20, 1.45, 1.72, -14))]; B['ghost'] += ears(w, haz, hel) * 1.1; send += w * .6                 # the neck
    hm = filt(load('hum'), [150, 5000], 'band'); lv_ = np.sqrt(filt(hm ** 2, .8, 'low', 1, True).clip(1e-12)); hm = hm / np.maximum(lv_, .10 * np.percentile(lv_, 99)) ** .8; hm /= rms(hm[int(40 * SR):int(60 * SR)])                               # a woman humming, from the dark end of the corridor
    c = hm[int(39.6 * SR):int((39.6 + A0 - .02 - .8) * SR)]; w = Z(); add(w, .8, c * shape(len(c), 1.5, .015)); w *= env([(0, -39), (3, -36), (6, -33), (9, -30), (A0, -26)]); az_, el_, _ = where(np.full(len(Q), .9), np.linspace(30, 17, len(Q)), 1.4); B['hum'] = ears(w, az_, el_) * .8; send += w * 1.3
    c = hm[int(48.05 * SR):int((48.05 + M.HANG - .16 - (AT['g8'] + M.LEN['g8'] - .05)) * SR)]; w = Z(); add(w, AT['g8'] + M.LEN['g8'] - .05, c * shape(len(c), .10, .10), db(-22)); B['hum2'] = ears(w, 104, 4) * 1.2; send += w * .10                       # ... and at the very end, at his ear
    # ---- lamps: hum and strike sit at each tube ----
    lm = bedcut(load('lamp'), 5); lm = filt(lm, 90, 'high'); lm /= rms(lm); tb = filt(load('tube'), [500, 11000], 'band'); et = maximum_filter1d(np.abs(tb), 96); et[:SR // 2] = 0; pt, _ = find_peaks(et, height=12 * np.median(et), distance=int(.12 * SR)); pt = pt[(pt > SR) & (pt < len(tb) - SR)]
    tk = [(lambda c: c * shape(len(c), .002, .05) / np.abs(c).max())(tb[p - 150:p + int(.09 * SR)]) for p in pt]; B['lamps'] = np.zeros((n, 2)); q2 = np.arange(0, M.DUR, .004)
    for u, ly in M.LAMP_Y.items():
        lv = np.array([M.lamp(v_, u) if v_ < M.CUT else 0. for v_ in q2]); a_, e_, d_ = where(.82, ly, 2.42)
        if d_.min() > 14: continue
        y = lm * uniform_filter1d(np.interp(t, q2, lv), 500) * db(-39) / (d_ * .55 + .3); j = np.r_[lv[5:] - lv[:-5], np.zeros(5)]
        for sg, th, g0 in ((1, .30, 1.), (-1, .32, .7)):
            for i in find_peaks(sg * j, height=th, distance=14)[0]: add(y, q2[i] + .008, tk[int(rng.integers(len(tk)))], db(-19) * g0 * abs(j[i]) * rng.uniform(.6, 1.1) * 2.2 / (d_[int(q2[i] * SR)] + 1.2))
        B['lamps'] += ears(y, a_, e_); send += y * .35
    # ---- door ----
    a_, e_, d_ = where(.40, 11.95, 1.2); dr = Z(); cr = filt(load('creak'), [150, 9000], 'band'); L = SH1 - SH0; ec = uniform_filter1d(cr ** 2, int(.5 * SR)); i = int(np.argmax(ec)); i = max(0, min(i - int(L * SR / 2), len(cr) - int((L + .1) * SR))); c = cr[i:i + int((L + .02) * SR)]; add(dr, SH0 + .02, c * shape(len(c), .25, .04) / np.abs(c).max(), db(-15))
    sl = load('slam'); i = int(np.argmax(np.abs(sl) > .25 * np.abs(sl).max())); c = body(sl[max(0, i - 200):i + int(2.2 * SR)], .8); add(dr, SH1 - 200 / SR, c * shape(len(c), .002, .8) / np.abs(c).max(), db(-3.5)); B['door'] = ears(dr, a_, e_) * 1.05; send += dr * .5
    # ---- outside: wide, open on the right ----
    nt = bedcut(load('night', False), 32); nt = filt(nt, 90, 'high'); nt = wide(nt / rms(nt), 1.5) * [.85, 1.12]; wd = bedcut(load('wind', False), 86); wd = filt(wd, [110, 3500], 'band'); wd = wide(wd / rms(wd), 1.7) * [.85, 1.12]
    B['air'] = nt * db(-38) + wd * (db(-43) * env([(0, 0), (SEEN - 1, 0), (SEEN + 1, 5), (B0, 5), (B1 + 1, 0), (SH1, 6), (M.DUR, 6)]))[:, None]
    # ---- music: layers that enter, open up and swell with fear(t); hard stops where the picture stops ----
    mus = np.zeros((n, 2)); inn = np.clip(t / .5, 0, 1)[:, None]; col = lambda g: g[:, None]
    def bed(name, at, w_, b_=0.): x = wide(bedcut(load(name, False), at), w_); x /= rms(x); return np.stack([body(x[:, c], b_) for c in (0, 1)], 1) if b_ else x
    dn = bed('drone', 20, 1.3, .9); dk_ = filt(dn, 420, 'low', 1); op = np.clip((FEAR - .15) / .6, 0, 1)[:, None]; mus += (dk_ * (1 - op) * 1.25 + dn * op) * col(db(-32 + 11.5 * FEAR)) * inn                         # low bed: dark at first, opens with fear
    pd = bed('pad', 0, 1.5); mus += pd * col(lay(.10, .9, -35, -28))
    mt = bed('metal', 28.6 - A0, 1.5); mt = filt(mt, 130, 'high'); mus += mt * col(lay(.42, .95, -36, -24.5))                                                                                      # far metal groans
    ps_ = bed('pulse', 0, 1., 1.6); mus += ps_ * col(lay(.50, 1., -31, -21))                                                                                                                # sub pulse
    bw = load('bowed', False); bw = wide(bw, 1.5); bw = filt(bw, 160, 'high'); bw /= rms(bw); bs = np.zeros((n, 2))
    for end, L in ((B0, B0 - SEEN - .9), (M.CUT, M.CUT - AT['g7'] - .3)): c = bw[int((23.45 - L) * SR):int(23.45 * SR)]; add(bs, end - L, c * shape(len(c), 1.2, .012)[:, None])
    mus += bs * col(lay(.66, 1., -34, -19.5))                                                                                                                                                # bowed strings, tighter and tighter
    wh = filt(load('whisper'), [260, 8000], 'band'); wh /= rms(wh[int(20 * SR):int(50 * SR)]); w = Z(); L_ = int((B0 - SEEN - 2.) * SR); add(w, SEEN + 2., wh[int(36 * SR):][:L_] * shape(L_, 2., .012)); L2 = int((M.CUT - AT['g7'] - .9) * SR); add(w, AT['g7'] + .9, wh[int(48 * SR):][:L2] * shape(L2, 1.6, .012)); w *= lay(.66, 1., -38, -22.5); B['whisper'] = ears(w, 62 * t, 12 * np.sin(t * .9)) + ears(np.r_[np.zeros(int(.37 * SR)), w][:n], -47 * t + 140, 0) * .8           # voices circling his head
    def peak_at(name, at, g, keep=1.2, w=1.4, pre=99, fi=.4):
        x = load(name, False); e_ = uniform_filter1d((x ** 2).sum(1), int(.12 * SR)); p = int(np.argmax(e_)); a = max(0, p - int(pre * SR)); c = wide(x[a:p + int(keep * SR)], w); c = c / np.abs(c).max() * shape(len(c), fi, min(keep * .8, 1.))[:, None]; add(mus, at - (p - a) / SR, c, db(g))
    def hitf(name, a_, L, w_, h): x = load(name, False); i = int(np.argmax(np.abs(x).max(1) > .3 * np.abs(x).max())) if a_ is None else int(a_ * SR); c = wide(x[max(0, i - 100):i + int(L * SR)], w_); c = np.stack([body(c[:, k], h) for k in (0, 1)], 1); return c / np.abs(c).max() * shape(len(c), .001, L * .6)[:, None]
    peak_at('riser', A0 + .02, -15, .06, 1.5, 9, 3.); peak_at('choir', B0 - .01, -14.5, .02, 1.5, 5., 1.5); peak_at('suck', SEEN - .03, -17, .03, 1.5, .5, .2); peak_at('suck', B0 - .02, -15, .03, 1.5, 2.2, .3); peak_at('suck', SH1 - .05, -17, .05, 1.5, 1.6, .3)
    bm, st_, bra = hitf('boom', None, 4., 1., 1.9), hitf('strings', .4, 4., 1.3, 0.), hitf('braam', None, 5., 1.3, 1.2)
    for at, g in ((SEEN, -8.), (M.J1[1], -13.), (M.J2[1], -9.), (SH1, -9.)): add(mus, at, bm, db(g))
    for at, g in ((SEEN, -11.5), (M.J1[1], -17.), (M.J2[1], -13.)): add(mus, at, st_ if at == SEEN else st_[:int(1.2 * SR)] * shape(int(1.2 * SR), .002, .6)[:, None], db(g))
    add(mus, SEEN + .01, bra, db(-12)); add(mus, M.J2[1], bra[:int(2 * SR)] * shape(int(2 * SR), .004, .4)[:, None], db(-15))
    pn = hitf('piano', None, 6., 1.3, .7); [add(mus, at, pn, db(g)) for at, g in ((.02, -15), (AT['g7'] + M.LEN['g7'] + .05, -12.5))]
    # ---- his heart: exactly the beats that shake the picture (motion.HEART) ----
    hr = load('heart'); eh = uniform_filter1d(np.abs(hr), int(.04 * SR)); ph, _ = find_peaks(eh, height=.6 * eh.max(), distance=int(.7 * SR)); one = [body(hr[p - int(.10 * SR):p + int(.62 * SR)], 1.7) for p in ph[2:12]]; one = [c * shape(len(c), .02, .2) / np.abs(c).max() for c in one]; hbt = Z(); bt = [b for b, _ in M.HEART] + [M.CUT + .3]
    for i, (at, k) in enumerate(M.HEART): L = min(int((bt[i + 1] - at + .10) * SR), len(one[0])); add(hbt, at - .10, one[i % 10][:L] * shape(L, .02, .10), db(-23.5 + 18.5 * k))
    hbt *= 1 - M.smooth(t, M.CUT - .01, M.CUT + .02); B['heart'] = np.stack([hbt, hbt], 1) * .95
    # ---- phone: buzz opens the video, a camera alert brings her back ----
    bz = load('buzz'); i = int(np.argmax(np.abs(bz) > .2 * np.abs(bz).max())); c = filt(bz[i - 200:i + int(.42 * SR)], 110, 'high'); u = Z(); add(u, .02, body(c * shape(len(c), .004, .06) / np.abs(c).max(), .6), db(-10)); pg = load('ping'); add(u, AT['g6'] - .50, pg * shape(len(pg), .002, .2) / np.abs(pg).max(), db(-17)); B['phone'] = np.stack([u, u], 1) * .8; send += u * .08; hu = load('hangup'); hu = filt(hu, [300, 5000], 'band'); w = Z(); add(w, M.HANG - .18, hu[:int(1.38 * SR)] * shape(int(1.38 * SR), .01, .04) / np.abs(hu).max(), db(-16)); B['phone'] += ears(w, 38, -40) + w[:, None] * .25; send += w * .10             # the call drops
    # ---- mix ----
    B['room'] = verb(send) * .50
    dk = filt(np.r_[act, np.zeros(SR)], 3.0, 'low', 1, True)[:n].clip(0, 1); dm = db(-6.0 * dk); da = db(-4.0 * dk); hush = db(-60 * (M.smooth(t, B0 - .015, B0 + .02) * (1 - M.smooth(t, B1 - .06, B1 + .02))))               # real silence
    hold = db(-22 * M.smooth(t, A0 + .03, A0 + .09) * (1 - M.smooth(t, SEEN - .16, SEEN - .10))); tail = db(-26 * M.smooth(t, M.CUT - .02, M.CUT + .05))              # the dark holds its breath before she is there
    mid = filt(mus, [320, 4200], 'band', 2, True); mus = mus - mid * (1 - db(-9. * dk))[:, None]                          # the music steps out of the way of the words only
    B['music'] = mus * db(2.0) * (dm * hush * hold * tail)[:, None]; B['heart'] *= db(-2.5 * dk)[:, None]
    for k in ('whisper', 'ghost'): B[k] *= (hush * db(-9. * dk) * (1 - M.smooth(t, M.CUT - .02, M.CUT + .02)))[:, None]
    B['hum'] *= (db(-4. * dk))[:, None]; B['self'] *= db(-3.5 * dk)[:, None]; B['gal'] *= db(2. * M.smooth(t, SEEN, SEEN + 1))[:, None]; B['vac'] *= db(2.5 * M.smooth(t, SEEN, SEEN + 1) * (1 - M.smooth(t, M.CUT, M.CUT + 1)))[:, None]; B['man'] *= db(2.5 * M.smooth(t, SEEN, SEEN + 1))[:, None]
    for k in ('robot', 'air', 'lamps', 'steps', 'door'): B[k] = B[k] * da[:, None]
    for k in ('robot', 'air', 'lamps', 'room', 'self', 'gal', 'rail', 'steps'): B[k] = B[k] * hush[:, None]
    post = 1 - M.smooth(t, M.CUT - .01, M.CUT + .06) * .93; B['air'] *= post[:, None]; B['room'] *= (1 - M.smooth(t, M.CUT, M.CUT + .5) * .8)[:, None]
    mix = sum(B.values()); mix = filt(mix, 34, 'high'); mix = mix - .20 * filt(mix, 62, 'low', 1) + .42 * filt(mix, 7500, 'high', 1); return mix, B         # a little less sub, a little more air

def master(mix):
    # slow, transparent levelling (max 3 dB) then a look-ahead limiter; no pumping
    p = filt((mix ** 2).mean(1), .7, 'low', 1, True).clip(1e-9); g = (np.sqrt(p) / rms(mix)) ** -.18; mix = mix * np.clip(g, db(-3), db(3))[:, None]; mix = mix * db(LUFS - loudness(mix))
    for _ in range(8): out = limit(mix, db(CEIL)); mix = mix * db(LUFS - loudness(out))
    e = int(.004 * SR); out[:e] *= np.linspace(0, 1, e)[:, None]; e = int(.25 * SR); out[-e:] *= np.linspace(1, 0, e)[:, None]; return out, float(20 * np.log10(np.abs(mix).max()) - CEIL)
if __name__ == '__main__':
    mix, B = render(); out, red = master(mix); wavfile.write(sys.argv[4], SR, np.round(out * 32767).astype('<i2'))
    if len(sys.argv) > 5: os.makedirs(sys.argv[5], exist_ok=True); g = rms(out) / rms(mix); [wavfile.write(f'{sys.argv[5]}/{k}.wav', SR, (v * g).astype('<f4')) for k, v in B.items()]
    print(f"{loudness(out):.2f} LUFS  true peak {20 * np.log10(np.abs(resample_poly(out, 4, 1, axis=0)).max()):.2f} dBTP  limiter up to {red:.1f} dB")
