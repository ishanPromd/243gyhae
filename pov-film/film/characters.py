"""The rider (rain-soaked coat, hood, jeans, bare fingers in knitted gloves) and the keeper's wardrobe."""
import math
import numpy as np
import bpy
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from . import geo, materials as M, config as C, bicycle, face as FA
from .human import Human, laplacian, store_rest, vertex_normals

GRIP = {f: v for f, v in (("index", (-12, 49, 61)), ("middle", (-3, 52, 64)), ("ring", (-6, 34, 58)), ("pinky", (-19, 22, 30)))}
THUMB = ((0.72, 0.62, 0.25), (0.84, 0.52, 0.02), (0.88, 0.42, -0.20))        # each thumb bone as (forward, down, inward) in the hand


def dress(h, col, prefix, mats, coat_len=None, loose=1.0, only=None):
    """Generate clothing from the body's own topology so it always fits and skins correctly."""
    J = h.J
    hip, neck = J["joint-pelvis"][2], J["joint-neck"][2]
    wrist_x = abs(J["joint-l-hand"][0])
    parts = {}

    def along(p):         # 0 at the elbow, 1 at the wrist, measured along the forearm axis
        p = np.atleast_2d(p)
        el = np.array([abs(J["joint-l-elbow"][0]), *J["joint-l-elbow"][1:]])
        wr = np.array([wrist_x, *J["joint-l-hand"][1:]])
        q = np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]])
        return ((q - el) @ (wr - el)) / ((wr - el) @ (wr - el))
    h.along = along

    def drape(P):         # below the waist the coat hangs as a tube instead of following the body
        w0, w1 = hip + 0.20, hip + 0.04
        k = np.clip((w0 - P[:, 2]) / (w0 - w1), 0, 1) * (np.abs(P[:, 0]) < 0.30)
        k = k * k * (3 - 2 * k)
        cy = J["joint-pelvis"][1] - 0.005
        th = np.arctan2(P[:, 1] - cy, P[:, 0])
        flare = 0.05 * np.clip((w1 - P[:, 2]) / 0.25, 0, 1)
        fold = 1 + 0.035 * np.sin(th * 9 + 1.0) * np.clip((w0 - P[:, 2]) / 0.3, 0, 1)
        rx, ry = (0.198 + flare) * fold, (0.152 + flare) * fold
        r = 1 / np.sqrt((np.cos(th) / rx) ** 2 + (np.sin(th) / ry) ** 2)
        z = np.where(P[:, 2] < hip + 0.06, hip + 0.06 - (hip + 0.06 - P[:, 2]) * 1.9, P[:, 2])   # lengthen the hem
        T = np.column_stack([r * np.cos(th), cy + r * np.sin(th), z])
        return P * (1 - k[:, None]) + T * k[:, None]

    def limb(p):          # 0 on the torso, 1 along the sleeve
        return np.clip((np.abs(p[:, 0]) - 0.16) / 0.06, 0, 1)

    def coat_off(p):
        body = 0.024 + 0.030 * np.clip((neck - p[:, 2]) / 0.5, 0, 1)
        sleeve = 0.009 + 0.014 * np.clip((wrist_x - np.abs(p[:, 0])) / 0.2, 0, 1)
        a = limb(p)
        return loose * (body * (1 - a) + sleeve * a)

    hem = hip - 0.045
    want = lambda k: only is None or k in only
    parts["jacket"] = h.region(prefix + "_jacket", col,
                               lambda c, f: (c[2] > hem and c[2] < neck + 0.045 or abs(c[0]) > 0.24) and
                               (abs(c[0]) < 0.24 or along(c)[0] < 0.955),
                               mats["coat"], coat_off, smooth_iter=9, group="helper-tights", post=drape)
    if want("trousers"):
        parts["trousers"] = h.region(prefix + "_trousers", col, lambda c, f: c[2] < hip + 0.10 and abs(c[0]) < 0.30 and c[2] > 0.085,
                                 mats["trousers"], lambda p: 0.010 + 0.016 * np.clip((0.55 - p[:, 2]) / 0.5, 0, 1),
                                 smooth_iter=3, subdiv=1, group="helper-tights",
                                 noise=lambda p: 0.006 * np.sin(p[:, 2] * 52 + 5 * np.sin(p[:, 0] * 30 + p[:, 1] * 26)))
    if want("boots"):
        parts["boots"] = h.region(prefix + "_boots", col, lambda c, f: c[2] < 0.135 and abs(c[0]) < 0.4, mats["boots"],
                              lambda p: 0.010 + 0.004 * (p[:, 2] < 0.03), smooth_iter=4, subdiv=1, group="helper-tights")
    if want("hands"):
        parts["hands"] = h.region(prefix + "_hands", col, lambda c, f: abs(c[0]) > 0.24 and along(c)[0] > 0.70, mats["hands"], 0.0016, subdiv=1)
    parts["head"] = h.region(prefix + "_head", col, lambda c, f: c[2] > neck - 0.06 and abs(c[0]) < 0.12, mats["skin"], 0, subdiv=1)
    parts["eyes"] = h.region(prefix + "_eye_l", col, lambda c, f: True, mats["eye"], 0, subdiv=1, group="helper-l-eye")
    parts["eyes2"] = h.region(prefix + "_eye_r", col, lambda c, f: True, mats["eye"], 0, subdiv=1, group="helper-r-eye")
    return parts


def hood(h, name, col, mat, trim):
    """Three-panel storm hood set back from the brow, with raised seams, a corded rim and hanging toggles."""
    J = h.J
    eye = (J["joint-l-eye"] + J["joint-r-eye"]) / 2
    cen = np.array([0, eye[1] - 0.085, eye[2] + 0.012])
    nu, nv = 88, 56
    V, F = [], []
    for i in range(nv + 1):           # v: 0 at the face opening -> 1 at the nape
        v = i / nv
        for j in range(nu + 1):       # u: under chin -> over crown -> under chin
            span = 128 + 52 * min(1.0, v / 0.22)      # open under the chin, closed behind it
            a = math.radians(-span + 2 * span * j / nu)
            rx, rz = 0.092 + 0.021 * math.sin(math.pi * min(1, v * 1.1)), 0.128 + 0.018 * math.sin(math.pi * v)
            shrink = 1.0 if v < 0.45 else math.cos((v - 0.45) / 0.55 * math.pi / 2) ** 0.62
            x = rx * math.sin(a) * shrink
            z = rz * math.cos(a) * (shrink if math.cos(a) > 0 else 0.55 + 0.45 * shrink)
            y = 0.062 - 0.208 * v
            peak = max(0.0, math.cos(a)) ** 2 * (1 - v) ** 3
            y += 0.034 * peak
            z += -0.012 * peak
            if math.cos(a) < 0:       # sweep down into the collar
                k = -math.cos(a)
                z -= 0.075 * k
                y -= 0.020 * k * (1 - v)
                x *= 1 + 0.22 * k
            V.append(cen + np.array([x, y, z]))
    w = nu + 1
    for i in range(nv):
        for j in range(nu):
            F.append((i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j))
    P = np.array(V)
    N = vertex_normals(P, F)
    N = N * np.sign(((P - cen) * N).sum(1))[:, None]
    U, W = np.meshgrid(np.linspace(-1, 1, nu + 1), np.linspace(0, 1, nv + 1))
    U, W = U.ravel(), W.ravel()
    # the cloth hangs from the crown: soft vertical folds on the sides, slumped rolls at the nape, a gathered rim
    side = np.clip((np.abs(U) - 0.22) / 0.25, 0, 1)
    f = 0.0065 * side * np.sin(W * 21 + 5.0 * U + 1.6 * np.sin(U * 7 + W * 5)) * np.clip(W * 5, 0, 1)
    f += 0.0080 * np.clip((W - 0.50) / 0.2, 0, 1) * np.clip((np.abs(U) - 0.15) / 0.2, 0, 1) * np.sin(U * 17 + W * 9 + 1.3 * np.sin(W * 14))
    f += 0.0045 * np.sin(U * 9 + 6 * W + 0.7) * np.sin(W * 13 + 2.2 * U)
    f += 0.0011 * np.exp(-(W / 0.06) ** 2) * np.sin(U * 41 + 4 * np.sin(U * 9)) * (0.6 + 0.4 * np.sin(U * 5 + 1))
    f -= 0.012 * np.exp(-((U - 0.12) / 0.20) ** 2 - ((W - 0.52) / 0.20) ** 2)            # one side has collapsed under the rain
    P = P + N * f[:, None]
    from . import wrinkles as WR
    PF, FF = WR.shape(P, np.array(F), np.column_stack([U, W]))
    me = geo.quads(name, PF, FF, mat, True)
    store_rest(me)
    o = geo.add(name, me, col)

    def weight(ob, Q):
        vg, nk = ob.vertex_groups.new(name="head"), ob.vertex_groups.new(name="spine_03")
        for i, p in enumerate(Q):
            k = float(np.clip((eye[2] - 0.075 - p[2]) / 0.10, 0, 0.85))
            vg.add([i], 1 - k, "REPLACE")
            if k > 0:
                nk.add([i], k, "REPLACE")
        ob.parent = h.arm
        ob.modifiers.new("rig", "ARMATURE").object = h.arm
    weight(o, PF)
    m = o.modifiers.new("thick", "SOLIDIFY")
    m.thickness, m.offset = 0.0016, 1
    m = o.modifiers.new("sub", "SUBSURF")
    m.levels = m.render_levels = 1
    # rim channel with its cord, panel seams, cords and toggles
    b = geo.Builder()
    G = P.reshape(nv + 1, nu + 1, 3)
    NG = N.reshape(nv + 1, nu + 1, 3)
    b.tube(G[0] + NG[0] * 0.0008, 0.0036, mat, 8)
    b.tube(G[3, 2:-2] + NG[3, 2:-2] * 0.0022, 0.0009, trim, 6)
    for u in (0.335, 0.665):
        j = int(u * nu)
        b.tube(G[3:-4, j] + NG[3:-4, j] * 0.0022, 0.0017, mat, 6)
        b.tube(G[3:-4, j + 1] + NG[3:-4, j + 1] * 0.0016, 0.0006, trim, 5)
    for s, e in ((-1, 0), (1, nu)):
        p = G[0, e] + np.array([0, 0.004, -0.004])
        pts = [p, p + np.array([s * 0.004, 0.018, -0.030]), p + np.array([s * 0.001, 0.030, -0.075]), p + np.array([-s * 0.006, 0.034, -0.120])]
        b.tube(pts, 0.0021, trim, 8, res=6)
        b.cyl(0.0062, pts[2] + np.array([0, 0, 0.012]), pts[2] - np.array([0, 0, 0.012]), M.black_plastic(), 14, bevel=0.002)
        b.cyl(0.0034, pts[3], pts[3] - np.array([0, 0, 0.016]), M.black_plastic(), 10, bevel=0.001)
    me = b.build(name + "_trim")
    store_rest(me)
    tr = geo.add(name + "_trim", me, col)
    weight(tr, np.array([v.co for v in me.vertices]))
    return o, tr


def seat(h, root, pelvis, lean=20, extra=0):
    """Sit the skeleton: place the pelvis and curve the spine toward the bars."""
    p0 = h.J["joint-pelvis"]
    h.arm.parent = root
    h.arm.location = Vector(pelvis) - Vector(p0)
    X = (1, 0, 0)
    # rotate pelvis about its own head: compensate object origin
    h.rot("pelvis", X, -lean * 0.45)
    for b, k in (("spine_01", 0.35), ("spine_02", 0.35), ("spine_03", 0.25)):
        h.rot(b, X, -(lean + extra) * k)
    h.rot("neck_01", X, lean * 0.30)
    h.rot("head", X, lean * 0.65)


def grip_hand(h, s, bars_parent, col, prefix):
    """Wrap a hand round the handlebar grip and solve the arm with IK."""
    sg = -1 if s == "l" else 1
    p, q = Vector((sg * 0.205, 0.413, 1.0945)), Vector((sg * 0.335, 0.350, 1.088))
    G, d = p.lerp(q, 0.52), (q - p).normalized()
    fh = Vector((d.y, -d.x, 0)) if s == "l" else Vector((-d.y, d.x, 0))
    fh = fh if fh.y > 0 else -fh
    f = (fh.normalized() * 0.97 + Vector((0, 0, -0.18))).normalized()
    n = (Vector((0, 0, -1)) - f * Vector((0, 0, -1)).dot(f)).normalized()
    rf, rn, _ = h.hand_frame(s)
    # knuckles sit above and just ahead of the bar so the fingers close round it and come back underneath
    bn = h.arm.data.bones
    L = (bn[f"middle_01_{s}"].head_local - bn[f"hand_{s}"].head_local).length
    W = G + Vector((0, 0, 0.0310)) - fh.normalized() * 0.008 - f * L
    tgt = geo.empty(f"{prefix}_ik_hand_{s}", col, W)
    bicycle.attach(tgt, bars_parent)
    pole = geo.empty(f"{prefix}_pole_elbow_{s}", col, (sg * 0.42, -0.35, 0.35), parent=h.arm.parent)
    bpy.context.view_layer.update()
    h.ik(f"lowerarm_{s}", tgt, pole)
    ori = geo.empty(f"{prefix}_rot_hand_{s}", col, W)
    ori.parent = bars_parent
    ori.matrix_parent_inverse = bars_parent.matrix_world.inverted()
    h.orient(f"hand_{s}", ori, rf, rn, f, n)
    h.curl(s, GRIP)
    _, _, ra = h.hand_frame(s)
    prev = Quaternion()
    for k, (a, b, c) in enumerate(THUMB, 1):               # thumb closes under the bar toward the fingertips
        bone = bn[f"thumb_0{k}_{s}"]
        full = (bone.tail_local - bone.head_local).rotation_difference(rf * a + rn * b + ra * c)
        q = prev.inverted() @ full
        h.rot(f"thumb_0{k}_{s}", q.axis, math.degrees(q.angle))
        prev = full
    return tgt


# how she sits while riding, and how she stands astride the frame once the wheel is trapped
PELVIS = (Vector((0, -0.255, 1.000)), Vector((-0.030, -0.020, 0.930)))
STARE = (52.0, 1.0)          # neck and head turn toward the train on top of the twist of the shoulders (yaw right, pitch up)
TWIST = 22.0


def _skin_like(h, o):
    """Give sewn-on parts the skin weights of the nearest body vertex so they move with the garment."""
    kd = KDTree(len(h.body_idx))
    for i in h.body_idx:
        kd.insert(h.P[i], int(i))
    kd.balance()
    near = np.array([kd.find(v.co)[1] for v in o.data.vertices])
    for b, (i, w) in h.W.items():
        full = np.zeros(len(h.P))
        full[i] = w
        x = full[near]
        if (x > 0.01).any():
            vg = o.vertex_groups.new(name=b)
            for k in np.where(x > 0.01)[0]:
                vg.add([int(k)], float(x[k]), "REPLACE")
    o.parent = h.arm
    o.modifiers.new("rig", "ARMATURE").object = h.arm
    return o


def jeans(h, col, mat):
    """Straight-leg jeans: real compression folds at groin, knee and ankle, felled seams and a turned hem."""
    from . import simulation as SM
    J = h.J
    hip, knee = J["joint-pelvis"][2], J["joint-l-knee"][2]
    o = h.region("RIDER_trousers", col, lambda c, f: c[2] < hip + 0.10 and abs(c[0]) < 0.30 and c[2] > 0.080, mat,
                 lambda p: 0.012 + 0.020 * np.clip((0.55 - p[:, 2]) / 0.45, 0, 1) + 0.006 * np.clip((p[:, 2] - 0.55) / 0.3, 0, 1), smooth_iter=5, group="helper-tights")
    SM.subdivide(o, 2)
    P = np.array([v.co for v in o.data.vertices])
    N = np.array([v.normal for v in o.data.vertices])
    lx = np.where(P[:, 0] > 0, 1, -1) * abs(J["joint-l-knee"][0])
    th = np.arctan2(P[:, 1] - J["joint-l-knee"][1], (P[:, 0] - lx) * np.sign(P[:, 0]))       # around the leg, 0 = outer side, +90 = front
    z = P[:, 2]
    ridge = lambda a: 1 - np.abs(np.sin(a)) ** 0.7 * 1.6
    back = 0.5 - 0.5 * np.sin(th)
    f = 0.0075 * np.exp(-((z - knee) / 0.075) ** 2) * (0.35 + 0.9 * back) * ridge((z - knee) * 82 + 0.9 * np.cos(th * 2 + 1) + 0.6 * np.sin(th * 3))
    f += 0.0085 * np.clip((0.27 - z) / 0.12, 0, 1) * ridge(z * 78 + 1.2 * np.sin(th + 0.6) + 0.5 * np.sin(th * 3))
    f += 0.0060 * np.exp(-((z - (hip - 0.07)) / 0.085) ** 2) * ridge((z + 0.55 * np.abs(P[:, 0])) * 66 + 0.8 * np.sin(th * 2))
    f += 0.0035 * np.sin(z * 31 + 2.2 * np.sin(th * 2 + z * 9)) * np.sin(th * 3 + z * 14)
    P = P + N * f[:, None]
    o.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
    store_rest(o.data)
    o.data.shade_smooth()
    tree = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()) if False else BVHTree.FromPolygons([tuple(p) for p in P], [tuple(f.vertices) for f in o.data.polygons])
    b = geo.Builder()
    thread = M.simple("SeamThread", (0.20, 0.115, 0.045), 0.75)
    for s in (-1, 1):
        for a, w in ((0.0, 0.0011), (math.pi, 0.0009)):
            seam, st = [], []
            for zz in np.linspace(0.095, hip - 0.10, 60):
                c = np.array([s * (abs(J["joint-l-knee"][0]) + (zz - knee) * 0.06), J["joint-l-knee"][1], zz])
                d = np.array([s * math.cos(a), 0.0, 0.0])
                hit, n, _, _ = tree.ray_cast(Vector(c + d * 0.25), Vector(-d), 0.25)
                if hit:
                    seam.append(np.array(hit + n * 0.0008))
                    st.append(np.array(hit + n * 0.0014) + np.array([0, 0.0045, 0]))
            if len(seam) > 4:
                b.tube(seam, w * 1.8, mat, 6)
                for k in range(len(st) - 1):
                    p, q = st[k], st[k + 1]
                    for e in range(3):
                        b.cyl(0.00055, p + (q - p) * (e / 3 + 0.05), p + (q - p) * (e / 3 + 0.26), thread, 5)
    me = b.build("RIDER_seams")
    store_rest(me)
    _skin_like(h, geo.add("RIDER_seams", me, col))
    m = o.modifiers.new("thick", "SOLIDIFY")
    m.thickness, m.offset = 0.0018, 1
    return o


def boots(h, col, mat):
    """Lace-up ankle boots with a welted rubber sole."""
    J = h.J
    o = h.region("RIDER_boots", col, lambda c, f: c[2] < 0.165 and abs(c[0]) < 0.4, mat,
                 lambda p: 0.0095 + 0.004 * np.clip((p[:, 2] - 0.09) / 0.05, 0, 1), smooth_iter=5, subdiv=2, group="helper-tights",
                 noise=lambda p: 0.0022 * np.sin(p[:, 1] * 130 + 2 * np.sin(p[:, 0] * 60)) * np.exp(-((p[:, 2] - 0.075) / 0.03) ** 2))
    sole = h.region("RIDER_soles", col, lambda c, f: c[2] < 0.060 and abs(c[0]) < 0.4, M.rubber(), 0.0165, smooth_iter=4, subdiv=2, group="helper-tights",
                    post=lambda P: np.column_stack([P[:, 0], P[:, 1], np.clip((P[:, 2] - 0.012) * 1.6, -0.012, 0.013)]))
    h.arm.data.pose_position = "REST"
    P = h.P
    fs = [f for f, g in zip(h.faces, h.groups) if g == "helper-tights" and P[f[0]][2] < 0.2]
    tree = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(f) for f in fs])
    b = geo.Builder()
    lace = M.simple("Lace", (0.030, 0.026, 0.022), 0.8)
    eyelet = M.steel("Eyelet", (0.30, 0.27, 0.22), 0.2, 0.35)
    for s in (-1, 1):
        ank = J["joint-l-ankle"] * np.array([s * np.sign(J["joint-l-ankle"][0]), 1, 1])
        rows = []
        for k in range(6):
            u = k / 5
            y, z = ank[1] + 0.082 - 0.052 * u, 0.02 + 0.10 * u + 0.03
            pts = []
            for a in (-0.021, -0.008, 0.008, 0.021):
                hit, n, _, _ = tree.ray_cast(Vector((ank[0] + a, y + 0.09, z + 0.14)), Vector((0, -0.55, -0.84)), 0.5)
                if hit:
                    pts.append(np.array(hit + n * 0.0135))
            if len(pts) == 4:
                rows.append(pts)
                b.tube(pts, 0.0017, lace, 6, res=4)
                for e in (0, 3):
                    b.lathe([(0.0022, 0.0), (0.0040, 0.0008), (0.0040, 0.0016), (0.0022, 0.0016)], 12, pts[e], (math.radians(-40), 0, 0), eyelet)
        for r0, r1 in zip(rows, rows[1:]):
            b.tube([r0[0], (r0[1] + r1[2]) / 2 + np.array([0, 0.0015, 0.0025]), r1[3]], 0.0016, lace, 6, res=4)
            b.tube([r0[3], (r0[2] + r1[1]) / 2 + np.array([0, 0.0010, 0.0010]), r1[0]], 0.0016, lace, 6, res=4)
    h.arm.data.pose_position = "POSE"
    me = b.build("RIDER_laces")
    store_rest(me)
    _skin_like(h, geo.add("RIDER_laces", me, col))
    return o


def hands(h, col, flesh):
    """Bare, cold fingers in fingerless gloves of undyed grey wool, pale enough to read as hands against the wet road."""
    along = h.along
    tips = np.zeros(len(h.P))
    for b, (i, w) in h.W.items():
        if b[:-2].endswith(("_02", "_03")) and b.split("_")[0] in ("index", "middle", "ring", "pinky", "thumb") and not b.startswith("thumb_02"):
            tips[i] += w
    first = np.zeros(len(h.P))
    for b, (i, w) in h.W.items():
        if b[:-2].endswith("_01") and b.split("_")[0] in ("index", "middle", "ring", "pinky"):
            first[i] += w
    sel = lambda c, f: abs(c[0]) > 0.24 and along(c)[0] > 0.70
    o = h.region("RIDER_hands", col, sel, flesh, 0.0004, subdiv=2)
    # red cold knuckles: distance to the finger joints on the back of the hand
    rest = np.array([v.co for v in o.data.vertices])
    kn = np.zeros(len(rest))
    for s in "lr":
        _, n, _ = h.hand_frame(s)
        for f in ("index", "middle", "ring", "pinky"):
            for j in ("02", "03"):
                c = np.array(h.arm.data.bones[f"{f}_{j}_{s}"].head_local) - np.array(n) * 0.007
                kn = np.maximum(kn, np.exp(-(np.linalg.norm(rest - c, axis=1) / 0.0085) ** 2))
    o.data.attributes.new("knuckles", "FLOAT", "POINT").data.foreach_set("value", kn.astype(np.float32))
    gl = h.region("RIDER_gloves", col, lambda c, f: sel(c, f) and tips[f].mean() < 0.30, M.knit(color=(0.165, 0.158, 0.152)), 0.0026, smooth_iter=1, subdiv=2)
    th = gl.modifiers.new("thick", "SOLIDIFY")
    th.thickness, th.offset = 0.0016, 1
    while gl.modifiers.find("thick") > gl.modifiers.find("sub"):
        gl.modifiers.move(gl.modifiers.find("thick"), gl.modifiers.find("sub"))
    # storm cuff that shows between sleeve and glove
    cuff = h.region("RIDER_cuffs", col, lambda c, f: abs(c[0]) > 0.24 and 0.74 < along(c)[0] < 1.02, M.knit("CuffRib", (0.030, 0.012, 0.018)), 0.0062, smooth_iter=6, subdiv=2, group="helper-tights")
    return o, gl, cuff


def build_rider(col, bike):
    h = Human("RIDER", female=1.0, stature=1.67, shape=FA.SHAPE, face=FA.TERROR)
    h.scale_hand = 0.97
    h.build_armature(col)
    flesh, eye = FA.skin(), FA.eye()
    coat = M.raincoat()
    mats = dict(coat=coat, trousers=M.denim(), boots=M.leather("Boots", (0.050, 0.026, 0.014)), hands=flesh, skin=flesh, eye=eye)
    p = dress(h, col, "RIDER", mats, loose=1.18, only=("jacket", "head", "eyes", "eyes2"))
    level_hem(h, p["jacket"])
    p["trousers"] = jeans(h, col, mats["trousers"])
    p["boots"] = boots(h, col, mats["boots"])
    p["hands"], p["gloves"], p["cuffs"] = hands(h, col, flesh)
    p["hood"], p["hood_trim"] = hood(h, "RIDER_hood", col, coat, M.simple("Cord", (0.020, 0.016, 0.018), 0.7))
    p.update(FA.build(h, col, flesh, eye))
    h.parts = p
    # two authored body poses
    seat(h, bike["root"], PELVIS[0], lean=21)
    bones = ("pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "head")
    ride = {b: h.arm.pose.bones[b].rotation_quaternion.copy() for b in bones}
    for b in bones:
        h.arm.pose.bones[b].rotation_quaternion = (1, 0, 0, 0)
    seat(h, bike["root"], PELVIS[1], lean=1)
    for b, k in (("spine_01", 0.25), ("spine_02", 0.35), ("spine_03", 0.40)):
        h.rot(b, (0, 0, 1), -TWIST * k)                     # shoulders turn toward the noise
    h.rot("spine_02", (0, 1, 0), -5)                        # and shrink away from it
    stand = {b: h.arm.pose.bones[b].rotation_quaternion.copy() for b in bones}
    h.poses = {b: (ride[b], stand[b]) for b in bones}
    set_pose(h, 0.0)
    for s, sg in (("l", 1), ("r", -1)):                     # shoulders pulled forward and up: tense, arms nearly straight
        h.rot(f"clavicle_{s}", (0, 0, 1), -sg * 13)
        h.rot(f"clavicle_{s}", (0, 1, 0), -sg * 4)
    h.foot_con = []
    for s in "lr":
        grip_hand(h, s, bike["bars"], col, "RIDER")
        sg = -1 if s == "l" else 1
        # foot rides the pedal; ankle target sits above and behind the axle
        off = Vector((0.0, -0.092, 0.098))
        ank = geo.empty(f"RIDER_ik_foot_{s}", col, off, parent=bike[f"pedal_{s}"])
        kn = geo.empty(f"RIDER_pole_knee_{s}", col, (sg * 0.11, 1.4, 0.75), parent=bike["root"])
        bpy.context.view_layer.update()
        h.ik(f"calf_{s}", ank, kn)
        rot = geo.empty(f"RIDER_rot_foot_{s}", col, parent=bike[f"pedal_{s}"])
        h.orient(f"foot_{s}", rot, Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((sg * 0.05, 1, -0.22)), Vector((0, 0.22, 1)))
        if s == "l":                                         # the left foot can leave its pedal and find the ground
            g = geo.empty("RIDER_ground_foot", col, GROUND_FOOT, parent=bike["root"])
            c = ank.constraints.new("COPY_LOCATION")
            c.target, c.influence = g, 0.0
            g2 = geo.empty("RIDER_ground_rot", col, parent=bike["root"])
            Q = h.arm.data.bones["foot_l"].matrix_local.to_3x3()
            g2.rotation_mode = "QUATERNION"
            g2.rotation_quaternion = (Matrix.Rotation(math.radians(12), 3, "Z") @ Matrix.Rotation(math.radians(-14), 3, "X") @ Q).to_quaternion()
            c2 = rot.constraints.new("COPY_ROTATION")
            c2.target, c2.influence = g2, 0.0
            h.foot_con = [(ank, c), (rot, c2)]
    bpy.context.view_layer.update()
    h.key_head = lambda yaw, pitch, k: key_head(h, yaw, pitch, k)
    return h


GROUND_FOOT = Vector((-0.235, -0.120, 0.150))       # ankle, bicycle space, heel just off the wet boards


def set_pose(h, k):
    """k = 0 riding, 1 standing astride the trapped bicycle."""
    h.arm.location = PELVIS[0].lerp(PELVIS[1], k) - Vector(h.J["joint-pelvis"])
    for b, (q0, q1) in h.poses.items():
        h.arm.pose.bones[b].rotation_quaternion = q0.slerp(q1, k)
    for _, c in getattr(h, "foot_con", []):
        c.influence = k


def key_head(h, yaw, pitch, k):
    """Animate the whole body between its two poses (k per frame) with neck and head turned toward the train."""
    n = len(k)
    loc = np.array([PELVIS[0].lerp(PELVIS[1], float(a)) - Vector(h.J["joint-pelvis"]) for a in k])
    geo.key_transform(h.arm, loc=loc)
    share = {"neck_01": 0.42, "head": 0.58}
    for b, (q0, q1) in h.poses.items():
        pb = h.arm.pose.bones[b]
        Mx = pb.bone.matrix_local.to_3x3()
        inv = Mx.inverted()
        out, last = [], None
        for i in range(n):
            q = q0.slerp(q1, float(k[i]))
            if b in share:
                R = Matrix.Rotation(math.radians(-yaw[i] * share[b]), 3, "Z") @ Matrix.Rotation(math.radians(pitch[i] * share[b]), 3, "X")
                q = (inv @ R @ Mx).to_quaternion() @ q
            if last is not None and q.dot(last) < 0:
                q.negate()
            last = q.copy()
            out.append(tuple(q))
        out = np.array(out)
        for a in range(4):
            geo.key_array(h.arm, f'pose.bones["{b}"].rotation_quaternion', out[:, a], a)
    for o, c in h.foot_con:
        geo.key_array(o, f'constraints["{c.name}"].influence', k)


# hidden from the camera while she looks out of her own eyes
POV_HIDDEN = ("jacket", "trim", "hood", "hood_trim", "head", "eyes", "eyes2", "teeth_u", "teeth_l", "tongue", "lashes", "brows", "hairline")


def arm_cloth(R, inset=0.0):
    """Which points of the coat pattern belong to the sleeves (rest pose, arms held out)."""
    x = np.abs(R[:, 0])
    return (x > 0.172 + inset) & (R[:, 2] > np.where(x > 0.225, 0.98, 1.10))


def heal(o, car, frame):
    """A few points of the folds sit on slivers of the cloth, and there the binding throws them out as long threads.
    Play the cloth at several moments, find every point whose edges stretch, and let those points rest between their neighbours."""
    from .simulation import SIM_FPS
    n = len(o.data.vertices)
    ed = np.empty(len(o.data.edges) * 2, np.int32)
    o.data.edges.foreach_get("vertices", ed)
    ed = ed.reshape(-1, 2)

    def lengths(f):
        car.modifiers["cloth_cache"].eval_frame = f
        bpy.context.view_layer.update()
        ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        me = ev.to_mesh()
        co = np.empty(n * 3, np.float32)
        me.vertices.foreach_get("co", co)
        ev.to_mesh_clear()
        co = co.reshape(-1, 3)
        return np.linalg.norm(co[ed[:, 0]] - co[ed[:, 1]], axis=1)
    base, many = lengths(frame), np.zeros(n, int)
    for s in (8.7, 9.1, 9.5, COAT_STOP, COAT_STOP + 0.10, COAT_STOP + 0.25, 11.5, 14.0, 17.0, 19.5):
        far = lengths(s * SIM_FPS) > np.maximum(2.5 * base, 0.022)
        many = np.maximum(many, np.bincount(ed[far].ravel(), minlength=n))
    bad = many >= 2                                          # the thrown point itself; its neighbours have one long edge each
    g = o.vertex_groups.new(name="thrown")
    if bad.any():
        g.add([int(i) for i in np.where(bad)[0]], 1.0, "REPLACE")
    m = o.modifiers.new("heal", "SMOOTH")
    m.factor, m.iterations, m.vertex_group = 0.9, 40, "thrown"
    left = max((lengths(s * SIM_FPS)).max() for s in (8.7, 9.5, COAT_STOP + 0.10, 14.0))
    car.modifiers["cloth_cache"].eval_frame = frame
    print(f"{o.name}: {int(bad.sum())} thrown points healed, longest edge {left * 100:.1f} cm")


def pov_sleeves(h, col, part="sleeves", frame=60, tag="ride", region=None):
    """The coat while we are inside her: folded cloth riding on the simulated coat, but the lens sees only the outside
    of the torso, and the collar right under the camera is left out. The full coat takes over when consciousness leaves."""
    from . import wrinkles as WR
    j, car = h.parts["jacket"], h.carrier
    R, X, F, n = WR.coat(h, h.fold_src, "rider_coat", frame, tag)          # folded in the pose of this cloth frame
    name = f"RIDER_{part}_pov"
    if region:                                               # sleeves and body apart: a cuff that hangs against the coat must not be tied to it
        car = car.copy()
        car.name = f"RIDER_coat_carrier_{part}"
        col.objects.link(car)
        car.modifiers.remove(car.modifiers["tri"])
        me = car.data
        rest = np.empty(len(me.vertices) * 3, np.float32)
        me.attributes["rest"].data.foreach_get("vector", rest)
        rest = rest.reshape(-1, 3)
        on = arm_cloth(rest, -0.012) if region == "arms" else ~arm_cloth(rest, 0.012)
        g = car.vertex_groups.get(region) or car.vertex_groups.new(name=region)
        g.add([int(i) for i in np.where(on)[0]], 1.0, "REPLACE")
        cut = car.modifiers.new("cut", "MASK")
        cut.vertex_group = region
        h.carriers.append(car)
        arm = arm_cloth(R)[F].mean(1) >= 0.5
        F = F[arm if region == "arms" else ~arm]
        used = np.unique(F)
        F, R, X = np.searchsorted(used, F), R[used], X[used]
    o = geo.add(name, WR.to_mesh(name, X, R, F, list(j.data.materials)), col)
    o.parent = car.parent
    o.matrix_parent_inverse, o.matrix_basis = car.matrix_parent_inverse.copy(), car.matrix_basis.copy()
    if "tri" not in car.modifiers:
        tri = car.modifiers.new("tri", "TRIANGULATE")        # folded quads can be concave, triangles cannot
        tri.quad_method = "FIXED"
    car.modifiers["cloth_cache"].eval_frame = frame
    sd = o.modifiers.new("ride", "SURFACE_DEFORM")
    sd.target, sd.falloff = car, 4.0
    bpy.context.view_layer.update()
    with bpy.context.temp_override(object=o, active_object=o):
        bpy.ops.object.surfacedeform_bind(modifier="ride")
    if not sd.is_bound:
        raise RuntimeError("riding sleeves did not bind to the cloth")
    if region:
        heal(o, car, frame)
    if region == "arms":                                     # stretched over the bars the wet cloth clings: give the arms the body of a lined sleeve
        m = o.modifiers.new("even", "SMOOTH")
        m.factor, m.iterations = 0.5, 5
        m = o.modifiers.new("lining", "DISPLACE")
        m.strength, m.mid_level = 0.009, 0.0
    if not region:                                           # riding: the smallest folds pinch into pits that read as holes, so ease the sleeves only
        vg = o.vertex_groups.new(name="arms_even")
        vg.add([int(i) for i in np.where(arm_cloth(R))[0]], 1.0, "REPLACE")
        m = o.modifiers.new("even", "SMOOTH")
        m.factor, m.iterations, m.vertex_group = 0.5, 7, "arms_even"
        m = o.modifiers.new("lining", "DISPLACE")
        m.strength, m.mid_level, m.vertex_group = 0.005, 0.0, "arms_even"
    nz = h.J["joint-neck"][2]
    keep = ~((np.abs(R[:, 0]) < 0.12) & (R[:, 2] > nz - 0.035))
    vg = o.vertex_groups.new(name="pov_mask")
    vg.add([int(i) for i in np.where(keep)[0]], 1.0, "REPLACE")
    m = o.modifiers.new("mask", "MASK")
    m.vertex_group = "pov_mask"
    for i, mat in enumerate(o.data.materials):
        c = mat.copy()
        c.name = mat.name + "_pov"
        nt = c.node_tree
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        src = out.inputs["Surface"].links[0].from_socket
        g, tr, mx = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader")
        lp, both = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath")
        both.operation = "MULTIPLY"
        nt.links.new(g.outputs["Backfacing"], both.inputs[0])
        nt.links.new(lp.outputs["Is Camera Ray"], both.inputs[1])
        # torso only: in the sleeves the wet cloth lies flat on itself and must stay solid
        at, sx, ab, lt, tor = (nt.nodes.new(k) for k in ("ShaderNodeAttribute", "ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath"))
        at.attribute_name = "rest"
        ab.operation, lt.operation, tor.operation = "ABSOLUTE", "LESS_THAN", "MULTIPLY"
        lt.inputs[1].default_value = 0.215
        nt.links.new(at.outputs["Vector"], sx.inputs[0])
        nt.links.new(sx.outputs["X"], ab.inputs[0])
        nt.links.new(ab.outputs[0], lt.inputs[0])
        nt.links.new(lt.outputs[0], tor.inputs[1])
        # cloth right under the lens (a fold of the chest, the upper sleeve) must not float in the picture either
        cd, close, either, seen = nt.nodes.new("ShaderNodeCameraData"), *(nt.nodes.new("ShaderNodeMath") for _ in range(3))
        close.operation, either.operation, seen.operation = "LESS_THAN", "MAXIMUM", "MULTIPLY"
        close.inputs[1].default_value = 0.47 if region else 0.45
        nt.links.new(cd.outputs["View Distance"], close.inputs[0])
        nt.links.new(close.outputs[0], either.inputs[1])
        nt.links.new(either.outputs[0], seen.inputs[0])
        nt.links.new(lp.outputs["Is Camera Ray"], seen.inputs[1])
        if region:                                           # standing: the sewn forearms are the only cloth she sees
            nt.links.new(both.outputs[0], tor.inputs[0])
            nt.links.new(tor.outputs[0], either.inputs[0])
            hide = seen
        else:
            nt.links.new(g.outputs["Backfacing"], either.inputs[0])
            nt.links.new(seen.outputs[0], tor.inputs[0])
            hide = tor
        nt.links.new(hide.outputs[0], mx.inputs[0])
        nt.links.new(src, mx.inputs[1])
        nt.links.new(tr.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
        o.data.materials[i] = c
    h.parts[part] = o
    return o


def level_hem(h, o):
    """Cut the coat to one clean hem line, a little longer behind, before it is simulated."""
    me = o.data
    n = np.zeros(len(me.edges), int)
    ek = {tuple(sorted(e.vertices)): e.index for e in me.edges}
    for f in me.polygons:
        for k in f.edge_keys:
            n[ek[tuple(sorted(k))]] += 1
    bd = {v for e in me.edges if n[e.index] == 1 for v in e.vertices}
    hip = h.J["joint-pelvis"]
    for i in bd:
        c = me.vertices[i].co
        if c.z < hip[2] + 0.02 and abs(c.x) < 0.32:
            c.z = hip[2] - 0.205 - 0.035 * np.clip((hip[1] - c.y) / 0.15, -1, 1)
    store_rest(me)


def coat_trim(h, col, core, mat):
    """Sewn details in the coat's rest shape: storm placket with snaps, pocket flaps, seams, hem and cuff tabs."""
    P = np.array([v.co for v in core.data.vertices])
    tree = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(f.vertices) for f in core.data.polygons])
    J = h.J
    neck, hip = J["joint-neck"], J["joint-pelvis"]
    thread = M.simple("CoatThread", (0.13, 0.008, 0.028), 0.7)
    snap = M.steel("Snap", (0.34, 0.33, 0.32), 0.12, 0.28)
    b = geo.Builder()

    def cast(o, d, lift):
        hit, n, _, _ = tree.ray_cast(Vector(o), Vector(d).normalized(), 1.0)
        if hit is None:
            return None, None
        n = n if n.dot(Vector(d)) < 0 else -n
        return np.array(hit + n * lift), np.array(n)

    def stitch(pts, r=0.00055):
        for a, c in zip(pts[:-1], pts[1:]):
            b.cyl(r, a + (c - a) * 0.15, a + (c - a) * 0.80, thread, 5)

    def panel(x0, x1, z0, z1, nx, nz, height, hang=0.0, side=1, edge=0.0035):
        G = np.full((nz + 1, nx + 1, 3), np.nan)
        for i in range(nz + 1):
            for j in range(nx + 1):
                u, w = j / nx, i / nz
                rim = min(u, 1 - u) * abs(x1 - x0) < edge * 0.5 or min(w, 1 - w) * abs(z1 - z0) < edge * 0.5
                lift = 0.0002 if rim else height + hang * w ** 2 * math.sin(math.pi * u) ** 0.5
                q, _ = cast((x0 + (x1 - x0) * u, side * 0.6, z0 + (z1 - z0) * w), (0, -side, 0), lift)
                if q is not None:
                    G[i, j] = q
        V, F = G.reshape(-1, 3), []
        for i in range(nz):
            for j in range(nx):
                f = (i * (nx + 1) + j, i * (nx + 1) + j + 1, (i + 1) * (nx + 1) + j + 1, (i + 1) * (nx + 1) + j)
                if not np.isnan(V[list(f)]).any():
                    F.append(f)
        b.raw(np.nan_to_num(V), F, mat)
        return G
    top, hem = neck[2] - 0.045, P[np.abs(P[:, 0]) < 0.10][:, 2].min() + 0.012
    G = panel(-0.020, 0.032, top, hem, 8, 90, 0.0042)
    for k in (1, 7):
        stitch([q + np.array([0, 0.0006, 0]) for q in G[2:-2, k] if not np.isnan(q).any()])
    for w in np.linspace(0.05, 0.95, 7):
        q = G[int(w * 90), 4]
        if not np.isnan(q).any():
            b.lathe([(0.0, 0.0034), (0.0040, 0.0032), (0.0066, 0.0018), (0.0072, 0.0), (0.0072, -0.002)], 20, q, (-math.pi / 2, 0, 0), snap)
    for s in (-1, 1):
        z0 = hip[2] + 0.075
        F = panel(s * 0.060, s * 0.150, z0, z0 - 0.070, 12, 9, 0.0040, 0.006)
        stitch([q + np.array([0, 0.0006, 0]) for q in F[1, 1:-1] if not np.isnan(q).any()])
        stitch([q + np.array([0, 0.0006, 0]) for q in F[-2, 1:-1] if not np.isnan(q).any()])
        q = F[7, 6]
        if not np.isnan(q).any():
            b.lathe([(0.0, 0.0034), (0.0040, 0.0032), (0.0066, 0.0018), (0.0072, 0.0), (0.0072, -0.002)], 20, q, (-math.pi / 2, 0, 0), snap)
        # armhole seam and sleeve seam
        sh = J["joint-l-shoulder"] * np.array([s * np.sign(J["joint-l-shoulder"][0]), 1, 1])
        for x, r in ((0.172, 0.0016), (0.180, 0.0)):
            ring = []
            for a in np.linspace(0, 2 * math.pi, 72, endpoint=False):
                d = np.array([0, math.cos(a), math.sin(a)])
                q, _ = cast(np.array([s * x, sh[1], sh[2] - 0.045]) + d * 0.45, -d, 0.0007)
                if q is not None and np.linalg.norm(q - np.array([s * x, sh[1], sh[2] - 0.045])) < 0.20:
                    ring.append(q)
            if len(ring) > 20:
                if r:
                    b.tube(ring, r, mat, 6)
                else:
                    stitch(ring[::1])
        # cuff tab and turned cuff
        el = J["joint-l-elbow"] * np.array([s * np.sign(J["joint-l-elbow"][0]), 1, 1])
        wr = J["joint-l-hand"] * np.array([s * np.sign(J["joint-l-hand"][0]), 1, 1])
        ax = (wr - el) / np.linalg.norm(wr - el)
        e1 = np.cross(ax, [0, 1, 0]); e1 /= np.linalg.norm(e1)
        e2 = np.cross(ax, e1)
        for u, r in ((0.905, 0.0024), (0.835, 0.0)):
            ring = []
            for a in np.linspace(0, 2 * math.pi, 48, endpoint=False):
                d = e1 * math.cos(a) + e2 * math.sin(a)
                q, _ = cast(el + ax * u * np.linalg.norm(wr - el) + d * 0.16, -d, 0.0007)
                if q is not None:
                    ring.append(q)
            if len(ring) > 12:
                if r:
                    b.tube(ring + ring[:1], r, mat, 6)
                else:
                    stitch(ring + ring[:1])
        V, F2 = [], []
        for i in range(15):
            for j in range(5):
                a = math.radians(20 + 105 * i / 14)
                d = e1 * math.cos(a) + e2 * math.sin(a)
                u = 0.850 + 0.055 * j / 4 * 0.75
                q, _ = cast(el + ax * u * np.linalg.norm(wr - el) + d * 0.16, -d, 0.0002 if i in (0, 14) or j in (0, 4) else 0.0036)
                V.append(q if q is not None else el)
        for i in range(14):
            for j in range(4):
                F2.append((i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j))
        b.raw(V, F2, M.black_plastic())
    # yoke seam across back and chest
    for side in (-1, 1):
        for dz in (0.0, -0.006):
            line = [cast((x, side * 0.6, neck[2] - 0.155 + dz + 0.012 * math.cos(x * 16)), (0, -side, 0), 0.0007)[0] for x in np.linspace(-0.165, 0.165, 70)]
            line = [q for q in line if q is not None and (abs(q[0]) > 0.036 or side < 0)]
            if side > 0:
                parts = [[q for q in line if q[0] < 0], [q for q in line if q[0] > 0]]
            else:
                parts = [line]
            for ln in parts:
                if len(ln) > 3:
                    b.tube(ln, 0.0014, mat, 6) if dz == 0.0 else stitch(ln)
    me = b.build("RIDER_coat_trim")
    store_rest(me)
    return geo.add("RIDER_coat_trim", me, col)


COAT_JAM = 7.60                # second of the coat simulation in which the board breaks
COAT_STOP, COAT_HIT = 9.9565, 0.1875      # ... in which she is back in her body, and from there until the train is on her line


def coat_clock(w):
    """World second -> second of the coat simulation. Ride and crash play as simulated; while she fights the wheel the
    standing coat keeps stirring in the wind; from second nine on both clocks run together, and the moments
    time stops and the train reaches her line are the same moments on both."""
    from .timeline import W_JAM, W_FREEZE
    w = np.asarray(w, float)
    a, b = W_JAM + 0.60, 9.0
    e = b + COAT_STOP - W_FREEZE
    u = np.clip((w - a) / (b - a), 0, 1)
    stir = COAT_JAM + 0.60 + (e - COAT_JAM - 0.60) * u + 0.32 * np.sin(np.pi * u) * np.sin(2 * np.pi * 2.6 * u)
    v, hit = w - W_FREEZE, C.TRAIN_GAP / C.TRAIN_SPEED
    late = COAT_STOP + np.where(v < 0, v, np.where(v < hit, v * COAT_HIT / hit, v - hit + COAT_HIT))
    return np.where(w < a, w - W_JAM + COAT_JAM, np.where(w < b, stir, late))


def rider_cloth(h, col, seconds):
    from . import simulation as SM
    from .timeline import W_JAM, smoother
    j = h.parts["jacket"]
    SM.subdivide(j, 2)
    body = h.region("RIDER_collider", col, lambda c, f: c[2] > 0.55 or abs(c[0]) > 0.24, None, 0.004, group="helper-tights")
    body.hide_render = True
    J = h.J
    wx, nz, hz = abs(J["joint-l-hand"][0]), J["joint-neck"][2], J["joint-pelvis"][2]
    # an undecorated copy carries the sewn-on parts
    core = j.copy()
    core.data = j.data.copy()
    core.name = "RIDER_coat_core"
    col.objects.link(core)
    core.hide_render = True
    core.modifiers.clear()
    trim = coat_trim(h, col, core, j.data.materials[0])
    trim.parent = h.arm
    sd = trim.modifiers.new("sewn", "SURFACE_DEFORM")
    sd.target = core
    sd.falloff = 4.0
    core.parent = h.arm
    bpy.context.view_layer.update()
    with bpy.context.temp_override(object=trim, active_object=trim):
        bpy.ops.object.surfacedeform_bind(modifier="sewn")
    if not sd.is_bound:
        raise RuntimeError("coat trim did not bind to the cloth")
    h.parts["trim"] = trim
    h.core = core

    def pin(P):
        x = np.abs(P[:, 0])
        cuff = np.clip((h.along(P) - 0.80) / 0.08, 0, 1) * (x > 0.24)
        collar = np.clip((P[:, 2] - (nz + 0.002)) / 0.03, 0, 1) * (x < 0.14)
        yoke = 0.55 * np.clip((P[:, 2] - (nz - 0.13)) / 0.12, 0, 1)
        sleeve = 0.05 * np.clip((x - 0.20) / 0.05, 0, 1)
        return np.maximum.reduce([cuff, collar, yoke, sleeve, np.full(len(P), 0.012)])

    def wind(t):
        g = 1 + 0.55 * math.sin(t * 7.1) * math.sin(t * 2.3 + 1)
        ride = (95.0 + 45.0 * float(np.clip((t - 4.0) / 1.5, 0, 1))) * g * (1 - 0.85 * float(np.clip((t - COAT_JAM + 0.5) / 0.6, 0, 1)))
        if t < COAT_STOP:
            bow = 60.0 * float(np.clip((t - COAT_STOP + 1.2) / 1.2, 0, 1))      # air the train pushes ahead of itself
            return (-bow * g, -ride, 14 * math.sin(t * 9))
        u = t - COAT_STOP                     # yanked back, then the train's slipstream
        pull = 380 * math.exp(-((u - 0.12) / 0.10) ** 2)
        blast = 300 * float(np.clip((u - 0.22) / 0.12, 0, 1)) * math.exp(-max(0, u - 3.2) * 1.6)
        return (-60.0 * g - blast * g, pull - 0.25 * blast * math.sin(u * 13), 28 * math.sin(u * 17) * (blast > 5))

    stand = lambda w, jam=W_JAM: float(smoother(np.array([w]), jam + 0.08, jam + 0.46)[0])
    mc = SM.cloth(h, j, body, "rider_coat", seconds, wind, pin, bend=0.9, stiff=26, mass=0.30, quality=7, grow=0.055, pose=lambda s: set_pose(h, stand(s, COAT_JAM)),
                  keyed=[(h.arm, "location")] + [(o, f'constraints["{c.name}"].influence') for o, c in h.foot_con])
    set_pose(h, 0.0)
    m2 = core.modifiers.new("cloth_cache", "MESH_CACHE")
    for a in ("cache_format", "filepath", "play_mode", "time_mode", "eval_frame", "forward_axis", "up_axis"):
        setattr(m2, a, getattr(mc, a))
    sm = core.modifiers.new("relax", "SMOOTH")
    sm.factor, sm.iterations = 0.5, 2
    h.stand = stand
    body.hide_viewport = True
    fold_coat(h, col)
    return mc


def fold_coat(h, col):
    """Two folded coats on top of the simulation: one for the held world, where the lens walks around her and
    nothing moves, and one for the sleeves she sees while riding, which rides on the moving cloth."""
    from . import wrinkles as WR
    from .simulation import SIM_FPS
    from .timeline import TC
    j, core = h.parts["jacket"], h.core
    mats = list(j.data.materials)
    # the held coat: time stands still, so one shape is enough
    held = float(coat_clock(TC.local("simulation", C.T["face"]))) * SIM_FPS
    h.held_frame = round(held)
    R, X, F, n = WR.coat(h, j.data, "rider_coat", round(held), "held")
    me = WR.to_mesh("RIDER_jacket_folded", X, R, F, mats)
    # carrier of the riding sleeves: the simulated cloth itself, kept for playback
    car = core.copy()
    car.data = core.data.copy()
    car.name = "RIDER_coat_carrier"
    col.objects.link(car)
    car.hide_render = True
    h.carriers = [car]
    h.carrier = car
    # the sewn-on parts follow the folded surface
    lay = X[:n].copy()
    for m in ("cloth_cache", "relax"):
        core.modifiers.remove(core.modifiers[m])
    core.data.vertices.foreach_set("co", lay.astype(np.float32).ravel())
    core.data.update()
    j.data = me
    for m in ("cloth_cache", "relax"):
        j.modifiers.remove(j.modifiers[m])
    j.modifiers["thick"].thickness = 0.0012
    h.fold_src = car.data




def cap_mesh(name, ghost):
    """Peaked railwayman's cap (crown, piped band, glossy visor, badge)."""
    from .supernatural import ghost_mat
    if ghost:
        cloth_m = ghost_mat("SpiritCap", (0.42, 0.70, 1.0), 0.8, 0.92, (0.045, 0.080, 0.145), relief=0.003)
        band = ghost_mat("SpiritBand", (0.42, 0.70, 1.0), 0.6, 0.85, (0.20, 0.26, 0.34), relief=0.0)
        vis = ghost_mat("SpiritVisor", (0.60, 0.82, 1.0), 0.35, 0.97, (0.012, 0.018, 0.030), relief=0.0, inner=0.0)
        badge = ghost_mat("SpiritBrass")
    else:
        cloth_m = M.waxed_cloth("CapSerge", (0.014, 0.020, 0.042), rough=0.85, drop=0.12)
        band, vis = M.simple("CapBand", (0.20, 0.010, 0.022), 0.6), M.simple("CapVisor", (0.006, 0.006, 0.008), 0.12, coat=1.0)
        badge = M.steel("CapBadge", (0.45, 0.42, 0.36), 0.15, 0.25)
    b = geo.Builder()
    n = 56
    prof = [(0.098, 0.0), (0.100, 0.004), (0.100, 0.040), (0.103, 0.044), (0.126, 0.068), (0.131, 0.076), (0.126, 0.083), (0.085, 0.088), (0.0, 0.086)]
    V, F = geo.lathe_arrays(prof, n)
    V = [(x, y * 1.14, z + 0.10 * max(0, y) * (z / 0.09) + 0.0014 * math.sin(math.atan2(y, x) * 7) * (z > 0.06)) for x, y, z in V]
    k = 2 * n
    b.raw(V, [f for f in F if min(f) >= k], cloth_m)
    b.raw(V, [f for f in F if min(f) < k], band)
    VV, VF = [], []
    m = 26
    for i in range(m + 1):
        a = math.radians(18 + 144 * i / m)
        w = math.sin((a - math.radians(18)) / math.radians(144) * math.pi) ** 0.7
        for u in (0, 0.5, 1.0):
            r = 0.098 + 0.058 * u * w
            VV.append((r * math.cos(a), r * 1.14 * math.sin(a), 0.010 - 0.034 * u ** 1.3 * w))
    for i in range(m):
        for j in range(2):
            q = i * 3 + j
            VF.append((q, q + 1, q + 4, q + 3))
    b.raw(VV, VF, vis)
    if not ghost:
        b.raw([(x, y, z - 0.003) for x, y, z in VV], [f[::-1] for f in VF], vis)
    b.cyl(0.013, (0, 0.108, 0.026), (0, 0.120, 0.028), badge, 20, bevel=0.002)
    me = b.build(name)
    store_rest(me)
    return me


def lantern(name, col, loc=(0, 0, 0), parent=None):
    """Railway hand lamp hanging from its bail; origin at the top of the bail."""
    tin = M.steel(name + "_tin", (0.07, 0.075, 0.08), 0.55, 0.38)
    b = geo.Builder()
    top = -0.155
    b.tube([(-0.062, 0, top - 0.035), (-0.066, 0, top + 0.07), (-0.030, 0, -0.008), (0, 0, 0), (0.030, 0, -0.008), (0.066, 0, top + 0.07), (0.062, 0, top - 0.035)], 0.0024, tin, 8, res=8)
    b.lathe([(0.0, 0.040), (0.026, 0.038), (0.034, 0.026), (0.030, 0.018), (0.046, 0.010), (0.054, -0.004), (0.050, -0.014), (0.040, -0.016)], 36, (0, 0, top), mat=tin)
    b.lathe([(0.040, 0.0), (0.056, -0.004), (0.062, -0.020), (0.064, -0.062), (0.060, -0.070), (0.0, -0.070)], 40, (0, 0, top - 0.128), mat=tin)
    b.cyl(0.011, (0.05, 0, top - 0.150), (0.078, 0, top - 0.150), tin, 14, bevel=0.002)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        b.tube([(0.042 * math.cos(a), 0.042 * math.sin(a), top - 0.014), (0.058 * math.cos(a), 0.058 * math.sin(a), top - 0.07), (0.052 * math.cos(a), 0.052 * math.sin(a), top - 0.130)], 0.0018, tin, 6, res=6)
    b.lathe([(0.0503, 0), (0.0530, 0.002), (0.0503, 0.004)], 36, (0, 0, top - 0.074), mat=tin)
    body = geo.add(name, b.build(name), col, loc, parent=parent)
    g = geo.Builder()
    g.lathe([(0.036, -0.016), (0.046, -0.040), (0.050, -0.070), (0.046, -0.100), (0.040, -0.126)], 40, (0, 0, top), mat=M.glass("LampGlass", (0.97, 0.95, 0.92), 0.04))
    gl = geo.add(name + "_glass", g.build(name + "_glass"), col, parent=body)
    gl.visible_shadow = False
    f = geo.Builder()
    m, t = M.material(name + "_flame")
    st = t.value("Strength", 0.0)
    _, _, z = t.sep(t.coord("Object"))
    c = t.ramp(t.rng(z, top - 0.122, top - 0.070, smooth=False), [(0.0, (0.25, 0.35, 1.0)), (0.18, (1.0, 0.42, 0.10)), (0.6, (1.0, 0.60, 0.22)), (1.0, (1.0, 0.40, 0.08))])
    t.out(t.node("ShaderNodeEmission", {"Color": c, "Strength": st}).outputs[0])
    f.lathe([(0.0, -0.118), (0.0075, -0.110), (0.0105, -0.098), (0.0080, -0.084), (0.0035, -0.072), (0.0, -0.064)], 20, (0, 0, top), mat=m)
    fl = geo.add(name + "_flame", f.build(name + "_flame"), col, parent=body)
    ld = bpy.data.lights.new(name + "_light", "POINT")
    ld.color, ld.energy, ld.shadow_soft_size = (1.0, 0.50, 0.20), 0.0, 0.018
    lo = geo.add(name + "_light", ld, col, (0, 0, top - 0.09), parent=body)
    return dict(body=body, flame=fl, light=lo, mat=m, parts=[body, gl, fl])
