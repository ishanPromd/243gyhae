"""Cloth simulation, baked to PC2 point caches that are replayed on *simulation* time.

The solver runs once in ordinary time; playback goes through a Mesh Cache modifier whose
eval_frame is keyed from the TimeController, so cloth can freeze mid-flutter and resume.
"""
import os
import struct
import numpy as np
import bpy
from . import config as C, geo

SIM_FPS = 30
SETTLE = 46            # frames used to move from rest pose to story pose and settle


def write_pc2(path, frames, start=0.0):
    a = np.asarray(frames, np.float32)
    with open(path + ".tmp", "wb") as f:
        f.write(struct.pack("<12siiffi", b"POINTCACHE2\0", 1, a.shape[1], start, 1.0, a.shape[0]))
        f.write(a.tobytes())
    os.replace(path + ".tmp", path)                      # a render that is reading the old file is not disturbed


def subdivide(o, levels=1):
    m = o.modifiers.new("presub", "SUBSURF")
    m.levels = m.render_levels = levels
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    while o.modifiers[0].name != "presub":
        bpy.ops.object.modifier_move_up(modifier="presub")
    bpy.ops.object.modifier_apply(modifier="presub")
    o.select_set(False)


def _ramp_pose(h, frames):
    """Key the armature from rest pose (frame 1) to its story pose (frame `frames`)."""
    keyed = []
    for pb in h.arm.pose.bones:
        q = pb.rotation_quaternion.copy() if pb.rotation_mode == "QUATERNION" else None
        if q:
            pb.rotation_quaternion = (1, 0, 0, 0)
            pb.keyframe_insert("rotation_quaternion", frame=1)
            pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=frames)
        for c in pb.constraints:
            v = c.influence
            c.influence = 0
            c.keyframe_insert("influence", frame=1)
            c.influence = v
            c.keyframe_insert("influence", frame=frames)
            keyed.append((c, v))
    return keyed


def _clear_pose_keys(h, keyed):
    q = {pb.name: pb.rotation_quaternion.copy() for pb in h.arm.pose.bones}
    h.arm.animation_data_clear()
    for pb in h.arm.pose.bones:
        if pb.rotation_mode == "QUATERNION":
            pb.rotation_quaternion = q[pb.name]
    for c, v in keyed:
        c.influence = v


def cloth(h, garment, collider, name, seconds, wind, pin, quality=6, mass=0.22, bend=0.35, stiff=12, grow=0.0, pose=None, keyed=()):
    """Simulate `garment` on the posed character and attach the cache.

    wind(t) -> (x, y, z) force in character space for simulation time t (seconds).
    pin(P)  -> 0..1 pin weights from rest positions.
    grow    -> how much more cloth than body there is (0.05 = 5 % ease, which is what makes folds).
    pose(t) -> optional: puts the armature into its story pose at simulation time t; `keyed` lists the
               (object, data path) pairs it touches besides the pose bones.
    """
    os.makedirs(C.CACHE, exist_ok=True)
    path = os.path.join(C.CACHE, name + ".pc2")
    n = len(garment.data.vertices)
    frames = int(seconds * SIM_FPS) + 2
    ok = False
    if os.path.exists(path):
        with open(path, "rb") as f:
            hd = struct.unpack("<12siiffi", f.read(32))
        ok = hd[2] == n and hd[5] >= frames
    if not ok:
        S = bpy.context.scene
        keep = (S.frame_start, S.frame_end, S.frame_current)
        S.frame_start, S.frame_end = 1, SETTLE + frames
        rest = np.empty(n * 3, np.float32)
        garment.data.attributes["rest"].data.foreach_get("vector", rest)
        w = np.clip(pin(rest.reshape(-1, 3)), 0, 1)
        vg = garment.vertex_groups.new(name="pin")
        for i in np.where(w > 0.01)[0]:
            vg.add([int(i)], float(w[i]), "REPLACE")
        cm = collider.modifiers.new("col", "COLLISION")
        collider.collision.thickness_outer = 0.006
        collider.collision.cloth_friction = 12
        m = garment.modifiers.new("cloth", "CLOTH")
        s = m.settings
        s.quality, s.mass = quality, mass
        s.tension_stiffness = s.compression_stiffness = stiff
        s.shear_stiffness, s.bending_stiffness = stiff * 0.5, bend
        s.tension_damping = s.compression_damping = 6
        s.air_damping = 1.2
        s.shrink_min = -grow
        s.vertex_group_mass = "pin"
        s.pin_stiffness = 1.0
        m.collision_settings.distance_min = 0.005
        m.collision_settings.use_self_collision = False
        m.point_cache.frame_start, m.point_cache.frame_end = 1, SETTLE + frames
        fields = []
        for ax, rot in enumerate(((0, np.pi / 2, 0), (-np.pi / 2, 0, 0), (0, 0, 0))):
            bpy.ops.object.effector_add(type="WIND", location=(0, 0, 0), rotation=rot)
            e = bpy.context.object
            e.field.noise = 1.6
            e.field.flow = 0.5
            for f in range(1, SETTLE + frames + 1, 2):
                e.field.strength = wind(max(0.0, (f - SETTLE) / SIM_FPS))[ax] if f > SETTLE * 0.6 else 0
                e.field.keyframe_insert("strength", frame=f)
            fields.append(e)
        cons = _ramp_pose(h, int(SETTLE * 0.55))
        if pose:
            for f in range(SETTLE, SETTLE + frames + 1):
                pose((f - SETTLE) / SIM_FPS)
                for pb in h.arm.pose.bones:
                    if pb.name in h.poses:
                        pb.keyframe_insert("rotation_quaternion", frame=f)
                for o, dp in keyed:
                    o.keyframe_insert(dp, frame=f)
        out = []
        for f in range(1, SETTLE + frames + 1):
            S.frame_set(f)
            if f >= SETTLE:
                ev = garment.evaluated_get(bpy.context.evaluated_depsgraph_get())
                co = np.empty(n * 3, np.float32)
                ev.data.vertices.foreach_get("co", co)
                out.append(co.reshape(-1, 3))
        write_pc2(path, out)
        garment.modifiers.remove(m)
        collider.modifiers.remove(cm)
        for e in fields:
            bpy.data.objects.remove(e)
        for o, _ in keyed:
            o.animation_data_clear()
        _clear_pose_keys(h, cons)
        S.frame_start, S.frame_end = keep[0], keep[1]
        S.frame_set(keep[2])
    rig = garment.modifiers.get("rig")
    if rig:
        garment.modifiers.remove(rig)
    mc = garment.modifiers.new("cloth_cache", "MESH_CACHE")
    mc.cache_format = "PC2"
    mc.filepath = path
    mc.play_mode = "CUSTOM"
    mc.time_mode = "FRAME"
    mc.eval_frame = 0
    mc.forward_axis, mc.up_axis = "POS_Y", "POS_Z"
    sm = garment.modifiers.new("relax", "SMOOTH")
    sm.factor, sm.iterations = 0.5, 2 if pose else 3
    th = garment.modifiers.new("thick", "SOLIDIFY")
    th.thickness, th.offset = 0.0022, 1
    return mc


def key_cache(mc_owner, sim_time):
    """Replay a baked cloth cache on controller time (array of seconds, one per frame)."""
    f = np.clip(np.asarray(sim_time) * SIM_FPS, 0, None)
    geo.key_array(mc_owner, 'modifiers["cloth_cache"].eval_frame', f)
