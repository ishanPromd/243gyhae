"""Mesh-building helpers. Everything in the film is real geometry built from these."""
import math
import numpy as np
import bpy
import bmesh
from mathutils import Matrix, Vector


def collection(name, parent=None):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c


def add(name, data, col, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), parent=None):
    o = bpy.data.objects.new(name, data)
    o.location, o.rotation_euler, o.scale = loc, rot, scale
    (col if not isinstance(col, str) else collection(col)).objects.link(o)
    if parent:
        o.parent = parent
    return o


def empty(name, col, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    o = add(name, None, col, loc, rot, parent=parent)
    o.empty_display_size = 0.1
    return o


def mesh(name, verts, faces, mat=None, smooth=True, edges=()):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], list(edges), [tuple(map(int, f)) for f in faces])
    me.validate()
    if smooth:
        me.shade_smooth()
    if mat:
        me.materials.append(mat)
    return me


def quads(name, V, F, mat=None, smooth=False, mat_idx=None):
    """Fast path for large numpy quad/tri meshes."""
    V, F = np.asarray(V, np.float32), np.asarray(F, np.int32)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.ravel())
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, F.shape[1], dtype=np.int32))
    if smooth:
        me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    for m in (mat if isinstance(mat, (list, tuple)) else [mat] if mat else []):
        me.materials.append(m)
    if mat_idx is not None:
        me.polygons.foreach_set("material_index", np.asarray(mat_idx, np.int32))
    me.update(calc_edges=True)
    return me


class Builder:
    """Accumulates primitive parts into one mesh with several material slots."""

    def __init__(self):
        self.bm = bmesh.new()
        self.mats = []

    def _slot(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def _finish(self, geom_faces, mat, smooth):
        i = self._slot(mat)
        for f in geom_faces:
            f.material_index = i
            f.smooth = smooth

    def box(self, size, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, bevel=0.0, seg=2, taper=None):
        """Bevelled box. taper=(sx, sy) scales the top face."""
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1)
        for v in tmp.verts:
            top = v.co.z > 0
            v.co.x *= size[0] * (taper[0] if taper and top else 1)
            v.co.y *= size[1] * (taper[1] if taper and top else 1)
            v.co.z *= size[2]
        if bevel:
            bmesh.ops.bevel(tmp, geom=tmp.edges[:], offset=min(bevel, min(size) * 0.49), segments=seg,
                            profile=0.5, affect="EDGES", clamp_overlap=True)
        self._merge(tmp, Matrix.LocRotScale(Vector(loc), euler(rot), None), mat, bool(bevel))

    def _merge(self, tmp, M, mat, smooth):
        me = bpy.data.meshes.new("tmp")
        tmp.transform(M)
        tmp.to_mesh(me)
        tmp.free()
        n = len(self.bm.faces)
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        self.bm.faces.ensure_lookup_table()
        self._finish(self.bm.faces[n:], mat, smooth)

    def raw(self, V, F, mat=None, smooth=True, M=None):
        vs = [self.bm.verts.new(Vector(v) if M is None else M @ Vector(v)) for v in V]
        out = []
        for f in F:
            try:
                out.append(self.bm.faces.new([vs[i] for i in f]))
            except ValueError:
                pass
        self._finish(out, mat, smooth)

    def lathe(self, profile, seg=32, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, smooth=True, scale=(1, 1, 1)):
        """Revolve (radius, z) points about local Z."""
        V, F = lathe_arrays(profile, seg)
        self.raw(V, F, mat, smooth, Matrix.LocRotScale(Vector(loc), euler(rot), Vector(scale)))

    def cyl(self, r, a, b, mat=None, seg=20, r2=None, caps=True, bevel=0.0):
        """Capped cylinder / cone between two points."""
        a, b = Vector(a), Vector(b)
        L = (b - a).length
        r2 = r if r2 is None else r2
        pr = [(r, 0), (r2, L)]
        if bevel:
            pr = [(r - bevel, 0), (r, bevel), (r2, L - bevel), (r2 - bevel, L)]
        if caps:
            pr = [(0, 0)] + pr + [(0, L)]
        M = Matrix.Translation(a) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4()
        V, F = lathe_arrays(pr, seg)
        self.raw(V, F, mat, True, M)

    def tube(self, pts, r, mat=None, seg=10, closed=False, res=None, caps=True):
        """Sweep a circle along a poly-line (optionally Catmull-Rom resampled)."""
        P = np.asarray(pts, float)
        if res:
            P = catmull(P, res, closed)
        V, F = tube_arrays(P, r, seg, closed)
        if caps and not closed:
            n = len(P)
            F = F + [tuple(range(seg))[::-1], tuple(range((n - 1) * seg, n * seg))]
        self.raw(V, F, mat, True)

    def build(self, name, autosmooth=40, weld=1e-5):
        if weld:
            bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts[:], dist=weld)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        if autosmooth:
            me.set_sharp_from_angle(angle=math.radians(autosmooth))
        return me


def euler(rot):
    from mathutils import Euler, Quaternion
    return rot if isinstance(rot, (Quaternion, Matrix)) else Euler(rot)


def lathe_arrays(profile, seg):
    V, F = [], []
    for r, z in profile:
        for k in range(seg):
            a = 2 * math.pi * k / seg
            V.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(len(profile) - 1):
        r0, r1 = profile[i][0], profile[i + 1][0]
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            c, d = b + seg, a + seg
            if r0 < 1e-9 and r1 < 1e-9:
                continue
            if r0 < 1e-9:
                F.append((i * seg, c, d))
            elif r1 < 1e-9:
                F.append((a, b, (i + 1) * seg))
            else:
                F.append((a, b, c, d))
    return V, F


def catmull(P, res, closed=False):
    P = np.asarray(P, float)
    n = len(P)
    out = []
    rng = n if closed else n - 1
    for i in range(rng):
        p0 = P[(i - 1) % n] if closed or i > 0 else 2 * P[0] - P[1]
        p1, p2 = P[i % n], P[(i + 1) % n]
        p3 = P[(i + 2) % n] if closed or i + 2 < n else 2 * P[-1] - P[-2]
        for u in np.arange(res) / res:
            out.append(0.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u ** 2
                              + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3))
    if not closed:
        out.append(P[-1])
    return np.array(out)


def tube_arrays(P, r, seg, closed=False):
    P = np.asarray(P, float)
    n = len(P)
    R = np.broadcast_to(np.asarray(r, float), (n,))
    tan = np.gradient(P, axis=0) if not closed else np.roll(P, -1, 0) - np.roll(P, 1, 0)
    tan /= np.linalg.norm(tan, axis=1)[:, None] + 1e-12
    ref = np.array([0, 0, 1.0]) if abs(tan[0][2]) < 0.9 else np.array([1.0, 0, 0])
    u = np.cross(tan[0], ref)
    u /= np.linalg.norm(u)
    V, F = [], []
    for i in range(n):  # parallel transport frame avoids twisting
        u = u - tan[i] * np.dot(u, tan[i])
        u /= np.linalg.norm(u) + 1e-12
        w = np.cross(tan[i], u)
        for k in range(seg):
            a = 2 * math.pi * k / seg
            V.append(P[i] + R[i] * (math.cos(a) * u + math.sin(a) * w))
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(seg):
            l = (k + 1) % seg
            F.append((i * seg + k, i * seg + l, j * seg + l, j * seg + k))
    return V, F


# --------------------------------------------------------------- animation keys
def fcurve(owner, path, index=0, group=None):
    if owner.animation_data is None:
        owner.animation_data_create()
    ad = owner.animation_data
    if ad.action is None:
        ad.action = bpy.data.actions.new(f"{getattr(owner, 'name', 'data')}_act")
    return ad.action.fcurve_ensure_for_datablock(owner, path, index=index)


def key_array(owner, path, values, index=0, start=1, step=1):
    """Write one F-curve from an array sampled once per frame (linear between frames)."""
    v = np.asarray(values, float)
    # drop redundant keys so the .blend stays small and editable
    keep = np.ones(len(v), bool)
    if len(v) > 2:
        keep[1:-1] = ~((np.abs(v[1:-1] - v[:-2]) < 1e-7) & (np.abs(v[1:-1] - v[2:]) < 1e-7))
    fr = (start + step * np.arange(len(v)))[keep]
    v = v[keep]
    fc = fcurve(owner, path, index)
    fc.keyframe_points.clear()
    fc.keyframe_points.add(len(v))
    fc.keyframe_points.foreach_set("co", np.column_stack([fr, v]).ravel())
    fc.keyframe_points.foreach_set("interpolation", np.ones(len(v), int))
    fc.update()
    return fc


def key_transform(obj, loc=None, rot=None, quat=None, scale=None):
    if loc is not None:
        for i in range(3):
            key_array(obj, "location", np.asarray(loc)[:, i], i)
    if rot is not None:
        obj.rotation_mode = "XYZ"
        for i in range(3):
            key_array(obj, "rotation_euler", np.asarray(rot)[:, i], i)
    if quat is not None:
        obj.rotation_mode = "QUATERNION"
        q = np.array(quat, float)
        for i in range(1, len(q)):
            if np.dot(q[i], q[i - 1]) < 0:
                q[i] *= -1
        for i in range(4):
            key_array(obj, "rotation_quaternion", q[:, i], i)
    if scale is not None:
        for i in range(3):
            key_array(obj, "scale", np.asarray(scale)[:, i], i)


def key_step(owner, path, on_ranges, true=1.0, false=0.0):
    """Constant-interpolated on/off channel; on_ranges are (start_frame, end_frame) inclusive."""
    fc = fcurve(owner, path)
    pts = [(1, true if any(a <= 1 <= b for a, b in on_ranges) else false)]
    for a, b in on_ranges:
        if a > 1:
            pts.append((a, true))
        pts.append((b + 1, false))
    pts = sorted(dict(pts).items())
    fc.keyframe_points.clear()
    fc.keyframe_points.add(len(pts))
    fc.keyframe_points.foreach_set("co", np.array(pts, float).ravel())
    for k in fc.keyframe_points:
        k.interpolation = "CONSTANT"
    fc.update()
