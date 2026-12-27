"""Diesel locomotive and two coaches. Train space: nose at x = 0, body extends toward +X,
rail head at z = 0.0, centre line y = 0. The train travels toward -X."""
import math
import numpy as np
import bpy
from mathutils import Vector
from . import geo, materials as M, config as C

HW = C.TRAIN_HALF_W
WR = 0.46


def livery():
    navy = M.painted("LocoBlue", (0.020, 0.052, 0.135), 0.32, 0.25, 0.65, 0.7)
    band = M.painted("LocoBand", (0.52, 0.54, 0.53), 0.35, 0.2, 0.75, 0.6)
    red = M.painted("LocoRed", (0.36, 0.014, 0.020), 0.35, 0.25, 0.6, 0.6)
    under = M.painted("Underframe", (0.020, 0.019, 0.019), 0.65, 0.4, 0.6, 0.2)
    roof = M.painted("Roof", (0.075, 0.082, 0.090), 0.6, 0.3, 0.7, 0.3)
    return navy, band, red, under, roof


def bogie(b, cx, n, mat, steel, wheelbase):
    xs = [cx + (i - (n - 1) / 2) * wheelbase for i in range(n)]
    L = wheelbase * (n - 1) + 1.5
    for s in (-1, 1):
        b.box((L, 0.10, 0.26), (cx, s * 0.98, 0.62), mat=mat, bevel=0.03)
        b.box((L * 0.55, 0.12, 0.16), (cx, s * 1.00, 0.84), mat=mat, bevel=0.03)
        for x in xs:
            b.cyl(0.13, (x, s * 0.99, WR), (x, s * 1.12, WR), mat, 20, bevel=0.015)
            b.box((0.34, 0.14, 0.30), (x, s * 1.0, WR + 0.02), mat=mat, bevel=0.03)
            for dx in (-0.30, 0.30):           # coil springs
                for k in range(6):
                    b.cyl(0.055, (x + dx, s * 1.03, 0.50 + k * 0.05), (x + dx, s * 1.03, 0.522 + k * 0.05), steel, 12)
        for x in (cx - L / 2 + 0.1, cx + L / 2 - 0.1):
            b.tube([(x, s * 1.02, 0.60), (x, s * 1.06, 0.38), (x, s * 0.80, 0.14)], 0.018, mat, 8, res=4)
    return xs


def wheelset(name, col, steel, tread):
    b = geo.Builder()
    for s in (-1, 1):
        y0 = s * (C.TRACK_GAUGE / 2 + 0.035)
        pr = [(0.0, -0.05), (0.10, -0.05), (0.14, -0.022), (0.33, -0.018), (0.375, -0.055), (WR, -0.052), (WR - 0.004, 0.038),
              (WR + 0.028, 0.045), (WR + 0.026, 0.070), (0.37, 0.068), (0.33, 0.022), (0.14, 0.026), (0.10, 0.05), (0.0, 0.05)]
        b.lathe(pr, 56, (0, y0, 0), (s * math.pi / 2, 0, 0), tread)
    b.cyl(0.075, (0, -0.72, 0), (0, 0.72, 0), steel, 16)
    return geo.add(name, b.build(name), col)


def hull(sections, xs):
    """Loft closed (y, z) loops along x."""
    n = len(sections[0])
    V = [(x, y, z) for x, sec in zip(xs, sections) for y, z in sec]
    F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k)
         for i in range(len(xs) - 1) for k in range(n)]
    return V, F


def body_loop(hw, z0, z1, crown=0.42, nseg=10, shoulder=0.30):
    """Cross-section: straight tumblehome sides and curved roof."""
    pts = [(-hw + 0.02, z0), (-hw, z0 + 0.25), (-hw, z1 - shoulder)]
    for k in range(1, nseg):
        a = math.pi * (1 - k / nseg)
        c = math.cos(a)
        pts.append((hw * math.copysign(abs(c) ** 0.62, c), z1 - shoulder + crown * math.sin(a) ** 0.8))
    pts += [(hw, z1 - shoulder), (hw, z0 + 0.25), (hw - 0.02, z0)]
    return pts


def text(name, body, size, col, loc, rot, mat, parent=None, extrude=0.004, align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.size, cu.extrude = body, size, extrude
    cu.align_x, cu.align_y = align, "CENTER"
    cu.materials.append(mat)
    return geo.add(name, cu, col, loc, rot, parent=parent)


def locomotive(col, root):
    navy, band, red, under, roof = livery()
    steel, tread = M.steel("BogieSteel", (0.10, 0.10, 0.10), 0.6), M.steel("Tread", (0.22, 0.22, 0.23), 0.35, 0.38)
    rub, ch, win = M.rubber(), M.steel("Rail_bright", (0.45, 0.45, 0.46), 0.1, 0.25), M.dark_window()
    L = C.LOCO_LEN
    b = geo.Builder()
    # ---- main hull: raked nose, then constant section
    z0, z1 = 0.98, 3.55
    xs, secs = [], []
    for x, hw, top, bottom in ((0.10, HW - 0.13, 2.02, z0 + 0.02), (0.13, HW - 0.09, 2.08, z0), (0.20, HW - 0.05, 2.12, z0)):
        xs.append(x)
        secs.append(body_loop(hw, bottom, top, 0.05, shoulder=0.05))
    V, F = hull(secs, xs)
    n = len(secs[0])
    b.raw(V, F + [tuple(range(n))], navy)
    # nose lower box continues below the windscreen; cab rakes back from z = 2.12
    cab = [(0.20, 2.12, 0.05), (0.34, 2.45, 0.10), (0.62, 3.10, 0.20), (0.78, 3.36, 0.27), (0.98, 3.50, 0.30), (1.4, z1, 0.30)]
    xs, secs = [], []
    for x, top, sh in cab:
        xs.append(x)
        secs.append(body_loop(HW - 0.05 + 0.05 * min(1, (x - 0.2) / 0.5), z0, top, 0.05 + sh * 0.6, shoulder=max(0.05, sh)))
    for x in np.linspace(2.0, L, 10):
        xs.append(x)
        secs.append(body_loop(HW, z0, z1, 0.30, shoulder=0.30))
    V, F = hull(secs, xs)
    b.raw(V, F + [tuple(range((len(xs) - 1) * n, len(xs) * n))[::-1]], navy)
    # ---- windscreens follow the rake
    rake = Vector((0.62 - 0.34, 0, 3.10 - 2.45)).normalized()
    nrm = Vector((-rake.z, 0, rake.x))
    ang = math.atan2(rake.x, rake.z)
    for s in (-1, 1):
        c = Vector((0.475, s * 0.62, 2.775)) + nrm * 0.02
        b.box((0.05, 1.06, 0.74), c, (0, ang, 0), rub, 0.02, 3)
        b.box((0.05, 0.94, 0.62), c + nrm * 0.012, (0, ang, 0), win, 0.018, 3)
        p = c + nrm * 0.055 + rake * -0.33 + Vector((0, s * 0.22, 0))     # wiper
        b.cyl(0.022, p - nrm * 0.03, p + nrm * 0.01, rub, 12)
        q = p + rake * 0.46 + Vector((0, -s * 0.36, 0))
        b.tube([p, p.lerp(q, 0.5) + nrm * 0.02, q], 0.007, rub, 8, res=4)
        b.box((0.010, 0.016, 0.50), q - rake * 0.02 - nrm * 0.012, (s * 0.35, ang, 0), rub, 0.003)
        # cab side window and door
        b.box((0.62, 0.03, 0.52), (1.55, s * (HW + 0.002), 2.78), mat=rub, bevel=0.012)
        b.box((0.54, 0.03, 0.44), (1.55, s * (HW + 0.008), 2.78), mat=win, bevel=0.012)
        for x in (2.25, 2.95):
            b.box((0.02, 0.02, 1.95), (x, s * (HW + 0.004), 2.15), mat=under)
        b.box((0.68, 0.02, 0.02), (2.60, s * (HW + 0.004), 3.12), mat=under)
        b.box((0.44, 0.03, 0.50), (2.60, s * (HW + 0.004), 2.76), mat=win, bevel=0.012)
        for x in (2.17, 3.03):
            b.tube([(x, s * (HW + 0.01), 1.35), (x, s * (HW + 0.06), 1.42), (x, s * (HW + 0.06), 2.65), (x, s * (HW + 0.01), 2.72)], 0.014, ch, 8, res=3)
        for k in range(4):
            b.box((0.60, 0.16, 0.03), (2.60, s * (HW - 0.06), 0.30 + 0.20 * k), mat=under, bevel=0.006)
        # louvres and panel seams down the engine room
        for x0 in np.arange(3.9, L - 1.4, 2.35):
            for k in range(13):
                b.box((1.5, 0.018, 0.045), (x0 + 0.75, s * (HW + 0.004), 2.02 + k * 0.088), (s * 0.55, 0, 0), roof)
            b.box((0.014, 0.012, 2.1), (x0 - 0.36, s * (HW + 0.002), 2.15), mat=under)
        # waist band and red sole bar
        b.box((L - 0.55, 0.012, 0.24), (L / 2 + 0.30, s * (HW + 0.001), 1.72), mat=band)
        b.box((L - 0.45, 0.014, 0.10), (L / 2 + 0.25, s * (HW - 0.004), 1.06), mat=red)
    # ---- nose: visibility panel, lamps, number, handrails
    b.box((0.03, 2.30, 0.46), (0.092, 0, 1.70), mat=band, bevel=0.010)
    for k in range(-4, 5):                                   # hazard chevrons
        for s in (-1, 1):
            if abs(k) % 2 == 0:
                b.box((0.010, 0.120, 0.24), (0.082, k * 0.25, 1.315), (math.radians(28) * (1 if k > 0 else -1 if k < 0 else 0), 0, 0), red)
                break
    b.box((0.03, 2.34, 0.05), (0.09, 0, 1.44), mat=under, bevel=0.01)
    b.box((0.06, 0.52, 0.30), (0.72, 0, 3.40), (0, ang * 0.7, 0), rub, 0.03)
    for s in (-1, 1):
        b.lathe([(0.105, 0), (0.120, 0.02), (0.120, 0.05), (0.098, 0.05), (0.090, 0.0)], 40, (0.690, s * 0.125, 3.415), (0, -math.pi / 2 + ang * 0.7, 0), ch)
        b.box((0.09, 0.46, 0.27), (0.085, s * 0.92, 1.70), mat=rub, bevel=0.03, seg=3)
        for dy in (-0.105, 0.105):
            b.lathe([(0.088, 0), (0.100, 0.015), (0.100, 0.035), (0.082, 0.035), (0.075, 0.0)], 36, (0.045, s * 0.92 + dy, 1.70), (0, -math.pi / 2, 0), ch)
        b.tube([(0.09, s * 0.55, 1.98), (0.02, s * 0.55, 2.0), (0.02, s * 1.10, 2.0), (0.09, s * 1.10, 1.98)], 0.013, ch, 8, res=4)
        # buffers
        b.cyl(0.105, (0.10, s * 0.87, 1.02), (-0.20, s * 0.87, 1.02), under, 28, bevel=0.01)
        b.cyl(0.070, (-0.18, s * 0.87, 1.02), (-0.42, s * 0.87, 1.02), ch, 24)
        b.lathe([(0, 0.02), (0.12, 0.018), (0.215, 0.004), (0.225, -0.008), (0.215, -0.030), (0.07, -0.04)], 44, (-0.43, s * 0.87, 1.02), (0, -math.pi / 2, 0), M.steel("Buffer", (0.20, 0.20, 0.20), 0.35, 0.35))
        # brake and air hoses
        for k, dy in enumerate((0.30, 0.44)):
            b.tube([(0.08, s * dy, 0.86), (-0.10, s * dy, 0.84), (-0.17, s * (dy + 0.01), 0.62), (-0.10, s * (dy + 0.02), 0.44)], 0.024, rub, 12, res=6)
            b.cyl(0.032, (0.08, s * dy, 0.86), (-0.02, s * dy, 0.86), red if k else ch, 12)
    # buffer beam, coupling hook and link
    b.box((0.22, 2.62, 0.42), (0.18, 0, 0.98), mat=red, bevel=0.02)
    b.box((0.16, 0.16, 0.24), (0.03, 0, 1.02), mat=under, bevel=0.02)
    b.tube([(0.02, 0, 1.02), (-0.16, 0, 1.03), (-0.26, 0, 0.98), (-0.25, 0, 0.90), (-0.17, 0, 0.90)], 0.034, under, 12, res=6)
    for s in (-1, 1):
        b.tube([(-0.20, s * 0.055, 0.96), (-0.24, s * 0.06, 0.74), (-0.21, s * 0.05, 0.55), (-0.21, 0, 0.50)], 0.021, under, 10, res=6)
    # snow plough
    for s in (-1, 1):
        V = [(-0.12, 0, 0.12), (-0.12, 0, 0.66), (0.42, s * 1.30, 0.66), (0.42, s * 1.30, 0.12),
             (-0.09, 0, 0.12), (-0.02, 0, 0.66), (0.50, s * 1.30, 0.66), (0.45, s * 1.30, 0.12)]
        b.raw(V, [(0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (3, 7, 4, 0), (2, 6, 7, 3)], under, False)
        for k in range(5):
            y = s * (0.2 + 0.24 * k)
            x = -0.12 + 0.415 * abs(y)
            b.box((0.012, 0.11, 0.40), (x - 0.012, y, 0.40), (0, 0, s * math.atan2(0.54, 1.30)), band if k % 2 else red)
    # roof furniture
    for x, w, l, h in ((3.4, 1.0, 1.3, 0.16), (6.2, 1.3, 2.4, 0.22), (9.6, 1.3, 2.4, 0.22), (12.2, 0.9, 1.0, 0.18)):
        b.box((l, w, h), (x, 0, 3.60 + h / 2), mat=roof, bevel=0.03)
    for s in (-1, 1):                                        # horns
        b.lathe([(0.016, 0.0), (0.020, 0.18), (0.034, 0.30), (0.085, 0.38), (0.088, 0.385), (0.030, 0.30)], 24, (1.55, s * 0.20, 3.76), (0, -math.pi / 2, 0), ch)
        b.box((0.2, 0.05, 0.14), (1.45, s * 0.20, 3.68), mat=under, bevel=0.01)
    b.box((3.6, 2.3, 0.62), (L / 2, 0, 0.66), mat=under, bevel=0.06)
    o = geo.add("LOCO_body", b.build("LOCO_body"), col, parent=root)
    m = geo.Builder()
    ax = bogie(m, 3.1, 2, under, steel, 2.3) + bogie(m, L - 3.0, 2, under, steel, 2.3)
    geo.add("LOCO_bogies", m.build("LOCO_bogies"), col, parent=root)
    white = M.emitter("NumberInk", (0.80, 0.84, 0.86), 0.25)
    text("LOCO_number", "4117", 0.24, col, (0.070, 0, 1.70), (math.pi / 2, 0, -math.pi / 2), M.simple("NumberPaint", (0.02, 0.03, 0.06), 0.5), root)
    text("LOCO_side_no", "4117", 0.30, col, (3.35, -HW - 0.014, 1.40), (math.pi / 2, 0, 0), white, root)
    # lamp lenses (emissive) - separate so exposure and glare can be tuned
    e = geo.Builder()
    hot = M.emitter("TrainLamp", (1.0, 0.93, 0.80), 90)
    for s in (-1, 1):
        e.cyl(0.092, (0.655, s * 0.125, 3.428), (0.662, s * 0.125, 3.425), hot, 32)
        e.cyl(0.074, (0.022, s * 0.815, 1.70), (0.030, s * 0.815, 1.70), hot, 32)
    geo.add("LOCO_lamps", e.build("LOCO_lamps"), col, parent=root)
    e = geo.Builder()
    for s in (-1, 1):
        e.cyl(0.070, (0.022, s * 1.025, 1.70), (0.030, s * 1.025, 1.70), M.emitter("MarkerLamp", (0.55, 0.75, 1.0), 9), 32)
    geo.add("LOCO_markers", e.build("LOCO_markers"), col, parent=root)
    return ax, steel, tread


def coach(col, root, x0, idx, last):
    navy, band, red, under, roof = livery()
    steel, rub = M.steel("BogieSteel"), M.rubber()
    glow = M.material("CoachWindow")
    if glow[1]:       # fluorescent compartment wall behind the passengers
        t = glow[1]
        x, y, z = t.sep(t.coord("Object"))
        lum = t.add(t.rng(z, 2.05, 2.72, 0.42, 0.85), t.mul(t.rng(t.absn(t.sub(z, 2.655)), 0.022, 0.010), 2.2))
        lum = t.mul(lum, t.rng(t.math("SINE", t.mul(x, 9.0)), -1, 1, 0.82, 1.0))
        em = t.node("ShaderNodeEmission", {"Color": (0.86, 0.95, 1.0, 1), "Strength": t.mul(lum, 1.5)}).outputs[0]
        t.out(em)
    pane = M.material("CoachPane")
    if pane[1]:
        t = pane[1]
        nrm = t.bump(M.droplets(t, t.coord("Object"), 90, 0.5), 0.5, 0.004)
        fr = t.node("ShaderNodeFresnel", {"IOR": 1.5, "Normal": nrm}).outputs[0]
        t.out(t.node("ShaderNodeMixShader", {0: t.add(t.mul(fr, 0.9), 0.03), 1: t.node("ShaderNodeBsdfTransparent", {"Color": (0.80, 0.86, 0.88, 1)}).outputs[0],
                                             2: t.node("ShaderNodeBsdfGlossy", {"Roughness": 0.05, "Normal": nrm}).outputs[0]}).outputs[0])
    dim = M.emitter("CoachPassenger", (0.62, 0.50, 0.52), 0.075)
    hair = M.emitter("CoachHair", (0.5, 0.5, 0.6), 0.018)
    cloth = M.emitter("CoachSeat", (0.20, 0.42, 0.95), 0.10)
    curtain = M.emitter("CoachCurtain", (0.9, 0.14, 0.26), 0.16)
    phone = M.emitter("CoachPhone", (0.55, 0.78, 1.0), 9.0)
    rng = np.random.default_rng(300 + idx)
    L = C.COACH_LEN
    b = geo.Builder()
    xs = [x0, x0 + 0.05] + list(np.linspace(x0 + 0.2, x0 + L - 0.2, 8)) + [x0 + L - 0.05, x0 + L]
    secs = [body_loop(HW - (0.05 if i in (0, len(xs) - 1) else 0), 0.95, 3.50, 0.34, shoulder=0.34) for i in range(len(xs))]
    V, F = hull(secs, xs)
    n = len(secs[0])
    b.raw(V, F + [tuple(range(n)), tuple(range((len(xs) - 1) * n, len(xs) * n))[::-1]], navy)
    for s in (-1, 1):
        b.box((L - 0.3, 0.012, 0.98), (x0 + L / 2, s * (HW + 0.001), 2.36), mat=band)
        b.box((L - 0.2, 0.014, 0.08), (x0 + L / 2, s * (HW + 0.002), 1.14), mat=red)
        for k in range(8):
            x = x0 + 1.9 + k * (L - 3.8) / 7
            b.box((1.18, 0.03, 0.78), (x, s * (HW + 0.004), 2.38), mat=rub, bevel=0.03)
            wy = lambda d: s * (HW + d)
            b.box((1.08, 0.004, 0.68), (x, wy(0.021), 2.38), mat=glow[0])
            for q in (-0.36, 0.24):                          # seat backs, passengers, all of them looking down
                b.box((0.40, 0.012, 0.34), (x + q + 0.06, wy(0.026), 2.17), mat=cloth, bevel=0.05)
                if rng.random() < 0.62:
                    px, pz, tilt = x + q + rng.uniform(-0.03, 0.05), 2.385 + rng.uniform(-0.02, 0.03), rng.uniform(0.02, 0.05)
                    b.lathe([(0, -1), (0.55, -0.86), (0.86, -0.4), (1, 0.1), (0.86, 0.62), (0.5, 0.92), (0, 1)], 20, (px + tilt, wy(0.034), pz), mat=dim, scale=(0.078, 0.007, 0.105))
                    b.lathe([(0, -0.2), (0.9, -0.1), (1.04, 0.2), (0.9, 0.75), (0.5, 1.04), (0, 1.1)], 20, (px + tilt * 0.6, wy(0.036), pz + 0.012), mat=hair, scale=(0.080, 0.007, 0.105))
                    b.lathe([(0, -1), (0.98, -0.95), (1, 0.1), (0.8, 0.55), (0.34, 0.80), (0.28, 1.1), (0, 1.1)], 24, (px, wy(0.034), pz - 0.215), mat=dim, scale=(0.185, 0.008, 0.125))
                    if rng.random() < 0.7:
                        b.box((0.050, 0.004, 0.085), (px + 0.13, wy(0.042), pz - 0.20), (0, 0.35, 0), mat=phone, bevel=0.006)
            for q in (-1, 1):                                # drawn-back curtains
                for j in range(4):
                    b.cyl(0.013, (x + q * (0.525 - 0.022 * j), wy(0.030), 2.05), (x + q * (0.525 - 0.018 * j), wy(0.030), 2.715), curtain, 10)
            b.box((1.10, 0.003, 0.70), (x, wy(0.047), 2.38), mat=pane[0])
            for (dx, dz, sx, sz) in ((0, 0.355, 1.16, 0.035), (0, -0.355, 1.16, 0.035), (0.555, 0, 0.035, 0.74), (-0.555, 0, 0.035, 0.74), (0, 0.17, 1.10, 0.018)):
                b.box((sx, 0.058, sz), (x + dx, wy(0.026), 2.38 + dz), mat=rub, bevel=0.008)
        for x in (x0 + 0.72, x0 + L - 0.72):
            b.box((0.74, 0.022, 2.0), (x, s * (HW + 0.002), 2.10), mat=red, bevel=0.01)
            b.box((0.40, 0.03, 0.62), (x, s * (HW + 0.006), 2.42), mat=glow[0], bevel=0.03)
            for d in (-0.44, 0.44):
                b.tube([(x + d, s * (HW + 0.01), 1.3), (x + d, s * (HW + 0.055), 1.36), (x + d, s * (HW + 0.055), 2.2), (x + d, s * (HW + 0.01), 2.26)], 0.012, steel, 8, res=3)
            for k in range(3):
                b.box((0.7, 0.20, 0.03), (x, s * (HW - 0.05), 0.40 + 0.22 * k), mat=under, bevel=0.005)
    b.box((L - 6.5, 2.2, 0.5), (x0 + L / 2, 0, 0.68), mat=under, bevel=0.05)
    b.box((C.COUPLING + 0.2, 1.1, 1.9), (x0 - C.COUPLING / 2, 0, 2.0), mat=rub, bevel=0.05)
    for k in range(5):
        b.box((0.7, 0.6, 0.12), (x0 + 1.6 + k * 2.9, 0, 3.56), mat=roof, bevel=0.03)
    ax = bogie(b, x0 + 2.6, 2, under, steel, 2.1) + bogie(b, x0 + L - 2.6, 2, under, steel, 2.1)
    if last:
        for s in (-1, 1):
            b.cyl(0.085, (x0 + L, s * 1.0, 1.35), (x0 + L + 0.05, s * 1.0, 1.35), M.emitter("TrainTail", (1.0, 0.010, 0.015), 60), 28)
    geo.add(f"COACH_{idx}", b.build(f"COACH_{idx}"), col, parent=root)
    return ax


def build(col):
    root = geo.empty("TRAIN_root", col)
    ax, steel, tread = locomotive(col, root)
    x = C.LOCO_LEN + C.COUPLING
    for i in range(C.COACHES):
        ax += coach(col, root, x, i + 1, i == C.COACHES - 1)
        x += C.COACH_LEN + C.COUPLING
    ws = wheelset("WHEELSET", col, steel, tread)
    wheels = []
    for i, a in enumerate(ax):
        o = ws if i == 0 else geo.add(f"WHEELSET_{i}", ws.data, col)
        o.location, o.parent = (a, 0, WR), root
        wheels.append(o)
    body = bpy.data.objects["LOCO_body"]
    for o in list(root.children):                                               # number, lamps and markers sit on the body, not on the axles
        if o.name.startswith("LOCO_") and o.name not in ("LOCO_body", "LOCO_bogies"):
            o.parent = body
    cars = [body] + [bpy.data.objects[f"COACH_{i + 1}"] for i in range(C.COACHES)]
    return dict(root=root, cars=cars, wheels=wheels, length=x - C.COUPLING)
