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
from film import config as C, bicycle as BK, audio as AU
from film.timeline import TC, W_FREEZE

T = C.T
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
bpy.ops.wm.open_mainfile(filepath=args[0] if args and args[0].endswith(".blend") else C.BLEND)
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
pics = [i for i in bpy.data.images if i.source == "FILE"]
check("external files", not missing and [i.name for i in pics] == ["skin_female.jpg"] and all(i.packed_file for i in pics),
      "cloth caches found; one picture, the CC0 skin map, packed in the scene" if not missing else str(missing))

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
tt = C.START + np.arange(N) / C.FPS                            # story seconds

cp = P["CAM_consciousness"]
v = np.linalg.norm(np.diff(cp, axis=0), axis=1) * C.FPS
dq = np.degrees(2 * np.arccos(np.clip(np.abs((Q[1:] * Q[:-1]).sum(1)), 0, 1))) * C.FPS
jump = np.abs(np.diff(v)) * C.FPS
check("camera is one unbroken move", v.max() < 10 and dq.max() < 480, f"max {v.max():.1f} m/s (frame {v.argmax() + 1}), max turn {dq.max():.0f} deg/s (frame {dq.argmax() + 1})")
for nm in ("detach", "back"):
    k = C.t2f(T[nm]) - 1
    seam = np.linalg.norm(cp[k + 1] - 2 * cp[k] + cp[k - 1]) * 1000
    check(f"no seam at '{nm}'", seam < 12, f"second difference {seam:.1f} mm")
check("camera height", cp[:, 2].min() > 0.85, f"{cp[:, 2].min():.2f} m to {cp[:, 2].max():.2f} m")
check("lens 14-50 mm equivalent", lens.min() >= 14 and lens.max() <= 50 and np.abs(np.diff(lens)).max() < 6, f"{lens.min():.1f}-{lens.max():.1f} mm")

fz = (tt >= T["freeze_b"] + 0.05) & (tt <= T["restore_a"] - 0.05)
quiet = fz.copy()                                              # frozen frames between two heartbeats
for b in C.BEATS_HELD:
    quiet &= ~((tt > b - 0.10) & (tt < b + 0.32))
runs = np.split(np.where(quiet)[0], np.where(np.diff(np.where(quiet)[0]) > 1)[0] + 1)


def rest(x):
    return max(np.ptp(x[k], axis=0).max() for k in runs if len(k) > 1)


drift = {n: rest(P[n]) for n in ("BIKE_root", "TRAIN_root")}
for n in crows[:8] + leaves[:20]:
    drift[n] = max(rest(series(obj(n), "location", k)) for k in range(3))
w = max(drift.values())
check("frozen world is still between beats", w < 1e-4, f"largest movement {w * 1000:.3f} mm in {quiet.sum()} frames, {len(drift)} objects")
tx = P["TRAIN_root"][:, 0]
step = [tx[C.t2f(b - 0.05) - 1] - tx[C.t2f(b + 0.25) - 1] for b in C.BEATS_HELD]
check("each heartbeat brings the train closer", min(step) > 0.04 and max(step) < 0.15, f"{len(step)} beats, {min(step) * 100:.0f}-{max(step) * 100:.0f} cm each, {sum(step):.2f} m in all")
rain = obj("FX_rain")
rt = series(rain, next(k for k in curves(rain) if "Socket_1" in k[0])[0])
check("rain hangs in the freeze", rest(rt[:, None]) < 1e-4 and np.ptp(rt[:200]) > 5, f"clock range {rest(rt[:, None]):.5f} s between beats")
turn = np.abs(np.diff(TC.rate("world", tt)))
stop = (tt[1:] > T["freeze_a"] - 0.04) & (tt[1:] < T["freeze_b"] + 0.04)
check("time stops dead and starts gently", (turn[stop] > 0.01).sum() <= 4 and turn[~stop].max() < 0.12, f"from full speed to nothing in {(turn[stop] > 0.01).sum()} frames; elsewhere at most {turn[~stop].max():.3f} per frame")
check("the stop falls on her heartbeat", abs(C.BEATS_FEAR[-1] - (T["freeze_a"] + T["freeze_b"]) / 2) < 1 / C.FPS, f"beat {C.BEATS_FEAR[-1]:.2f} s, stop {T['freeze_a']:.2f}-{T['freeze_b']:.2f} s")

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
hit = C.t2f(TC.screen("vehicles", TC.local("vehicles", C.START) + (nose[0] - C.LANE_X) / C.TRAIN_SPEED))
check("train clears the front wheel", gap[over].min() > 0.05, f"closest {gap[over].min() * 100:.0f} cm while the train fills the lane (frames {np.where(over)[0][0] + 1}-{np.where(over)[0][-1] + 1})")
# the train as she sees it going by: neither its body nor her view may hop from one frame to the next
root, cars = obj("TRAIN_root"), [obj("LOCO_body")] + [obj(f"COACH_{i + 1}") for i in range(C.COACHES)]
ends = np.cumsum([C.LOCO_LEN + C.COUPLING / 2] + [C.COACH_LEN + C.COUPLING] * C.COACHES)
level = []
for f in range(C.t2f(T["restore_b"]), C.FRAMES + 1):
    S.frame_set(f)
    lx = np.clip(cam.matrix_world.translation.x - root.matrix_world.translation.x, 0, length - 0.5)        # the part beside her, later the tail
    k = min(int(np.searchsorted(ends, lx)), len(cars) - 1)
    level.append((k, (cars[k].matrix_world @ Vector((lx, 0, 1.2))).z))
hop = [abs(b[1] - a[1]) for a, b in zip(level[:-1], level[1:]) if a[0] == b[0]]
i0, i1 = C.t2f(24.6) - 1, C.t2f(27.0)      # from the end of the push of air until she turns her head after it
view = np.degrees(2 * np.arccos(np.clip(np.abs((Q[i0 + 1:i1] * Q[i0:i1 - 1]).sum(1)), 0, 1)))
jolt = np.abs(np.diff(view)).max()
check("the train runs level past her", max(hop) < 0.004 and jolt < 0.25, f"wagons move {max(hop) * 1000:.1f} mm up or down per frame at most, her view changes pace by {jolt:.2f} degrees")
k0 = np.where(over)[0][0]
near_miss = [(nose[C.t2f(T[k]) - 1] - C.LANE_X) for k in ("jam", "look1", "down1", "look2", "down2", "head_turn", "freeze_a", "back", "pull_a", "bullet_b", "pull_b")]
check("the danger only ever grows", all(np.diff(near_miss) < 0) and 0.2 < near_miss[-1] < 0.8, "train to rider: " + " > ".join(f"{q:.1f}" for q in near_miss) + " m")
hub = []
for sec in C.TUGS + [T[k] for k in ("look1", "detach", "keeper_nod", "back")]:
    S.frame_set(C.t2f(sec))
    hub.append(front.matrix_world.translation.copy())
low = max(h.z - BK.R for h in hub)
check("front wheel is trapped in the hole", low < -0.02 and max(abs(h.x - C.HOLE[0]) for h in hub) < 0.12, f"tyre {-low * 1000:.0f} mm or more below the boards from the crash to the rescue")
S.frame_set(C.t2f(T["face"]))
whole, broken = [o for o in bpy.data.objects if "whole" in o.name.lower()], [o for o in bpy.data.objects if "broken" in o.name.lower()]
check("board is broken after the crash", whole and broken and whole[0].hide_render and not broken[0].hide_render, f"{[o.name for o in broken]} shown")
check("without the pull she is hit", C.FREEZE_Y + fw > -C.TRAIN_HALF_W, f"at the freeze the wheel is {(C.FREEZE_Y + fw + C.TRAIN_HALF_W) * 100:.0f} cm inside the train's path")

# ------------------------------------------------------------------ camera clearance in the spirit flight
test = [o for o in bpy.data.objects if o.type == "MESH" and o.name.split("_")[0] in ("BIKE", "RIDER", "KEEPER", "XING", "HUT", "LOCO", "COACH", "CROW", "FX")
        and o.name not in ("FX_fog", "FX_rain", "FX_splashes", "KEEPER_specks", "KEEPER_collider", "RIDER_sleeves_pov", "RIDER_sleeves_stand_pov", "RIDER_coat_stand_pov") and "collider" not in o.name]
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
for fr in (120, 608, 1038):
    S.frame_set(fr)
    ctr = [curves(rain)[(next(k for k in curves(rain) if "Socket_3" in k[0])[0], k)].evaluate(fr) for k in range(2)]
    d = math.hypot(ctr[0] - cp[fr - 1, 0], ctr[1] - cp[fr - 1, 1])
    if d > 0.01:
        break
check("rain volume follows the camera", d < 0.01, f"offset {d:.4f} m")
near = {}
for fr in (20, 150, 508, 706, 988, 1068):
    S.frame_set(fr)
    dg = bpy.context.evaluated_depsgraph_get()
    c = cam.matrix_world.translation
    near[fr] = min((i.matrix_world.translation - c).length for i in dg.object_instances
                   if i.is_instance and i.parent and i.parent.name == "FX_rain" and i.matrix_world.to_scale()[2] > 1e-4)
fall, held = min(near[k] for k in (20, 150, 988, 1068)), min(near[k] for k in (508, 706))
check("no drop smears across the lens", fall > 1.0 and held > 0.29, f"nearest falling drop {fall:.2f} m, nearest hanging drop {held:.2f} m")
S.frame_set(60)
dg = bpy.context.evaluated_depsgraph_get()
gl = obj("RIDER_hands").evaluated_get(dg)
bars = obj("BIKE_bars").evaluated_get(dg)
co = np.array([gl.matrix_world @ q.co for q in gl.data.vertices])
near = min((bars.matrix_world @ bars.closest_point_on_mesh(bars.matrix_world.inverted() @ Vector(q))[1] - Vector(q)).length for q in co[::7])
check("fingers close on the handlebar", near < 0.006, f"nearest skin {near * 1000:.1f} mm from the grip")
arm = obj("RIDER_rig") if "RIDER_rig" in bpy.data.objects else next(o for o in bpy.data.objects if o.type == "ARMATURE" and o.name.startswith("RIDER"))
reach = 0.0
for fr in (1, 40, 118, 160, 205):
    S.frame_set(fr)
    for sd in "lr":
        a = (arm.matrix_world @ arm.pose.bones[f"foot_{sd}"].head - obj(f"RIDER_ik_foot_{sd}").matrix_world.translation).length
        b = (arm.matrix_world @ arm.pose.bones[f"hand_{sd}"].head - obj(f"RIDER_ik_hand_{sd}").matrix_world.translation).length
        reach = max(reach, a, b)
check("feet stay on the pedals", reach < 0.015, f"largest gap between limb and target {reach * 1000:.1f} mm")
off = []
for key in ("detach", "back"):
    S.frame_set(C.t2f(T[key]) - (key == "detach"))
    hd = arm.matrix_world @ arm.pose.bones["head"].tail
    off.append((cam.matrix_world.translation - hd).length)
check("camera leaves and re-enters her head", max(off) < 0.22, f"lens {off[0] * 100:.0f} cm / {off[1] * 100:.0f} cm from the crown of her head")

# ------------------------------------------------------------------ sound
wav = os.path.join(C.OUTPUT, "still_on_duty.wav")
if os.path.exists(wav):
    with wave.open(wav) as a:
        q = np.frombuffer(a.readframes(a.getnframes()), np.uint8).reshape(-1, a.getsampwidth()).astype(np.int32)
        x = q[:, -1].astype(np.int8).astype(np.int32)              # little-endian PCM, any width
        for k in range(q.shape[1] - 2, -1, -1):
            x = (x << 8) | q[:, k]
        x = x / 2.0 ** (8 * a.getsampwidth() - 1)
        n, sr, ch = a.getnframes(), a.getframerate(), a.getnchannels()
    x = x.reshape(-1, ch)
    check("sound format and length", sr == 48000 and ch == 2 and abs(n / sr - C.DURATION) < 1 / 60, f"{sr} Hz, {ch} ch, {n / sr:.3f} s")
    check("no clipping", np.abs(x).max() < 1.0, f"peak {20 * np.log10(np.abs(x).max()):.1f} dBFS")
    at = lambda q: int((q - C.START) * sr)                         # story second -> sample
    rms = lambda a, b: 20 * np.log10(np.sqrt((x[at(a):at(b)] ** 2).mean()) + 1e-9)
    calm = max(rms(b + 0.62, b + 0.85) for b in C.BEATS_HELD[1:4])
    check("silence sells the freeze", rms(8.7, 9.4) - calm > 10, f"horn {rms(8.7, 9.4):.0f} dB, frozen world between beats {calm:.0f} dB, train passing {rms(24.5, 26):.0f} dB")
    bass = np.abs(AU.filt(x.mean(1), 32, 130, 2))
    env = np.convolve(bass, np.ones(1440) / 1440, "same")
    late, rise = [], []
    for b in C.BEATS_HELD[1:] + C.BEATS_BULLET:
        i = at(b - 0.12)
        k = env[i:i + int(0.30 * sr)]
        on = np.argmax(k > k[: int(0.08 * sr)].max() + 0.45 * (k.max() - k[: int(0.08 * sr)].max())) / sr - 0.12
        late.append(on)
        rise.append(20 * np.log10(k.max() / (np.median(k[: int(0.08 * sr)]) + 1e-6)))
    check("heartbeats land with the picture", max(np.abs(late)) < 2.5 / C.FPS and np.median(rise) > 5, f"{len(late)} beats, offset {min(late) * 1000:.0f} to {max(late) * 1000:.0f} ms, median rise {np.median(rise):.0f} dB")
    hit = float(TC.screen("audio", W_FREEZE + C.TRAIN_GAP / C.TRAIN_SPEED))
    full = AU.filt(x.T, 200, 6000).T
    band = lambda a, b: 20 * np.log10(np.sqrt((full[at(a):at(b)] ** 2).mean()) + 1e-9)
    check("the train hits like a wall", band(hit, hit + 0.4) - band(hit - 0.45, hit - 0.06) > 10, f"{band(hit - 0.45, hit - 0.06):.0f} dB -> {band(hit, hit + 0.4):.0f} dB at {hit:.2f} s")
    check("the horn owns the arrival", band(8.35, C.HUSH[0]) - band(0.6, 3.2) > 8, f"flight {band(0.6, 3.2):.0f} dB, horn {band(8.35, C.HUSH[0]):.0f} dB")
    near3 = [rms(*q) for q in ((T["look1"] + 0.2, T["down1"]), (T["look2"] + 0.2, T["down2"]), (T["head_turn"] + 0.2, C.HUSH[0]))]
    check("the arrival grows with the distance", near3[1] - near3[0] > 2 and near3[2] - near3[1] > 1.5, "three looks up: " + " > ".join(f"{q:.0f}" for q in near3) + " dB")
    hushed, alone = rms(C.HUSH[1] + 0.10, C.BEATS_FEAR[-1] - 0.03), rms(C.BEATS_FEAR[-1], C.BEATS_FEAR[-1] + 0.15)
    check("silence, then one heartbeat", near3[2] - hushed > 25 and alone - hushed > 20, f"horn {near3[2]:.0f} dB, silence {hushed:.0f} dB, heartbeat {alone:.0f} dB")
    side = lambda a, b: 10 * np.log10((full[at(a):at(b), 1] ** 2).mean() / (full[at(a):at(b), 0] ** 2).mean())
    check("the train is where the eye finds it", side(T["horn_far"] + 0.04, T["horn_far"] + 0.26) > 0.8 and side(hit - 0.02, hit + 0.12) > side(hit + 0.45, hit + 1.2) + 3 and side(hit + 0.45, hit + 1.2) < 0,
          f"right minus left ear: {side(T["horn_far"] + 0.04, T["horn_far"] + 0.26):+.1f} dB before she looks, {side(hit - 0.02, hit + 0.12):+.0f} dB at the nose, {side(hit + 0.45, hit + 1.2):+.0f} dB after it")
    with wave.open(wav.replace(".wav", "_51.wav")) as a:
        fmt = (a.getnchannels(), a.getframerate(), a.getnframes())
        y = np.frombuffer(a.readframes(a.getnframes()), np.uint8).reshape(-1, 6, 3)[..., 1:].copy().view("<i2")[..., 0] / 32768.0
    lv = 20 * np.log10(np.sqrt((y[at(hit):at(hit + 2)] ** 2).mean(0)) + 1e-9)
    check("5.1 mix", fmt == (6, 48000, n) and lv.min() > -45, "train pass L R C LFE Ls Rs: " + " ".join(f"{q:.0f}" for q in lv) + " dB")
    check("loudness", -15.5 < AU.lufs(x.T) < -12.5 and np.abs(x).max() < 10 ** (-1 / 20), f"{AU.lufs(x.T):.1f} LUFS")
else:
    check("sound", False, "run scripts/make_audio.py first")

fails = [q for q in rows if not q["ok"]]
json.dump(rows, open(os.path.join(C.OUTPUT, "validation.json"), "w"), indent=1)
print(f"\n{len(rows) - len(fails)}/{len(rows)} checks passed")
sys.exit(1 if fails else 0)
