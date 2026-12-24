"""Clean linear EXR -> phone footage. python post.py EXRDIR OUT.mp4|OUTDIR [--stills] [--nocap] [--audio mix.wav]"""
import OpenEXR, os
import cv2, numpy as np, sys, glob, subprocess, argparse, time
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--stills', action='store_true'); ap.add_argument('--audio'); ap.add_argument('--nocap', action='store_true'); A = ap.parse_args()
cv2.setNumThreads(0)                                              # no OpenCV threads before the fork below
W, H = 1080, 1920; rng = np.random.default_rng(3); G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
yy, xx = np.mgrid[:H, :W].astype('float32'); r2 = ((xx - W / 2)**2 + (yy - H / 2)**2) / (W**2 / 4 + H**2 / 4); VIG = (1 / (1 + .55 * r2))[..., None]**1.3
smudge = np.clip(G(rng.normal(size=(H, W)).astype('float32'), 90) * 110 + .55, .15, 1.2)[..., None]        # greasy lens
# noise pool: frames reuse 10 fields with random shifts and flips (much cheaper than fresh noise each frame)
def field():
    nz = rng.normal(size=(H, W, 3)).astype('float32'); return .45 * nz + 1.5 * G(nz, 1.0) + 2.0 * G(rng.normal(size=(H, W, 3)).astype('float32'), 2.6)
POOL = [field() for _ in range(10)]; FINE = [rng.normal(size=(H, W, 1)).astype('float32') for _ in range(6)]; last = -1
BLOT = [(lambda q: q / q.std())(G(rng.normal(size=(H // 2, W // 2, 3)).astype('float32'), 5)) for _ in range(8)]
def pick(P, avoid=-1):
    i = int(rng.choice([k for k in range(len(P)) if k != avoid])); a = np.roll(P[i], (int(rng.integers(P[i].shape[0])), int(rng.integers(P[i].shape[1]))), (0, 1)); return i, (a[:, ::-1] if rng.random() < .5 else a)
def bloom(L):
    s = cv2.resize(L, (W // 4, H // 4), interpolation=cv2.INTER_AREA); hot = np.maximum(s - .9, 0); hot = np.minimum(hot, 30)
    b = .075 * G(hot, 2.0) + .050 * G(hot, 8) + .042 * G(hot, 32) + .026 * G(hot, 90)
    k = np.zeros((161, 161), 'float32'); cv2.line(k, (0, 112), (160, 48), 1, 1); k *= np.exp(-((np.mgrid[:161, :161][1] - 80) / 26.)**2).astype('float32'); k = G(k, .9); k /= k.sum()
    b += .034 * cv2.filter2D(hot, -1, k)                                                             # finger-smear streak
    b = cv2.resize(b, (W, H), interpolation=cv2.INTER_CUBIC) * smudge
    g = cv2.resize(G(np.minimum(hot, 14), 1.6), (W, H))[::-1, ::-1]; return b + g * np.array([.0030, .0048, .0021], 'float32')   # BGR ghost, mirrored through centre
def curve(x):
    x = np.maximum(x, 0); y = np.where(x < .0031308, 12.92 * x, 1.055 * np.power(np.maximum(x, 1e-6), 1 / 2.4) - .055); k = .80
    return np.where(y > k, k + (1 - k) * (1 - np.exp(-(y - k) / (1 - k) * .85)), y)
# ---- mist: ray-marched in the real corridor, lit by the same tubes, using the render's depth ----
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import motion as M
from scipy.ndimage import map_coordinates
def fbm3(n=64):
    k = np.sqrt(sum(a**2 for a in np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n, np.fft.rfftfreq(n) * n, indexing='ij'))); amp = np.where(k > 0, np.maximum(k, 2.)**-2.1, 0); a = np.fft.irfftn(np.fft.rfftn(np.random.default_rng(8).normal(size=(n,) * 3)) * amp, s=(n,) * 3, axes=(0, 1, 2)); return (a / a.std()).astype('float32')
FOG = fbm3(); SIG = .020
RED, GRN, HALL = ((.12, 7.10, 1.83), (.05, .06, 1.), .05), ((.81, 31.8, 2.25), (.35, 1., .15), .16), ((.05, 11.72, 1.35), (.72, .86, 1.), .16)
def rays(t, h, w):
    x, y, z, p, yw, ro = [float(v) for v in M.camera(t)]; c, s_ = np.cos, np.sin
    Rz = lambda a: np.array([[c(a), -s_(a), 0], [s_(a), c(a), 0], [0, 0, 1]]); Rx = lambda a: np.array([[1, 0, 0], [0, c(a), -s_(a)], [0, s_(a), c(a)]])
    R = Rz(yw) @ Rx(np.pi / 2 + p) @ Rz(ro); f = 27.5 / 36 * h; v, u = np.mgrid[:h, :w]; d = np.stack([(u + .5 - w / 2) / f, -(v + .5 - h / 2) / f, -np.ones((h, w))], -1); return np.array([x, y, z]), (d @ R.T).astype('float32')
def mist(L, Z, t):
    h0, w0 = Z.shape; h, w = h0 // 4, w0 // 4; o, d = rays(t, h, w); n = 46; FAR = 46.; PW = 1.9
    e = np.linspace(0, 1, n + 1)**PW; jit = np.random.default_rng(int(t * 30 + .5) + 900).random((h, w)).astype('float32') * .8; S_ = np.zeros((h, w, 3), 'float32'); tr = np.ones((h, w), 'float32'); ln = np.linalg.norm(d, axis=-1); far = FAR; VS = np.zeros((n + 1, h, w, 3), 'float32'); VT = np.ones((n + 1, h, w), 'float32')
    lights = [((.82, M.LAMP_Y[u], 2.42), {3: (1., .96, .74), 4: (.92, 1., .80)}.get(u, (.96, 1., .82)), 1.0 * M.lamp(t, u)) for u in M.LAMP_Y] + [RED, GRN, (HALL[0], HALL[1], HALL[2] * float(np.clip(M.door(t) / 50, 0, 1)))]
    rd, k_ = M.robot_led(t); rx, ry = [float(v) for v in M.robot(t)[:2]]; lights.append(((rx, ry, .16), (.03, .05, 1.), (.035 if t < M.OUT_A[0] else .020 if t < M.OUT_B[0] + .3 else .22) * k_ * rd))
    for i in range(n):
        s = (e[i] + (e[i + 1] - e[i]) * jit) * far; ds = (e[i + 1] - e[i]) * far * ln; P = o + d * s[..., None]
        q = [((P[..., 0] * 1.5 + .10 * t) * 9) % 64, ((P[..., 1] * .75 - .16 * t) * 9) % 64, ((P[..., 2] * 1.9 - .05 * t) * 9) % 64]; dn = map_coordinates(FOG, q, order=1, mode='wrap')
        zc = np.maximum(P[..., 2], 0); out = P[..., 0] > 1.80; rho = SIG * np.clip(1. + .34 * dn, .15, 3) * (.85 + 1.3 * np.exp(-zc / .45)); rho = np.where(out, SIG * .85, rho); a = np.exp(-rho * ds); J = np.zeros((h, w, 3), 'float32') + np.where(out, .0022, .0004)[..., None] * np.array([1.12, 1., .92], 'float32')
        for (lx, ly, lz), col, I in lights:
            if I < .002: continue
            r2_ = (P[..., 0] - lx)**2 + (P[..., 1] - ly)**2 + (P[..., 2] - lz)**2; J += (.36 * I / (r2_ + .06) * np.where(out, .25, 1))[..., None] * np.array(col, 'float32')
        S_ += (tr * (1 - a))[..., None] * J; tr = tr * a; VS[i + 1] = G(S_, .9); VT[i + 1] = G(tr, .9)
    k = (np.clip(Z, 0, FAR) / FAR)**(1 / PW) * n; v, u = np.mgrid[:h0, :w0].astype('float32'); co = [k, (v + .5) / 4 - .5, (u + .5) / 4 - .5]
    S_ = np.stack([map_coordinates(VS[..., c], co, order=1, mode='nearest') for c in range(3)] + [map_coordinates(VT, co, order=1, mode='nearest')], -1).astype('float32')
    Hs, px = sweep(t, h0, w0)                                               # depth is one random instant of the shutter; the picture is the whole of it: smear the mist the same way
    if px > 1.5: S_ = G(S_, min(.6 + .10 * px, 2.2)); S_ = sum(cv2.warpPerspective(S_, m_, (w0, h0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for m_ in Hs) / len(Hs)
    S_ = G(S_, 1.0); return L * S_[..., 3:] + np.maximum(S_[..., :3], 0)      # depth is not anti-aliased, the picture is
def sweep(t, h, w, n=11, shutter=.8):
    """How the picture turns while the shutter is open: homographies from this frame to instants around it, and the longest travel in pixels."""
    f = 27.5 / 36 * h; C = np.array([[1 / f, 0, -w / 2 / f], [0, -1 / f, h / 2 / f], [0, 0, -1]]); Ci = np.linalg.inv(C); c, s_ = np.cos, np.sin
    Rz = lambda a: np.array([[c(a), -s_(a), 0], [s_(a), c(a), 0], [0, 0, 1]]); Rx = lambda a: np.array([[1, 0, 0], [0, c(a), -s_(a)], [0, s_(a), c(a)]])
    def R(q): _, _, _, p, yw, ro = [float(v) for v in M.camera(q)]; return Rz(yw) @ Rx(np.pi / 2 + p) @ Rz(ro)
    R0 = R(t); Hs = [Ci @ R(t + d).T @ R0 @ C for d in np.linspace(-.5, .5, n) * shutter / 30]; e = np.array([[w / 2, h / 2, 1], [0, 0, 1], [w, h, 1]]).T; a, b = Hs[0] @ e, Hs[-1] @ e; return Hs, float(np.hypot(*(a[:2] / a[2] - b[:2] / b[2])).max())
# ---- captions: small, inside the Reels / Shorts safe area (x 8-92 %, y 24-32 %), added after the phone look ----
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FONT = os.environ.get('CAP_FONT', '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'); TINT = dict(man=(255, 255, 255), gal=(196, 222, 255), vac=(255, 158, 146))
def card(txt, col, size, cy):
    ft = ImageFont.truetype(FONT, size); im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); ln = txt.split('|'); lh = int(size * 1.26); y = cy - lh * len(ln) / 2
    for l in ln: d.text((W / 2, y + lh / 2), l, 255, font=ft, anchor='mm'); y += lh
    a = np.asarray(im, 'float32') / 255; edge = np.asarray(im.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.6)), 'float32') / 255; sh = np.asarray(im.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(13)), 'float32') / 255
    return a[..., None], np.clip(edge * .62 + sh * .60, 0, .86)[..., None], np.array(col[::-1], 'float32')
CARDS = [(M.HOOK[0], M.HOOK[1], card(M.HOOK[2], TINT['man'], 58, 520))]
for i_, (k_, who, at, ln_, txt) in enumerate(M.LINES):
    if k_ != 'm1': nx = M.LINES[i_ + 1][2] - .06 if i_ + 1 < len(M.LINES) else M.DUR; CARDS.append((at - .05, min(at + ln_ + .42, nx), card(txt, TINT[who], 52, 520 if at < M.CUT else 900)))
def caption(u8, t):
    for a, b, (al, dk, col) in CARDS:
        if a <= t < b:
            k = min(1, (t - a) / .08 + (a <= 0), (b - t) / .10); f = u8.astype('float32'); f = f * (1 - dk * k); f = f * (1 - al * k) + col * al * k * .97; return f.clip(0, 255).astype('uint8')
    return u8
files = [f'{A.src}/{i:04d}.exr' for i in range(M.N)] if os.environ.get('WAIT') else sorted(glob.glob(f'{A.src}/*.exr')); prevL = None; ev = None; prevN = None; pipe = None
if not A.stills:
    tmp = A.out + '.pre.mp4'
    pipe = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-b:v', '10M', '-maxrate', '14M', '-bufsize', '14M', '-g', '30', '-bf', '0', '-pix_fmt', 'yuv420p', '-color_range', 'tv', tmp], stdin=subprocess.PIPE)
def prep(f):
    while os.environ.get('WAIT') and not (os.path.exists(f) and time.time() - os.path.getmtime(f) > 3): time.sleep(1)      # WAIT=1: start while the last frames are still rendering
    ch = {k: v for p_ in OpenEXR.File(f).parts for k, v in p_.channels.items()}; ck = next(k for k in ch if 'Combined' in k); zk = next(k for k in ch if 'Depth' in k)
    L = ch[ck].pixels[..., 2::-1].astype('float32'); Zb = ch[zk].pixels.astype('float32'); Zb = Zb[..., 0] if Zb.ndim == 3 else Zb; return mist(np.maximum(L, 0), Zb, int(os.path.basename(f)[:4]) / 30).astype('float32')
import multiprocessing as mp; pool = mp.get_context('fork').Pool(int(os.environ.get('JOBS', 3)))                          # mist frame by frame in parallel; the phone look below needs the frames in order
cv2.setNumThreads(4)
for n, (f, L) in enumerate(zip(files, pool.imap(prep, files, chunksize=2))):
    hot = np.maximum(L - 1.2, 0); L = np.minimum(L, 1.2) + G(np.minimum(hot, 16), 1.15); L = cv2.resize(L, (W, H), interpolation=cv2.INTER_CUBIC); L = np.maximum(L, 0)
    if not A.stills:                                                                                  # autofocus hunts once, when she appears
        q = n / 30 - M.SEEN - .30; fz = .9 * np.exp(-(q / .10)**2) + .45 * np.exp(-((q - .32) / .09)**2)
        if fz > .04: z = 1 + .007 * fz; L = cv2.warpAffine(G(L, .4 + 2.6 * fz), np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    lum = L @ np.array([.07, .72, .21], 'float32'); m = np.exp(np.log(np.minimum(lum, 2) + 1e-3).mean()); tgt = np.clip(np.log(.105 / m), 1.2, 2.45)
    ev = tgt if (ev is None or A.stills) else ev + (tgt - ev) * .035                                   # lagging auto-exposure
    L = L * np.exp(ev * .8 + .2 * np.log(.085 / .017)) * np.array([1.0, .985, 1.01], 'float32')
    L = (L + bloom(L)) * VIG + .0002
    # sensor noise in linear, then the phone's temporal + chroma denoise eats most of it, unevenly
    sh = np.sqrt(L * .0011 + 5e-6); last, nz = pick(POOL, last)
    nz = .55 * nz.mean(-1, keepdims=True) * 1.5 + .45 * nz
    L = L * (1 + .12 * np.exp(-G(L.mean(-1), 12) / .05))[..., None]                                  # night-mode shadow lift
    L = L + sh * nz * .75
    if prevL is not None and not A.stills:
        d = G(np.abs(L - prevL).mean(-1), 2.5) / (G(L.mean(-1), 2.5) + .01); w = (.42 * np.exp(-(d / .16)**2))[..., None]; L = L * (1 - w) + prevL * w
    prevL = L; I = curve(L).astype('float32')
    Y = I @ np.array([.114, .587, .299], 'float32'); C = I - Y[..., None]; C = G(cv2.resize(C, (W // 2, H // 2), interpolation=cv2.INTER_AREA), 2.0); C = cv2.resize(C + .0055 * pick(BLOT)[1] * np.clip(1.1 - 2.2 * cv2.resize(Y, (W // 2, H // 2)), 0, 1)[..., None], (W, H))
    base = cv2.bilateralFilter(Y, 5, .045, 2.2); Y = .55 * base + .45 * Y                               # watercolour smear
    mk = 1 - np.clip((cv2.dilate(G(Y, 2), np.ones((9, 9))) - .72) / .2, 0, 1); Y = Y + 0.30 * mk * (Y - G(Y, 1.3)); Y = Y + .42 * Y * (1 - np.clip(Y, 0, 1)) * (Y - .40)                      # oversharpen + local tone mapping
    Y = np.maximum(Y - .032, 0) / .968; sat = 1.38 * np.clip(Y * 6, .35, 1)[..., None]; I = Y[..., None] + C * sat
    I = I + pick(FINE)[1] * .010 * np.clip(1.25 - Y, .25, 1)[..., None]; u8 = (np.clip(I, 0, 1) * 255 + .5).clip(0, 255).astype('uint8'); u8 = u8 if A.nocap else caption(u8, int(os.path.basename(f)[:4]) / 30)
    if A.stills: os.makedirs(A.out, exist_ok=True); cv2.imwrite(f'{A.out}/{os.path.basename(f)[:-4]}.jpg', u8, [1, 82])
    else: pipe.stdin.write(u8.tobytes())
if pipe:
    for k in range(len(files), M.NT): pipe.stdin.write(caption(np.zeros((H, W, 3), 'uint8'), k / 30).tobytes())       # black: only the voice is left
    pool.terminate(); pool.join(); pipe.stdin.close(); pipe.wait()                                  # the workers hold a copy of the pipe: while they live ffmpeg never sees its end
    # second generation, like a clip that went through a messaging app
    au = ['-i', A.audio, '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-shortest'] if A.audio else []
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp] + au[:2] + ['-c:v', 'libx264', '-preset', 'slow', '-b:v', '9M', '-maxrate', '13M', '-bufsize', '16M', '-pix_fmt', 'yuv420p'] + au[2:] + ['-movflags', '+faststart', A.out]); os.remove(tmp)
