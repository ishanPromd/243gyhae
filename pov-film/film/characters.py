"""The rider (raincoat, hood, gloves) and the keeper (greatcoat, peaked cap)."""
import math
import numpy as np
import bpy
from mathutils import Matrix, Vector
from . import geo, materials as M, config as C, bicycle
from .human import Human, laplacian, store_rest, vertex_normals

GRIP = {f: v for f, v in (("index", (48, 62, 38)), ("middle", (56, 68, 40)), ("ring", (60, 70, 42)), ("pinky", (62, 68, 42)))}


def dress(h, col, prefix, mats, coat_len=None, loose=1.0):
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
    parts["jacket"] = h.region(prefix + "_jacket", col,
                               lambda c, f: (c[2] > hem and c[2] < neck + 0.045 or abs(c[0]) > 0.24) and
                               (abs(c[0]) < 0.24 or along(c)[0] < 0.955),
                               mats["coat"], coat_off, smooth_iter=9, group="helper-tights", post=drape)
    parts["trousers"] = h.region(prefix + "_trousers", col, lambda c, f: c[2] < hip + 0.10 and abs(c[0]) < 0.30 and c[2] > 0.085,
                                 mats["trousers"], lambda p: 0.010 + 0.016 * np.clip((0.55 - p[:, 2]) / 0.5, 0, 1),
                                 smooth_iter=3, subdiv=1, group="helper-tights",
                                 noise=lambda p: 0.006 * np.sin(p[:, 2] * 52 + 5 * np.sin(p[:, 0] * 30 + p[:, 1] * 26)))
    parts["boots"] = h.region(prefix + "_boots", col, lambda c, f: c[2] < 0.135 and abs(c[0]) < 0.4, mats["boots"],
                              lambda p: 0.010 + 0.004 * (p[:, 2] < 0.03), smooth_iter=4, subdiv=1, group="helper-tights")
    parts["hands"] = h.region(prefix + "_hands", col, lambda c, f: abs(c[0]) > 0.24 and along(c)[0] > 0.70, mats["hands"], 0.0016, subdiv=1)
    parts["head"] = h.region(prefix + "_head", col, lambda c, f: c[2] > neck - 0.06 and abs(c[0]) < 0.12, mats["skin"], 0, subdiv=1)
    parts["eyes"] = h.region(prefix + "_eye_l", col, lambda c, f: True, mats["eye"], 0, subdiv=1, group="helper-l-eye")
    parts["eyes2"] = h.region(prefix + "_eye_r", col, lambda c, f: True, mats["eye"], 0, subdiv=1, group="helper-r-eye")
    return parts


def hood(h, name, col, mat):
    """Hood: smoothed offset shell of the skull, opened at the face, with a stiff peak."""
    J = h.J
    eye = (J["joint-l-eye"] + J["joint-r-eye"]) / 2
    crown = h.P[h.body_idx, 2].max()
    neck = J["joint-neck"][2]
    cen = np.array([0, eye[1] - 0.085, eye[2] + 0.012])
    nu, nv = 40, 26
    V, F = [], []
    for i in range(nv + 1):           # v: 0 at the face opening -> 1 at the nape
        v = i / nv
        for j in range(nu + 1):       # u: under chin -> over crown -> under chin
            span = 132 + 48 * min(1.0, v / 0.22)      # open under the chin, closed behind it
            a = math.radians(-span + 2 * span * j / nu)
            rx, rz = 0.099 + 0.016 * math.sin(math.pi * v), 0.136 + 0.012 * math.sin(math.pi * v)
            shrink = 1.0 if v < 0.45 else math.cos((v - 0.45) / 0.55 * math.pi / 2) ** 0.62
            x = rx * math.sin(a) * shrink
            z = rz * math.cos(a) * (shrink if math.cos(a) > 0 else 0.55 + 0.45 * shrink)
            y = 0.112 - 0.250 * v
            peak = max(0.0, math.cos(a)) ** 2 * (1 - v) ** 3
            y += 0.046 * peak
            z += -0.020 * peak
            if math.cos(a) < 0:       # sweep down into the collar
                k = -math.cos(a)
                z -= 0.075 * k
                y -= 0.030 * k * (1 - v) + 0.0
                x *= 1 + 0.22 * k
            V.append(cen + np.array([x, y, z]))
    w = nu + 1
    for i in range(nv):
        for j in range(nu):
            F.append((i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j))
    P = np.array(V)
    rng = np.random.default_rng(5)
    N = vertex_normals(P, F)
    fold = 0.004 * np.sin(P[:, 1] * 95 + 3.0 * np.sin(P[:, 2] * 32)) * np.clip((cen[1] - P[:, 1] + 0.03) / 0.06, 0, 1)
    P = P + N * fold[:, None] + rng.normal(0, 0.0004, P.shape)
    me = geo.mesh(name, P, F, mat)
    store_rest(me)
    o = geo.add(name, me, col)
    vg = o.vertex_groups.new(name="head")
    vg.add(range(len(P)), 1.0, "REPLACE")
    nk = o.vertex_groups.new(name="spine_03")
    for i, p in enumerate(P):
        k = float(np.clip((eye[2] - 0.07 - p[2]) / 0.10, 0, 0.75))
        if k > 0:
            vg.add([i], 1 - k, "REPLACE")
            nk.add([i], k, "REPLACE")
    o.parent = h.arm
    o.modifiers.new("rig", "ARMATURE").object = h.arm
    m = o.modifiers.new("thick", "SOLIDIFY")
    m.thickness, m.offset = 0.0035, 1
    m = o.modifiers.new("sub", "SUBSURF")
    m.levels = m.render_levels = 1
    return o


def buff(h, name, col, mat):
    """Neck gaiter pulled up over nose and mouth."""
    J = h.J
    eye = (J["joint-l-eye"] + J["joint-r-eye"]) / 2
    neck = J["joint-neck"][2]
    return h.region(name, col, lambda c, f: neck - 0.02 < c[2] < eye[2] - 0.022 and abs(c[0]) < 0.09, mat,
                    0.0045, smooth_iter=9, subdiv=1)


def glasses(h, name, col):
    """Clear rain glasses: thin wrap lens, brow bar and temples."""
    eye = (h.J["joint-l-eye"] + h.J["joint-r-eye"]) / 2
    b = geo.Builder()
    V, F = [], []
    n, m = 28, 8
    for i in range(n + 1):
        a = math.radians(-62 + 124 * i / n)
        nose = 0.012 * math.exp(-(a / 0.14) ** 2)
        for j in range(m + 1):
            k = j / m
            V.append((0.074 * math.sin(a), eye[1] - 0.028 + 0.066 * math.cos(a) + 0.004 * math.sin(math.pi * k),
                      eye[2] + 0.021 - (0.042 - nose) * k * (1 - 0.25 * (abs(a) / 1.08) ** 3)))
    for i in range(n):
        for j in range(m):
            F.append((i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1))
    b.raw(V, F, M.glass("Visor", (0.80, 0.86, 0.90), 0.03))
    top = [V[i * (m + 1)] for i in range(n + 1)]
    b.tube(top, 0.0022, M.black_plastic(), 8)
    for e in (0, n):
        x, y, z = V[e * (m + 1)]
        b.tube([(x, y, z), (x * 1.06, y - 0.045, z), (x * 1.04, y - 0.095, z - 0.012)], 0.0020, M.black_plastic(), 8, res=4)
    o = geo.add(name, b.build(name), col)
    o.vertex_groups.new(name="head").add(range(len(o.data.vertices)), 1.0, "REPLACE")
    o.parent = h.arm
    o.modifiers.new("rig", "ARMATURE").object = h.arm
    return o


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
    sc = h.scale_hand
    W = G - f * 0.082 * sc - n * 0.037
    tgt = geo.empty(f"{prefix}_ik_hand_{s}", col, W)
    bicycle.attach(tgt, bars_parent)
    pole = geo.empty(f"{prefix}_pole_elbow_{s}", col, (sg * 0.42, -0.35, 0.35), parent=h.arm.parent)
    bpy.context.view_layer.update()
    h.ik(f"lowerarm_{s}", tgt, pole)
    ori = geo.empty(f"{prefix}_rot_hand_{s}", col, W)
    ori.parent = bars_parent
    ori.matrix_parent_inverse = bars_parent.matrix_world.inverted()
    h.orient(f"hand_{s}", ori, rf, rn, f, n)
    h.curl(s, GRIP, thumb=(18, 26, 30))
    return tgt


def build_rider(col, bike):
    h = Human("RIDER", female=0.62, stature=1.67)
    h.scale_hand = 0.97
    h.build_armature(col)
    mats = dict(coat=M.waxed_cloth("Raincoat", M.RASPBERRY, translucent=0.10, band=(1.085, 0.014)), trousers=M.denim(),
                boots=M.leather("Boots", (0.030, 0.018, 0.012)), hands=M.glove(), skin=M.skin(),
                eye=M.simple("Eye", (0.22, 0.20, 0.19), 0.06, coat=1.0))
    p = dress(h, col, "RIDER", mats)
    p["hood"] = hood(h, "RIDER_hood", col, mats["coat"])
    p["buff"] = buff(h, "RIDER_buff", col, M.waxed_cloth("Buff", (0.020, 0.024, 0.034), rough=0.8, drop=0.1))
    p["glasses"] = glasses(h, "RIDER_glasses", col)
    seat(h, bike["root"], (0, -0.255, 1.035), lean=19)
    for s in "lr":
        grip_hand(h, s, bike["bars"], col, "RIDER")
        sg = -1 if s == "l" else 1
        # foot rides the pedal; ankle target sits above and behind the axle
        off = Vector((sg * 0.0, -0.095, 0.085))
        ank = geo.empty(f"RIDER_ik_foot_{s}", col, off, parent=bike[f"pedal_{s}"])
        kn = geo.empty(f"RIDER_pole_knee_{s}", col, (sg * 0.11, 1.4, 0.75), parent=bike["root"])
        bpy.context.view_layer.update()
        h.ik(f"calf_{s}", ank, kn)
        ft = h.arm.data.bones[f"foot_{s}"]
        rot = geo.empty(f"RIDER_rot_foot_{s}", col, parent=bike[f"pedal_{s}"])
        h.orient(f"foot_{s}", rot, Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((sg * 0.05, 1, -0.10)), Vector((0, 0.10, 1)))
    bpy.context.view_layer.update()
    h.parts = p
    return h


POV_HIDDEN = ("jacket", "hood", "buff", "head", "eyes", "eyes2", "glasses")   # hidden from camera while inside the head


def pov_sleeves(h, col):
    """First person sees sleeves only: same cloth cache, torso masked, camera rays only."""
    j = h.parts["jacket"]
    o = j.copy()
    o.name = "RIDER_sleeves_pov"
    col.objects.link(o)
    vg = o.vertex_groups.new(name="sleeve_mask")
    rest = np.empty(len(j.data.vertices) * 3, np.float32)
    j.data.attributes["rest"].data.foreach_get("vector", rest)
    R = rest.reshape(-1, 3)
    x = np.abs(R[:, 0])
    vg.add([int(i) for i in np.where((x > 0.265) & (h.along(R) < 0.80))[0]], 1.0, "REPLACE")   # cuffs ride up when she reaches
    m = o.modifiers.new("mask", "MASK")
    m.vertex_group = "sleeve_mask"
    for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
        setattr(o, a, False)
    h.parts["sleeves"] = o
    return o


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


def rider_cloth(h, col, seconds):
    from . import simulation as SM
    from .timeline import W_FREEZE
    j = h.parts["jacket"]
    SM.subdivide(j, 1)
    body = h.region("RIDER_collider", col, lambda c, f: c[2] > 0.55 or abs(c[0]) > 0.24, None, 0.004, group="helper-tights")
    body.hide_render = True
    J = h.J
    wx, nz, hz = abs(J["joint-l-hand"][0]), J["joint-neck"][2], J["joint-pelvis"][2]

    def pin(P):
        x = np.abs(P[:, 0])
        cuff = np.clip((h.along(P) - 0.72) / 0.14, 0, 1) * (x > 0.24)
        collar = np.clip((P[:, 2] - (nz + 0.002)) / 0.03, 0, 1) * (x < 0.14)
        yoke = 0.75 * np.clip((P[:, 2] - (nz - 0.26)) / 0.16, 0, 1)
        sleeve = 0.30 * np.clip((x - 0.20) / 0.05, 0, 1)
        base = 0.03 + 0.05 * np.clip((P[:, 2] - hz) / 0.25, 0, 1)
        return np.maximum.reduce([cuff, collar, yoke, sleeve, base])

    def wind(t):
        g = 1 + 0.55 * math.sin(t * 7.1) * math.sin(t * 2.3 + 1)
        ride = 130.0 * g
        if t < W_FREEZE:
            return (0, -ride, 18 * math.sin(t * 9))
        u = t - W_FREEZE                      # yanked back, then the train's slipstream
        pull = 420 * math.exp(-((u - 0.15) / 0.12) ** 2)
        blast = 330 * float(np.clip((u - 0.28) / 0.12, 0, 1)) * math.exp(-max(0, u - 3.3) * 1.6)
        return (-blast * g, pull - 0.25 * blast * math.sin(u * 13), 30 * math.sin(u * 17) * (blast > 5))

    mc = SM.cloth(h, j, body, "rider_coat", seconds, wind, pin, bend=1.6, stiff=18, mass=0.28, quality=8)
    body.hide_viewport = True
    return mc
