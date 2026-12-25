"""Procedural plants: branching trees with real leaf geometry, grass, reeds, weeds, litter."""
import math
import numpy as np
import bpy
from . import geo, config as C, materials as M
from .environment import scatter, ground_h
from .nodes import material


def leaf_mat(name, a, b, trans=0.35, wind=0.0):
    m, t = material(name)
    if t:
        r = t.node("ShaderNodeObjectInfo").outputs["Random"]
        isl = t.node("ShaderNodeNewGeometry").outputs["Random Per Island"]
        n = t.noise(t.coord("Object"), 1.3, 3)
        col = t.mix(t.math("FRACT", t.add(isl, t.mul(r, 0.3))), a, b)
        col = t.mix(t.rng(n, 0.4, 0.7), col, tuple(c * 0.55 for c in a))
        s = t.bsdf(color=col, rough=0.30, spec=0.5, coat=0.25, coat_rough=0.1)
        tl = t.node("ShaderNodeBsdfTranslucent", {"Color": t.mix(0.5, col, b)}).outputs[0]
        t.out(t.node("ShaderNodeMixShader", {0: trans, 1: s, 2: tl}).outputs[0])
    return m


def bark():
    m, t = material("Bark")
    if t:
        v = t.coord("Object")
        n = t.noise(t.scale(v, (9, 9, 1.6)), 1.4, 7, 0.65)
        g = t.rng(t.noise(v, 1.7, 3), 0.48, 0.66)
        t.out(t.bsdf(color=t.mix(t.mul(g, 0.6), t.mix(n, (0.014, 0.012, 0.011), (0.075, 0.066, 0.058)), (0.020, 0.032, 0.014)),
                     rough=0.55, coat=0.3, coat_rough=0.2, normal=t.bump(n, 0.9, 0.03)))
    return m


def leaf_quads(C0, D, U, size, rng, curl=0.18, aspect=0.46):
    """Pointed, folded 6-vertex leaves: centres C0, directions D, ups U."""
    n = len(C0)
    D = D / np.linalg.norm(D, axis=1)[:, None]
    S = np.cross(D, U)
    S /= np.linalg.norm(S, axis=1)[:, None] + 1e-9
    N = np.cross(S, D)
    L = (size * rng.uniform(0.7, 1.25, n))[:, None]
    w = L * aspect
    p0 = C0
    p1 = C0 + D * L * 0.34 + S * w * 0.5 + N * L * curl * 0.5
    p2 = C0 + D * L * 0.74 + S * w * 0.36 + N * L * curl * 0.25
    p3 = C0 + D * L - N * L * curl
    p4 = C0 + D * L * 0.74 - S * w * 0.36 + N * L * curl * 0.25
    p5 = C0 + D * L * 0.34 - S * w * 0.5 + N * L * curl * 0.5
    m = C0 + D * L * 0.50
    V = np.stack([p0, p1, p2, p3, p4, p5, m], 1).reshape(-1, 3)
    b = np.arange(n)[:, None] * 7
    F = np.concatenate([b + [0, 1, 2, 6], b + [6, 2, 3, 4], b + [0, 6, 4, 5]], 0)
    return V, F


def tree(name, seed, height=11.0, spread=1.0, leaves=26000, leaf=0.12, crown_lo=0.32, mats=None):
    rng = np.random.default_rng(seed)
    BV, BF, tips, off = [], [], [], 0

    def grow(p, d, length, r, depth):
        nonlocal off
        n = max(3, int(length / 0.35) + 2)
        pts, q, dd = [p], p.copy(), d.copy()
        for _ in range(n - 1):
            dd = dd + rng.normal(0, 0.085 + 0.03 * depth, 3) + np.array([0, 0, 0.035 if depth else 0.0])
            dd /= np.linalg.norm(dd)
            q = q + dd * length / (n - 1)
            pts.append(q.copy())
        rad = np.linspace(r, r * (0.38 if depth else 0.30), n)
        seg = (12, 7, 5, 4, 3)[min(depth, 4)]
        if depth <= 3:
            V, F = geo.tube_arrays(np.array(pts), rad, seg)
            BV.extend(V)
            BF.extend([[a + off for a in f] for f in F])
            off += len(V)
        if depth >= 2:
            for i in range(1, n):
                tips.append((pts[i], dd.copy(), depth))
        if depth < 4:
            k = (int(rng.integers(11, 15)), 6, 5, 3)[depth]
            for i in range(k):
                u = rng.uniform(crown_lo, 1.0) if depth == 0 else rng.uniform(0.25, 1.0)
                j = min(n - 2, int(u * (n - 1)))
                base = pts[j] + (pts[j + 1] - pts[j]) * (u * (n - 1) - j)
                az = rng.uniform(0, 2 * math.pi) if depth else i * 2.399 + rng.uniform(-0.4, 0.4)
                side = np.array([math.cos(az), math.sin(az), 0])
                ang = rng.uniform(0.55, 1.05) if depth else np.interp(u, [crown_lo, 1], [1.25, 0.45])
                nd = dd * math.cos(ang) + side * math.sin(ang) * spread
                if depth == 0:
                    ln = height * 0.36 * (1.12 - 0.72 * abs(u - 0.50) / 0.5 * (1 if u > 0.5 else 0.45)) * rng.uniform(0.75, 1.1) * spread
                else:
                    ln = length * rng.uniform(0.38, 0.60)
                grow(base, nd / np.linalg.norm(nd), ln, max(0.004, rad[j] * rng.uniform(0.42, 0.62)), depth + 1)

    grow(np.zeros(3) - [0, 0, 0.3], np.array([rng.normal(0, 0.03), rng.normal(0, 0.03), 1.0]), height, height * 0.017, 0)
    T = np.array([t[0] for t in tips])
    TD = np.array([t[1] for t in tips])
    pick = rng.integers(0, len(T), leaves)
    c = T[pick] + rng.normal(0, 0.13, (leaves, 3))
    d = TD[pick] * 0.5 + rng.normal(0, 0.6, (leaves, 3)) + np.array([0, 0, -0.35])
    u = np.array([0, 0, 1.0]) + rng.normal(0, 0.35, (leaves, 3))
    LV, LF = leaf_quads(c, d, u, leaf, rng)
    V = np.concatenate([np.array(BV), LV])
    F = np.concatenate([np.array(BF), LF + len(BV)])
    idx = np.concatenate([np.zeros(len(BF), int), np.ones(len(LF), int)])
    sm = geo.quads(name, V, F, mats, True, idx)
    return sm


def grass_tuft(name, seed, blades, h, mat, lean=0.5, width=0.0055, radius=0.09, seed_heads=False):
    rng = np.random.default_rng(seed)
    a, r = rng.uniform(0, 6.283, blades), radius * np.sqrt(rng.random(blades))
    base = np.column_stack([r * np.cos(a), r * np.sin(a), np.full(blades, -0.03)])
    az = a + rng.normal(0, 0.9, blades)
    H = h * rng.uniform(0.45, 1.15, blades)
    ln = lean * rng.uniform(0.2, 1.1, blades)
    side = np.column_stack([-np.sin(az), np.cos(az), np.zeros(blades)])
    V, F = [], []
    K = 5
    for k in range(K):
        u = k / (K - 1)
        c = base + np.column_stack([np.cos(az) * ln * H * u ** 2.1, np.sin(az) * ln * H * u ** 2.1, H * (u - 0.32 * ln * u ** 3)])
        w = width * (1 - u ** 1.6) + 0.0004
        V += [c - side * w, c + side * w]
    V = np.stack(V, 1).reshape(-1, 3)
    b = np.arange(blades)[:, None] * (2 * K)
    F = np.concatenate([b + [2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2] for k in range(K - 1)])
    return geo.quads(name, V, F, mat, True)


def weed(name, seed, mat, n=34, size=0.10, h=0.30):
    """Broad-leaved roadside weeds."""
    rng = np.random.default_rng(seed)
    a = rng.uniform(0, 6.283, n)
    z = h * rng.uniform(0.15, 1.0, n)
    r = 0.13 * (0.5 + z / h) * rng.uniform(0.4, 1.0, n)
    c = np.column_stack([r * np.cos(a), r * np.sin(a), z])
    d = np.column_stack([np.cos(a), np.sin(a), rng.uniform(-0.45, 0.35, n)])
    V, F = leaf_quads(c, d, np.tile([0, 0, 1.0], (n, 1)) + rng.normal(0, 0.25, (n, 3)), size, rng, 0.12, 0.62)
    SV, SF, off = [], [], 0
    for i in range(0, n, 2):
        v, f = geo.tube_arrays(np.array([[0, 0, -0.03], c[i] * [0.5, 0.5, 0.7], c[i]]), 0.0024, 3)
        SV += v
        SF += [[q + off for q in g] for g in f]
        off += len(v)
    return geo.quads(name, np.concatenate([V, np.array(SV)]), np.concatenate([F, np.array(SF) + len(V)]), mat, True)


def build(col):
    rng = np.random.default_rng(C.SEED)
    leafA = leaf_mat("LeafA", (0.010, 0.030, 0.014), (0.030, 0.062, 0.022))
    leafB = leaf_mat("LeafB", (0.014, 0.026, 0.012), (0.048, 0.056, 0.018))
    gr = leaf_mat("Grass", (0.018, 0.040, 0.012), (0.070, 0.085, 0.030), 0.3)
    wd = leaf_mat("Weeds", (0.014, 0.042, 0.018), (0.034, 0.074, 0.026), 0.3)
    dry = leaf_mat("DryStem", (0.050, 0.042, 0.022), (0.110, 0.088, 0.046), 0.2)
    bk = bark()
    trees = [tree("tree_a", 11, 11.5, 1.1, 34000, 0.135, 0.16, [bk, leafA]),
             tree("tree_b", 23, 9.0, 1.2, 28000, 0.125, 0.10, [bk, leafB]),
             tree("tree_c", 37, 14.0, 0.95, 38000, 0.135, 0.24, [bk, leafA]),
             tree("tree_d", 51, 5.0, 1.45, 24000, 0.100, 0.03, [bk, leafB]),
             tree("tree_bare", 64, 10.0, 1.1, 1500, 0.10, 0.25, [bk, leafB])]
    # --- tree placement: hand-guarded sight lines, natural clumping elsewhere
    P, K, S = [], [], []
    tries = 0
    while len(P) < 230 and tries < 9000:
        tries += 1
        x = rng.choice([-1, 1]) * rng.uniform(8.0, 60) ** 1.0
        y = rng.uniform(-96, 92)
        ax = abs(x)
        if ax > 26 and rng.random() < 0.45:
            continue
        if abs(y) < 5.8 + 0.02 * ax:                    # railway corridor
            continue
        if -13 < x < -4 and -11 < y < 1:                # hut clearing
            continue
        if 5.2 < x < 8.2:                               # telegraph line
            continue
        if any((x - q[0]) ** 2 + (y - q[1]) ** 2 < (2.3 if ax < 16 else 3.2) ** 2 for q in P):
            continue
        P.append((x, y, float(ground_h(x, y))))
        edge = ax < 12
        K.append(int(rng.choice([0, 1, 2, 3, 4], p=[.18, .27, .12, .36, .07] if edge else [.32, .24, .28, .10, .06])))
        S.append(rng.uniform(0.8, 1.22))
    n = len(P)
    R = np.column_stack([rng.normal(0, 0.03, n), rng.normal(0, 0.03, n), rng.uniform(0, 6.283, n)])
    scatter("VEG_trees", col, trees, P, R, S, K)
    # --- grass: dense within the camera corridor, thinning outward
    tufts = [grass_tuft(f"tuft{i}", 100 + i, 46, h, gr, ln) for i, (h, ln) in enumerate(((0.26, 0.6), (0.36, 0.75), (0.20, 0.9), (0.44, 0.5)))]
    tufts += [grass_tuft("tuft_dry", 120, 30, 0.62, dry, 0.35, 0.0036), grass_tuft("reed", 121, 22, 1.15, dry, 0.28, 0.0050, 0.11)]
    tufts += [weed(f"weed{i}", 140 + i, wd, 34, s, h) for i, (s, h) in enumerate(((0.10, 0.26), (0.075, 0.42), (0.14, 0.20)))]
    N = 30000
    side = rng.choice([-1, 1], N)
    ax = 3.32 + np.abs(rng.normal(0, 1, N)) * 3.0 + rng.uniform(0, 0.4, N)
    ax = np.where(rng.random(N) < 0.22, rng.uniform(6, 16, N), ax)
    x = side * ax
    y = np.where(rng.random(N) < 0.42, rng.uniform(-17, 14, N), rng.uniform(-88, 74, N))
    keep = (np.abs(y) > 2.75 + rng.uniform(0, 0.8, N)) & ~((x > -7.75) & (x < -4.85) & (y > -6.65) & (y < -3.45))
    keep &= ~((np.hypot(x - C.BARRIER[0], y - C.BARRIER[1]) < 0.9) | (np.hypot(x + C.BARRIER[0], y + C.BARRIER[1]) < 0.9))
    keep &= ~((x > -5.2) & (x < -3.3) & (np.abs(y + 4.4) < 1.2) & (rng.random(N) < 0.8))
    keep &= ~((np.abs(x - 5.0) < 0.7) & (np.abs(y + 3.9) < 0.55))
    x, y, ax = x[keep], y[keep], ax[keep]
    n = len(x)
    z = ground_h(x, y)
    ditch = np.abs(ax - 5.0) < 0.75
    k = rng.choice(9, n, p=[.24, .20, .17, .13, .07, .01, .08, .05, .05])
    k = np.where(ditch & (rng.random(n) < 0.32), 5, k)
    sc = rng.uniform(0.65, 1.30, n) * np.clip((ax - 3.1) / 0.8, 0.40, 1.0)
    scatter("VEG_grass", col, tufts, np.column_stack([x, y, z]), np.column_stack([rng.normal(0, 0.12, n), rng.normal(0, 0.12, n), rng.uniform(0, 6.283, n)]), sc, k)
    # --- wet leaf litter on road and verge
    lit = []
    for i, c in enumerate(((0.085, 0.034, 0.012), (0.045, 0.024, 0.012), (0.110, 0.062, 0.018))):
        r2 = np.random.default_rng(300 + i)
        V, F = leaf_quads(np.zeros((1, 3)), np.array([[1.0, 0, 0]]), np.array([[0, 0, 1.0]]), 0.075, r2, 0.05, 0.6)
        lit.append(geo.quads(f"litter{i}", V - [0.035, 0, -0.004], F, leaf_mat(f"Litter{i}", c, tuple(q * 0.5 for q in c), 0.1), True))
    n = 2600
    ax = np.where(rng.random(n) < 0.72, 3.0 - np.abs(rng.normal(0, 0.45, n)), rng.uniform(0, 3.1, n))
    x, y = ax * rng.choice([-1, 1], n), np.where(rng.random(n) < 0.35, rng.uniform(-14, 10, n), rng.uniform(-85, 70, n))
    z = ground_h(np.clip(x, -3.2, 3.2), y) + 0.003
    scatter("VEG_litter", col, lit, np.column_stack([x, y, z]), np.column_stack([rng.normal(0, 0.10, n), rng.normal(0, 0.10, n), rng.uniform(0, 6.283, n)]),
            rng.uniform(0.6, 1.3, n), rng.integers(0, 3, n))
