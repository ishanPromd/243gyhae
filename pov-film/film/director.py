"""Performance: turns the TimeController clocks into keyframes for every actor and system."""
import math
import numpy as np
import bpy
from mathutils import Matrix, Vector, Euler
from . import geo, config as C, bicycle as BK, characters as CH, simulation as SM, weather as WX, camera_rig, wildlife
from .timeline import TC, W_FREEZE, smooth, smoother, pulse, fbm1, spring

T = C.T
t = np.arange(C.FRAMES) / C.FPS


def node_value(owner_tree, name, values):
    n = owner_tree.nodes[name]
    geo.key_array(owner_tree, f'nodes["{name}"].outputs[0].default_value', values)
    return n


def bicycle_motion():
    """Integrate the ride on vehicle time, then hand it to the keeper in the frozen world."""
    w = TC.local("vehicles", t)
    wg = np.linspace(0, float(w[-1]) + 0.1, 20000)
    wb = float(TC.local("vehicles", T["brake"]))
    v = C.BIKE_SPEED * (1 + 0.025 * fbm1(wg * 0.8, 3)) - 4.2 * np.maximum(wg - wb, 0)
    v = np.where(wg <= W_FREEZE, np.maximum(v, 0), 0)
    s = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(wg))])
    s += C.FREEZE_Y - np.interp(W_FREEZE, wg, s)
    y = np.interp(w, wg, s)
    # the pull: he drags bicycle and rider clear while the world crawls
    a, b = T["bullet_a"] - 0.05, T["bullet_b"] + 0.02
    pull = smoother(t, a, b)
    settle = np.where(t > b, 0.045 * np.exp(-(t - b) * 5) * np.sin((t - b) * 14), 0)
    y = y + (C.SAFE_Y - C.FREEZE_Y) * pull + settle
    dist = y - y[0]
    riding = np.clip(np.interp(w, wg, v) / C.BIKE_SPEED, 0, 1) * (t < T["freeze_b"])
    x = C.LANE_X + 0.055 * fbm1(w * 0.55, 11) * (1 - smooth(w, W_FREEZE - 2.2, W_FREEZE - 0.4))
    latv = np.gradient(x, 1 / C.FPS)
    lean = spring(np.clip(latv * 0.9, -0.1, 0.1) + 0.016 * fbm1(w * 1.1, 12) * riding, 1 / C.FPS, 2.0)
    tug = np.exp(-((t - (a + 0.45)) / 0.35) ** 2)
    lean = lean + 0.030 * tug
    dive = spring(np.where((t > T["brake"]) & (t < T["freeze_b"] + 0.2), -0.020, 0.0), 1 / C.FPS, 3.0, 0.6) * (t < T["restore_a"])
    dive = np.where(t >= T["freeze_b"], dive[int(T["freeze_b"] * C.FPS)] * (1 - smooth(t, T["restore_a"], a + .3)), dive)
    pitch = dive + 0.055 * pulse(t, a, a + 0.35, b - 0.25, b + 0.12)      # front wheel lifts as he hauls
    bounce = 0.0030 * fbm1(dist * 1.5, 13) + 0.0016 * fbm1(dist * 6, 14)
    bounce = bounce + 0.012 * np.exp(-((dist - (dist.max() * 0 + (-1.45 - y[0]) - 0.63)) / 0.10) ** 2) * (t < T["freeze_b"])
    rear_lift = np.where(pitch > 0, 0.45 * np.sin(pitch), 0)
    steer = 0.045 * fbm1(w * 1.3, 15) * (0.4 + 0.6 * riding) + 0.05 * tug
    coast = float(TC.local("vehicles", 6.9))
    cr = np.interp(w, wg, np.concatenate([[0], np.cumsum(np.diff(s) * (1 - smooth(wg[1:], coast, coast + 0.5)))])) / BK.GEAR
    cr = cr - cr[-1]                                    # cranks come to rest level
    speed = np.interp(w, wg, v) * TC.rate("vehicles", t)
    return dict(y=y, x=x, lean=lean, pitch=pitch, bounce=bounce + rear_lift, steer=steer, heading=np.zeros_like(t) - 0.10 * latv,
                crank=cr + 0.25, pedal=riding * (1 - smooth(w, coast, coast + 0.5)), speed=speed, dist=dist, w=w, pull=pull, world_speed=np.interp(w, wg, v))


def animate_bicycle(bike, m):
    geo.key_transform(bike["root"], loc=np.column_stack([m["x"], m["y"], m["bounce"]]), rot=np.column_stack([m["pitch"], m["lean"], m["heading"]]))
    geo.key_array(bike["steer"], "rotation_euler", m["steer"], 2)
    roll = -m["dist"] / BK.R
    for k in ("front", "rear"):
        geo.key_array(bike[k], "rotation_euler", roll, 0)
    ang = -2 * np.pi * m["crank"]
    geo.key_array(bike["crank"], "rotation_euler", ang, 0)
    for k in ("pedal_l", "pedal_r"):
        geo.key_array(bike[k], "rotation_euler", -ang, 0)
    # speed read-out: updates four times a second of vehicle time, holds during the freeze
    sp = np.where(t < T["freeze_b"], m["world_speed"], np.where(t < T["restore_b"], m["world_speed"][int(T["freeze_b"] * C.FPS) - 3], 0)) * 3.6
    q = np.floor(m["w"] * 4) / 4
    disp = np.interp(q, m["w"][: int(T["freeze_b"] * C.FPS)], sp[: int(T["freeze_b"] * C.FPS)])
    disp = np.where(t < T["restore_b"], np.where(t < T["freeze_b"], disp, disp[int(T["freeze_b"] * C.FPS) - 1]), 0).round().astype(int)
    for (d, seg), o in bike["segments"].items():
        on = []
        for v in disp:
            s = f"{v:2d}"
            on.append(seg in BK.SEG[s[d]])
        on = np.array(on)
        geo.key_array(o, "hide_render", (~on).astype(float))
        for k in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for kp in k.keyframe_points:
                kp.interpolation = "CONSTANT"


def animate_train(train):
    w = TC.local("vehicles", t)
    x = C.LANE_X + C.TRAIN_GAP - C.TRAIN_SPEED * (w - W_FREEZE)
    sway = 0.004 * np.sin(w * 7.3) + 0.003 * np.sin(w * 11.9)
    geo.key_transform(train["root"], loc=np.column_stack([x, 0.4 * sway, 0.010 + 0.0015 * np.sin(w * 17)]), rot=np.column_stack([sway, np.zeros_like(x), np.zeros_like(x)]))
    rot = -(x - x[0]) / 0.46
    for o in train["wheels"]:
        geo.key_array(o, "rotation_euler", -rot, 1)
    return x


def animate_crossing(x, lights, tt=t):
    """The joke: everything that should have worked, works - several seconds too late."""
    b = T["barrier"]
    fall = np.where(tt < b, 0, np.minimum(1, (np.maximum(tt - b, 0) / 0.62) ** 1.9))
    hit = b + 0.62
    bounce = np.where(tt > hit, np.abs(np.sin((tt - hit) * 9.0)) * 0.085 * np.exp(-(tt - hit) * 4.2), 0)
    ang = np.radians(84) * (1 - fall) + bounce
    shiver = np.where(tt < b, 0.004 * np.sin(tt * 23) * smoother(tt, 23.8, 24.4) * (1 - smoother(tt, 26.8, 27.6)), 0)
    for i, pv in enumerate(x["boom"]):
        d = int(i * 5)
        a = np.concatenate([np.full(d, ang[0]), ang[: len(ang) - d]]) if d else ang
        geo.key_array(pv, "rotation_euler", -(a + shiver), 1)
    on = tt >= hit - 0.12
    ph = ((tt - hit) * 2.6) % 1.0
    for (side, s), (mt, lamp) in lights["wig"].items():
        gate = np.where((ph < 0.5) == (s > 0), 1.0, 0.0) * on
        lev = np.zeros_like(gate)
        for i in range(1, len(gate)):                    # incandescent rise and decay
            lev[i] = lev[i - 1] + (gate[i] - lev[i - 1]) * (0.55 if gate[i] > lev[i - 1] else 0.40)
        node_value(mt.node_tree, "Strength", 26 * lev)
        geo.key_array(lamp, "energy", 34 * lev)


def pendulum(tt, start, amp, freq, damp, phase=0.0):
    u = np.maximum(tt - start, 0)
    return np.where(tt >= start, amp * np.exp(-u * damp) * np.sin(2 * np.pi * freq * u + phase), 0)


def flame(tt, seed, on, off):
    f = 1 + 0.16 * fbm1(tt * 7, seed, 3) + 0.10 * fbm1(tt * 19, seed + 1, 2)
    return f * smoother(tt, on, on + 0.05) * (1 - smoother(tt, off, off + 0.22))


def animate_hut(hut, lamp):
    """Cold lantern on the way in; gone in the freeze; lit and swinging at the end."""
    gone = [(C.t2f(T["freeze_a"]) + 8, C.t2f(26.2))]
    for o in lamp["parts"] + [hut["cap"]]:
        geo.key_step(o, "hide_render", gone)
    ws = TC.local("simulation", t)
    wind = 0.030 * np.sin(ws * 3.1) + 0.02 * fbm1(ws * 1.7, 71)
    geo.key_array(lamp["body"], "rotation_euler", wind + pendulum(t, 26.2, 0.42, 0.95, 0.24, 0.9), 0)
    geo.key_array(lamp["body"], "rotation_euler", 0.4 * wind + pendulum(t, 26.2, 0.16, 0.95, 0.24, 0.1), 1)
    f = flame(t, 80, 26.2, T["lantern_out"])
    dip = 1 - 0.55 * pulse(t, 31.25, 31.45, 31.55, 31.75)               # one small bow before it goes out
    f = f * dip
    node_value(lamp["mat"].node_tree, "Strength", 95 * f)
    geo.key_array(lamp["light"].data, "energy", 26 * f)
    geo.key_array(lamp["flame"], "scale", 0.02 + 1.0 * np.clip(f, 0, 1.3), 2)
    geo.key_array(hut["cap"], "delta_rotation_euler", pendulum(t, 26.2, 0.16, 1.3, 0.5), 0)


def animate_keeper(k, cam, m):
    """Mirror apparition, then the pull. Position is glued to the rack he is holding."""
    root = k.root
    n = len(t)
    loc = np.zeros((n, 3))
    grip = k.grip
    rack = np.column_stack([m["x"] - 0.045, m["y"] - 0.700, np.zeros(n)])
    loc[:, 0] = rack[:, 0] - grip.x
    loc[:, 1] = rack[:, 1] - grip.y
    ap = t < 3.0
    loc[ap] = np.column_stack([m["x"][ap] - 0.98, m["y"][ap] - 3.0, np.zeros(ap.sum())])
    loc[:, 0] += 0.004 * fbm1(t * 0.5, 91)
    geo.key_transform(root, loc=loc)
    show = [(C.t2f(T["mirror_in"] - .2), C.t2f(T["mirror_out"] - .30)), (C.t2f(15.15), C.t2f(23.85))]
    for o in k.objects():
        geo.key_step(o, "hide_render", show, 0.0, 1.0)
    # gaze: straight along the pull until the consciousness arrives, then he looks at us
    head_w = root.matrix_world.translation
    turn = smoother(t, T["keeper_turn"], T["keeper_turn"] + 1.35) * (1 - smoother(t, 21.3, 21.9))
    face = np.column_stack([loc[:, 0], loc[:, 1] + 0.18, np.full(n, 1.45)])
    d = cam["pos"] - face
    yaw = np.degrees(np.arctan2(d[:, 0], d[:, 1]))
    pit = np.degrees(np.arctan2(d[:, 2], np.hypot(d[:, 0], d[:, 1])))
    nod = -9 * pulse(t, T["keeper_nod"], T["keeper_nod"] + 0.35, T["keeper_nod"] + 0.45, T["keeper_nod"] + 0.95)
    k.key_head(np.clip(yaw * 1.24, -84, 84) * turn + 1.2 * fbm1(t * 0.4, 92), np.clip(pit, -20, 20) * turn + nod + 0.8 * fbm1(t * 0.5, 93) - 4 * (1 - turn))
    sup = TC.local("supernatural", t)
    SM.key_cache(k.parts["skirt"], np.clip(sup - 9.0, 0, 15.0))
    for nm in ("SpiritKeeper", "SpiritFace", "SpiritHair", "SpiritBrass", "SpiritBand", "SpiritVisor", "SpiritCap"):
        nt = bpy.data.materials[nm].node_tree
        node_value(nt, "sup_time", sup)
        # he condenses out of the fog as we come round the bicycle
        node_value(nt, "visibility", np.where(t < 3, 1.45, smoother(t, 15.5, 17.7)) * (1 - smoother(t, 23.2, 23.85)))
    WX.set_gn(k.specks[0], k.specks[1], "Time", sup)
    geo.key_transform(k.specks[0], loc=loc)
    f = flame(t, 85, 0.0, 99)
    vis = np.where(t < 3, 1.0, smoother(t, 15.2, 16.1))
    node_value(k.lamp["mat"].node_tree, "Strength", 85 * f * vis)
    geo.key_array(k.lamp["light"].data, "energy", (15 * (t > 3) + 24 * (t < 3)) * f * vis)
    geo.key_array(k.lamp["body"], "rotation_euler", 0.05 * np.sin(sup * 2.1) + 0.03 * fbm1(sup, 94), 0)
    geo.key_array(k.lamp["body"], "rotation_euler", 0.06 * np.sin(sup * 1.7 + 1), 1)


def animate_rider(h, m, cam):
    """Swap what the lens may see of her own body as consciousness leaves and returns."""
    SM.key_cache(h.parts["jacket"], TC.local("simulation", t))
    SM.key_cache(h.parts["sleeves"], TC.local("simulation", t))
    head = np.array(cam["eye"])
    d = np.linalg.norm(cam["pos"] - head, axis=1)
    inside = np.where((t < T["detach"]) | (t >= T["back"]), True, d < 0.50)
    fr = np.where(~inside)[0] + 1
    rng = [(int(fr[0]), int(fr[-1]))]
    for k in CH.POV_HIDDEN:
        geo.key_step(h.parts[k], "visible_camera", rng)
    geo.key_step(h.parts["sleeves"], "hide_render", rng)
    return rng


def animate_weather(scene, rain, splash, cam):
    w = TC.local("world", t)
    r = TC.rate("world", t)
    WX.set_gn(rain[0], rain[1], "Time", w + 20)
    WX.set_gn(rain[0], rain[1], "Rate", np.clip(r, 0, 1))
    node_value(bpy.data.materials["RainWater"].node_tree, "sky_catch", 0.04 + 0.16 * np.clip(r, 0, 1) ** 0.7)
    node_value(bpy.data.materials["RainWater"].node_tree, "coverage", 1 - 0.68 * np.clip(r, 0, 1) ** 0.6)
    fwd = np.column_stack([np.sin(cam["yaw"]), np.cos(cam["yaw"])])
    ctr = np.column_stack([cam["pos"][:, 0], cam["pos"][:, 1], np.full(len(t), 3.0)])
    for i in range(3):
        WX.set_gn(rain[0], rain[1], "Centre", ctr[:, i], i)
        WX.set_gn(rain[0], rain[1], "Eye", cam["pos"][:, i], i)
    # the mirror is the first story beat: keep reflected streaks out of it while she looks
    geo.key_step(rain[0], "visible_glossy", [(1, C.t2f(2.4))], 0.0, 1.0)
    WX.set_gn(splash[0], splash[1], "Time", w + 20)
    WX.set_gn(splash[0], splash[1], "CentreY", np.clip(cam["pos"][:, 1], -90, 60))
    node_value(scene.world.node_tree, "env_time", w)
    node_value(bpy.data.materials["WetAsphalt"].node_tree, "env_time", w + 20)


def exposure(scene, base):
    """Iris behaviour: eases down for the headlamps, opens again in the dark that follows."""
    ev = base + 0.75 * (1 - smoother(t, 6.4, 8.0))                            # eyes wide open on the dark road
    ev = ev - 0.55 * smoother(t, 7.5, 8.6) * (1 - smoother(t, 10.6, 12.2))
    ev = ev - 0.25 * smoother(t, 14.6, 15.6) * (1 - smoother(t, 16.6, 17.6))
    ev = ev + 0.30 * smoother(t, 17.4, 18.6) * (1 - smoother(t, 21.0, 21.6))
    ev = ev - 0.55 * smoother(t, 21.7, 22.2) * (1 - smoother(t, 24.0, 25.2))
    ev = ev + 0.20 * smoother(t, 27.0, 28.5)
    ev = ev - 5.0 * smoother(t, T["lantern_out"] + 0.10, T["end"] - 0.10)     # the lamp was the last light
    geo.key_array(scene.view_settings, "exposure", ev) if False else None
    return ev
