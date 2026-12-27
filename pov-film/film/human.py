"""Anatomically correct rigged humans.

Body mesh, joint layout and skin weights come from the MakeHuman / MPFB project (CC0,
bundled in assets/mpfb_cc0). This module mixes the macro shape targets, builds a real
Blender armature with IK for arms and legs, poses every finger and extracts body regions
as separate meshes so clothing can be generated from the same topology.
"""
import gzip
import json
import math
import os
import numpy as np
import bpy
from mathutils import Matrix, Vector, Quaternion
from . import config as C
from . import geo

_cache = {}


def _load_base():
    if "base" in _cache:
        return _cache["base"]
    V, VT, faces, uvs, groups, g = [], [], [], [], [], ""
    joints = {}
    with gzip.open(os.path.join(C.ASSETS, "base.obj.gz"), "rt") as f:
        for ln in f:
            if ln.startswith("v "):
                V.append([float(x) for x in ln.split()[1:4]])
            elif ln.startswith("vt "):
                VT.append([float(x) for x in ln.split()[1:3]])
            elif ln.startswith("g "):
                g = ln.split()[1]
            elif ln.startswith("f "):
                idx = [int(p.split("/")[0]) - 1 for p in ln.split()[1:]]
                if g.startswith("joint-"):
                    joints.setdefault(g, set()).update(idx)
                else:
                    faces.append(idx)
                    uvs.append([int(p.split("/")[1]) - 1 for p in ln.split()[1:]])
                    groups.append(g)
    with gzip.open(os.path.join(C.ASSETS, "weights.game_engine.json.gz"), "rt") as f:
        w = json.load(f)["weights"]
    with open(os.path.join(C.ASSETS, "rig.game_engine.json")) as f:
        rig = json.load(f)
    rig = rig.get("bones", rig)
    _cache["uv"] = (np.array(VT), uvs)
    _cache["base"] = (np.array(V), faces, np.array(groups), {k: sorted(v) for k, v in joints.items()}, w, rig)
    return _cache["base"]


def skin_regions():
    """Per-vertex weights of named skin regions (see scripts/make_face_masks.py)."""
    if "regions" not in _cache:
        n = len(_load_base()[0])
        with gzip.open(os.path.join(C.ASSETS, "skin_regions.json.gz"), "rt") as f:
            d = json.load(f)
        out = {}
        for k, v in d.items():
            a = np.zeros(n)
            a[[int(i) for i in v]] = list(v.values())
            out[k.replace("-", "_")] = a
        _cache["regions"] = out
    return _cache["regions"]


def _target(path):
    out_i, out_d = [], []
    with gzip.open(os.path.join(C.ASSETS, "targets", path + ".target.gz"), "rt") as f:
        for ln in f:
            if ln.strip() and not ln.startswith("#"):
                p = ln.split()
                out_i.append(int(p[0]))
                out_d.append([float(x) for x in p[1:4]])
    return np.array(out_i, int), np.array(out_d, float).reshape(-1, 3)


class Human:
    """female / old are 0..1 macro weights; the character faces +Y after placement.
    shape: extra body targets, face: expression targets (both {target path: weight})."""

    def __init__(self, name, female=0.5, old=0.0, height=0.0, stature=None, shape=None, face=None):
        self.name = name
        V, self.faces, self.groups, joints, self.weights, self.rig = _load_base()
        V = V.copy()
        for g, wg in (("female", female), ("male", 1 - female)):
            for a, wa in (("old", old), ("young", 1 - old)):
                if wg * wa <= 0:
                    continue
                i, d = _target(f"universal-{g}-{a}-averagemuscle-averageweight")
                np.add.at(V, i, d * wg * wa)
                for r in ("african", "asian", "caucasian"):
                    i, d = _target(f"{r}-{g}-{a}")
                    np.add.at(V, i, d * wg * wa / 3)
        if height > 0:
            i, d = _target("height/male-old-averagemuscle-averageweight-maxheight")
            np.add.at(V, i, d * height)
        for k, wt in (shape or {}).items():
            i, d = _target(k)
            np.add.at(V, i, d * wt)
        # MakeHuman (x, y-up, z-forward) decimetres -> Blender metres, facing +Y
        conv = lambda q: np.column_stack([-q[:, 0], q[:, 2], q[:, 1]]) * 0.1
        P = conv(V)
        E = np.zeros_like(V)                  # the expression is kept apart: hair, lashes and masks use the neutral face
        for k, wt in (face or {}).items():
            i, d = _target(k)
            np.add.at(E, i, d * wt)
        E = conv(E)
        body = np.unique(np.concatenate([f for f, g in zip(self.faces, self.groups) if g == "body"]))
        if stature:
            k = stature / np.ptp(P[body, 2])
            P, E = P * k, E * k
        P[:, 2] -= P[body, 2].min()
        self.neutral = P
        self.J = {k: P[v].mean(0) for k, v in joints.items()}
        self.P = P = P + E
        self.body_idx = body
        self.W = {k: (np.array([i for i, _ in v], int), np.array([w for _, w in v], float)) for k, v in self.weights.items()}
        self.arm = None

    # ------------------------------------------------------------- armature
    def build_armature(self, col, parent=None):
        ad = bpy.data.armatures.new(self.name + "_rig")
        ob = geo.add(self.name + "_rig", ad, col, parent=parent)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.mode_set(mode="EDIT")
        order, done = [], set()
        while len(order) < len(self.rig):
            for k, v in self.rig.items():
                if k not in done and (not v["parent"] or v["parent"] in done):
                    order.append(k)
                    done.add(k)
        for k in order:
            v = self.rig[k]
            b = ad.edit_bones.new(k)
            ends = []
            for e in ("head", "tail"):
                s = v[e]
                ends.append(self.J[s["cube_name"]] if s["strategy"] == "CUBE" else self.P[s["vertex_indices"]].mean(0))
            b.head, b.tail = ends
            if (b.tail - b.head).length < 1e-3:
                b.tail = b.head + Vector((0, 0, 0.05))
            if v["parent"]:
                b.parent = ad.edit_bones[v["parent"]]
            # deterministic roll: bone X axis as close as possible to character X
            b.align_roll(Vector((0, 1, 0)) if abs(b.vector.normalized().y) < 0.9 else Vector((0, 0, 1)))
        bpy.ops.object.mode_set(mode="OBJECT")
        ad.display_type = "STICK"
        self.arm = ob
        return ob

    # --------------------------------------------------------- mesh extraction
    def region(self, name, col, face_filter, mat=None, offset=0.0, smooth_iter=0, subdiv=0, group="body",
               thickness=0.0, skin=True, noise=None, post=None):
        """Extract a body region as its own skinned object, optionally pushed out as clothing."""
        pick = [i for i, (f, g) in enumerate(zip(self.faces, self.groups)) if g == group and face_filter(self.P[f].mean(0), f)]
        fs = [self.faces[i] for i in pick]
        idx = np.unique(np.concatenate(fs))
        remap = -np.ones(len(self.P), int)
        remap[idx] = np.arange(len(idx))
        F = [tuple(remap[i] for i in f) for f in fs]
        P = self.P[idx].copy()
        if smooth_iter:
            P = laplacian(P, F, smooth_iter)
        if offset is not None and (callable(offset) or offset):
            N = vertex_normals(P, F)
            d = offset(P) if callable(offset) else offset
            P = P + N * np.reshape(np.broadcast_to(d, (len(P),)), (-1, 1))
        if noise:
            P = P + vertex_normals(P, F) * noise(P)[:, None]
        if post:
            P = post(P)
        me = geo.mesh(name, P, F, mat)
        store_rest(me)
        if group == "body":
            VT, uvs = _cache["uv"]
            uv = np.concatenate([VT[uvs[i]] for i in pick]).astype(np.float32)
            if len(uv) == len(me.loops):
                me.uv_layers.new(name="skin").data.foreach_set("uv", uv.ravel())
            for k, w in skin_regions().items():          # lips, lids, ears, nails... as vertex weights for the skin shader
                if w[idx].max() > 0.05:
                    me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", w[idx].astype(np.float32))
        o = geo.add(name, me, col)
        if skin:
            self.skin(o, idx)
        if thickness:
            m = o.modifiers.new("thick", "SOLIDIFY")
            m.thickness, m.offset = thickness, 1.0
        if subdiv:
            m = o.modifiers.new("sub", "SUBSURF")
            m.levels = m.render_levels = subdiv
        return o

    def eyeball(self, name, col, mat, group, rings=44, seg=64):
        """A round eyeball in place of the base mesh's 70-sided one: fine enough for a full-size close-up, with the bulge
        of the cornea, so that lamps leave a point of light in the eye. The pole looks along +Y."""
        P = self.P[np.unique(np.concatenate([f for f, g in zip(self.faces, self.groups) if g == group]))]
        s = np.linalg.lstsq(np.c_[2 * P, np.ones(len(P))], (P ** 2).sum(1), rcond=None)[0]      # sphere through the old one
        c, r = s[:3], math.sqrt(s[3] + (s[:3] ** 2).sum()) * 0.972
        u = np.linspace(0, 1, rings + 1)
        th = math.pi * (0.45 * u + 0.55 * u ** 3)                                 # rings close together over the iris
        a = np.linspace(0, 2 * math.pi, seg, endpoint=False)
        rho = r * np.sin(th)
        y = r * np.cos(th)
        k = np.clip(1 - rho / 0.0066, 0, 1) * (th < 1.0)
        y = y + 0.0013 * k * k * (3 - 2 * k)
        V = np.stack([rho[:, None] * np.cos(a), np.broadcast_to(y[:, None], (rings + 1, seg)), rho[:, None] * np.sin(a)], -1)
        i = np.arange((rings + 1) * seg).reshape(rings + 1, seg)
        F = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)
        me = geo.quads(name, V.reshape(-1, 3) + c, F, mat, True)
        store_rest(me)
        o = geo.add(name, me, col)
        o.vertex_groups.new(name="head").add(range(len(me.vertices)), 1.0, "REPLACE")
        o.parent = self.arm
        o.modifiers.new("rig", "ARMATURE").object = self.arm
        return o

    def skin(self, o, idx):
        look = -np.ones(len(self.P), int)
        look[idx] = np.arange(len(idx))
        for b, (i, w) in self.W.items():
            k = look[i]
            m = (k >= 0) & (w > 1e-3)
            if m.any():
                vg = o.vertex_groups.new(name=b)
                for a, x in zip(k[m], w[m]):
                    vg.add([int(a)], float(x), "REPLACE")
        o.parent = self.arm
        md = o.modifiers.new("rig", "ARMATURE")
        md.object = self.arm
        return o

    # ----------------------------------------------------------------- posing
    def rot(self, bone, axis, deg):
        """Rotate a bone about an axis given in rest armature space (accumulates)."""
        pb = self.arm.pose.bones[bone]
        pb.rotation_mode = "QUATERNION"
        M = pb.bone.matrix_local.to_3x3()
        q = (M.inverted() @ Matrix.Rotation(math.radians(deg), 3, Vector(axis)) @ M).to_quaternion()
        pb.rotation_quaternion = q @ pb.rotation_quaternion

    def hand_frame(self, s):
        """(finger direction, palm normal) of the rest hand; s is 'l' or 'r'."""
        h = {b: Vector(self.arm.data.bones[f"{b}_{s}"].head_local) for b in
             ("hand", "index_01", "middle_01", "pinky_01")}
        f = (h["middle_01"] - h["hand"]).normalized()
        across = (h["index_01"] - h["pinky_01"]).normalized()
        n = f.cross(across).normalized()
        n = n if s == "l" else -n     # palm normal points out of the palm
        return f, n, across

    def curl(self, s, amounts, spread=0.0, thumb=(0, 0, 0)):
        """Curl fingers about the knuckle line. amounts = {finger: (mcp, pip, dip)} degrees."""
        f, n, across = self.hand_frame(s)
        for finger, (a, b, c) in amounts.items():
            h = Vector(self.arm.data.bones[f"{finger}_01_{s}"].head_local)
            t = Vector(self.arm.data.bones[f"{finger}_03_{s}"].tail_local)
            d = (t - h).normalized()
            axis = d.cross(n).normalized()
            for k, deg in ((1, a), (2, b), (3, c)):
                self.rot(f"{finger}_0{k}_{s}", axis, deg)
        for k, deg in enumerate(thumb, 1):
            h = Vector(self.arm.data.bones[f"thumb_0{k}_{s}"].head_local)
            t = Vector(self.arm.data.bones[f"thumb_0{k}_{s}"].tail_local)
            axis = (t - h).normalized().cross((across * -0.35 + n).normalized()).normalized()
            self.rot(f"thumb_0{k}_{s}", axis, deg)

    def ik(self, chain_end, target, pole, chain=2):
        """Two-bone IK with a numerically calibrated pole angle."""
        pb = self.arm.pose.bones[chain_end]
        c = pb.constraints.new("IK")
        c.target, c.pole_target, c.chain_count = target, pole, chain
        c.iterations = 200
        root = pb.parent
        a, b = root.bone.head_local, root.bone.tail_local
        # a slight pre-bend toward the pole keeps the solver on the right side
        best = None
        for deg in range(-180, 180, 15):
            c.pole_angle = math.radians(deg)
            bpy.context.view_layer.update()
            mid = self.arm.matrix_world @ root.tail
            h = self.arm.matrix_world @ root.head
            t = self.arm.matrix_world @ pb.tail
            u = (t - h).normalized()
            p = pole.matrix_world.translation - h
            p = (p - u * p.dot(u)).normalized()
            m = mid - h
            m = m - u * m.dot(u)
            s = m.normalized().dot(p) if m.length > 1e-5 else -1
            if best is None or s > best[0]:
                best = (s, deg)
        lo = best[1]
        for deg in np.arange(lo - 15, lo + 15.1, 1.5):
            c.pole_angle = math.radians(deg)
            bpy.context.view_layer.update()
            mid, h = self.arm.matrix_world @ root.tail, self.arm.matrix_world @ root.head
            t = self.arm.matrix_world @ pb.tail
            u = (t - h).normalized()
            p = pole.matrix_world.translation - h
            p = (p - u * p.dot(u)).normalized()
            m = mid - h
            m = m - u * m.dot(u)
            s = m.normalized().dot(p) if m.length > 1e-5 else -1
            if s > best[0]:
                best = (s, deg)
        c.pole_angle = math.radians(best[1])
        bpy.context.view_layer.update()
        return c

    def orient(self, bone, target, rest_f, rest_n, f, n):
        """Drive a hand/foot orientation: rest frame (rest_f, rest_n) is taken to (f, n) in
        the space of `target`'s parent; a Copy Rotation constraint keeps it glued there."""
        def frame(a, b):
            a = Vector(a).normalized()
            b = (Vector(b) - a * Vector(b).dot(a)).normalized()
            return Matrix((a, b, a.cross(b))).transposed()
        Q = frame(f, n) @ frame(rest_f, rest_n).inverted()
        R = Q @ self.arm.data.bones[bone].matrix_local.to_3x3()
        target.rotation_mode = "QUATERNION"
        target.rotation_quaternion = R.to_quaternion()
        c = self.arm.pose.bones[bone].constraints.new("COPY_ROTATION")
        c.target = target
        return c


def store_rest(me):
    """Save undeformed coordinates so procedural textures follow skinning and cloth."""
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    a = me.attributes.get("rest") or me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", co)


# ----------------------------------------------------------------- mesh maths
def vertex_normals(P, F):
    N = np.zeros_like(P)
    for f in F:
        a, b, c = P[f[0]], P[f[1]], P[f[2]]
        n = np.cross(b - a, c - a)
        if len(f) == 4:
            n = np.cross(P[f[2]] - P[f[0]], P[f[3]] - P[f[1]])
        for i in f:
            N[i] += n
    return N / (np.linalg.norm(N, axis=1)[:, None] + 1e-12)


def laplacian(P, F, it, keep_boundary=True, lam=0.5):
    n = len(P)
    I, J = [], []
    cnt = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]):
            I += [a, b]
            J += [b, a]
            k = (min(a, b), max(a, b))
            cnt[k] = cnt.get(k, 0) + 1
    I, J = np.array(I), np.array(J)
    bd = np.zeros(n, bool)
    for (a, b), c in cnt.items():
        if c == 1:
            bd[a] = bd[b] = True
    deg = np.bincount(I, minlength=n)[:, None]
    for _ in range(it):
        S = np.zeros_like(P)
        np.add.at(S, I, P[J])
        Q = P + lam * (S / deg - P)
        if keep_boundary:
            Q[bd] = P[bd]
        P = Q
    return P
