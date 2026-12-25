"""Continuity and technical validation of the built film. Exit code 1 if anything fails.

python scripts/validate.py          (or: blender -b -P scripts/validate.py)
"""
import json
import math
import os
import sys
import wave
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
import numpy as np
from mathutils import Vector
from film import config as C, bicycle as BK
from film.timeline import TC

T = C.T
bpy.ops.wm.open_mainfile(filepath=C.BLEND)
S = bpy.context.scene
rows = []


def check(name, ok, detail):
    rows.append(dict(check=name, ok=bool(ok), detail=detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name:<34} {detail}", flush=True)


def obj(n):
    return bpy.data.objects[n]


# ------------------------------------------------------------------ project settings
r = S.render
check("engine / fps / length", r.engine == "CYCLES" and r.fps == 30 and S.frame_end == C.FRAMES and 30 <= C.DURATION <= 45,
      f"{r.engine} {r.fps} fps, frames {S.frame_start}-{S.frame_end} = {C.DURATION:.1f} s")
f = C.PROFILES["final"]
check("delivery profile", f["res"] == (1080, 1920) and 256 <= f["samples"] <= 512 and f["mb"], f"{f['res'][0]}x{f['res'][1]}, {f['samples']} samples, motion blur {f['mb']}")
check("view transform", S.view_settings.view_transform == "AgX", S.view_settings.view_transform + " / " + S.view_settings.look)
missing = [bpy.path.abspath(m.filepath) for o in bpy.data.objects for m in o.modifiers if m.type == "MESH_CACHE" and not os.path.exists(bpy.path.abspath(m.filepath))]
check("external files", not missing and not [i for i in bpy.data.images if i.source == "FILE"], f"cloth caches found, no image textures" if not missing else str(missing))

# ------------------------------------------------------------------ every animated path really exists
bad, count = [], 0
ids = [x for coll in (bpy.data.objects, bpy.data.materials, bpy.data.cameras, bpy.data.lights, bpy.data.shape_keys, bpy.data.node_groups, bpy.data.worlds, bpy.data.scenes) for x in coll]
for i in ids + [m.node_tree for m in bpy.data.materials if m.node_tree] + [w.node_tree for w in bpy.data.worlds if w.node_tree]:
    ad = i.animation_data
    if not (ad and ad.action):
        continue
    for layer in ad.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                if bag.slot != ad.action_slot:
                    continue
                for fc in bag.fcurves:
                    count += 1
                    try:
                        i.path_resolve(fc.data_path)
                    except ValueError:
                        bad.append(f"{i.name}: {fc.data_path}")
check("animation paths resolve", not bad, f"{count} curves" if not bad else f"{len(bad)} broken, e.g. {bad[:3]}")

# ------------------------------------------------------------------ per-frame sweep of the transforms that matter
cam = S.camera
names = ["CAM_consciousness", "BIKE_root", "TRAIN_root", "KEEPER_root"]
crows = [o.name for o in bpy.data.objects if o.name.startswith("CROW_")]
leaves = [o.name for o in bpy.data.objects if o.name.startswith("FX_leaf")]
wheels = [o for o in bpy.data.objects if o.name.startswith("BIKE_") and "wheel" in o.name.lower()]
front = obj("BIKE_front") if "BIKE_front" in bpy.data.objects else wheels[0]
N = C.FRAMES
P = {n: np.zeros((N, 3)) for n in names}
Q = np.zeros((N, 4))
roll, lens = np.zeros(N), np.zeros(N)


def curves(idb):
    a = idb.animation_data.action
    for bag in a.layers[0].strips[0].channelbags:
        if bag.slot == idb.animation_data.action_slot:
            return {(fc.data_path, fc.array_index): fc for fc in bag.fcurves}


def series(idb, path, k=0):
    fc = curves(idb).get((path, k))
    return np.array([fc.evaluate(q) for q in range(1, N + 1)]) if fc else None


for n in names:
    for k in range(3):
        s = series(obj(n), "location", k)
        P[n][:, k] = s if s is not None else obj(n).location[k]
for k in range(4):
    Q[:, k] = series(cam, "rotation_quaternion", k)
roll = series(front, "rotation_euler", 0)
lens = series(cam.data, "lens")
tt = np.arange(N) / C.FPS

cp = P["CAM_consciousness"]
v = np.linalg.norm(np.diff(cp, axis=0), axis=1) * C.FPS
dq = np.degrees(2 * np.arccos(np.clip(np.abs((Q[1:] * Q[:-1]).sum(1)), 0, 1))) * C.FPS
jump = np.abs(np.diff(v)) * C.FPS
check("camera is one unbroken move", v.max() < 9 and dq.max() < 330, f"max {v.max():.1f} m/s (frame {v.argmax() + 1}), max turn {dq.max():.0f} deg/s (frame {dq.argmax() + 1})")
for nm in ("detach", "back"):
    k = C.t2f(T[nm]) - 1
    seam = np.linalg.norm(cp[k + 1] - 2 * cp[k] + cp[k - 1]) * 1000
    check(f"no seam at '{nm}'", seam < 12, f"second difference {seam:.1f} mm")
check("camera height", cp[:, 2].min() > 0.85, f"{cp[:, 2].min():.2f} m to {cp[:, 2].max():.2f} m")
check("lens 14-20 mm equivalent", lens.min() >= 14 and lens.max() <= 20, f"{lens.min():.1f}-{lens.max():.1f} mm")

fz = (tt >= T["freeze_b"] + 0.05) & (tt <= T["restore_a"] - 0.05)
drift = {n: np.ptp(P[n][fz], axis=0).max() for n in ("BIKE_root", "TRAIN_root")}
for n in crows[:8] + leaves[:20]:
    drift[n] = max(np.ptp(series(obj(n), "location", k)[fz]) for k in range(3))
w = max(drift.values())
check("world is perfectly still when frozen", w < 1e-4, f"largest movement {w * 1000:.3f} mm over {fz.sum()} frames, {len(drift)} objects")
rain = obj("FX_rain")
rt = series(rain, next(k for k in curves(rain) if "Socket_1" in k[0])[0])
check("rain hangs in the freeze", np.ptp(rt[fz]) < 1e-4 and np.ptp(rt[:200]) > 5, f"clock range {np.ptp(rt[fz]):.5f} s")
check("time rate is continuous", np.abs(np.diff(TC.rate("world", tt))).max() < 0.12, f"max change per frame {np.abs(np.diff(TC.rate('world', tt))).max():.3f}")

by = P["BIKE_root"][:, 1]
slip = np.abs(np.diff(-roll) * BK.R - np.diff(by)).max()
check("wheels roll without slipping", slip < 1e-3, f"max slip {slip * 1000:.3f} mm per frame (radius {BK.R:.4f} m)")
check("tyres stay on the road", np.abs(P["BIKE_root"][:, 2]).max() < 0.05, f"root height {P['BIKE_root'][:, 2].min() * 1000:.0f} to {P['BIKE_root'][:, 2].max() * 1000:.0f} mm (wheel lift in the pull is intended)")

# ------------------------------------------------------------------ train against bicycle
S.frame_set(1)
fw = 0.0
for o in bpy.data.objects:
    if o.name.startswith("BIKE_") and o.type == "MESH":
        for c in o.bound_box:
            fw = max(fw, (o.matrix_world @ Vector(c)).y - by[0])
nose = P["TRAIN_root"][:, 0]
length = C.LOCO_LEN + C.COACHES * (C.COACH_LEN + C.COUPLING)
over = (nose < C.LANE_X + 0.45) & (nose + length > C.LANE_X - 0.45)
gap = (-C.TRAIN_HALF_W - 0.10) - (by + fw)
hit = C.t2f(TC.screen("vehicles", TC.local("vehicles", 0) + (nose[0] - C.LANE_X) / C.TRAIN_SPEED))
check("train clears the front wheel", gap[over].min() > 0.05, f"closest {gap[over].min() * 100:.0f} cm while the train fills the lane (frames {np.where(over)[0][0] + 1}-{np.where(over)[0][-1] + 1})")
k0 = np.where(over)[0][0]
check("without the pull she is hit", C.FREEZE_Y + fw > -C.TRAIN_HALF_W, f"at the freeze the wheel is {(C.FREEZE_Y + fw + C.TRAIN_HALF_W) * 100:.0f} cm inside the train's path")

# ------------------------------------------------------------------ camera clearance in the spirit flight
test = [o for o in bpy.data.objects if o.type == "MESH" and o.name.split("_")[0] in ("BIKE", "RIDER", "KEEPER", "XING", "HUT", "LOCO", "COACH", "CROW", "FX")
        and o.name not in ("FX_fog", "FX_rain", "FX_splashes", "KEEPER_specks", "KEEPER_collider", "RIDER_sleeves_pov") and "collider" not in o.name]
worst, who, at = 9.0, "", 0
for fr in range(C.t2f(T["detach"] + 0.7), C.t2f(T["back"] - 0.35), 12):
    S.frame_set(fr)
    dg = bpy.context.evaluated_depsgraph_get()
    c = cam.matrix_world.translation
    for o in test:
        if o.hide_render:
            continue
        e = o.evaluated_get(dg)
        if not len(e.data.polygons):
            continue
        ok, loc, nrm, _ = e.closest_point_on_mesh(e.matrix_world.inverted() @ c)
        if ok:
            d = ((e.matrix_world @ loc) - c).length
            if d < worst:
                worst, who, at = d, o.name, fr
check("camera never touches geometry", worst > 0.10, f"closest {worst:.2f} m ({who}, frame {at})")

# ------------------------------------------------------------------ rain box follows the lens; contacts
for fr in (120, 500, 900):
    S.frame_set(fr)
    ctr = [curves(rain)[(next(k for k in curves(rain) if "Socket_3" in k[0])[0], k)].evaluate(fr) for k in range(2)]
    d = math.hypot(ctr[0] - cp[fr - 1, 0], ctr[1] - cp[fr - 1, 1])
    if d > 0.01:
        break
check("rain volume follows the camera", d < 0.01, f"offset {d:.4f} m")
near = {}
for fr in (17, 121, 400, 598, 833, 940):
    S.frame_set(fr)
    dg = bpy.context.evaluated_depsgraph_get()
    c = cam.matrix_world.translation
    near[fr] = min((i.matrix_world.translation - c).length for i in dg.object_instances
                   if i.is_instance and i.parent and i.parent.name == "FX_rain" and i.matrix_world.to_scale()[2] > 1e-4)
fall, held = min(near[k] for k in (17, 121, 833, 940)), min(near[k] for k in (400, 598))
check("no drop smears across the lens", fall > 1.0 and held > 0.29, f"nearest falling drop {fall:.2f} m, nearest hanging drop {held:.2f} m")
S.frame_set(60)
dg = bpy.context.evaluated_depsgraph_get()
gl = obj("RIDER_hands").evaluated_get(dg)
bars = obj("BIKE_bars").evaluated_get(dg)
co = np.array([gl.matrix_world @ q.co for q in gl.data.vertices])
near = min((bars.matrix_world @ bars.closest_point_on_mesh(bars.matrix_world.inverted() @ Vector(q))[1] - Vector(q)).length for q in co[::7])
check("gloves hold the handlebar", near < 0.012, f"nearest glove surface {near * 1000:.1f} mm from the bar")

# ------------------------------------------------------------------ sound
wav = os.path.join(C.OUTPUT, "still_on_duty.wav")
if os.path.exists(wav):
    with wave.open(wav) as a:
        x = np.frombuffer(a.readframes(a.getnframes()), np.int16 if a.getsampwidth() == 2 else np.int32).astype(float)
        x /= 2.0 ** (8 * a.getsampwidth() - 1)
        n, sr, ch = a.getnframes(), a.getframerate(), a.getnchannels()
    x = x.reshape(-1, ch)
    check("sound format and length", sr == 48000 and ch == 2 and abs(n / sr - C.DURATION) < 1 / 60, f"{sr} Hz, {ch} ch, {n / sr:.3f} s")
    check("no clipping", np.abs(x).max() < 1.0, f"peak {20 * np.log10(np.abs(x).max()):.1f} dBFS")
    rms = lambda a, b: 20 * np.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-9)
    check("silence sells the freeze", rms(7.4, 8.3) - rms(9.3, 10.2) > 12, f"horn {rms(7.4, 8.3):.0f} dB, frozen world {rms(9.3, 10.2):.0f} dB, train passing {rms(24.5, 26):.0f} dB")
else:
    check("sound", False, "run scripts/make_audio.py first")

fails = [q for q in rows if not q["ok"]]
json.dump(rows, open(os.path.join(C.OUTPUT, "validation.json"), "w"), indent=1)
print(f"\n{len(rows) - len(fails)}/{len(rows)} checks passed")
sys.exit(1 if fails else 0)
