"""Spirit rendering and the two supernatural performers: the keeper and the rider's own
out-of-body self. All of it runs on the *supernatural* channel, which never freezes."""
import math
import numpy as np
import bpy
from mathutils import Matrix, Vector
from . import geo, materials as M, config as C, bicycle
from .nodes import material
from .human import Human

UP = Vector((0, 0, 1))


def ghost_mat(name="Spirit", tint=(0.50, 0.78, 1.0), rim=1.2, opacity=0.70, albedo=(0.07, 0.12, 0.20), fade=(0.02, 0.62),
              relief=0.012, inner=0.04, cavity=0.0, wrist=None):
    """A body made of fog that remembers its surface. Lamps and dusk light it like cloth or skin
    (diffuse share), silhouettes glow (Fresnel), and slow wisps eat holes toward the ground. wrist = (elbow, wrist, from, to): the body
    dissolves along the forearm, so no cut edge shows through a transparent sleeve."""
    m, t = material(name)
    if not t:
        return m
    ge = t.node("ShaderNodeNewGeometry")
    face = t.node("ShaderNodeLayerWeight", {"Blend": 0.28}).outputs["Facing"]
    f = t.math("POWER", face, 3.0)
    v = t.rest()
    time = t.value("sup_time", 0.0)
    n = t.noise(t.vmath("ADD", t.scale(v, (6, 6, 3.2)), t.xyz(0, 0, t.mul(time, -0.35))), 1.0, 5, 0.62, 0.6)
    wisp = t.rng(n, 0.34, 0.66)
    _, _, z = t.sep(ge.outputs["Position"])
    ground = t.rng(t.add(z, t.mul(t.sub(n, 0.5), 0.34)), fade[0], fade[1])
    vis = t.value("visibility", 1.0)
    a = t.add(t.mul(t.fmix(wisp, 0.62, 1.0), opacity), t.mul(f, 0.75))
    a = t.mul(t.mul(a, ground), t.mul(vis, t.inv(ge.outputs["Backfacing"])))
    if wrist:
        el, wr, a0, a1 = wrist
        k = (np.asarray(wr) - el) / ((np.asarray(wr) - el) @ (np.asarray(wr) - el))
        x, y, z2 = t.sep(v)
        run = t.add(t.add(t.mul(t.absn(x), float(k[0])), t.mul(y, float(k[1]))), t.sub(t.mul(z2, float(k[2])), float(k @ el)))
        a = t.mul(a, t.rng(run, a0, a1))
    crease = t.noise(t.scale(v, (1, 1, 0.45)), 17, 5, 0.6, 0.8)
    nrm = t.bump(crease, 0.45, relief)
    shade = t.rng(crease, 0.30, 0.70, 0.62, 1.12)
    if cavity:                                  # age: wrinkles, sockets and knuckle folds hold the dark
        shade = t.mul(shade, t.rng(ge.outputs["Pointiness"], 0.440, 0.515, 1.0 - cavity, 1.10))
    df = t.node("ShaderNodeBsdfDiffuse", {"Color": t.vmath("SCALE", tuple(albedo), scale=shade), "Normal": nrm}).outputs[0]
    em = t.node("ShaderNodeEmission", {"Color": tint, "Strength": t.add(t.mul(f, rim), t.mul(t.fmix(wisp, 0.5, 1.0), inner))}).outputs[0]
    lit = t.node("ShaderNodeAddShader", {0: em, 1: df}).outputs[0]
    tr = t.node("ShaderNodeBsdfTransparent").outputs[0]
    t.out(t.node("ShaderNodeMixShader", {0: t.math("MINIMUM", a, 1.0), 1: tr, 2: lit}).outputs[0])
    return m


def whiskers(h, col, mat, seed=5):
    """Full beard, moustache, eyebrows and the hair below the cap, as tapered 3-D strands."""
    rng = np.random.default_rng(seed)
    e = np.abs(h.J["joint-l-eye"])
    faces = [f for f, g in zip(h.faces, h.groups) if g == "body" and h.P[f[0]][2] > e[2] - 0.16]
    C0 = np.array([h.P[f].mean(0) for f in faces])
    Q = np.array([h.P[f][:4] if len(f) >= 4 else h.P[f][[0, 1, 2, 2]] for f in faces])
    N = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0])
    area = np.linalg.norm(N, axis=1) + np.linalg.norm(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 0]), axis=1)
    N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
    x, y, z = np.abs(C0[:, 0]), C0[:, 1], C0[:, 2] - e[2]
    lip = (z > -0.078) & (z < -0.060) & (x < 0.024)
    beard = ((z < -0.074) & (z > -0.128) & (y > 0.055) & (x < 0.075) & ~lip) | ((x > 0.050) & (y > 0.028) & (y < 0.088) & (z < 0.004) & (z > -0.10))
    zones = [
        ("moustache", (z > -0.064) & (z < -0.0525) & (x < 0.030) & (y > 0.115), 900, (0.020, 0.034), lambda p, n: n * 0.55 + np.array([1.05 * np.tanh(p[0] * 90), 0.0, -0.75])),
        ("beard", beard, 3600, (0.026, 0.046), lambda p, n: n * 0.55 + np.array([0.10 * np.sign(p[0]), 0.10, -1.0])),
        ("brows", (z > 0.012) & (z < 0.024) & (x > 0.012) & (x < 0.046) & (y > 0.10), 340, (0.009, 0.016), lambda p, n: n * 0.55 + np.array([0.9 * np.sign(p[0]), 0, 0.15])),
        ("hair", (z > -0.030) & (z < 0.060) & (y < 0.034) & (N[:, 2] < 0.8), 2200, (0.022, 0.040), lambda p, n: n * 0.35 + np.array([0, -0.25, -1.0])),
    ]
    V, F, off = [], [], 0
    seg = 5
    for nm, sel, cnt, (l0, l1), dirf in zones:
        ids = np.where(sel & (area > 0))[0]
        if not len(ids):
            continue
        pick = rng.choice(ids, cnt, p=area[ids] / area[ids].sum())
        for k in pick:
            u, w = rng.random(2)
            p = (Q[k, 0] * (1 - u) + Q[k, 1] * u) * (1 - w) + (Q[k, 3] * (1 - u) + Q[k, 2] * u) * w
            d = dirf(p, N[k]) + rng.normal(0, 0.16, 3)
            d /= np.linalg.norm(d)
            L = rng.uniform(l0, l1)
            wave = rng.normal(0, 0.10, 3)
            s0 = np.cross(d, (0.3, 0.2, 0.93))
            s0 /= np.linalg.norm(s0) + 1e-9
            s1 = np.cross(d, s0)
            r = rng.uniform(0.00042, 0.00072)
            for j in range(seg):
                q = j / (seg - 1)
                c = p - N[k] * 0.001 + d * L * q + (N[k] * 0.0 + np.array([0, 0, -0.35]) + wave) * L * q * q
                rr = r * (1 - 0.85 * q)
                for a in (0, 2.094, 4.189):
                    V.append(c + (s0 * math.cos(a) + s1 * math.sin(a)) * rr)
            for j in range(seg - 1):
                for i in range(3):
                    F.append((off + j * 3 + i, off + j * 3 + (i + 1) % 3, off + (j + 1) * 3 + (i + 1) % 3, off + (j + 1) * 3 + i))
            off += seg * 3
    me = geo.quads(h.name + "_whiskers", np.array(V), np.array(F), mat, True)
    from .human import store_rest
    store_rest(me)
    o = geo.add(h.name + "_whiskers", me, col)
    o.vertex_groups.new(name="head").add(range(len(V)), 1.0, "REPLACE")
    o.parent = h.arm
    o.modifiers.new("rig", "ARMATURE").object = h.arm
    return o


def ghost_eye():
    """Moist pale eye: iris and pupil placed from the eyeball's own rest coordinates."""
    m, t = material("SpiritEye")
    if t:
        ge = t.node("ShaderNodeNewGeometry")
        x, y, z = t.sep(t.rest())
        ax = t.sub(t.absn(x), t.value("eye_x", 0.0288))
        az = t.sub(z, t.value("eye_z", 1.687))
        r = t.math("SQRT", t.add(t.mul(ax, ax), t.mul(az, az)))
        iris, pupil = t.rng(r, 0.0062, 0.0055), t.rng(r, 0.0027, 0.0022)
        c = t.mix(iris, (0.50, 0.56, 0.62), (0.10, 0.22, 0.34))
        c = t.mix(pupil, c, (0.004, 0.005, 0.008))
        t.out(t.bsdf(color=c, rough=0.08, coat=1.0, coat_rough=0.02, spec=0.6))
    return m


class Keeper:
    """J. Hale, crossing keeper: greatcoat, cap, lantern, and one hand on the bicycle rack."""

    def __init__(self, col, bike):
        from . import characters as CH, simulation as SM
        self.col, self.bike = col, bike
        self.root = geo.empty("KEEPER_root", col, (C.LANE_X, -9, 0))
        g = ghost_mat("SpiritKeeper", (0.42, 0.70, 1.0), 0.95, 0.72, (0.050, 0.092, 0.165))
        face = ghost_mat("SpiritFace", (0.55, 0.78, 1.0), 0.40, 0.95, (0.27, 0.34, 0.42), relief=0.004, inner=0.012, cavity=0.80)
        hair = ghost_mat("SpiritHair", (0.70, 0.86, 1.0), 0.25, 0.92, (0.42, 0.49, 0.56), relief=0.0, inner=0.012)
        brass = ghost_mat("SpiritBrass", (0.75, 0.88, 1.0), 0.8, 0.95, (0.55, 0.62, 0.70), relief=0.0, inner=0.10)
        h = self.h = Human("KEEPER", female=0.0, old=0.95, height=0.45, stature=1.80)
        h.scale_hand = 1.06
        h.build_armature(col, self.root)
        mats = dict(coat=g, trousers=g, boots=g, hands=face, skin=face, eye=ghost_eye())
        p = self.parts = CH.dress(h, col, "KEEPER", mats, coat_len=1.0)
        hip = h.J["joint-pelvis"][2]
        p["skirt"] = h.region("KEEPER_skirt", col, lambda c, f: c[2] > 0.36, g, 0.045, smooth_iter=6, group="helper-skirt",
                              noise=lambda P: 0.014 * np.sin(np.arctan2(P[:, 1], P[:, 0]) * 9) * np.clip((hip + 0.05 - P[:, 2]) / 0.4, 0, 1))
        # thighs are covered by the greatcoat: leave them out so the coat reads as one garment through his haze
        tr0 = p["trousers"]
        z = np.array([v.co.z for v in tr0.data.vertices])
        tr0.vertex_groups.new(name="below_coat").add([int(i) for i in np.where(z < 0.50)[0]], 1.0, "REPLACE")
        tr0.modifiers.new("under_coat", "MASK").vertex_group = "below_coat"
        for k in ("jacket",):
            m = p[k].modifiers.new("sub", "SUBSURF")
            m.levels = m.render_levels = 1
        # turned-up collar and buttons
        neck = h.J["joint-neck"]
        b = geo.Builder()
        pr = [(0.082, -0.030), (0.094, 0.010), (0.106, 0.058), (0.109, 0.060), (0.112, 0.048), (0.104, 0.002), (0.098, -0.030)]
        b.lathe(pr, 40, (0, neck[1] + 0.012, neck[2] - 0.012), (math.radians(8), 0, 0), g, scale=(1, 1.12, 1))
        for z in np.linspace(neck[2] - 0.13, hip - 0.02, 6):
            for sx in (-0.055, 0.055):
                y = max(q[1] for q in h.P[h.body_idx] if abs(q[2] - z) < 0.03 and abs(q[0]) < 0.10) + 0.040
                b.cyl(0.011, (sx, y - 0.01, z), (sx, y + 0.004, z), brass, 16, bevel=0.002)
        me = b.build("KEEPER_trim")
        from .human import store_rest
        store_rest(me)
        tr = geo.add("KEEPER_trim", me, col)
        co = np.array([v.co for v in me.vertices])
        for nm, sel in (("spine_03", co[:, 2] > neck[2] - 0.26), ("spine_01", co[:, 2] <= neck[2] - 0.26)):
            tr.vertex_groups.new(name=nm).add([int(i) for i in np.where(sel)[0]], 1.0, "REPLACE")
        tr.parent = h.arm
        tr.modifiers.new("rig", "ARMATURE").object = h.arm
        p["trim"] = tr
        # cap follows the head bone
        crown = h.P[h.body_idx, 2].max()
        eye = (h.J["joint-l-eye"] + h.J["joint-r-eye"]) / 2
        cm = CH.cap_mesh("KEEPER_cap", True)
        cap = geo.add("KEEPER_cap", cm, col)
        for v in cm.vertices:
            v.co = Matrix.Rotation(math.radians(-7), 3, "X") @ v.co + Vector((0, eye[1] - 0.090, crown - 0.050))
        store_rest(cm)
        cap.vertex_groups.new(name="head").add(range(len(cm.vertices)), 1.0, "REPLACE")
        cap.parent = h.arm
        cap.modifiers.new("rig", "ARMATURE").object = h.arm
        p["cap"] = cap
        p["whiskers"] = whiskers(h, col, hair)
        self._pose(col)
        self.lamp = CH.lantern("KEEPER_lantern", col, parent=self.lamp_hook)
        self.specks = specks(col)

    # pulling pose: hips low and back, spine reaching, left hand locked on the rack
    def _pose(self, col):
        h, root = self.h, self.root
        p0 = Vector(h.J["joint-pelvis"])
        h.arm.location = Vector((0, 0, 0.800)) - p0
        X = (1, 0, 0)
        h.rot("pelvis", X, -10)
        for b, a in (("spine_01", 5), ("spine_02", 5), ("spine_03", 3)):
            h.rot(b, X, -a)
        h.rot("neck_01", X, 8)
        h.rot("head", X, 8)
        bpy.context.view_layer.update()
        self.k_neck = h.arm.pose.bones["neck_01"].rotation_quaternion.copy()
        self.k_head = h.arm.pose.bones["head"].rotation_quaternion.copy()
        # left hand on the rack rail (root space: rack end is 0.60 m ahead, 0.79 m up)
        self.grip = Vector((-0.115, 0.585, 0.800))
        f, n = Vector((0.15, 0.80, -0.58)).normalized(), Vector((0.05, -0.55, -0.83))
        rf, rn, _ = h.hand_frame("l")
        W = self.grip - f * 0.086 - n.normalized() * 0.026
        tgt = geo.empty("KEEPER_ik_hand_l", col, W, root)
        pole = geo.empty("KEEPER_pole_l", col, (-0.75, -0.1, 0.85), root)
        bpy.context.view_layer.update()
        h.ik("lowerarm_l", tgt, pole)
        h.orient("hand_l", geo.empty("KEEPER_rot_l", col, parent=root), rf, rn, f, n)
        h.curl("l", {"index": (52, 72, 46), "middle": (58, 76, 48), "ring": (62, 78, 48), "pinky": (64, 76, 46)}, thumb=(16, 30, 34))
        # right arm carries the lantern out to the side
        self.hook_pos = Vector((0.400, 0.115, 1.360))
        f2, n2 = Vector((0.72, 0.60, -0.10)).normalized(), Vector((0.10, -0.22, -1.0))
        rf, rn, _ = h.hand_frame("r")
        W2 = self.hook_pos - f2 * 0.088 - n2.normalized() * 0.022
        self.tgt_r = geo.empty("KEEPER_ik_hand_r", col, W2, root)
        pole = geo.empty("KEEPER_pole_r", col, (0.55, -0.55, 0.60), root)
        bpy.context.view_layer.update()
        h.ik("lowerarm_r", self.tgt_r, pole)
        h.orient("hand_r", geo.empty("KEEPER_rot_r", col, parent=root), rf, rn, f2, n2)
        h.curl("r", {"index": (58, 78, 50), "middle": (62, 80, 52), "ring": (64, 80, 52), "pinky": (66, 78, 50)}, thumb=(18, 32, 36))
        self.lamp_hook = geo.empty("KEEPER_lamp_hook", col, self.hook_pos, root)
        for s, pos, yaw in (("l", (-0.13, 0.36, 0.085), 6), ("r", (0.17, -0.36, 0.100), -28)):
            t = geo.empty(f"KEEPER_ik_foot_{s}", col, pos, root)
            k = geo.empty(f"KEEPER_pole_knee_{s}", col, (pos[0] * 1.6, 2.2, 0.7), root)
            bpy.context.view_layer.update()
            h.ik(f"calf_{s}", t, k)
            r = math.radians(yaw)
            h.orient(f"foot_{s}", geo.empty(f"KEEPER_rot_foot_{s}", col, parent=root), Vector((0, 1, 0)), UP, Vector((-math.sin(r), math.cos(r), -0.05 if s == "l" else 0.0)), UP)
        bpy.context.view_layer.update()

    def simulate(self, seconds):
        from . import simulation as SM
        h, sk = self.h, self.parts["skirt"]
        SM.subdivide(sk, 1)
        body = h.region("KEEPER_collider", self.col, lambda c, f: c[2] < 1.15 and abs(c[0]) < 0.3, None, 0.004, group="helper-tights")
        body.hide_render = True
        hz = h.J["joint-pelvis"][2]
        top = float(np.max([v.co.z for v in sk.data.vertices]))

        def pin(P):
            return np.clip((P[:, 2] - (top - 0.10)) / 0.06, 0, 1)

        def wind(t):   # a wind that belongs only to him
            return (12 * math.sin(t * 1.3), -9 - 11 * math.sin(t * 0.9 + 1), 4 * math.sin(t * 2.1))
        SM.cloth(h, sk, body, "keeper_coat", seconds, wind, pin, bend=1.0, stiff=12, mass=0.35)
        sk.modifiers.remove(sk.modifiers["thick"])      # single skin keeps the spirit airy
        body.hide_viewport = True

    def key_head(self, yaw, pitch):
        """Turn neck and head (degrees, per frame) on the supernatural clock."""
        h = self.h
        for bone, base, k in (("neck_01", self.k_neck, 0.40), ("head", self.k_head, 0.60)):
            pb = h.arm.pose.bones[bone]
            Mx = pb.bone.matrix_local.to_3x3()
            inv = Mx.inverted()
            q = []
            for y, p in zip(yaw, pitch):
                R = Matrix.Rotation(math.radians(-y * k), 3, "Z") @ Matrix.Rotation(math.radians(p * k), 3, "X")
                q.append((inv @ R @ Mx).to_quaternion() @ base)
            q = np.array([tuple(a) for a in q])
            for i in range(4):
                geo.key_array(h.arm, f'pose.bones["{bone}"].rotation_quaternion', q[:, i], i)

    def objects(self):
        return [o for o in self.parts.values()] + self.lamp["parts"] + [self.lamp["light"], self.specks[0]]


def specks(col, count=420):
    """Spectral embers that lift off the keeper and dissolve."""
    from .weather import _group, _points, GN, _instancer
    rng = np.random.default_rng(31)
    P = np.column_stack([rng.normal(0, 0.26, count), rng.normal(0.05, 0.26, count), rng.uniform(0.0, 1.5, count)])
    o = _points("KEEPER_specks", P, {"ph": rng.random(count), "sz": rng.uniform(0.4, 1.3, count) ** 2}, col)
    b = geo.Builder()
    b.lathe([(0, -1), (0.7, -0.7), (1, 0), (0.7, 0.7), (0, 1)], 8, mat=M.emitter("SpeckGlow", (0.62, 0.86, 1.0), 5.0), scale=(0.0021,) * 3)
    lib = geo.collection("SOURCES")
    s = geo.add("speck", b.build("speck"), lib)
    ng, ids = _group("SpeckField", [("Time", "NodeSocketFloat")])
    g = GN(ng)
    gi = g.N.new("NodeGroupInput")
    p = g.N.new("GeometryNodeInputPosition").outputs[0]
    ph = g.attr("ph", "FLOAT")
    u = g.m("FRACT", g.m("ADD", g.m("MULTIPLY", gi.outputs["Time"], 0.22), ph))
    sw = g.m("ADD", g.m("MULTIPLY", gi.outputs["Time"], 0.9), g.m("MULTIPLY", ph, 40.0))
    off = g.xyz(g.m("MULTIPLY", g.m("SINE", sw), 0.07), g.m("SUBTRACT", g.m("MULTIPLY", g.m("COSINE", sw), 0.06), g.m("MULTIPLY", u, 0.22)), g.m("MULTIPLY", u, 0.62))
    life = g.m("MULTIPLY", g.m("SINE", g.m("MULTIPLY", u, math.pi)), g.attr("sz", "FLOAT"))
    oi = g.N.new("GeometryNodeObjectInfo")
    oi.inputs["Object"].default_value = s
    _instancer(g, gi, oi.outputs["Geometry"], g.v("ADD", p, off), None, g.xyz(life, life, life))
    o.modifiers.new("specks", "NODES").node_group = ng
    o.visible_shadow = False
    return o, ids


class Spirit:
    """The rider's own translucent arms, posed in camera space while she is out of her body."""

    def __init__(self, col, camera):
        from . import characters as CH
        self.root = geo.empty("SPIRIT_root", col, (0, 0, 0), camera, (-math.pi / 2, 0, 0))
        coat = ghost_mat("SpiritCoat", (1.0, 0.42, 0.60), 1.0, 0.26, (0.40, 0.05, 0.11), fade=(-90, -89), inner=0.02)
        h = self.h = Human("SPIRIT", female=0.62, stature=1.67)
        h.scale_hand = 0.97
        h.build_armature(col, self.root)
        J = h.J
        eye = Vector((J["joint-l-eye"] + J["joint-r-eye"]) / 2)
        h.arm.location = Vector((0, 0.02, 0.02)) - eye
        self.parts = {}
        el = np.array([abs(J["joint-l-elbow"][0]), *J["joint-l-elbow"][1:]])
        wr = np.array([abs(J["joint-l-hand"][0]), *J["joint-l-hand"][1:]])

        g = ghost_mat("SpiritSelf", (0.66, 0.86, 1.0), 1.25, 0.30, (0.42, 0.52, 0.62), fade=(-90, -89), relief=0.002, inner=0.03,
                      wrist=(el, wr, 0.90, 1.00))

        def along(c):
            return ((np.array([abs(c[0]), c[1], c[2]]) - el) @ (wr - el)) / ((wr - el) @ (wr - el))
        self.parts["sleeves"] = h.region("SPIRIT_sleeves", col, lambda c, f: abs(c[0]) > 0.25 and along(c) < 0.955, coat,
                                         lambda P: 0.016 + 0.004 * np.sin(P[:, 0] * 90 + 4 * np.sin(P[:, 2] * 40)), smooth_iter=3, subdiv=2, group="helper-tights")
        self.parts["hands"] = h.region("SPIRIT_hands", col, lambda c, f: abs(c[0]) > 0.24 and along(c) > 0.76, g, 0.0012, subdiv=2)
        self.tgt = {}
        for s in "lr":
            sg = -1 if s == "l" else 1
            t = geo.empty(f"SPIRIT_ik_{s}", col, (sg * 0.165, 0.36, -0.30), self.root)
            pole = geo.empty(f"SPIRIT_pole_{s}", col, (sg * 0.55, -0.15, -0.95), self.root)
            bpy.context.view_layer.update()
            h.ik(f"lowerarm_{s}", t, pole)
            rf, rn, _ = h.hand_frame(s)
            f, n = Vector((-sg * 0.10, 0.62, 0.78)), Vector((-sg * 0.45, 0.70, -0.55))
            h.orient(f"hand_{s}", geo.empty(f"SPIRIT_rot_{s}", col, parent=self.root), rf, rn, f, n)
            h.curl(s, {"index": (4, 14, 8), "middle": (10, 18, 10), "ring": (16, 22, 12), "pinky": (18, 26, 14)}, thumb=(-6, 8, 10))
            self.tgt[s] = t

    def animate(self, t):
        """Raise the hands into view, drift, then let them fall away."""
        from .timeline import smoother, fbm1
        T = C.T
        up = smoother(t, T["hands_in"], T["hands_in"] + 0.9) * (1 - smoother(t, T["hands_out"] - 0.7, T["hands_out"] + 0.1))
        for i, s in enumerate("lr"):
            sg = -1 if s == "l" else 1
            lag = np.interp(t - 0.10 * i, t, up)
            loc = np.column_stack([sg * (0.24 - 0.075 * lag) + 0.008 * fbm1(t * 0.7, 40 + i),
                                   0.30 + 0.085 * lag + 0.010 * fbm1(t * 0.6, 44 + i),
                                   -0.62 + 0.345 * lag + 0.012 * fbm1(t * 0.8, 48 + i)])
            geo.key_transform(self.tgt[s], loc=loc)
