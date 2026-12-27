"""City bicycle: accurate 700C geometry, separate steering, wheels, crank and pedals.

Bicycle space: x right, y forward, z up, origin on the road below the bottom bracket.
"""
import math
import numpy as np
import bpy
from mathutils import Matrix, Vector
from . import geo, materials as M, config as C

R = 0.345
REAR, FRONT, BB = Vector((0, -0.45, R)), Vector((0, 0.63, R)), Vector((0, 0.0, 0.285))
HEAD_LO, HEAD_HI = Vector((0, 0.470, 0.660)), Vector((0, 0.397, 0.860))
AXIS = (HEAD_HI - HEAD_LO).normalized()
BAR_C = Vector((0, 0.42, 1.065))
GRIP_L = [(-0.205, 0.413, 1.094), (-0.335, 0.350, 1.088)]
CRANK, PEDAL_X = 0.17, 0.125
GEAR = 5.0                      # metres travelled per crank revolution


def attach(o, parent):
    bpy.context.view_layer.update()
    o.parent = parent
    o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def wheel(name, col, teeth=False):
    b = geo.Builder()
    rub, al, ch = M.rubber(), M.alloy(), M.chrome()
    tyre = [(R - 0.034 + 0.021 * math.cos(a) + 0.0, 0.021 * math.sin(a)) for a in np.linspace(-2.2, 2.2, 15)]
    tyre = [(r + 0.013, z) for r, z in tyre]
    b.lathe(tyre, 96, rot=(0, math.pi / 2, 0), mat=rub)
    rim = [(0.313, -0.0105), (0.318, -0.0125), (0.305, -0.0125), (0.296, -0.006), (0.294, 0.0),
           (0.296, 0.006), (0.305, 0.0125), (0.318, 0.0125), (0.313, 0.0105)]
    b.lathe(rim, 96, rot=(0, math.pi / 2, 0), mat=al)
    for a in np.arange(0, 360, 4.0):  # tread: centre bars and shoulder lugs
        for sx, w, off, dr in ((-1, 0.0062, 0.0, 0.0002), (1, 0.0062, 2.0, 0.0002), (-1.95, 0.0048, 2.0, 0.0042), (1.95, 0.0048, 0.0, 0.0042)):
            t = math.radians(a + off)
            r = R - dr
            b.box((w, 0.0135, 0.0022), (sx * 0.0062, r * math.cos(t), r * math.sin(t)), (t - math.pi / 2, 0, 0), rub)
    tape = M.simple("SidewallTape", (0.42, 0.43, 0.42), 0.35)
    for s in (-1, 1):                 # reflective sidewall line and bead
        b.lathe([(0.3235, s * 0.0198), (0.3275, s * 0.0207), (0.3315, s * 0.0205)], 96, rot=(0, math.pi / 2, 0), mat=tape)
        b.lathe([(0.3140, s * 0.0135), (0.3165, s * 0.0160), (0.3190, s * 0.0165)], 96, rot=(0, math.pi / 2, 0), mat=rub)
    b.cyl(0.017, (-0.030, 0, 0), (0.030, 0, 0), ch, 20, bevel=0.002)
    for s in (-1, 1):
        b.cyl(0.029, (s * 0.026, 0, 0), (s * 0.030, 0, 0), ch, 24)
        for k in range(16):  # 3-cross lacing
            a = 2 * math.pi * k / 16 + (0 if s > 0 else math.pi / 16)
            h = a + (1 if k % 2 else -1) * 1.15
            b.cyl(0.00115, (s * 0.028, 0.026 * math.cos(h), 0.026 * math.sin(h)),
                  (s * 0.004, 0.297 * math.cos(a), 0.297 * math.sin(a)), ch, 5, caps=False)
    b.cyl(0.0045, (-0.062, 0, 0), (0.062, 0, 0), ch, 10)
    for s in (-1, 1):
        b.cyl(0.0085, (s * 0.063, 0, 0), (s * 0.071, 0, 0), ch, 6)
        b.lathe([(0.0, 0.006), (0.005, 0.005), (0.0062, 0.0)], 12, (s * 0.071, 0, 0), (0, s * math.pi / 2, 0), ch)
        for k in range(16):           # nipples
            a = 2 * math.pi * k / 16 + (0 if s > 0 else math.pi / 16)
            b.cyl(0.0019, (s * 0.004, 0.284 * math.cos(a), 0.284 * math.sin(a)), (s * 0.002, 0.2965 * math.cos(a), 0.2965 * math.sin(a)), al, 6)
    b.box((0.003, 0.012, 0.035), (0.0, 0.0, 0.312), (0, 0, 0), ch)  # valve
    b.box((0.055, 0.004, 0.022), (0, 0, 0.17), mat=M.emitter("SpokeReflector", (1.0, 0.95, 0.85), 0.05), bevel=0.001)
    return geo.add(name, b.build(name), col)


def fender(b, centre, a0, a1, mat, stays):
    n = 36
    prof = [(-0.027, -0.012), (-0.022, -0.003), (-0.011, 0.002), (0, 0.003), (0.011, 0.002), (0.022, -0.003), (0.027, -0.012)]
    V, F = [], []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        for x, h in prof:
            r = R + 0.024 + h
            V.append((x, centre.y + r * math.cos(a), centre.z + r * math.sin(a)))
    k = len(prof)
    for i in range(n):
        for j in range(k - 1):
            F.append((i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j))
    b.raw(V, F, mat)
    b.raw([(x, y - (y - centre.y) * 0.006, z - (z - centre.z) * 0.006) for x, y, z in V], [f[::-1] for f in F], mat)
    for deg in stays:
        a = math.radians(deg)
        for s in (-1, 1):
            b.cyl(0.0024, (s * 0.055, centre.y, centre.z),
                  (s * 0.026, centre.y + (R + 0.014) * math.cos(a), centre.z + (R + 0.014) * math.sin(a)), M.chrome(), 6)


def stripe(b, centre, a0, a1, mat):
    """Two thin lining stripes that follow the mudguard."""
    n = 40
    for x0, x1, h in ((-0.0135, -0.0110, 0.0022), (0.0110, 0.0135, 0.0022)):
        V = []
        for i in range(n + 1):
            a = math.radians(a0 + 3 + (a1 - a0 - 6) * i / n)
            for x in (x0, x1):
                hh = np.interp(abs(x), (0, 0.011, 0.022), (0.003, 0.002, -0.003))
                r = R + 0.0244 + hh
                V.append((x, centre.y + r * math.cos(a), centre.z + r * math.sin(a)))
        b.raw(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], mat)


def calliper(b, wheel_c, up, fwd, mats):
    """Dual-pivot rim brake: up = direction from the hub to the brake, fwd = side it is bolted on."""
    al, bk, rub, ch = mats
    up, fwd = Vector(up).normalized(), Vector(fwd).normalized()
    X = Vector((1, 0, 0))
    at = lambda x, r, f: wheel_c + up * r + fwd * f + X * x
    b.cyl(0.0040, at(0, 0.385, -0.030), at(0, 0.385, 0.026), ch, 12)
    b.cyl(0.0085, at(0, 0.385, 0.012), at(0, 0.385, 0.024), ch, 6)
    for s in (-1, 1):
        rad = [0.0080] * 5 + [0.0068] * 5 + [0.0055] * 6
        pts = [at(-s * 0.010, 0.402, 0.013), at(s * 0.016, 0.396, 0.013), at(s * 0.040, 0.366, 0.012), at(s * 0.036, 0.322, 0.010)]
        b.tube(pts, np.interp(np.linspace(0, 1, 16), np.linspace(0, 1, len(rad)), rad), al, 12, res=5)
        b.tube([at(-s * 0.010, 0.402, 0.013), at(-s * 0.030, 0.414, 0.012), at(-s * 0.048, 0.412, 0.011)], 0.0045, al, 10, res=5)
        # shoe holder and pad against the rim wall
        side = fwd.cross(up).normalized()
        tang = up.cross(X).normalized()
        c = at(s * 0.0205, 0.306, 0.006)
        q = Matrix((X, tang, up)).transposed().to_quaternion()
        b.box((0.0080, 0.052, 0.012), c, q, rub, 0.002)
        b.box((0.0050, 0.054, 0.014), c + X * (s * 0.0060), q, bk, 0.0015)
        b.cyl(0.0042, c + X * (s * 0.004), at(s * 0.044, 0.318, 0.010), ch, 10)


def chain(b, c0, r0, c1, r1, x, mat):
    """Roller chain wrapped round two sprockets in the plane x = const."""
    c0, c1 = Vector(c0), Vector(c1)
    d = Vector((0, c1.y - c0.y, c1.z - c0.z))
    L, base = d.length, math.atan2(d.z, d.y)
    al = math.acos((r0 - r1) / L)
    path = []
    for a in np.linspace(base + al, base + 2 * math.pi - al, 60):
        path.append((c0.y + r0 * math.cos(a), c0.z + r0 * math.sin(a)))
    for a in np.linspace(base - al, base + al, 24):
        path.append((c1.y + r1 * math.cos(a), c1.z + r1 * math.sin(a)))
    P = np.array(path + path[:1])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = int(round(s[-1] / 0.0127))
    q = np.linspace(0, s[-1], n, endpoint=False)
    Y, Z = np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])
    for i in range(n):
        j = (i + 1) % n
        ang = math.atan2(Z[j] - Z[i], Y[j] - Y[i])
        b.cyl(0.0040, (x - 0.0045, Y[i], Z[i]), (x + 0.0045, Y[i], Z[i]), mat, 8)
        off = 0.0038 if i % 2 else 0.0052
        for sx in (-1, 1):
            b.box((0.0011, 0.0205, 0.0086), (x + sx * off, (Y[i] + Y[j]) / 2, (Z[i] + Z[j]) / 2), (ang, 0, 0), mat, 0.0005, 1)


def toothed(b, r, teeth, x, w, mat):
    for k in range(teeth):
        a = 2 * math.pi * k / teeth
        b.box((w, 0.0062, 0.0085), (x, r * math.cos(a), r * math.sin(a)), (a - math.pi / 2, 0, 0), mat, 0.0012, 1)


SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc",
       "8": "abcdefg", "9": "abcdfg", " ": "", "-": "g"}


def build(col):
    paint, ch, al, bk, rub = M.frame_paint(), M.chrome(), M.alloy(), M.black_plastic(), M.rubber()
    grip = M.leather()
    root = geo.empty("BIKE_root", col)
    out = {"root": root}

    # ---- main frame ----
    b = geo.Builder()
    seat_top = Vector((0, -0.175, 0.80))
    b.cyl(0.0190, HEAD_LO, HEAD_HI, paint, 28)
    for z in (HEAD_LO, HEAD_HI):
        b.cyl(0.0225, z - AXIS * 0.006, z + AXIS * 0.006, ch, 28, bevel=0.002)
    b.cyl(0.0165, BB, seat_top, paint, 24)
    b.cyl(0.0150, HEAD_LO + AXIS * 0.155, Vector((0, -0.158, 0.755)), paint, 24)
    b.cyl(0.0185, HEAD_LO + AXIS * 0.035, BB, paint, 24)
    b.cyl(0.022, (-0.036, 0, BB.z), (0.036, 0, BB.z), paint, 28, bevel=0.002)
    for s in (-1, 1):
        b.tube([(s * 0.018, 0, BB.z), (s * 0.034, -0.10, 0.295), (s * 0.058, -0.42, R - 0.005), (s * 0.060, -0.45, R)], 0.0095, paint, 14, res=6)
        b.tube([(s * 0.014, -0.165, 0.765), (s * 0.040, -0.22, 0.68), (s * 0.058, -0.44, R + 0.02), (s * 0.060, -0.45, R)], 0.0070, paint, 12, res=6)
    b.cyl(0.0132, seat_top, (0, -0.218, 0.872), ch, 20)
    b.cyl(0.0205, seat_top - Vector((0, -0.006, 0.018)), seat_top + Vector((0, -0.004, 0.010)), al, 20, bevel=0.002)
    # brazed lugs, seat cluster, cable stops, head badge, lining
    line = M.lining()
    for p, q in ((HEAD_LO + AXIS * 0.155, Vector((0, -0.158, 0.755))), (HEAD_LO + AXIS * 0.035, BB)):
        d = (q - p).normalized()
        b.cyl(0.0205, p + d * 0.012, p + d * 0.052, paint, 24, r2=0.0192, bevel=0.0015)
        b.cyl(0.0190, p + d * 0.052, p + d * 0.056, line, 24)
        b.cyl(0.0205, q - d * 0.050, q - d * 0.014, paint, 24, r2=0.0205, bevel=0.0015)
    for z in (0.030, 0.150):
        b.cyl(0.0218, HEAD_LO + AXIS * (z - 0.016), HEAD_LO + AXIS * (z + 0.016), paint, 28, bevel=0.002)
    b.cyl(0.0198, BB + Vector((0, -0.170, 0.500)), BB + Vector((0, -0.183, 0.535)), paint, 24, bevel=0.002)
    ds = (BB - (HEAD_LO + AXIS * 0.035)).normalized()
    for u in (0.20, 0.215, 0.30, 0.315):                       # two lining bands on the down tube
        c = HEAD_LO + AXIS * 0.035 + ds * u
        b.cyl(0.0188, c, c + ds * (0.004 if u in (0.20, 0.315) else 0.0015), line, 28)
    badge = HEAD_LO + AXIS * 0.095 + Vector((0, 0.0188, 0.007))
    b.lathe([(0.0, 0.0030), (0.010, 0.0026), (0.0125, 0.0010), (0.0125, -0.002)], 24, badge, (-math.pi / 2 + 0.35, 0, 0), ch, scale=(0.8, 1.25, 1))
    # drivetrain: sprocket, chain and an open guard so the works can be seen
    cs = M.chain_steel()
    chain(b, BB, 0.0905, REAR, 0.0385, 0.064, cs)
    b2 = geo.Builder()
    toothed(b2, 0.0385, 18, 0.0, 0.0024, cs)
    b2.lathe([(0.014, -0.0012), (0.0375, -0.0012), (0.0375, 0.0012), (0.014, 0.0012)], 36, rot=(0, math.pi / 2, 0), mat=cs)
    geo.add("BIKE_sprocket", b2.build("BIKE_sprocket"), col, (0.064, REAR.y, REAR.z), parent=root)
    guard, F = [], []
    arc = [(BB.y + 0.112 * math.cos(a), BB.z + 0.112 * math.sin(a)) for a in np.linspace(math.radians(-12), math.radians(100), 22)] + [(-0.10, 0.400), (-0.20, 0.404), (-0.30, 0.404), (-0.385, 0.398)]
    for y, z in arc:
        cy, cz = BB.y, BB.z
        inner = 0.80 if y > -0.03 else 0.93
        guard += [(0.0740, y, z), (0.0775, y, z - 0.002), (0.0775, cy + (y - cy) * (inner if y > -0.03 else 1), cz + (z - cz) * inner - (0 if y > -0.03 else 0.016))]
    for i in range(len(arc) - 1):
        for j in range(2):
            F.append((i * 3 + j, i * 3 + j + 1, (i + 1) * 3 + j + 1, (i + 1) * 3 + j))
    b.raw(guard, F, paint)
    b.raw([(x - 0.0014, y, z) for x, y, z in guard], [f[::-1] for f in F], paint)
    b.cyl(0.0030, (0.0750, -0.30, 0.395), (0.050, -0.30, 0.330), ch, 8)
    # kick stand, folded back; ring lock on the seat stays
    b.box((0.050, 0.034, 0.012), (-0.030, -0.085, 0.292), mat=al, bevel=0.003)
    b.tube([(-0.052, -0.085, 0.290), (-0.066, -0.13, 0.270), (-0.078, -0.33, 0.245)], [0.0085, 0.0085, 0.008, 0.008, 0.0075, 0.0075, 0.007, 0.007, 0.007, 0.007, 0.0075], al, 12, res=5)
    b.cyl(0.0110, (-0.078, -0.325, 0.2455), (-0.079, -0.352, 0.242), M.rubber(), 14, bevel=0.002)
    lc, lu = Vector((0, -0.262, 0.612)), (Vector((0, -0.158, 0.755)) - Vector((0, -0.45, R))).normalized()
    ln = Vector((0, lu.z, -lu.y))
    ring = [lc + Vector((0.052 * math.cos(a), 0, 0)) - ln * (0.058 * math.sin(a) - 0.020) for a in np.linspace(math.radians(-35), math.radians(215), 26)]
    b.tube(ring, 0.0085, bk, 12)
    b.box((0.050, 0.030, 0.034), lc + Vector((0.058, 0, 0)) - ln * -0.010, (math.radians(-35), 0, 0), bk, 0.006)
    b.box((0.012, 0.004, 0.016), lc + Vector((0.080, 0.012, 0.010)), (math.radians(-35), 0, 0.2), ch, 0.0015)
    # rear brake on the bridge, its cable along the top tube
    calliper(b, REAR, (0, 0.52, 0.85), (0, -0.85, 0.52), (al, bk, rub, ch))
    b.cyl(0.0060, (-0.036, -0.232, 0.690), (0.036, -0.232, 0.690), paint, 12)
    b.tube([HEAD_LO + AXIS * 0.150 + Vector((0.0, 0.02, 0.012)), (0.006, 0.25, 0.8090), (0.006, 0.0, 0.7870), (0.006, -0.12, 0.7765), (0.016, -0.20, 0.745), (0.044, -0.255, 0.726)], 0.0026, rub, 8, res=7)
    for y in (0.22, 0.05, -0.10):
        b.cyl(0.0165, (0, y, 0.785 - 0.0525 * (0.22 - y) + 0.0), (0, y - 0.006, 0.785 - 0.0525 * (0.226 - y)), ch, 20)
    # rear rack (what the keeper takes hold of)
    rack = [(-0.055, -0.20, 0.785), (-0.062, -0.42, 0.79), (-0.062, -0.70, 0.79), (-0.035, -0.745, 0.79),
            (0.035, -0.745, 0.79), (0.062, -0.70, 0.79), (0.062, -0.42, 0.79), (0.055, -0.20, 0.785)]
    b.tube(rack, 0.0055, ch, 10, res=5)
    for y in (-0.34, -0.48, -0.62):
        b.cyl(0.0042, (-0.061, y, 0.79), (0.061, y, 0.79), ch, 8)
    b.cyl(0.0042, (0, -0.22, 0.79), (0, -0.742, 0.79), ch, 8)
    for s in (-1, 1):
        for y in (-0.42, -0.64):
            b.cyl(0.0040, (s * 0.062, y, 0.79), (s * 0.062, -0.455, R + 0.03), ch, 8)
    fender(b, REAR, 35, 205, paint, (75, 150))
    stripe(b, REAR, 35, 205, line)
    b.lathe([(0.0, 0.006), (0.020, 0.005), (0.024, 0.0), (0.024, -0.004)], 24, (0, -0.822, 0.420), (math.pi / 2 - 0.25, 0, 0), M.simple("RearReflector", (0.30, 0.006, 0.010), 0.08, coat=1.0))
    for s in (-1, 1):                                           # saddle springs
        b.tube([(s * 0.052 + 0.0125 * math.cos(a), -0.345 + 0.0125 * math.sin(a), 0.860 + 0.0052 * a / math.pi) for a in np.linspace(0, 11 * math.pi, 100)], 0.0026, ch, 7)
    # rear lamp housing
    b.box((0.075, 0.030, 0.045), (0, -0.760, 0.745), mat=bk, bevel=0.010)
    # saddle
    sv, sf = saddle()
    b.raw(sv, sf, M.leather("Saddle", (0.028, 0.017, 0.012)))
    for s in (-1, 1):
        b.tube([(s * 0.02, -0.12, 0.892), (s * 0.03, -0.20, 0.872), (s * 0.035, -0.30, 0.882), (s * 0.03, -0.36, 0.912)], 0.0035, ch, 8, res=5)
    frame = geo.add("BIKE_frame", b.build("BIKE_frame"), col)
    frame.parent = root
    out["frame"] = frame

    tail = geo.Builder()
    tail.box((0.060, 0.006, 0.030), (0, -0.777, 0.745), mat=M.emitter("TailLamp", (1.0, 0.012, 0.02), 14), bevel=0.003)
    out["tail"] = geo.add("BIKE_tail_lamp", tail.build("BIKE_tail_lamp"), col, parent=root)

    # ---- steering assembly ----
    steer = geo.empty("BIKE_steer", col, HEAD_LO)
    steer.rotation_mode = "QUATERNION"
    steer.rotation_quaternion = AXIS.to_track_quat("Z", "Y")
    steer.parent = root
    steer_ctl = geo.empty("BIKE_steer_ctl", col)      # rotate this about local Z to steer
    steer_ctl.parent = steer
    out["steer"] = steer_ctl

    b = geo.Builder()
    crown = HEAD_LO - AXIS * 0.012
    b.box((0.120, 0.034, 0.034), crown - AXIS * 0.010, (math.radians(-20), 0, 0), ch, 0.010)
    for s in (-1, 1):
        b.tube([(s * 0.050, *(crown - AXIS * 0.012)[1:]), (s * 0.054, 0.525, 0.50), (s * 0.058, 0.580, 0.40), (s * 0.060, 0.630, R)],
               [0.0125, 0.0120, 0.0120, 0.0118, 0.0112, 0.0108, 0.0104, 0.0100, 0.0096, 0.0092, 0.0088, 0.0086, 0.0084, 0.0082, 0.0080, 0.0078, 0.0076, 0.0075, 0.0075],
               paint, 16, res=6)
    fender(b, FRONT, 8, 165, paint, (40, 100))
    line = M.lining()
    stripe(b, FRONT, 8, 165, line)
    flap, k = [], 7                                             # rubber mud flap
    a0 = math.radians(165)
    for i in range(6):
        for x in np.linspace(-0.027, 0.027, k):
            r = R + 0.024 - 0.010 * (abs(x) / 0.027) ** 3
            u = i / 5
            flap.append((x * (1 + 0.35 * u), FRONT.y + r * math.cos(a0 + 0.20 * u) - 0.004 * u, FRONT.z + r * math.sin(a0 + 0.20 * u)))
    ff = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(5) for j in range(k - 1)]
    b.raw(flap, ff, rub)
    b.raw([(x, y - 0.0022, z) for x, y, z in flap], [f[::-1] for f in ff], rub)
    calliper(b, FRONT, crown - FRONT, (0, 0.95, 0.30), (al, bk, rub, ch))
    # quill stem and handlebar
    b.cyl(0.0112, HEAD_HI, HEAD_HI + AXIS * 0.125, ch, 20)
    top = HEAD_HI + AXIS * 0.125
    b.cyl(0.0150, top - AXIS * 0.030, top + AXIS * 0.012, ch, 24, bevel=0.003)
    b.tube([top, top + Vector((0, 0.03, 0.022)), BAR_C], 0.0135, ch, 16, res=6)
    b.cyl(0.0185, BAR_C - Vector((0.024, 0, 0)), BAR_C + Vector((0.024, 0, 0)), ch, 24, bevel=0.003)
    bar = [(-0.335, 0.350, 1.088), (-0.235, 0.402, 1.095), (-0.150, 0.425, 1.090), (-0.070, 0.421, 1.069), (0, 0.42, 1.065),
           (0.070, 0.421, 1.069), (0.150, 0.425, 1.090), (0.235, 0.402, 1.095), (0.335, 0.350, 1.088)]
    b.tube(bar, 0.0111, ch, 20, res=8)
    for s in (-1, 1):
        p, q = Vector((s * 0.205, 0.413, 1.0945)), Vector((s * 0.335, 0.350, 1.088))
        d = (q - p).normalized()
        b.cyl(0.0165, p, q, grip, 28, bevel=0.003)
        for k in range(9):  # stitched rings
            c = p + d * (0.010 + 0.0145 * k)
            b.cyl(0.0172, c, c + d * 0.002, grip, 28)
        b.cyl(0.0175, q, q + d * 0.007, ch, 28, bevel=0.002)
        # brake lever
        c = p - d * 0.018
        b.cyl(0.0165, c - d * 0.008, c + d * 0.008, bk, 20, bevel=0.002)
        b.box((0.024, 0.040, 0.018), c + Vector((s * 0.004, 0.022, -0.004)), (0, 0, -s * 0.35), bk, 0.005)
        b.tube([c + Vector((0, 0.034, -0.006)), c + Vector((s * 0.035, 0.050, -0.010)), c + Vector((s * 0.085, 0.028, -0.014)),
                c + Vector((s * 0.130, 0.004, -0.014))], [0.0060] * 6 + [0.0055] * 6 + [0.0052] * 6 + [0.0068], al, 20, res=6)
        ball = [(0.0088 * math.sin(math.pi * k / 14), -0.0088 * math.cos(math.pi * k / 14)) for k in range(15)]
        b.lathe(ball, 28, c + Vector((s * 0.1335, 0.002, -0.014)), mat=al)              # the round tip every safe lever has
        # brake and gear cables
        b.tube([c + Vector((-s * 0.004, 0.040, -0.004)), c + Vector((-s * 0.07, 0.105, 0.012)), (s * 0.045, 0.535, 1.000),
                (s * 0.012, 0.515, 0.880), (0, 0.490, 0.74)], 0.0026, rub, 8, res=9)
    # bell
    bell = Vector((-0.118, 0.424, 1.105))
    b.lathe([(0.0, 0.021), (0.010, 0.020), (0.0185, 0.0155), (0.0235, 0.008), (0.0250, 0.000), (0.0240, 0.000), (0.0, 0.002)], 40, bell, mat=ch)
    b.cyl(0.0125, bell - Vector((0, 0, 0.030)), bell, bk, 20, bevel=0.002)
    b.box((0.022, 0.008, 0.004), bell + Vector((0.026, -0.010, -0.004)), (0, 0, -0.5), ch, 0.0015)
    # headlamp body
    lamp = Vector((0, 0.500, 0.985))
    b.lathe([(0.0, -0.046), (0.012, -0.045), (0.024, -0.036), (0.032, -0.016), (0.0355, 0.010), (0.0375, 0.016), (0.0375, 0.024),
             (0.0335, 0.024)], 40, lamp, (-math.pi / 2 - 0.12, 0, 0), ch)
    b.tube([lamp + Vector((0, -0.01, -0.03)), (0, 0.475, 0.935), HEAD_HI + Vector((0, 0.02, -0.01))], 0.0055, bk, 10, res=5)
    # mirror stalk and shell
    mc = Vector(C.MIRROR)
    b.cyl(0.0165, Vector((-0.186, 0.419, 1.0935)), Vector((-0.176, 0.421, 1.0925)), bk, 20, bevel=0.002)
    b.tube([(-0.181, 0.424, 1.105), (-0.200, 0.440, 1.140), (-0.250, 0.468, 1.160), mc - mirror_aim(mc) * 0.014 + Vector((0.012, 0, -0.026))], 0.0040, bk, 10, res=7)
    aim = mirror_aim(mc)
    mq = aim.to_track_quat("Z", "Y")
    b.lathe([(0.0, -0.021), (0.021, -0.019), (0.040, -0.012), (0.0515, 0.000), (0.0525, 0.005), (0.0510, 0.0065), (0.0495, 0.0050)],
            48, mc, mq, bk)
    # computer mount and body
    cq = Matrix.Rotation(math.radians(38), 3, "X").to_quaternion()
    cc = BAR_C + Vector((0, 0.022, 0.034))
    b.box((0.060, 0.090, 0.013), cc, cq, bk, 0.0055, 3)
    b.box((0.030, 0.030, 0.022), cc - Vector((0, 0.004, 0.016)), cq, bk, 0.004)
    bars = geo.add("BIKE_bars", b.build("BIKE_bars"), col)
    attach(bars, steer_ctl)
    out["bars"] = bars

    mg = geo.Builder()
    mg.lathe([(0, 0.0036), (0.025, 0.0033), (0.0500, 0.0027)], 48, mat=M.mirror_glass())
    mo = geo.add("BIKE_mirror", mg.build("BIKE_mirror"), col, mc)
    mo.rotation_mode = "QUATERNION"
    mo.rotation_quaternion = mq
    out["mirror"] = attach(mo, steer_ctl)

    lens = geo.Builder()
    lens.lathe([(0.0, 0.006), (0.018, 0.0045), (0.0335, 0.0)], 40, mat=M.emitter("HeadLamp", (0.86, 0.94, 1.0), 60))
    lo = geo.add("BIKE_lamp_lens", lens.build("BIKE_lamp_lens"), col, lamp + Vector((0, 0.0225, -0.003)), (-math.pi / 2 - 0.12, 0, 0))
    out["lens"] = attach(lo, steer_ctl)

    # screen: glass, backlight and seven-segment digits driven by real speed
    scr = geo.empty("BIKE_screen", col, cc)
    scr.rotation_mode = "QUATERNION"
    scr.rotation_quaternion = cq
    attach(scr, steer_ctl)
    sb = geo.Builder()
    sb.box((0.050, 0.074, 0.0008), (0, 0, 0.0068), mat=M.simple("LCD", (0.004, 0.010, 0.014), 0.08, emit=(0.02, 0.10, 0.14), emit_str=0.6))
    ink = M.emitter("LCDInk", (0.42, 0.93, 1.0), 2.2)
    for k in range(9):
        sb.box((0.0032, 0.0016 + 0.0009 * k, 0.0003), (-0.019 + 0.0048 * k, -0.0265 + 0.00045 * k, 0.0075), mat=ink)
    sb.box((0.040, 0.0006, 0.0003), (0, 0.0180, 0.0075), mat=ink)
    so = geo.add("BIKE_screen_face", sb.build("BIKE_screen_face"), col, parent=scr)
    out["screen"] = so
    out["segments"] = {}
    for d, cx in ((0, -0.0110), (1, 0.0110)):
        w, h, th = 0.0072, 0.0125, 0.0030
        lay = dict(a=(0, h, 2 * w, th), g=(0, 0, 2 * w, th), d=(0, -h, 2 * w, th), f=(-w, h / 2, th, h), b=(w, h / 2, th, h),
                   e=(-w, -h / 2, th, h), c=(w, -h / 2, th, h))
        for k, (x, y, sx, sy) in lay.items():
            g = geo.Builder()
            g.box((sx * 0.92, sy * 0.92, 0.0003), (cx + x, y - 0.001, 0.0075), mat=ink)
            out["segments"][(d, k)] = geo.add(f"BIKE_seg_{d}{k}", g.build(f"seg{d}{k}"), col, parent=scr)

    # ---- rotating parts ----
    fw = wheel("BIKE_wheel_front", col)
    fw.location = FRONT
    out["front"] = attach(fw, steer_ctl)
    rw = wheel("BIKE_wheel_rear", col)
    rw.location = REAR
    rw.parent = root
    out["rear"] = rw

    b = geo.Builder()
    for s in (-1, 1):
        d = -s
        b.box((0.016, 0.030, 0.185), (s * 0.078, 0, d * 0.080), mat=al, bevel=0.006, taper=None)
        b.cyl(0.020, (s * 0.068, 0, 0), (s * 0.088, 0, 0), al, 24, bevel=0.003)
        b.cyl(0.0062, (s * 0.080, 0, d * CRANK), (s * 0.165, 0, d * CRANK), ch, 12)
    b.lathe([(0.066, -0.0016), (0.0885, -0.0016), (0.0885, 0.0016), (0.066, 0.0016), (0.066, -0.0016)], 60, (0.064, 0, 0), (0, math.pi / 2, 0), al)
    toothed(b, 0.0905, 44, 0.064, 0.0026, M.chain_steel())
    for k in range(5):                                          # spider arms
        a = 2 * math.pi * k / 5
        b.box((0.006, 0.014, 0.062), (0.069, 0.046 * math.cos(a), 0.046 * math.sin(a)), (a - math.pi / 2, 0, 0), al, 0.002)
        b.cyl(0.0045, (0.062, 0.070 * math.cos(a), 0.070 * math.sin(a)), (0.0745, 0.070 * math.cos(a), 0.070 * math.sin(a)), ch, 8)
    ck = geo.add("BIKE_crank", b.build("BIKE_crank"), col, BB, parent=root)
    out["crank"] = ck
    for s, nm in ((-1, "l"), (1, "r")):
        b = geo.Builder()
        b.box((0.092, 0.018, 0.022), (0, 0.030, 0), mat=bk, bevel=0.005)
        b.box((0.092, 0.018, 0.022), (0, -0.030, 0), mat=bk, bevel=0.005)
        for x in (-0.042, 0.042):
            b.box((0.006, 0.078, 0.014), (x, 0, 0), mat=al, bevel=0.002)
        for y in (-0.0395, 0.0395):
            b.box((0.050, 0.003, 0.012), (0, y, 0), mat=M.simple("PedalReflector", (0.42, 0.12, 0.004), 0.08, coat=1.0), bevel=0.001)
        b.cyl(0.0085, (-0.046, 0, 0), (0.046, 0, 0), al, 14)
        p = geo.add(f"BIKE_pedal_{nm}", b.build(f"BIKE_pedal_{nm}"), col, (s * PEDAL_X, 0, -s * CRANK), parent=ck)
        out[f"pedal_{nm}"] = p
    return out


def mirror_aim(mc):
    """Normal that reflects the rider's eye line down the road behind the bicycle."""
    eye = Vector(C.EYE) + Vector(C.LEAN_IN)
    behind = Vector((-0.98, -3.0, 1.30))
    return ((eye - mc).normalized() + (behind - mc).normalized()).normalized()


def saddle():
    n, k = 22, 20
    V, F = [], []
    for i in range(n + 1):
        u = i / n
        y = -0.105 - 0.27 * u
        w = 0.022 + 0.060 * (1 / (1 + math.exp(-(u - 0.55) * 11)))
        w *= math.sin(min(1.0, (1 - u) * 7 + 0.10) * math.pi / 2) * math.sin(min(1.0, u * 9 + 0.25) * math.pi / 2)
        top = 0.919 + 0.022 * u ** 2 - 0.012 * math.sin(math.pi * u)
        depth = 0.040 + 0.012 * u
        for j in range(k):
            a = 2 * math.pi * j / k
            x = w * math.copysign(abs(math.cos(a)) ** 0.75, math.cos(a))
            z = top + (0.010 * math.sin(a) if math.sin(a) > 0 else depth * math.sin(a) * abs(math.sin(a)) ** 0.3)
            V.append((x, y, z))
    for i in range(n):
        for j in range(k):
            F.append((i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j))
    F += [tuple(range(k)), tuple(range(n * k, (n + 1) * k))[::-1]]
    return V, F
