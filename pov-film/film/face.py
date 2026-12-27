"""A real, frightened face: cold wet skin, moist eyes, lashes, brows, teeth and rain-soaked hair.

The skin colour starts from a CC0 photographic skin map; everything else is geometry grown on the head mesh
plus procedural shaders."""
import math
import os
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from . import config as C, geo, materials as M
from .human import store_rest
from .nodes import material

E = "expression/"
SHAPE = {E + "chin-width-decr": 0.35, E + "head-oval": 0.35, E + "mouth-upperlip-volume-incr": 0.12, E + "mouth-lowerlip-volume-incr": 0.05,
         E + "nose-point-up": 0.25, E + "nose-width2-decr": 0.30, E + "l-cheek-bones-incr": 0.35, E + "r-cheek-bones-incr": 0.35,
         E + "l-eye-scale-incr": 0.20, E + "r-eye-scale-incr": 0.20}
TERROR = {E + "eye-left-opened-up": 0.72, E + "eye-right-opened-up": 0.78, E + "eyebrows-left-inner-up": 0.95, E + "eyebrows-right-inner-up": 0.90,
          E + "eyebrows-left-up": 0.35, E + "eyebrows-right-up": 0.42, E + "mouth-open": 0.27, E + "mouth-retraction": 0.42,
          E + "mouth-depression-retraction": 0.30, E + "nose-left-dilatation": 0.7, E + "nose-right-dilatation": 0.7, E + "neck-platysma": 0.7}


def skin(name="Skin", pale=0.0):
    """Cold, rain-wet skin: red where blood sits close (nose, cheeks, ears, knuckles), pale elsewhere."""
    m, t = material(name)
    if not t:
        return m
    v = t.rest()
    x, y, z = t.sep(v)
    ax = t.absn(x)
    n = t.noise(v, 18, 5)
    blotch = t.noise(v, 46, 4, 0.6)
    pores = t.voronoi(v, 1150)
    fine = t.noise(v, 420, 3, 0.6)
    photo = t.image(os.path.join(C.ASSETS, "textures", "skin_female.jpg"), "skin")
    base = t.mix(1.0, photo, (0.72, 0.66, 0.65), "MULTIPLY")                             # drained by cold and fear
    eye_z, eye_x, eye_y = t.value("eye_z", 1.55), t.value("eye_x", 0.031), t.value("eye_y", 0.10)
    dz = t.sub(z, eye_z)

    def spot(cx, cz, rx, rz):
        a = t.math("DIVIDE", t.sub(ax, cx), rx)
        b = t.math("DIVIDE", t.sub(dz, cz), rz)
        return t.rng(t.math("SQRT", t.add(t.mul(a, a), t.mul(b, b))), 1.0, 0.15)
    front = t.rng(t.sub(y, eye_y), -0.035, -0.005)
    nose = t.mul(spot(0.0, -0.036, 0.016, 0.016), front)
    cheek = t.mul(spot(0.046, -0.036, 0.026, 0.022), front)
    under = t.mul(spot(eye_x, -0.013, 0.020, 0.008), front)
    red = t.math("MAXIMUM", t.mul(nose, 0.75), t.math("MAXIMUM", t.mul(cheek, 0.42), t.mul(t.attr("ears"), 0.6)))
    knuckle = t.mul(t.attr("knuckles"), 0.55)
    red = t.mul(t.math("MAXIMUM", red, knuckle), t.rng(blotch, 0.15, 0.6, 0.55, 1.0))
    base = t.mix(t.mul(t.rng(blotch, 0.48, 0.78), 0.22), base, t.mix(1.0, base, (0.86, 0.60, 0.56), "MULTIPLY"))      # cold mottling
    col = t.mix(t.mul(red, 0.62), base, t.mix(1.0, base, (0.92, 0.42, 0.36), "MULTIPLY"))
    col = t.mix(t.mul(under, 0.55), col, t.mix(1.0, col, (0.72, 0.56, 0.60), "MULTIPLY"))
    lids = t.attr("eyelids")
    ring = t.math("MAXIMUM", t.rng(lids, 0.05, 0.4), t.mul(front, t.mul(t.rng(t.absn(t.sub(ax, eye_x)), 0.026, 0.016), t.rng(t.absn(dz), 0.016, 0.008))))
    col = t.mix(t.mul(ring, 0.80), col, (0.50, 0.315, 0.255))                              # the photograph wears lashes and shadow; she does not
    col = t.mix(t.mul(lids, 0.40), col, t.mix(1.0, col, (0.78, 0.50, 0.46), "MULTIPLY"))
    freckle = t.mul(t.rng(t.noise(v, 260, 2), 0.66, 0.74), t.math("MAXIMUM", nose, cheek))
    col = t.mix(t.mul(freckle, 0.35), col, (0.28, 0.130, 0.075))
    lips = t.rng(t.attr("lips"), 0.30, 0.75)
    col = t.mix(t.mul(lips, 0.72), col, t.mix(n, (0.335, 0.150, 0.145), (0.420, 0.215, 0.200)))        # lips gone pale and a little blue
    mouth = t.rng(t.attr("inside_mouth"), 0.3, 0.8)
    col = t.mix(mouth, col, (0.16, 0.022, 0.022))
    nails = t.rng(t.attr("fingernails"), 0.35, 0.7)
    col = t.mix(nails, col, (0.62, 0.36, 0.31))
    # rain: beads and a running film
    beads = M.droplets(t, v, 210, 0.40)
    trail = t.rng(t.noise(t.scale(v, (120, 60, 9)), 1.0, 3, 0.6), 0.58, 0.68)
    wrinkle = t.node("ShaderNodeTexWave", {"Vector": v, "Scale": 150, "Distortion": 3.0, "Detail": 2}, bands_direction="X").outputs[1]
    h = t.add(t.add(t.mul(pores, 0.55), t.mul(fine, 0.35)), t.mul(t.mul(lips, wrinkle), 0.22))
    # the raised brow gathers the forehead into three uneven lines and a pinch between the brows
    fore = t.mul(t.rng(dz, 0.026, 0.036), t.mul(t.rng(dz, 0.066, 0.054), t.rng(ax, 0.046, 0.022)))
    wob = t.add(dz, t.add(t.mul(t.noise(v, 34, 2), 0.010), t.mul(ax, -0.10)))
    line = t.math("POWER", t.absn(t.math("SINE", t.mul(wob, 330))), 0.45)
    pinch = t.mul(t.mul(t.rng(ax, 0.013, 0.004), t.rng(t.absn(t.sub(dz, 0.017)), 0.013, 0.004)), t.math("POWER", t.absn(t.math("SINE", t.mul(x, 560))), 0.5))
    nrm = t.bump(t.add(t.mul(fore, t.mul(line, t.rng(t.noise(v, 52, 2), 0.3, 0.6))), t.mul(pinch, t.mul(front, 0.8))), 0.55, 0.0015)
    grey = t.math("MULTIPLY", t.node("ShaderNodeRGBToBW", {0: photo}).outputs[0], 1.0)
    nrm = t.bump(grey, 0.35, 0.004, nrm)
    nrm = t.bump(h, 0.55, 0.0009, nrm)
    nrm = t.bump(t.add(beads, t.mul(trail, 0.05)), 0.40, 0.0012, nrm)
    r = t.fmix(trail, t.add(t.add(0.40, t.mul(fine, 0.14)), t.mul(t.sub(blotch, 0.5), 0.22)), 0.20)
    r = t.fmix(lips, r, 0.36)
    r = t.fmix(nails, r, 0.16)
    around = t.mul(spot(0.0, -0.070, 0.062, 0.046), front)            # the lips are a thin wall: no light bleeding into the mouth
    t.out(t.bsdf(color=col, rough=r, sss=t.mul(0.32, t.inv(around)), sss_scale=0.0026, sss_radius=(1.0, 0.36, 0.20), normal=nrm, spec=0.42, coat=t.fmix(mouth, t.mul(t.rng(blotch, 0.35, 0.65), 0.20), 1.0), coat_rough=0.14))
    return m


def eye(name="Eye", iris=(0.036, 0.018, 0.009)):
    """Eyeball from its own rest coordinates: fibrous iris, limbal ring, veined white, tear film. gaze_x/gaze_z shift the iris (m)."""
    m, t = material(name)
    if not t:
        return m
    x, y, z = t.sep(t.rest())
    ex = t.mul(t.math("SIGN", x), t.value("eye_x", 0.031))
    dx = t.sub(t.sub(x, ex), t.value("gaze_x", 0.0))
    dz = t.sub(t.sub(z, t.value("eye_z", 1.55)), t.value("gaze_z", 0.0))
    r = t.math("SQRT", t.add(t.mul(dx, dx), t.mul(dz, dz)))
    ang = t.math("ARCTAN2", dz, dx)
    fib = t.noise(t.xyz(t.mul(t.math("COSINE", ang), 9.0), t.mul(t.math("SINE", ang), 9.0), t.mul(r, 260.0)), 1.0, 4, 0.6)
    k_iris = t.rng(r, 0.0062, 0.0056)
    k_pupil = t.rng(r, 0.0028, 0.0024)                 # pinned by the headlamps
    limbal = t.mul(t.rng(r, 0.0044, 0.0060), k_iris)
    collar = t.rng(r, 0.0036, 0.0019)
    c_i = t.mix(t.rng(fib, 0.3, 0.7), tuple(c * 0.45 for c in iris), tuple(min(1, c * 2.6) for c in iris))
    c_i = t.mix(t.mul(collar, 0.6), c_i, (0.17, 0.085, 0.020))
    c_i = t.mix(t.mul(limbal, 0.9), c_i, (0.010, 0.009, 0.010))
    v = t.rest()
    vein = t.rng(t.voronoi(t.vmath("ADD", v, t.scale(t.noise(v, 160, 3, color=True), 0.010)), 240, "DISTANCE_TO_EDGE"), 0.05, 0.0)
    far = t.rng(r, 0.0062, 0.0120)
    white = t.mix(t.mul(vein, t.mul(far, 0.55)), t.mix(far, (0.70, 0.68, 0.655), (0.62, 0.47, 0.43)), (0.50, 0.075, 0.060))
    c = t.mix(k_iris, white, c_i)
    c = t.mix(k_pupil, c, (0.002, 0.002, 0.002))
    t.out(t.bsdf(color=c, rough=t.fmix(k_iris, 0.18, 0.35), coat=1.0, coat_rough=0.015, spec=0.5, sss=t.fmix(k_iris, 0.25, 0.0), sss_scale=0.002))
    return m


def hair_mat(name="WetHair", color=(0.034, 0.018, 0.010)):
    m, t = material(name)
    if t:
        n = t.noise(t.rest(), 140, 2)
        t.out(t.bsdf(color=t.mix(n, color, tuple(c * 2.2 for c in color)), rough=0.30, spec=0.55, coat=0.35, coat_rough=0.14))
    return m


def teeth_mat():
    m, t = material("Teeth")
    if t:
        n = t.noise(t.rest(), 90, 3)
        x, y, z = t.sep(t.rest())
        a = t.mul(t.math("ARCTAN2", x, t.sub(y, t.value("arch_y", 0.08))), 5.2)          # gaps between the teeth, along the arch
        gap = t.rng(t.absn(t.sub(t.math("FRACT", a), 0.5)), 0.36, 0.49)
        c = t.mix(n, (0.46, 0.41, 0.33), (0.58, 0.535, 0.45))
        t.out(t.bsdf(color=t.mix(t.mul(gap, 0.85), c, (0.09, 0.040, 0.032)), normal=t.bump(t.inv(gap), 0.6, 0.001), rough=0.16, coat=1.0, coat_rough=0.05, sss=0.2, sss_scale=0.002))
    return m


def tongue_mat():
    m, t = material("Tongue")
    if t:
        n = t.noise(t.rest(), 420, 2)
        t.out(t.bsdf(color=t.mix(n, (0.17, 0.040, 0.038), (0.27, 0.085, 0.075)), rough=0.34, coat=0.5, coat_rough=0.12, normal=t.bump(n, 0.4, 0.0006), sss=0.2, sss_scale=0.002))
    return m


def strands(name, h, col, mat, paths, radii, sides=3):
    """Tapered hair tubes from (n, k, 3) polylines; rides rigidly on the skull."""
    P = np.asarray(paths, float)
    n, k, _ = P.shape
    T = np.gradient(P, axis=1)
    T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-12
    A = np.cross(T, np.array([0.31, 0.22, 0.925]))
    A /= np.linalg.norm(A, axis=2, keepdims=True) + 1e-12
    B = np.cross(T, A)
    q = np.linspace(0, 1, k)
    r = np.asarray(radii).reshape(-1, 1) * (1 - 0.85 * q ** 2)[None]
    V = np.empty((n, k, sides, 3))
    for s in range(sides):
        a = 2 * math.pi * s / sides
        V[:, :, s] = P + (A * math.cos(a) + B * math.sin(a)) * r[..., None]
    i = np.arange(n * k * sides).reshape(n, k, sides)
    F = np.stack([i[:, :-1], np.roll(i, -1, 2)[:, :-1], np.roll(i, -1, 2)[:, 1:], i[:, 1:]], -1).reshape(-1, 4)
    me = geo.quads(name, V.reshape(-1, 3), F, mat, True)
    store_rest(me)
    o = geo.add(name, me, col)
    o.vertex_groups.new(name="head").add(range(len(me.vertices)), 1.0, "REPLACE")
    o.parent = h.arm
    o.modifiers.new("rig", "ARMATURE").object = h.arm
    return o


def lashes(h, col, mat, seed=3):
    """Real lashes grown along the lid lines given by the base mesh's lash cards."""
    rng = np.random.default_rng(seed)
    paths, rad = [], []
    for side in "lr":
        eye = h.P[[i for f, g in zip(h.faces, h.groups) if g == f"helper-{side}-eye" for i in f]].mean(0)
        for lid, cnt, L in ((2, 78, 0.0080), (1, 34, 0.0040)):
            idx = np.unique([i for f, g in zip(h.faces, h.groups) if g == f"helper-{side}-eyelashes-{lid}" for i in f])
            Q = h.P[idx]
            # lid line = the card vertices nearest the eyeball, ordered across the eye
            d = np.linalg.norm(Q - eye, axis=1)
            order = np.argsort(Q[:, 0])
            Q, d = Q[order], d[order]
            bins = np.array_split(np.arange(len(Q)), 11)
            line = np.array([Q[b[np.argmin(d[b])]] for b in bins])
            u = np.linspace(0, 1, len(line))
            for _ in range(cnt):
                s = rng.random()
                p = np.array([np.interp(s, u, line[:, a]) for a in range(3)])
                out = (p - eye) / np.linalg.norm(p - eye)
                up = np.array([0, 0, 1.0 if lid == 2 else -1.0])
                fan = np.array([np.sign(p[0]) * (0.25 + 0.5 * abs(p[0] - eye[0]) / 0.014) * np.sign(abs(p[0]) - abs(eye[0]) + 0.004), 0, 0])
                dr = np.array([0, 1.0, 0]) * 0.9 + out * 0.35 + fan * 0.5 + rng.normal(0, 0.10, 3)
                dr /= np.linalg.norm(dr)
                l = L * rng.uniform(0.65, 1.1)
                q = np.linspace(0, 1, 6)[:, None]
                paths.append(p + dr * l * q + up * l * 0.75 * q ** 2)
                rad.append(0.00011)
    return strands(h.name + "_lashes", h, col, mat, paths, np.array(rad))


def _head_faces(h):
    J = h.J
    zmin = J["joint-neck"][2]
    fs = [f for f, g in zip(h.faces, h.groups) if g == "body" and h.neutral[f[0]][2] > zmin and abs(h.neutral[f[0]][0]) < 0.13]
    return fs


def grow(h, col, seed=11):
    """Brows, swept-back hairline and the loose wet strands that stick to a frightened face."""
    rng = np.random.default_rng(seed)
    e = np.abs((h.J["joint-l-eye"] + np.array([0, 0, 0])))
    fs = _head_faces(h)
    tree = BVHTree.FromPolygons([tuple(p) for p in h.P], [tuple(f) for f in fs])
    C0 = np.array([h.neutral[f].mean(0) for f in fs])
    Q = np.array([h.P[(list(f) + [f[-1]])[:4]] for f in fs])
    N = np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])
    area = np.linalg.norm(N, axis=1)
    N = N / (area[:, None] + 1e-12)
    x, y, z = C0[:, 0], C0[:, 1] - e[1], C0[:, 2] - e[2]

    def sample(sel, cnt):
        ids = np.where(sel & (area > 0))[0]
        pick = rng.choice(ids, cnt, p=area[ids] / area[ids].sum())
        a, b = rng.random((cnt, 1)), rng.random((cnt, 1))
        return (Q[pick, 0] * (1 - a) + Q[pick, 1] * a) * (1 - b) + (Q[pick, 3] * (1 - a) + Q[pick, 2] * a) * b, N[pick]

    def hug(p, lift):
        """Wet hair clings: put the point back on the skin, `lift` metres above it."""
        loc, nrm, _, _ = tree.find_nearest(Vector(p))
        return np.array(loc + nrm * lift), np.array(nrm)

    hair = hair_mat()
    # brows
    P, nn = sample((z > 0.0125) & (z < 0.0215) & (np.abs(x) > 0.012) & (np.abs(x) < 0.047) & (y > -0.03), 2600)
    paths = []
    for p, n in zip(P, nn):
        s = np.sign(p[0])
        k = np.clip((abs(p[0]) - 0.012) / 0.035, 0, 1)
        arch = 0.0168 + 0.0022 * math.sin(math.pi * min(1, k * 1.25)) - 0.0030 * k              # keep them on one soft arch, thinner outside
        if abs(p[2] - e[2] - arch) > (0.0040 - 0.0022 * k) * rng.uniform(0.6, 1.05):
            continue
        d = n * 0.28 + np.array([s * (0.45 + 0.75 * k), 0, 0.62 - 0.85 * k]) + rng.normal(0, 0.07, 3)
        d /= np.linalg.norm(d)
        L = rng.uniform(0.0050, 0.0085) * (1 - 0.35 * k)
        q = np.linspace(0, 1, 5)[:, None]
        paths.append(p + d * L * q - n * L * 0.28 * q ** 2)
    out = {"brows": strands(h.name + "_brows", h, col, hair, paths, rng.uniform(0.00005, 0.00009, len(paths)))}
    # hairline: roots from the forehead edge back, combed back and out, soaked flat
    line = 0.066 - 0.40 * np.clip(np.abs(x) - 0.045, 0, 1) * 2.2
    scalp = (z > line) & (y < 0.010) & (y > -0.105) | ((np.abs(x) > 0.058) & (y < -0.052) & (y > -0.085) & (z > -0.030))
    P, nn = sample(scalp, 5200)
    paths, rad = [], []
    clump = rng.normal(0, 1, (260, 3))
    for i, (p, n) in enumerate(zip(P, nn)):
        c = clump[int((p[0] * 90 + p[2] * 40)) % 260]
        d = np.array([1.3 * p[0] / 0.08, -1.0, 0.25 - 0.9 * abs(p[0]) / 0.08]) + 0.22 * c + rng.normal(0, 0.10, 3)
        pts, q = [], p + n * 0.0006
        L = rng.uniform(0.040, 0.060)
        for k in range(8):
            pts.append(q)
            d = d / np.linalg.norm(d) + np.array([0, 0, -0.06])
            q, m = hug(q + d / np.linalg.norm(d) * L / 7, 0.0010 + 0.0016 * math.sin(math.pi * k / 7) + 0.0010 * rng.random())
        paths.append(pts)
        rad.append(rng.uniform(0.00020, 0.00034))
    out["hairline"] = strands(h.name + "_hairline", h, col, hair, paths, rad)
    # loose wet hair: a few flat clinging locks of fine hair from an uneven parting, stray single hairs, baby hair at the edge
    paths, rad = [], []

    def fall(x0, z0, L, drift, w, count, wave, gather, r0=0.00006, r1=0.00012):
        root, _ = hug(np.array([x0, e[1] + 0.03, e[2] + z0]), 0.001)
        ph = rng.uniform(0, 6)
        split = rng.uniform(0.45, 0.75)
        for _ in range(count):
            lane = rng.normal(0, 1)
            q, _ = hug(root + np.array([lane * w, 0, rng.normal(0, 0.0022)]), 0.0007)
            K = 18
            tip = rng.uniform(0.55, 1.0) if count > 3 else 1.0
            pts, fan, jit = [], rng.normal(0, 1), rng.normal(0, 1)
            x_mid = root[0]
            for k in range(K):
                pts.append(q)
                u = k / (K - 1)
                bend = drift * (1 - 0.7 * u) + wave * math.sin(ph + 5.5 * u) + 0.05 * jit * math.sin(9 * u + jit)
                x_mid += bend * L / (K - 1)
                pull = gather * (x_mid + lane * w * 0.55 - q[0]) / 0.010                 # water holds the lock together ...
                if u > split:
                    pull += 0.26 * fan * (u - split) / (1 - split)                      # ... until it breaks up into points
                d = np.array([bend + np.clip(pull, -0.6, 0.6), 0.0, -1.0])
                q, _ = hug(q + d / np.linalg.norm(d) * L * tip / (K - 1), 0.0006 + 0.0005 * abs(jit))
            paths.append(pts)
            rad.append(rng.uniform(r0, r1))

    for x0, z0, L, drift, w, count, wave in ((-0.060, 0.050, 0.088, 0.06, 0.0034, 13, 0.24), (-0.050, 0.060, 0.050, 0.10, 0.0040, 6, 0.30), (-0.030, 0.0735, 0.044, -0.25, 0.0050, 5, 0.25),
                                             (0.028, 0.0735, 0.052, 0.35, 0.0050, 5, 0.22), (0.059, 0.051, 0.074, -0.04, 0.0030, 11, 0.24), (0.050, 0.060, 0.036, 0.10, 0.0040, 5, 0.30)):
        fall(x0, z0, L, drift, w, count, wave, 0.80, 0.00006, 0.00012)
    for _ in range(46):                                                                  # strays
        x0 = rng.uniform(-0.058, 0.058)
        fall(x0, 0.078 - 9.0 * x0 ** 2, rng.uniform(0.030, 0.095), 9 * x0 + rng.normal(0, 0.35), 0.0003, 1, rng.uniform(0.1, 0.4), 0.2, 0.00005, 0.00009)
    for _ in range(420):                                                                 # baby hair
        x0 = rng.uniform(-0.062, 0.062)
        fall(x0, 0.0785 - 9.6 * x0 ** 2 + rng.normal(0, 0.002), rng.uniform(0.005, 0.017), 10 * x0 + rng.normal(0, 0.5), 0.0002, 1, 0.3, 0.1, 0.00003, 0.00006)
    out["locks"] = strands(h.name + "_locks", h, col, hair, paths, rad)
    return out


def build(h, col, head_mat, eye_mat):
    """Head parts for a visible, acting face. Returns {part: object}."""
    e = np.abs(h.J["joint-l-eye"])
    for mt in (head_mat, eye_mat):
        for k, v in (("eye_x", e[0]), ("eye_y", e[1]), ("eye_z", e[2])):
            if k in mt.node_tree.nodes:
                mt.node_tree.nodes[k].outputs[0].default_value = float(v)
    p = {}
    p["teeth_u"] = h.region(h.name + "_teeth_u", col, lambda c, f: True, teeth_mat(), 0, subdiv=1, group="helper-upper-teeth")
    p["teeth_l"] = h.region(h.name + "_teeth_l", col, lambda c, f: True, teeth_mat(), 0, subdiv=1, group="helper-lower-teeth")
    arch = h.P[np.unique(np.concatenate([f for f, g in zip(h.faces, h.groups) if g == "helper-upper-teeth"]))]
    teeth_mat().node_tree.nodes["arch_y"].outputs[0].default_value = float(arch[:, 1].min())
    p["tongue"] = h.region(h.name + "_tongue", col, lambda c, f: True, tongue_mat(), 0, subdiv=1, group="helper-tongue")
    # with the jaw dropped the tongue lies low and pulled back, clear of the upper teeth
    me = p["tongue"].data
    q = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", q)
    q = q.reshape(-1, 3)
    q[:, 2] = q[:, 2].min() + (q[:, 2] - q[:, 2].min()) * 0.72 - 0.0045
    q[:, 1] += 0.0060
    me.vertices.foreach_set("co", q.ravel())
    me.update()
    for o in (p["teeth_u"], p["teeth_l"], p["tongue"]):       # they follow the skull (the jaw is part of the expression)
        o.vertex_groups.clear()
        o.vertex_groups.new(name="head").add(range(len(o.data.vertices)), 1.0, "REPLACE")
    p["lashes"] = lashes(h, col, hair_mat())
    p.update(grow(h, col))
    return p
