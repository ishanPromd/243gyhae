"""Terrain, wet road, railway, crossing furniture, the keeper's hut and roadside detail."""
import math
import numpy as np
import bpy
from mathutils import Matrix, Vector, noise as mn
from . import geo, materials as M, config as C
from .nodes import material

Y0, Y1 = -92.0, 78.0                 # modelled extent of the road
X0, X1 = -95.0, 95.0


def ground_h(x, y):
    """Analytic terrain height (vectorised): road crown, shoulder, ditch, bank, track bed."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    ax = np.abs(x)
    s = lambda v, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((v - a) / (b - a), 0, 1))
    road = -0.012 * ax
    verge = -0.055 - 0.36 * s(ax, 3.5, 5.0) + 0.62 * s(ax, 5.2, 8.2)
    und = 0.22 * np.sin(x * 0.21 + 1.3) * np.sin(y * 0.17 + 0.4) + 0.12 * np.sin(x * 0.53 + y * 0.41)
    far = verge + (und + 0.35 * s(ax, 14, 45)) * s(ax, 7, 14)
    h = np.where(ax < 3.25, road, road * 0 + (-0.039) * (1 - s(ax, 3.25, 3.6)) + far * s(ax, 3.25, 3.6))
    ay = np.abs(y)
    track = -0.34 + 0.16 * s(ay, 1.2, 1.9) * 0            # flat bed under the ballast
    k = 1 - s(ay, 3.0, 5.6)
    k = k * s(ax, 3.3, 5.0)                                # road stays level through the crossing
    h = h * (1 - k) + track * k
    # level pad for the hut and barrier post
    pad = (1 - s(np.hypot((x - C.HUT[0]) / 2.6, (y - C.HUT[1]) / 2.9), 0.75, 1.25))
    pad2 = 1 - s(np.hypot((x - C.BARRIER[0]) / 1.0, (y - C.BARRIER[1]) / 1.0), 0.6, 1.2)
    pad3 = 1 - s(np.hypot((x + C.BARRIER[0]) / 1.0, (y + C.BARRIER[1]) / 1.0), 0.6, 1.2)
    pad = np.maximum.reduce([pad, pad2, pad3])
    return h * (1 - pad) + (-0.10) * pad


# ------------------------------------------------------------------- shaders
def ripple_normal(t, P, time, strength):
    """Expanding rain rings: one ring per Voronoi cell, phase driven by environment time."""
    total = None
    for i, (sc, off) in enumerate(((7.0, 0.0), (9.5, 3.7))):
        v = t.vmath("ADD", t.scale(P, sc), (off, off * 1.7, 0))
        n = t.node("ShaderNodeTexVoronoi", {"Vector": v, "Scale": 1.0, "Randomness": 0.85}, voronoi_dimensions="2D")
        r, g, _ = t.sep(n.outputs["Color"])
        ph = t.math("FRACT", t.add(t.mul(time, 1.35), t.mul(r, 7.3)))
        d = n.outputs["Distance"]
        x = t.sub(d, t.mul(ph, 0.62))
        ring = t.mul(t.math("SINE", t.mul(x, 34.0)), t.math("EXPONENT", t.mul(t.mul(x, x), -160.0)))
        ring = t.mul(ring, t.math("POWER", t.inv(ph), 1.6))
        total = ring if total is None else t.add(total, ring)
    return t.bump(total, strength, 0.004)


def asphalt():
    """Wet, patched asphalt with aggregate, cracks, ruts, puddles, rain ripples and worn paint.
    The road is flat, so every texture is evaluated in 2-D: same look at a third of the cost."""
    m, t = material("WetAsphalt")
    if not t:
        return m
    P = t.pos()
    x, y, z = t.sep(P)
    ax = t.absn(x)
    time = t.value("env_time", 0.0)
    big = t.noise(P, 0.55, 4, 0.55, dims="2D")
    mid = t.noise(P, 4.5, 5, 0.6, dims="2D")
    agg = t.node("ShaderNodeTexVoronoi", {"Vector": P, "Scale": 95.0, "Randomness": 1.0}, voronoi_dimensions="2D")
    ad = agg.outputs["Distance"]
    ar, _, _ = t.sep(agg.outputs["Color"])
    # cracks: warped cell borders, only in tired areas
    warp = t.vmath("ADD", P, t.vmath("SCALE", t.noise(P, 2.2, 3, 0.6, color=True, dims="2D"), scale=0.55))
    crk = t.voronoi(warp, 0.85, "DISTANCE_TO_EDGE", dims="2D")
    crk2 = t.voronoi(warp, 3.4, "DISTANCE_TO_EDGE", dims="2D")
    tired = t.rng(t.noise(P, 0.33, 2, dims="2D"), 0.44, 0.60)
    crack = t.math("MAXIMUM", t.mul(t.rng(crk, 0.012, 0.002), 0.9), t.mul(t.rng(crk2, 0.030, 0.006), tired))
    # resurfaced patch and longitudinal seam
    seam = t.rng(t.absn(t.add(t.sub(x, 0.06), t.mul(t.sub(mid, 0.5), 0.05))), 0.010, 0.003)
    patch = t.mul(t.mul(t.rng(x, -2.55, -2.52), t.rng(x, -0.62, -0.65)), t.mul(t.rng(y, -21.0, -20.95), t.rng(y, -14.4, -14.45)))
    # water: ruts, hollows, patch edges
    rut = t.add(t.rng(t.absn(t.sub(ax, 0.75)), 0.42, 0.05), t.rng(t.absn(t.sub(ax, 2.15)), 0.40, 0.05))
    pool = t.add(t.mul(rut, 0.085), t.add(big, t.mul(t.sub(mid, 0.5), 0.16)))
    pool = t.add(pool, t.mul(t.rng(ax, 2.35, 2.95), 0.10))
    puddle = t.rng(pool, 0.610, 0.655)
    film = t.rng(pool, 0.44, 0.63)
    # paint
    wear = t.rng(t.noise(P, 9.0, 6, 0.72, dims="2D"), 0.36, 0.47)
    edge = t.rng(t.absn(t.sub(ax, 2.72)), 0.062, 0.052)
    dash = t.mul(t.rng(ax, 0.062, 0.052), t.math("LESS_THAN", t.math("FRACT", t.math("DIVIDE", t.add(y, 100.0), 6.0)), 0.5))
    dash = t.mul(dash, t.rng(t.absn(y), 8.0, 8.05))
    stop = t.mul(t.rng(t.absn(t.add(y, 3.30)), 0.155, 0.145), t.mul(t.rng(x, -2.70, -2.68), t.rng(x, -0.10, -0.12)))
    stop2 = t.mul(t.rng(t.absn(t.sub(y, 3.30)), 0.155, 0.145), t.mul(t.rng(x, 0.10, 0.12), t.rng(x, 2.70, 2.68)))
    paint = t.mul(t.math("MAXIMUM", t.math("MAXIMUM", edge, dash), t.math("MAXIMUM", stop, stop2)), t.mul(wear, t.inv(crack)))
    # colour
    tone = t.mix(ar, (0.016, 0.018, 0.021), (0.066, 0.068, 0.072))
    tone = t.mix(t.rng(big, 0.35, 0.7), tone, t.mix(0.5, tone, (0.022, 0.023, 0.026)))
    tone = t.mix(patch, tone, (0.010, 0.011, 0.013))
    tone = t.mix(t.math("MAXIMUM", crack, seam), tone, (0.004, 0.004, 0.005))
    mud = t.mul(t.rng(ax, 2.75, 3.15), t.rng(mid, 0.35, 0.62))
    tone = t.mix(mud, tone, (0.030, 0.024, 0.017))
    tone = t.mix(paint, tone, t.mix(ar, (0.50, 0.52, 0.52), (0.72, 0.74, 0.74)))
    tone = t.mix(t.mul(film, 0.45), tone, t.mix(0.55, tone, (0.004, 0.005, 0.006)))
    rough = t.fmix(film, t.add(0.40, t.mul(ar, 0.16)), 0.17)
    rough = t.fmix(puddle, rough, 0.018)
    # relief vanishes under standing water, ripples replace it
    h = t.add(t.mul(t.math("SQRT", t.math("MAXIMUM", t.sub(0.36, t.mul(ad, ad)), 0.0)), 0.75), t.mul(mid, 0.5))
    h = t.sub(h, t.mul(t.math("MAXIMUM", crack, seam), 2.0))
    dry = t.node("ShaderNodeBump", {"Height": h, "Distance": 0.0042, "Strength": t.fmix(film, 0.75, 0.36)}).outputs[0]
    rip = ripple_normal(t, P, time, 0.55)
    n = t.node("ShaderNodeMix", data_type="VECTOR")
    for k, v in ((0, puddle), (4, dry), (5, rip)):
        t.set(n, k, v)
    t.out(t.bsdf(color=tone, rough=rough, normal=n.outputs[1], spec=0.5, coat=t.mul(film, 0.55), coat_rough=0.06))
    return m


def soil():
    m, t = material("VergeSoil")
    if t:
        P = t.pos()
        x, y, _ = t.sep(P)
        n = t.noise(P, 1.1, 7, 0.65)
        g = t.noise(P, 26, 5, 0.65)
        moss = t.rng(n, 0.42, 0.62)
        col = t.mix(moss, t.mix(g, (0.018, 0.013, 0.009), (0.050, 0.038, 0.027)), t.mix(g, (0.010, 0.020, 0.007), (0.026, 0.044, 0.014)))
        stones = t.voronoi(P, 34)
        col = t.mix(t.mul(t.rng(t.absn(x), 4.3, 3.4), t.rng(stones, 0.42, 0.25)), col, (0.070, 0.070, 0.072))
        water = t.mul(t.rng(t.absn(t.sub(t.absn(x), 4.95)), 0.55, 0.15), t.rng(n, 0.44, 0.52))
        t.out(t.bsdf(color=t.mix(water, col, (0.006, 0.007, 0.008)), rough=t.fmix(water, t.fmix(g, 0.45, 0.85), 0.03),
                     normal=t.bump(t.mul(t.add(g, t.mul(stones, -0.4)), t.inv(water)), 0.8, 0.03)))
    return m


def concrete(name="Concrete", base=0.20):
    m, t = material(name)
    if t:
        v = t.coord("Object")
        n, f = t.noise(v, 3.2, 8, 0.65), t.noise(v, 60, 4)
        s = t.noise(t.scale(v, (12, 12, 0.7)), 1, 5, 0.6)
        col = t.mix(t.mul(t.rng(s, 0.45, 0.72), 0.7), t.mix(n, (base * 0.6,) * 3, (base, base * 0.99, base * 0.96)), (0.020, 0.024, 0.020))
        t.out(t.bsdf(color=col, rough=0.5, coat=0.3, coat_rough=0.12, normal=t.bump(t.add(n, t.mul(f, 0.5)), 0.4, 0.006)))
    return m


def stone():
    m, t = material("Ballast")
    if t:
        r = t.node("ShaderNodeObjectInfo").outputs["Random"]
        v = t.coord("Object")
        n = t.noise(v, 14, 5)
        c = t.mix(r, (0.030, 0.031, 0.035), (0.115, 0.108, 0.100))
        t.out(t.bsdf(color=t.mix(n, c, (0.030, 0.018, 0.011)), rough=0.38, coat=0.35, coat_rough=0.12, normal=t.bump(n, 0.5, 0.006)))
    return m


def brick():
    m, t = material("HutBrick")
    if t:
        v = t.coord("Object")
        x, y, z = t.sep(v)
        b = t.node("ShaderNodeTexBrick", {"Vector": t.xyz(t.add(x, y), z, 0), "Color1": (0.120, 0.040, 0.030, 1), "Color2": (0.070, 0.028, 0.026, 1),
                                          "Mortar": (0.105, 0.100, 0.092, 1), "Scale": 1.0, "Mortar Size": 0.007, "Mortar Smooth": 0.25,
                                          "Bias": 0.0, "Brick Width": 0.225, "Row Height": 0.075})
        n = t.noise(v, 4, 7, 0.66)
        fine = t.noise(v, 70, 4)
        damp = t.rng(t.add(z, t.mul(n, 0.8)), 1.05, 0.35)
        flake = t.rng(n, 0.60, 0.66)                      # remnants of old whitewash
        col = t.mix(t.mul(flake, 0.75), b.outputs["Color"], (0.24, 0.25, 0.25))
        col = t.mix(t.mul(damp, 0.7), col, (0.014, 0.020, 0.012))
        t.out(t.bsdf(color=col, rough=t.fmix(damp, 0.62, 0.35), coat=0.2, coat_rough=0.2,
                     normal=t.bump(t.add(t.mul(b.outputs["Fac"], -1.2), t.mul(fine, 0.6)), 0.7, 0.006)))
    return m


# --------------------------------------------------------------------- build
def terrain(col):
    """Non-uniform grid: fine near the road, coarse far away."""
    xs = np.unique(np.concatenate([np.linspace(-95, -14, 28), np.linspace(-14, -3.2, 46), np.linspace(3.2, 14, 46), np.linspace(14, 95, 28)]))
    ys = np.unique(np.concatenate([np.linspace(Y0, -12, 110), np.linspace(-12, 12, 90), np.linspace(12, Y1, 90)]))
    X, Y = np.meshgrid(xs, ys)
    Z = ground_h(X, Y)
    rng = np.random.default_rng(C.SEED)
    rough = np.clip((np.abs(X) - 3.5) / 1.0, 0, 1)
    Z = Z + rough * rng.normal(0, 0.018, Z.shape)
    V = np.column_stack([X.ravel(), Y.ravel(), Z.ravel()])
    nx, ny = len(xs), len(ys)
    i = np.arange(nx * ny).reshape(ny, nx)
    F = np.column_stack([i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()])
    mid = (V[F[:, 0], 0] + V[F[:, 1], 0]) / 2
    F = F[np.abs(mid) > 3.1]
    geo.add("ENV_terrain", geo.quads("ENV_terrain", V, F, soil(), True), col)


def road(col):
    xs = np.linspace(-3.28, 3.28, 25)
    ys = np.unique(np.concatenate([np.linspace(Y0, Y1, 240), [-1.36, -1.34, 1.34, 1.36]]))
    X, Y = np.meshgrid(xs, ys)
    Z = ground_h(np.clip(X, -3.2, 3.2), Y)
    Z = np.where(np.abs(Y) < 1.35, -0.170, Z)           # the track pit under the crossing boards
    rng = np.random.default_rng(3)
    ragged = (np.abs(X) > 3.2) * rng.uniform(-0.10, 0.06, X.shape) * np.sign(X)
    Z = Z - (np.abs(X) > 3.2) * 0.05
    # slot for the crossing panels
    V = np.column_stack([(X + ragged).ravel(), Y.ravel(), Z.ravel()])
    nx, ny = len(xs), len(ys)
    i = np.arange(nx * ny).reshape(ny, nx)
    F = np.column_stack([i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()])
    geo.add("ENV_road", geo.quads("ENV_road", V, F, asphalt(), True), col)


def railway(col):
    b = geo.Builder()
    head = M.steel("RailHead", (0.50, 0.51, 0.52), 0.0, 0.16)
    web = M.steel("RailWeb", (0.09, 0.055, 0.035), 1.0, 0.7)
    prof = [(-0.036, 0.0), (-0.036, -0.030), (-0.010, -0.045), (-0.009, -0.120), (-0.070, -0.145), (-0.070, -0.158),
            (0.070, -0.158), (0.070, -0.145), (0.009, -0.120), (0.010, -0.045), (0.036, -0.030), (0.036, 0.0), (0.026, 0.006), (-0.026, 0.006)]
    g = C.TRACK_GAUGE / 2 + 0.036
    xs = np.linspace(X0, X1, 40)
    for s in (-1, 1):
        V = [(x, s * g + y, z + 0.010) for x in xs for y, z in prof]
        n = len(prof)
        hd, wb = [], []
        for i in range(len(xs) - 1):
            for k in range(n):
                f = (i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n)
                (hd if k in (0, 10, 11, 12, 13) else wb).append(f)
        b.raw(V, hd, head, False)
        b.raw(V, wb, web, False)
    geo.add("ENV_rails", b.build("ENV_rails", weld=0), col)
    # sleepers
    b = geo.Builder()
    b.box((0.25, 2.5, 0.16), (0, 0, -0.235), mat=concrete("SleeperConcrete", 0.16), bevel=0.02)
    for s in (-1, 1):
        for d in (-1, 1):
            b.box((0.10, 0.05, 0.03), (0, s * g + d * 0.095, -0.135), mat=web, bevel=0.006)
    sl = b.build("sleeper")
    xs = np.concatenate([np.arange(-95, -3.3, 0.62), np.arange(3.6, 95, 0.62)])
    P = np.column_stack([xs, np.zeros(len(xs)), np.zeros(len(xs))])
    scatter("ENV_sleepers", col, [sl], P, np.zeros((len(P), 3)), np.ones(len(P)), np.zeros(len(P), int))


def old_timber():
    """Crossing boards: creosoted oak, checked along the grain, polished by tyres, soaked by rain."""
    m, t = material("DeckTimber")
    if t:
        v = t.pos()
        x, y, z = t.sep(v)
        brd = t.math("FLOOR", t.math("DIVIDE", y, 0.2175))
        off = t.xyz(t.mul(brd, 3.7), t.mul(brd, 1.3), 0.0)
        g = t.vmath("ADD", t.scale(v, (2.2, 46, 46)), off)
        grain = t.noise(g, 1.0, 6, 0.62, 0.35)
        check = t.rng(t.noise(t.vmath("ADD", t.scale(v, (1.1, 30, 30)), off), 1.0, 3, 0.5), 0.60, 0.68)
        big = t.noise(v, 1.7, 4, 0.6)
        worn = t.rng(t.noise(v, 5.5, 5, 0.6), 0.45, 0.65)
        c = t.mix(t.rng(grain, 0.3, 0.7), (0.016, 0.012, 0.009), (0.110, 0.080, 0.057))
        c = t.mix(t.mul(worn, 0.45), c, (0.120, 0.098, 0.078))
        c = t.mix(check, c, (0.004, 0.003, 0.003))
        fresh = t.rng(t.attr("fresh"), 0.35, 0.65)                       # the break itself: rotten, orange-brown heart wood
        c = t.mix(fresh, c, t.mix(t.noise(t.scale(v, (6, 140, 140)), 1.0, 4), (0.085, 0.034, 0.012), (0.33, 0.185, 0.085)))
        wet = t.rng(big, 0.40, 0.62)
        h = t.add(t.mul(grain, 0.5), t.mul(check, -1.2))
        nrm = t.bump(h, 0.55, 0.0045)
        film = t.mul(wet, t.inv(fresh))
        t.out(t.bsdf(color=t.mix(t.mul(film, 0.45), c, (0.010, 0.008, 0.007)), rough=t.fmix(film, 0.60, 0.17), normal=nrm, coat=t.mul(film, 0.55), coat_rough=0.07, spec=0.45))
    return m


BOARD = 0.2175                                  # pitch of the crossing boards


def deck(col):
    """Timber crossing deck. Two boards in the bicycle's line are rotten: they exist whole and broken.
    Returns {"whole": object, "broken": object, "chips": [objects]} for the director."""
    rng = np.random.default_rng(77)
    wood = old_timber()
    iron = M.steel("DeckIron", (0.16, 0.15, 0.14), 0.75, 0.5)
    g = C.TRACK_GAUGE / 2 + 0.036
    hx, hy, _ = C.HOLE

    def board(b, x0, x1, y, seed, sag=0.0):
        r = np.random.default_rng(seed)
        b.box((x1 - x0, BOARD - 0.010, 0.10), ((x0 + x1) / 2, y, -0.046 + r.uniform(-0.004, 0.002) - sag), (r.uniform(-0.012, 0.012), 0, 0), wood, 0.007)
        for x in (x0 + 0.10, x1 - 0.10):
            for dy in (-0.055, 0.055):
                b.lathe([(0.0, 0.0055), (0.009, 0.005), (0.013, 0.0015), (0.013, -0.004)], 14, (x, y + dy, 0.003 - sag), mat=iron)

    b = geo.Builder()
    rows = [BOARD * (k - 2.5) for k in range(6)]
    seed = 0
    for i, y in enumerate(rows):
        cuts = [-3.6, -0.55, 1.45, 3.6] if i % 2 else [-3.6, -0.62, 0.9, 3.6]
        for x0, x1 in zip(cuts[:-1], cuts[1:]):
            seed += 1
            if abs(y - hy) < BOARD and x0 < hx < x1:
                continue
            board(b, x0 + 0.004, x1 - 0.004, y, seed)
    for s in (-1, 1):
        for k in range(3):
            y = s * (g + 0.095 + 0.18 * k + 0.09)
            for x0, x1 in ((-3.6, -1.0 + 0.5 * k), (-1.0 + 0.5 * k, 3.6)):
                b.box((x1 - x0 - 0.008, 0.172, 0.10), ((x0 + x1) / 2, y, -0.046 - 0.004 * rng.random()), (rng.uniform(-0.01, 0.01), 0, 0), wood, 0.007)
        b.box((7.2, 0.10, 0.16), (0, s * (g + 0.70), -0.075), mat=concrete(), bevel=0.012)
    geo.add("ENV_crossing_deck", b.build("ENV_crossing_deck"), col)

    bad = [y for y in rows if abs(y - hy) < BOARD]
    b = geo.Builder()
    for k, y in enumerate(bad):
        board(b, -3.596, (-0.55 if rows.index(y) % 2 else -0.62) - 0.004, y, 900 + k)
    whole = geo.add("ENV_deck_whole", b.build("ENV_deck_whole"), col)

    # broken state: each board ends in long splinters on both sides of the wheel, stubs hang into the pit
    b = geo.Builder()
    fresh = []

    def splinters(x_e, y, side):
        """Row of tapered shards following the grain; side = direction in which they point."""
        w = BOARD - 0.010
        n = 13
        edges = np.sort(np.concatenate([[0, 1], np.clip(np.linspace(0, 1, n + 1)[1:-1] + rng.normal(0, 0.034, n - 1), 0.015, 0.985)]))
        for a, c in zip(edges[:-1], edges[1:]):
            L = 0.010 + 0.150 * rng.random() ** 3.2
            y0, y1 = y - w / 2 + a * w, y - w / 2 + c * w
            zt, zb = 0.002 - rng.uniform(0, 0.012), -0.094 + rng.uniform(0, 0.030)
            dz = rng.uniform(-0.020, 0.012)
            for lay in range(3):
                za, zb2 = zt + (zb - zt) * lay / 3, zt + (zb - zt) * (lay + 1) / 3
                l = L * rng.uniform(0.35, 1.0)
                ym, zm = (y0 + y1) / 2 + rng.normal(0, 0.002), (za + zb2) / 2 + dz * l / 0.08
                V = [(x_e, y0, za), (x_e, y1, za), (x_e, y1, zb2), (x_e, y0, zb2),
                     (x_e + side * l, ym - 0.0012, zm + 0.0014), (x_e + side * l, ym + 0.0012, zm + 0.0014), (x_e + side * l, ym + 0.0010, zm - 0.0014), (x_e + side * l, ym - 0.0010, zm - 0.0014)]
                b.raw(V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], wood, False)
                fresh.extend([0, 0, 0, 0, 1, 1, 1, 1])

    def tick(n0):
        b.bm.verts.ensure_lookup_table()
        fresh.extend([0] * (len(b.bm.verts) - n0))
    for k, y in enumerate(bad):
        right = (-0.55 if rows.index(y) % 2 else -0.62) - 0.004
        for x0, x1, side in ((-3.596, hx - 0.150 + 0.02 * k, 1), (hx + 0.135 - 0.03 * k, right, -1)):
            n0 = len(b.bm.verts)
            b.box((x1 - x0, BOARD - 0.010, 0.10), ((x0 + x1) / 2, y, -0.048), mat=wood, bevel=0.005)
            tick(n0)
            splinters(x1 if side > 0 else x0, y, side)
        for q in range(3):                                # stubs that hang into the pit
            n0 = len(b.bm.verts)
            sx = -1 if (q + k) % 2 else 1
            b.box((rng.uniform(0.07, 0.13), rng.uniform(0.030, 0.065), rng.uniform(0.018, 0.034)),
                  (hx + sx * rng.uniform(0.060, 0.105), y + rng.uniform(-0.07, 0.07), rng.uniform(-0.105, -0.070)),
                  (rng.uniform(-0.4, 0.4), sx * rng.uniform(0.45, 0.95), rng.uniform(-0.4, 0.4)), wood, 0.003)
            fresh.extend([1] * (len(b.bm.verts) - n0))
    for _ in range(150):                                  # ballast in the pit
        r = rng.uniform(0.016, 0.034)
        n0 = len(b.bm.verts)
        b.box((r * 2, r * 1.6, r * 1.3), (hx + rng.uniform(-0.24, 0.24), hy + rng.uniform(-0.26, 0.26), -0.148 + rng.uniform(-0.012, 0.012)), rng.uniform(0, 3, 3), stone_wet(), r * 0.35)
        tick(n0)
    me = b.build("ENV_deck_broken", weld=0)
    a = me.attributes.new("fresh", "FLOAT", "POINT")
    if len(fresh) == len(me.vertices):
        a.data.foreach_set("value", np.array(fresh, np.float32))
    else:
        raise RuntimeError(f"deck shading data does not match the mesh ({len(fresh)} / {len(me.vertices)})")
    broken = geo.add("ENV_deck_broken", me, col)
    chips = []
    for k in range(26):
        L = rng.uniform(0.018, 0.075) * (1.3 if k < 6 else 0.8)
        w = rng.uniform(0.003, 0.011)
        V = [(-L / 2, -w, -w * .4), (-L / 2, w, -w * .4), (-L / 2, w, w * .4), (-L / 2, -w, w * .4), (L / 2, -w * .15, 0), (L / 2, w * .2, 0), (L / 2, w * .2, w * .15), (L / 2, -w * .15, w * .15)]
        cm = geo.mesh(f"ENV_chip_{k}", V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], wood, False)
        cm.attributes.new("fresh", "FLOAT", "POINT").data.foreach_set("value", np.ones(8, np.float32))
        chips.append(geo.add(f"ENV_chip_{k}", cm, col, (hx, hy, -0.12)))
    return dict(whole=whole, broken=broken, chips=chips)


def stone_wet():
    return M.wet_coat("PitStone", (0.055, 0.052, 0.050), 0.45, coat=0.5, drop_scale=90, density=0.3, drop=0.2)


def ballast(col):
    rng = np.random.default_rng(8)
    st = []
    for k in range(6):
        import bmesh
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.5)
        ax = rng.uniform(0.65, 1.0, 3)
        for v in bm.verts:
            d = mn.noise(v.co * 2.1 + Vector((k * 7, 0, 0))) * 0.35
            v.co = Vector((v.co.x * ax[0], v.co.y * ax[1], v.co.z * ax[2])) * (1 + d)
        me = bpy.data.meshes.new(f"stone{k}")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(stone())
        me.shade_smooth()
        me.set_sharp_from_angle(angle=0.6)
        st.append(me)
    n = 26000
    x = np.where(rng.random(n) < 0.72, rng.uniform(3.3, 26, n), rng.uniform(26, 70, n)) * rng.choice([-1, 1], n)
    y = np.clip(rng.normal(0, 1.35, n), -2.9, 2.9)
    z = -0.17 - 0.16 * np.clip((np.abs(y) - 1.35) / 1.3, 0, 1) + rng.uniform(-0.03, 0.02, n)
    keep = np.abs(np.abs(y) - (C.TRACK_GAUGE / 2 + 0.036)) > 0.10
    P = np.column_stack([x, y, z])[keep]
    m = len(P)
    scatter("ENV_ballast", col, st, P, rng.uniform(0, 6.28, (m, 3)), rng.uniform(0.045, 0.085, m), rng.integers(0, 6, m))


def scatter(name, col, meshes, P, R, S, idx, extra=None):
    """Instance `meshes` on points through a Geometry Nodes modifier (real Cycles instances)."""
    src = geo.collection("SOURCES")
    src.hide_render = True
    lib = bpy.data.collections.new(name + "_lib")
    src.children.link(lib)
    for i, me in enumerate(meshes):
        geo.add(f"{name}_{i:02d}", me, lib)
    pts = bpy.data.meshes.new(name + "_pts")
    pts.vertices.add(len(P))
    pts.vertices.foreach_set("co", np.asarray(P, np.float32).ravel())
    S = np.asarray(S, float)
    S3 = np.repeat(S[:, None], 3, 1) if S.ndim == 1 else S
    for nm, ty, v in (("rot", "FLOAT_VECTOR", R), ("scl", "FLOAT_VECTOR", S3)):
        a = pts.attributes.new(nm, ty, "POINT")
        a.data.foreach_set("vector", np.asarray(v, np.float32).ravel())
    a = pts.attributes.new("idx", "INT", "POINT")
    a.data.foreach_set("value", np.asarray(idx, np.int32))
    o = geo.add(name, pts, col)
    ng = bpy.data.node_groups.new(name + "_gn", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    ci = N.new("GeometryNodeCollectionInfo")
    ci.inputs["Collection"].default_value = lib
    ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True
    iop = N.new("GeometryNodeInstanceOnPoints")
    iop.inputs["Pick Instance"].default_value = True

    def attr(nm, ty):
        a = N.new("GeometryNodeInputNamedAttribute")
        a.data_type = ty
        a.inputs["Name"].default_value = nm
        return a.outputs[0]
    e2r = N.new("FunctionNodeEulerToRotation")
    L.new(attr("rot", "FLOAT_VECTOR"), e2r.inputs[0])
    m2p = N.new("GeometryNodeMeshToPoints")
    L.new(gi.outputs[0], m2p.inputs["Mesh"])
    L.new(m2p.outputs[0], iop.inputs["Points"])
    L.new(ci.outputs[0], iop.inputs["Instance"])
    L.new(attr("idx", "INT"), iop.inputs["Instance Index"])
    L.new(e2r.outputs[0], iop.inputs["Rotation"])
    L.new(attr("scl", "FLOAT_VECTOR"), iop.inputs["Scale"])
    L.new(iop.outputs[0], go.inputs[0])
    o.modifiers.new("scatter", "NODES").node_group = ng
    return o


def crossing(col):
    """Barriers, wig-wag lamps, bell, relay cabinet, signs. Returns animated parts."""
    white, red = M.enamel("SignalWhite", (0.62, 0.64, 0.64)), M.enamel("SignalRed", (0.40, 0.012, 0.018))
    grey, blk = M.painted("PostGrey", (0.13, 0.14, 0.15)), M.black_plastic()
    out = {"boom": [], "lamps": []}
    for side in (1, -1):              # near side (our lane) and far side (mirrored)
        bx, by = C.BARRIER[0] * side, C.BARRIER[1] * side
        r = geo.empty(f"XING_{'near' if side > 0 else 'far'}", col, (bx, by, -0.10), rot=(0, 0, 0 if side > 0 else math.pi))
        b = geo.Builder()
        b.box((0.62, 0.62, 0.14), (0, 0, 0.0), mat=concrete(), bevel=0.02)
        b.box((0.36, 0.34, 1.00), (0, 0, 0.57), mat=grey, bevel=0.02)
        b.box((0.40, 0.38, 0.05), (0, 0, 1.09), mat=grey, bevel=0.015)
        b.box((0.24, 0.012, 0.62), (0, -0.176, 0.58), mat=grey, bevel=0.006)
        b.box((0.03, 0.02, 0.10), (0.08, -0.186, 0.60), mat=blk, bevel=0.004)
        # lamp mast
        mx = -0.52
        b.cyl(0.052, (mx, 0.02, 0.0), (mx, 0.02, 2.95), grey, 24)
        b.cyl(0.10, (mx, 0.02, 0.0), (mx, 0.02, 0.10), grey, 24, bevel=0.01)
        b.box((0.74, 0.05, 0.06), (mx, -0.02, 2.18), mat=grey, bevel=0.01)
        for s in (-1, 1):
            b.lathe([(0, 0), (0.205, 0), (0.205, 0.012), (0, 0.012)], 44, (mx + s * 0.25, -0.075, 2.18), (math.pi / 2, 0, 0), blk)
            b.lathe([(0.108, 0.0), (0.114, 0.0), (0.114, 0.05), (0.108, 0.05)], 36, (mx + s * 0.25, -0.085, 2.18), (math.pi / 2, 0, 0), blk)
            V, F = [], []                                        # hood visor
            for i in range(15):
                a = math.pi * (0.02 + 0.96 * i / 14)
                for y, rr in ((-0.10, 0.116), (-0.30, 0.122)):
                    V.append((mx + s * 0.25 + rr * math.cos(a), y - 0.03 * math.sin(a) * (y < -0.2), 2.18 + rr * math.sin(a)))
            F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(14)]
            b.raw(V, F, blk)
            b.raw([(x * 1.0, y, z + 0.003) for x, y, z in V], [f[::-1] for f in F], blk)
        for a in (0.62, -0.62):                                  # crossbuck
            b.box((1.12, 0.018, 0.145), (mx, -0.045, 2.72), (0, a, 0), white, 0.004)
            b.box((1.12, 0.012, 0.022), (mx, -0.056 - (0.001 if a > 0 else 0), 2.72), (0, a, 0), red, 0.002)
        b.lathe([(0.0, 0.10), (0.05, 0.095), (0.10, 0.06), (0.122, 0.0), (0.112, 0.0), (0.0, 0.02)], 36, (mx, 0.02, 2.96), mat=M.steel("BellSteel", (0.30, 0.30, 0.31), 0.35, 0.3))
        o = geo.add(f"XING_post_{side}", b.build(f"XING_post_{side}"), col, parent=r)
        for s in (-1, 1):
            e = geo.Builder()
            e.lathe([(0, 0.026), (0.05, 0.022), (0.106, 0.0)], 36, (mx + s * 0.25, -0.088, 2.18), (math.pi / 2, 0, 0), None)
            nm = f"XING_lamp_{side}_{s}"
            mt, t = material(f"WigWag_{side}_{s}")
            st = t.value("Strength", 0.0)
            v = t.coord("Object")
            pat = t.voronoi(v, 70)
            em = t.node("ShaderNodeEmission", {"Color": (1.0, 0.012, 0.022, 1), "Strength": st}).outputs[0]
            gl = t.bsdf(color=(0.10, 0.004, 0.006), rough=0.12, coat=1.0, normal=t.bump(pat, 0.6, 0.004))
            t.out(t.node("ShaderNodeAddShader", {0: em, 1: gl}).outputs[0])
            me = e.build(nm)
            me.materials.clear()
            me.materials.append(mt)
            geo.add(nm, me, col, parent=r)
            out["lamps"].append((mt, side, s))
        # boom pivots about local Y; 0 = horizontal across the lane, 90 = raised
        pv = geo.empty(f"XING_boom_pivot_{side}", col, (0.0, 0.215, 1.18), parent=r)
        b = geo.Builder()
        L = 4.05
        for k in range(9):
            w = L / 9
            b.box((w, 0.036, 0.118 - 0.005 * k), (0.12 + w * (k + 0.5), 0, 0), mat=red if k % 2 == 0 else white, bevel=0.006)
        b.box((0.30, 0.07, 0.16), (0.02, 0, 0), mat=grey, bevel=0.015)
        b.box((0.62, 0.09, 0.28), (-0.48, 0, 0), mat=grey, bevel=0.03)     # counterweight
        b.cyl(0.055, (0, -0.06, 0), (0, 0.06, 0), blk, 24, bevel=0.008)
        for k in (2.0, 3.98):                                              # boom lamps
            b.cyl(0.040, (k, -0.03, 0.095), (k, 0.03, 0.095), M.simple("BoomLamp", (0.16, 0.006, 0.010), 0.1, coat=1.0), 20, bevel=0.006)
        bo = geo.add(f"XING_boom_{side}", b.build(f"XING_boom_{side}"), col, parent=pv)
        out["boom"].append(pv)
    # relay cabinet + warning sign + kilometre post
    b = geo.Builder()
    b.box((1.0, 0.55, 1.35), (0, 0, 0.72), mat=grey, bevel=0.02)
    b.box((1.08, 0.63, 0.06), (0, 0, 1.42), mat=grey, bevel=0.015)
    b.box((1.1, 0.7, 0.12), (0, 0, 0.0), mat=concrete(), bevel=0.02)
    for s in (-1, 1):
        b.box((0.46, 0.014, 1.18), (s * 0.24, -0.278, 0.74), mat=grey, bevel=0.005)
        for k in range(6):
            b.box((0.30, 0.02, 0.018), (s * 0.24, -0.286, 1.10 + k * 0.035), (0.5, 0, 0), grey)
    geo.add("XING_cabinet", b.build("XING_cabinet"), col, (5.0, -3.9, -0.32))
    b = geo.Builder()
    b.cyl(0.035, (0, 0, -0.5), (0, 0, 2.55), grey, 20)
    R = 0.52
    tri = lambda r, y: [(r * math.sin(a), y, 2.25 + r * math.cos(a)) for a in (0, 2.0944, 4.18879)]
    for r, y, mt in ((R, -0.040, red), (R * 0.76, -0.046, white)):
        f, k = tri(r, y), tri(r, y + 0.006)
        b.raw(f + k, [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], mt, False)
    for dz in (-0.03, 0.045):
        b.box((0.30, 0.004, 0.024), (0, -0.0485, 2.18 + dz), mat=blk)
    for dx in (-0.10, 0, 0.10):
        b.box((0.026, 0.004, 0.19), (dx, -0.0485, 2.185), mat=blk)
    geo.add("XING_warning", b.build("XING_warning"), col, (-3.75, -31.0, -0.1), (0, 0, -0.05))
    return out


def hut(col):
    """The abandoned keeper's cabin with its cold lantern, cap, garland and memorial plate."""
    hx, hy = C.HUT
    W, D, H = 2.30, 2.60, 2.35
    root = geo.empty("HUT_root", col, (hx, hy, -0.12))
    br, conc = brick(), concrete()
    wood, frame = M.painted("DoorPaint", (0.030, 0.085, 0.090), 0.5, 0.75, 0.6, 0.3), M.painted("FramePaint", (0.30, 0.32, 0.31), 0.5, 0.75, 0.6, 0.3)
    iron = M.steel("RoofIron", (0.12, 0.125, 0.13), 0.85, 0.5)
    b = geo.Builder()
    b.box((W + 0.20, D + 0.20, 0.20), (0, 0, 0.04), mat=conc, bevel=0.02)
    # +X wall (faces the road) has the door; it is assembled from piers so openings are real
    t = 0.22
    b.box((W, t, H), (0, -D / 2 + t / 2, 0.14 + H / 2), mat=br)
    b.box((W, t, H), (0, D / 2 - t / 2, 0.14 + H / 2), mat=br)
    b.box((t, D - 2 * t, H), (-W / 2 + t / 2, 0, 0.14 + H / 2), mat=br)
    fx = W / 2 - t / 2
    dy0, dy1 = -0.86, -0.06                # door opening
    wy0, wy1 = 0.24, 0.80                  # window opening
    b.box((t, D / 2 - t + dy0, H), (fx, (-D / 2 + t + dy0) / 2, 0.14 + H / 2), mat=br)
    b.box((t, wy0 - dy1, H), (fx, (dy1 + wy0) / 2, 0.14 + H / 2), mat=br)
    b.box((t, D / 2 - t - wy1, H), (fx, (wy1 + D / 2 - t) / 2, 0.14 + H / 2), mat=br)
    b.box((t, dy1 - dy0, H - 2.0), (fx, (dy0 + dy1) / 2, 0.14 + 2.0 + (H - 2.0) / 2), mat=br)
    b.box((t, wy1 - wy0, 0.98), (fx, (wy0 + wy1) / 2, 0.14 + 0.49), mat=br)
    b.box((t, wy1 - wy0, H - 1.85), (fx, (wy0 + wy1) / 2, 0.14 + 1.85 + (H - 1.85) / 2), mat=br)
    b.box((t + 0.08, wy1 - wy0 + 0.14, 0.07), (fx + 0.03, (wy0 + wy1) / 2, 0.14 + 0.97), mat=conc, bevel=0.012)
    # door: vertical boards, ledges, strap hinges, latch
    for k in range(6):
        w = (dy1 - dy0 - 0.08) / 6
        b.box((0.035, w - 0.006, 1.93), (fx + 0.03, dy0 + 0.04 + w * (k + 0.5), 0.14 + 0.985), mat=wood, bevel=0.004)
    for z in (0.45, 1.75):
        b.box((0.012, 0.52, 0.045), (fx + 0.054, dy0 + 0.31, z), mat=iron, bevel=0.004)
    b.cyl(0.022, (fx + 0.05, dy1 - 0.12, 1.12), (fx + 0.11, dy1 - 0.12, 1.12), iron, 16)
    b.box((0.02, 0.05, 0.05), (fx + 0.058, dy1 - 0.12, 0.98), mat=iron, bevel=0.006)
    for y in (dy0 + 0.02, dy1 - 0.02):
        b.box((0.09, 0.05, 2.0), (fx + 0.05, y, 0.14 + 1.0), mat=frame, bevel=0.006)
    b.box((0.09, dy1 - dy0, 0.05), (fx + 0.05, (dy0 + dy1) / 2, 2.12), mat=frame, bevel=0.006)
    # window with cracked dark panes
    for y in (wy0 + 0.02, (wy0 + wy1) / 2, wy1 - 0.02):
        b.box((0.05, 0.035, 0.86), (fx + 0.06, y, 0.14 + 1.42), mat=frame, bevel=0.005)
    for z in (1.15, 1.56, 1.97):
        b.box((0.05, wy1 - wy0, 0.035), (fx + 0.06, (wy0 + wy1) / 2, z), mat=frame, bevel=0.005)
    b.box((0.006, wy1 - wy0, 0.84), (fx + 0.05, (wy0 + wy1) / 2, 0.14 + 1.42), mat=M.dark_window())
    # corrugated roof with overhang
    V, F = [], []
    ny, nx = 150, 3
    for i in range(ny + 1):
        y = -D / 2 - 0.28 + (D + 0.56) * i / ny
        for j in range(nx + 1):
            x = -W / 2 - 0.25 + (W + 0.72) * j / nx
            V.append((x, y, 2.60 + 0.20 * (1 - j / nx) + 0.016 * math.sin(i * 2 * math.pi / 5.0)))
    for i in range(ny):
        for j in range(nx):
            a = i * (nx + 1) + j
            F.append((a, a + 1, a + nx + 2, a + nx + 1))
    n = len(V)
    b.raw(V + [(x, y, z - 0.006) for x, y, z in V], F + [tuple(n + q for q in f[::-1]) for f in F], iron)
    for y in (-D / 2 - 0.1, 0, D / 2 + 0.1):
        b.box((W + 0.6, 0.06, 0.09), (0.08, y, 2.60), (0, 0.09, 0), frame, 0.006)
    # gutter with a drip end
    b.tube([(W / 2 + 0.49, -D / 2 - 0.3, 2.555), (W / 2 + 0.49, D / 2 + 0.3, 2.525)], 0.045, iron, 12)
    # lantern bracket on the crossing-side corner
    lx, ly, lz = C.LANTERN[0] - hx, C.LANTERN[1] - hy, C.LANTERN[2] + 0.12
    wall = Vector((W / 2, ly, lz + 0.10))
    b.box((0.02, 0.07, 0.30), wall + Vector((0.01, 0, -0.06)), mat=iron, bevel=0.004)
    b.tube([wall + Vector((0.01, 0, 0.04)), (lx - 0.06, ly, lz + 0.14), (lx, ly, lz + 0.10), (lx + 0.012, ly, lz + 0.045), (lx, ly, lz + 0.012), (lx - 0.016, ly, lz + 0.03)], 0.0085, iron, 12, res=6)
    b.tube([wall + Vector((0.01, 0, -0.18)), (lx - 0.16, ly, lz + 0.03), (lx - 0.10, ly, lz + 0.13)], 0.0065, iron, 10, res=6)
    geo.add("HUT_body", b.build("HUT_body"), col, parent=root)
    # memorial plate beside the lantern
    px, pz, py = W / 2 + 0.012, 1.56, ly - 0.085
    b = geo.Builder()
    b.box((0.016, 0.46, 0.30), (px, py, pz), mat=M.enamel("PlateEnamel", (0.55, 0.58, 0.57)), bevel=0.006)
    b.box((0.018, 0.425, 0.265), (px, py, pz), mat=M.simple("PlateInk", (0.012, 0.024, 0.060), 0.35, coat=0.5), bevel=0.004)
    for sy in (-1, 1):
        for sz in (-1, 1):
            b.cyl(0.007, (px + 0.008, py + sy * 0.215, pz + sz * 0.135), (px + 0.014, py + sy * 0.215, pz + sz * 0.135), iron, 10)
    geo.add("HUT_plate", b.build("HUT_plate"), col, parent=root)
    ink = M.simple("PlateLetters", (0.66, 0.69, 0.68), 0.4)
    from .train import text
    for s, sz, dz in (("J. HALE", 0.060, 0.082), ("CROSSING KEEPER", 0.036, 0.022), ("1961 - 1998", 0.036, -0.030), ("NEVER ONCE LATE", 0.032, -0.084)):
        text("HUT_txt_" + s[:4], s, sz, col, (px + 0.0098, py, pz + dz), (math.pi / 2, 0, math.pi / 2), ink, root, 0.0006)
    # peg, cap and marigold garland (ember colour is the only warm accent in the frame)
    out = {"root": root}
    peg = Vector((W / 2 + 0.05, ly - 0.34, 1.99))
    b = geo.Builder()
    for sg in (-1, 1):                                     # nails that carry the garland
        b.cyl(0.004, (W / 2, py + sg * 0.235, 1.905), (W / 2 + 0.055, py + sg * 0.235, 1.912), iron, 8)
    b.cyl(0.008, peg - Vector((0.05, 0, 0)), peg + Vector((0.05, 0, 0.012)), iron, 12)
    geo.add("HUT_peg", b.build("HUT_peg"), col, parent=root)
    from .characters import cap_mesh
    out["cap"] = geo.add("HUT_cap", cap_mesh("HUT_cap", False), col, peg + Vector((0.020, 0, -0.075)),
                         (Matrix.Rotation(math.radians(52), 3, "Y") @ Matrix.Rotation(math.radians(-90), 3, "Z")).to_euler(), parent=root)   # hung by the band, visor down
    b = geo.Builder()
    rng = np.random.default_rng(2)
    pet = [M.simple(f"Marigold{i}", c, 0.6, sheen=0.3) for i, c in enumerate(((0.42, 0.10, 0.010), (0.50, 0.17, 0.014), (0.28, 0.05, 0.008)))]
    uu = np.linspace(0, 1, 600)                             # flowers threaded at even spacing along the sag
    gy = py + 0.235 * np.sin((uu - 0.5) * math.pi)
    gz = 1.90 - 0.575 * np.maximum(np.cos((uu - 0.5) * math.pi), 0) ** 0.55
    arc = np.concatenate([[0], np.cumsum(np.hypot(np.diff(gy), np.diff(gz)))])
    for i in range(46):
        y, z = (float(np.interp(arc[-1] * i / 45, arc, g)) for g in (gy, gz))
        c = Vector((W / 2 + 0.045, y, z)) + Vector(rng.normal(0, 0.004, 3))
        for ring, (r, k, h) in enumerate(((0.026, 9, 0.0), (0.019, 7, 0.006), (0.011, 5, 0.011))):
            for j in range(k):
                a = 2 * math.pi * j / k + rng.uniform(0, 0.4)
                d = Vector((0.35, math.cos(a), math.sin(a)))
                w = Vector((0, -math.sin(a), math.cos(a))) * r * 0.42
                q = c + Vector((h, 0, 0))
                b.raw([q - w * 0.3, q + d * r * 0.6 - w, q + d * r, q + d * r * 0.6 + w, q + w * 0.3], [(0, 1, 2, 3, 4)], pet[(i + ring) % 3], False)
    geo.add("HUT_garland", b.build("HUT_garland", weld=0), col, parent=root)
    # weeds and a tin with candle stubs at the wall foot
    b = geo.Builder()
    for k, (x, y, h) in enumerate(((0.12, 0.22, 0.10), (0.20, 0.30, 0.06), (0.11, 0.38, 0.13))):
        b.cyl(0.024, (W / 2 + x, y + 0.55, 0.14), (W / 2 + x, y + 0.55, 0.14 + h), M.simple("CandleWax", (0.52, 0.50, 0.46), 0.4, sss=0.2), 20, bevel=0.004)
        b.cyl(0.0016, (W / 2 + x, y + 0.55, 0.14 + h), (W / 2 + x + 0.004, y + 0.55, 0.153 + h), M.simple("Wick", (0.01, 0.01, 0.01), 0.9), 6)
    geo.add("HUT_candles", b.build("HUT_candles"), col, parent=root)
    return out


def poles(col):
    """Leaning timber telegraph poles with sagging wires: strong parallax cues."""
    wood = M.painted("PoleTimber", (0.060, 0.045, 0.034), 0.75, 0.2, 0.8, 0.2)
    wire, cer = M.simple("Wire", (0.010, 0.010, 0.011), 0.5), M.simple("Insulator", (0.30, 0.32, 0.31), 0.15, coat=1.0)
    rng = np.random.default_rng(12)
    b = geo.Builder()
    tops = []
    for y in np.arange(-88, 76, 27.0):
        x = 6.6 + rng.uniform(-0.2, 0.2)
        g = float(ground_h(x, y))
        lean = Vector((rng.uniform(-0.03, 0.03), rng.uniform(-0.02, 0.02), 1)).normalized()
        base, top = Vector((x, y, g - 0.4)), Vector((x, y, g)) + lean * 7.6
        b.cyl(0.135, base, top, wood, 18, r2=0.092)
        arms = []
        for z in (0.35, 0.85):
            c = top - lean * z
            b.box((1.7, 0.09, 0.10), c, mat=wood, bevel=0.008)
            for dx in (-0.75, -0.40, 0.40, 0.75):
                p = c + Vector((dx, 0, 0.05))
                b.lathe([(0.0, 0.14), (0.022, 0.135), (0.036, 0.10), (0.024, 0.085), (0.040, 0.05), (0.018, 0.03), (0.010, 0.0)], 14, p, mat=cer)
                arms.append(p + Vector((0, 0, 0.10)))
        tops.append(arms)
    for a, c in zip(tops[:-1], tops[1:]):
        for p, q in zip(a, c):
            sag = 0.55 + rng.uniform(-0.1, 0.15)
            pts = [p.lerp(q, u) - Vector((0, 0, sag * 4 * u * (1 - u))) for u in np.linspace(0, 1, 15)]
            b.tube(pts, 0.0065, wire, 5, caps=False)
    geo.add("ENV_poles", b.build("ENV_poles", weld=0), col)
    return tops
