"""Sewn sleeves: her two forearms, a hand's length from the lens - riding to the crossing, and standing after the train.

The body coat is a cloth simulation; at this distance its sleeves are too coarse. Here each sleeve is sewn as a clean
tube around the arm in the pose of the shot, cut longer than the arm (a straight sleeve on a bent elbow has cloth to spare
on the inside), and the fold solver of `wrinkles` lets that cloth buckle. Then it gets what a real coat sleeve has:
a turned hem with two rows of stitches, a felled seam, a cuff strap with a snap. It is skinned to the arm bones.
"""
import hashlib
import math
import os
import bpy
import numpy as np
from mathutils import Matrix, Vector
from . import config as C, geo, materials as M, wrinkles as WR

S0, S1 = -0.170, 0.196                     # metres along the arm from the elbow: under the coat's upper sleeve ... the hem
NS, NA = 130, 132                          # rows along, points around
HEM = 0.024


def smooth(x, a, b):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def bell(d, w):
    return np.exp(-(d / w) ** 2)


class Arm:
    """Centre line and cross frame of one bent arm: sh, el, wr are the joints, up points away from the ground."""

    def __init__(self, sh, el, wr, up=(0, 0, 1), side=1):
        self.el, self.side = np.array(el, float), side
        self.ua = (self.el - sh) / np.linalg.norm(self.el - sh)
        self.fa = (np.array(wr) - self.el) / np.linalg.norm(np.array(wr) - self.el)
        self.up = np.array(up, float)

    def frame(self, s, r=0.065):
        """Position and (axis, top, side) at arc length s; the corner of the elbow is rounded over +-r."""
        s = np.asarray(s, float)
        k = np.clip((s + r) / (2 * r), 0, 1)
        ax = self.ua * (1 - k)[:, None] + self.fa * k[:, None]
        # integral of the blended direction, exact at both ends
        a = np.minimum(s, -r)
        m = np.clip(s, -r, r)
        P = self.el + self.ua * a[:, None] + self.fa * np.maximum(s - r, 0)[:, None]
        q = (m + r) / (2 * r)
        P = P + 2 * r * (self.ua * (q - q * q / 2)[:, None] + self.fa * (q * q / 2)[:, None])
        ax /= np.linalg.norm(ax, axis=1, keepdims=True)
        top = self.up - ax * (ax @ self.up)[:, None]
        top /= np.linalg.norm(top, axis=1, keepdims=True)
        return P, ax, top, np.cross(ax, top) * self.side


def grid():
    s = np.linspace(S0, S1, NS)
    i = int(np.argmin(np.abs(s - (S1 - HEM))))
    s[i], s[i + 1] = S1 - HEM - 0.0009, S1 - HEM + 0.0009                         # a tight pair of rows: the step of the turned hem
    a = np.arange(NA) / NA * 2 * math.pi
    SS, AA = np.meshgrid(s, a, indexing="ij")
    i = np.arange(NS * NA).reshape(NS, NA)
    F = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)
    return SS.ravel(), AA.ravel(), F


def tube(arm, s, a, wind=0.0):
    """The sleeve before it folds: lies on top of the arm, hangs below it, a little flattened by the wind."""
    P, ax, top, sd = arm.frame(s)
    r = 0.0475 + 0.0065 * (1 - smooth(s, 0.02, 0.19)) + 0.004 * bell(s, 0.07) - 0.0035 * smooth(s, 0.150, 0.172)
    hang = 0.0085 + 0.004 * smooth(s, -0.02, 0.08) - 0.0095 * smooth(s, 0.08, 0.145)      # at the wrist the knitted cuff underneath carries it
    c, d = np.cos(a), np.sin(a)
    rt = r * (0.96 + 0.12 * np.clip(-c, 0, 1) ** 1.5)
    return P + top * (rt * c - hang)[:, None] + sd * (r * 0.97 * d)[:, None]


def solve(arm, inner, tag, seed):
    s, a, F = grid()
    base = tube(arm, s, a)
    x = np.stack([np.cos(a), np.sin(a)], 1) @ inner                              # 1 on the inside of the elbow
    along = 0.055 + 0.30 * bell(s - 0.005, 0.060) * (0.35 + 0.65 * np.clip(x, 0, 1)) + 0.17 * bell(s - 0.128, 0.036) + 0.05 * smooth(s, 0.03, 0.08)
    along *= 1 - 0.92 * smooth(s, S1 - HEM - 0.012, S1 - HEM)                    # the hem is double cloth: it does not crumple
    across = 0.030 + 0.030 * bell(s, 0.08)
    across = across * (1 - 0.7 * smooth(s, S1 - HEM - 0.012, S1 - HEM))
    axis = arm.frame(s)[1]
    # pattern space must be the straight sleeve; only directions and proportions are read from it
    pin = s < S0 + 0.006
    src = open(__file__, "rb").read() + open(WR.__file__, "rb").read()
    key = hashlib.sha1(src + base.tobytes()).hexdigest()[:12]
    p = os.path.join(C.CACHE, f"folds_{tag}.npz")
    if os.path.exists(p):
        d = np.load(p)
        if str(d["key"]) == key or WR.sparse is None:
            return s, a, F, d["X"].astype(float), base
    X = WR.crumple(base, base, F, axis, along, across, 0.0150, 0.0055 - 0.0030 * smooth(s, 0.08, 0.13), pin, stiff_bend=0.21, slide=0.011, iters=520, seed=seed, relax=0)
    np.savez_compressed(p, key=key, X=X.astype(np.float32))
    return s, a, F, X, base


def wrap(A, s_soft, a_soft):
    """Blur a (rows, around, ...) grid; the angle wraps."""
    n = A.shape[0]
    k = np.exp(-0.5 * ((np.arange(n)[:, None] - np.arange(n)) / s_soft) ** 2)
    A = np.tensordot(k / k.sum(1, keepdims=True), A, 1)
    m = A.shape[1]
    d = np.abs(np.arange(m)[:, None] - np.arange(m))
    k = np.exp(-0.5 * (np.minimum(d, m - d) / a_soft) ** 2)
    return np.moveaxis(np.tensordot(k / k.sum(1, keepdims=True), np.moveaxis(A, 1, 0), 1), 0, 1)


class Surface:
    """Reads points and normals of the folded sleeve at any (s, a)."""

    def __init__(self, s, X, F):
        self.s = s.reshape(NS, NA)[:, 0]
        self.X, self.N = X.reshape(NS, NA, 3), WR.normals(X, F).reshape(NS, NA, 3)

    def at(self, G, s, a):
        s, a = np.broadcast_arrays(np.asarray(s, float), np.asarray(a, float))
        i = np.clip(np.searchsorted(self.s, s) - 1, 0, NS - 2)
        u = np.clip((s - self.s[i]) / (self.s[i + 1] - self.s[i]), 0, 1)[..., None]
        q = (a / (2 * math.pi) * NA) % NA
        j = q.astype(int) % NA
        v = (q - q.astype(int))[..., None]
        k = (j + 1) % NA
        return (G[i, j] * (1 - u) + G[i + 1, j] * u) * (1 - v) + (G[i, k] * (1 - u) + G[i + 1, k] * u) * v


def details(sf, thread, cloth, snap, seam):
    """Stitches of the hem and the seam, the cuff strap and its snap. Returns (stitch and snap mesh, strap points, strap faces)."""
    b = geo.Builder()

    def row(s, a, r=0.00042, on=0.0026, pitch=0.0037, lift=0.0003):
        P = sf.at(sf.X, s, a) + sf.at(sf.N, s, a) * lift
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        q = lambda x: np.array([np.interp(x, L, P[:, k]) for k in range(3)])
        for x in np.arange(0.001, L[-1] - on, pitch):
            b.cyl(r, q(x), q(x + on), thread, 5)
    ring = np.linspace(0, 2 * math.pi, 400)
    row(np.full(400, S1 - 0.0045), ring)
    row(np.full(400, S1 - HEM + 0.0040), ring)
    along = np.linspace(-0.06, S1 - HEM, 260)
    for d in (-0.075, 0.075):
        row(along, np.full(260, seam + d), lift=0.0002)
    # the strap: pulled taut over the folds, sewn into the seam side, its tongue pointing up over the wrist
    n, m, half = 60, 13, 0.0115
    a0, a1, sc = math.radians(-128), math.radians(16), S1 - HEM - 0.0165
    a = np.linspace(a0, a1, n)
    w = half * np.sqrt(np.clip(1 - np.clip((a - (a1 - 0.17)) / 0.17, 0, 1) ** 2.4, 0.0, 1)) + 0.0004
    v = np.linspace(-1, 1, m)
    S, A = sc + w[:, None] * v[None], np.repeat(a[:, None], m, 1)
    soft = wrap(sf.X, 4.0, 5.0)
    ns = wrap(sf.N, 4.0, 5.0)
    ns /= np.linalg.norm(ns, axis=2, keepdims=True)
    B, N = sf.at(soft, S, A), sf.at(ns, S, A)
    over = ((sf.at(sf.X, S, A) - B) * N).sum(2).max(1)
    pad = np.r_[np.full(8, over[0]), over, np.full(8, over[-1])]
    over = np.convolve(np.lib.stride_tricks.sliding_window_view(pad, 9).max(1), np.ones(9) / 9, "same")[4:4 + n]
    top = B + N * (over + 0.0024)[:, None, None]
    edge = 0.0010 * (np.abs(v) > 0.99)                                            # rolled edges
    top = top - N * edge[None, :, None]
    bot = top - N * 0.0021
    i = np.arange(n * m).reshape(n, m)
    q = lambda I: np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4)
    k = n * m
    rim = np.r_[i[0, :], i[1:, -1], i[-1, -2::-1], i[-2:0:-1, 0]]
    side = np.stack([rim, np.roll(rim, -1), np.roll(rim, -1) + k, rim + k], -1)
    F = np.concatenate([q(i), q(i)[:, ::-1] + k, side])
    V = np.concatenate([top.reshape(-1, 3), bot.reshape(-1, 3)])
    for e in (1, m - 2):                                                          # top-stitched all round
        P = top[2:-3, e] + N[2:-3, e] * 0.0003
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        f = lambda x: np.array([np.interp(x, L, P[:, c]) for c in range(3)])
        for x in np.arange(0.001, L[-1] - 0.0026, 0.0037):
            b.cyl(0.00042, f(x), f(x + 0.0026), thread, 5)
    c = int(np.argmin(np.abs(a - (a1 - 0.27))))
    p, nn = top[c, m // 2], N[c, m // 2]
    b.cyl(0.0062, p - nn * 0.0004, p + nn * 0.0012, snap, 28, r2=0.0056, bevel=0.0004)
    b.cyl(0.0036, p + nn * 0.0010, p + nn * 0.0019, snap, 24, r2=0.0028, bevel=0.0003)
    return b, V, F


def posed(rig, side):
    """Joints of the arm in the rig's space and the pose change of its two bones, as evaluated now."""
    ev = rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
    pb = ev.pose.bones
    up, lo, ha = (pb[f"{k}_{side}"] for k in ("upperarm", "lowerarm", "hand"))
    J = [np.array(b.head) for b in (up, lo, ha)]
    return J, [np.array(b.matrix @ b.bone.matrix_local.inverted()) for b in (up, lo)]


def unpose(P, s, D):
    """Undo the skinning: where must each point rest so that the pose puts it exactly here."""
    w = smooth(s, -0.045, 0.045)
    M_ = D[0][None] * (1 - w)[:, None, None] + D[1][None] * w[:, None, None]
    h = np.concatenate([P, np.ones((len(P), 1))], 1)[..., None]
    return np.linalg.solve(M_, h)[:, :3, 0], w


def build(h, col, dist, tag="ride", frame=61, part="sleeves", hidden=()):
    """Sew both sleeves in the pose of one frame, skin them to the arms and cut the old forearms out of the coat.
    dist: metres ridden, per frame; the wind of the ride ripples the loose cloth and dies when the wheel jams.
    part: the simulated coat they are sewn onto; hidden: frame ranges in which another pair is worn."""
    S = bpy.context.scene
    keep = S.frame_current
    S.frame_set(frame)
    rig = h.arm
    J, _ = posed(rig, "l")
    print(f"{tag} sleeves: elbow bent {math.degrees(math.acos(np.clip(np.dot(*[(b - a) / np.linalg.norm(b - a) for a, b in zip(J, J[1:])]), -1, 1))):.0f} degrees")
    up = np.array(rig.matrix_world.to_3x3().inverted() @ Vector((0, 0, 1)))
    coat = bpy.data.materials["Raincoat"]
    thread = bpy.data.materials.get("SleeveThread") or M.simple("SleeveThread", (0.17, 0.020, 0.045), 0.75)
    snap = bpy.data.materials.get("SleeveSnap") or M.steel("SleeveSnap", (0.34, 0.33, 0.32), 0.12, 0.30)
    out = []
    dist = np.asarray(dist, float)
    speed = np.gradient(dist) * C.FPS
    wind = geo.add(f"RIDER_{tag}_sleeve_wind", None, col, parent=rig)
    wind.empty_display_size = 0.05
    ahead = np.array(rig.matrix_world.to_3x3().inverted() @ Vector((0, 1, 0)))
    for k in range(3):
        geo.key_array(wind, "location", -0.045 * dist * ahead[k], k)
    tex = bpy.data.textures.new("SleeveWind", "CLOUDS")
    tex.noise_scale, tex.noise_depth = 0.055, 1
    for side, sg, seed in (("l", 1, 3), ("r", -1, 8)):
        J, D = posed(rig, side)
        arm = Arm(*J, up=up, side=sg)
        _, _, top, sd = arm.frame(np.zeros(1))
        v = arm.fa - arm.ua
        v /= np.linalg.norm(v)
        s, a, F, X, _ = solve(arm, np.array([v @ top[0], v @ sd[0]]), f"{tag}_{side}", seed)
        if sg < 0:
            F = F[:, ::-1]
        N = WR.normals(X, F)
        if ((X - arm.frame(s)[0]) * N).sum(1).mean() < 0:
            F, N = F[:, ::-1], -N
        seam = math.radians(118)
        da = np.abs((a - seam + math.pi) % (2 * math.pi) - math.pi)
        X = X + N * (0.0013 * (s > S1 - HEM) + 0.0009 * (da * 0.05 < 0.0050) * (s < S1 - HEM) * (s > S0 + 0.02))[:, None]
        # where each point lies on the coat's pattern (arms held out), for the weave, the wax cracks and the rain
        q = lambda k: h.J[f"joint-{side}-{k}"]
        pat = Arm(q("shoulder"), q("elbow"), q("hand"), side=sg)
        rest = lambda s_, a_: tube(pat, s_, a_)
        sf = Surface(s, X, F)
        b, V, FS = details(sf, thread, coat, snap, seam)
        weights = []

        def skin(o, P, s_):
            Q, w = unpose(P, s_, D)
            o.data.vertices.foreach_set("co", Q.astype(np.float32).ravel())
            o.data.update()
            o.parent = rig
            for k, ww in ((f"upperarm_{side}", 1 - w), (f"lowerarm_{side}", w)):
                g = o.vertex_groups.new(name=k)
                for i in np.where(ww > 1e-4)[0]:
                    g.add([int(i)], float(ww[i]), "REPLACE")
            m = o.modifiers.new("arm", "ARMATURE")
            m.object = rig
            out.append(o)
            return o

        def cloth(nm, P, F_, R, s_):
            me = geo.quads(nm, P, F_, coat, True)
            at = me.attributes.get("rest") or me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
            at.data.foreach_set("vector", R.astype(np.float32).ravel())
            return skin(geo.add(nm, me, col), P, s_)
        o = cloth(f"RIDER_{tag}_sleeve_{side}", X, F, rest(s, a), s)
        loose = smooth(s, -0.12, -0.03) * (1 - smooth(s, 0.095, 0.135)) * (0.40 + 0.60 * smooth(-np.cos(a), -0.3, 0.8)) * smooth(da, 0.12, 0.45)
        g = o.vertex_groups.new(name="loose")                                    # not where it is stitched, strapped or stretched
        for i in np.where(loose > 0.01)[0]:
            g.add([int(i)], float(loose[i]), "REPLACE")
        m = o.modifiers.new("wind", "DISPLACE")
        m.texture, m.texture_coords, m.texture_coords_object, m.vertex_group, m.mid_level = tex, "OBJECT", wind, "loose", 0.5
        geo.key_array(o, 'modifiers["wind"].strength', 0.0075 * np.clip(speed / 6.4, 0, 1))
        m = o.modifiers.new("cloth", "SOLIDIFY")
        m.thickness, m.offset = 0.0015, -1.0
        m = o.modifiers.new("round", "SUBSURF")
        m.levels, m.render_levels = 0, 1
        n = len(V)
        st = np.full(n, S1 - HEM - 0.0165)
        ang = np.tile(np.repeat(np.linspace(math.radians(-128), math.radians(16), 60), 13), 2)
        o = cloth(f"RIDER_{tag}_strap_{side}", V, FS, rest(st + np.tile(np.linspace(-0.0115, 0.0115, 13), 120), ang), st)
        t = b.build(f"RIDER_{tag}_stitch_{side}", weld=0)
        P = np.empty(len(t.vertices) * 3, np.float32)
        t.vertices.foreach_get("co", P)
        P = P.reshape(-1, 3).astype(float)
        skin(geo.add(f"RIDER_{tag}_stitch_{side}", t, col), P, np.where((P - arm.el) @ (arm.fa + arm.ua) < 0, (P - arm.el) @ arm.ua, (P - arm.el) @ arm.fa))
    # the simulated coat keeps its body and upper sleeves
    old = h.parts[part]
    n = len(old.data.vertices)
    R = np.empty(n * 3, np.float32)
    old.data.attributes["rest"].data.foreach_get("vector", R)
    R = R.reshape(-1, 3)
    el, sh = np.array(h.J["joint-l-elbow"]), np.array(h.J["joint-l-shoulder"])
    Q = np.column_stack([np.abs(R[:, 0]), R[:, 1], R[:, 2]])
    el[0], sh[0] = abs(el[0]), abs(sh[0])
    ua = (el - sh) / np.linalg.norm(el - sh)
    from .characters import arm_cloth
    gone = arm_cloth(R) & ((Q - el) @ ua > S0 + 0.028)
    old.vertex_groups["pov_mask"].remove([int(i) for i in np.where(gone)[0]])
    for o in out:
        geo.key_step(o, "hide_render", list(hidden))
    h.parts[f"{tag}_sleeves"] = out
    S.frame_set(keep)
    return out
