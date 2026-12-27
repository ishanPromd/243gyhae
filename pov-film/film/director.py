"""Performance: turns the TimeController clocks into keyframes for every actor and system."""
import math
import numpy as np
import bpy
from mathutils import Matrix, Vector, Euler
from . import geo, config as C, bicycle as BK, characters as CH, simulation as SM, weather as WX, camera_rig, wildlife
from .timeline import TC, W_FREEZE, W_JAM, PASS_A, smooth, smoother, pulse, beats, fbm1, spring

T = C.T
t = C.START + np.arange(C.FRAMES) / C.FPS
ODOMETER = 52.5424                                  # metres between the point where the wheel counter reads zero and y = 0


def node_value(owner_tree, name, values):
    n = owner_tree.nodes[name]
    geo.key_array(owner_tree, f'nodes["{name}"].outputs[0].default_value', values)
    return n


def bicycle_motion():
    """The ride on vehicle time: cruise, flight, panic braking, the board that breaks; then the keeper's pull."""
    w = TC.local("vehicles", t)
    wg = np.linspace(C.START, float(w[-1]) + 0.1, 26500)
    lw = lambda k: float(TC.local("vehicles", T[k]))
    v = C.BIKE_SPEED + (C.FLEE_SPEED - C.BIKE_SPEED) * smoother(wg, lw("flee"), lw("flee") + 1.7)
    v = v * (1 + 0.025 * fbm1(wg * 0.8, 3)) - 5.6 * np.maximum(wg - lw("brake"), 0)          # wet rims: 0.57 g at best
    v = np.maximum(v, 0) * (1 - smooth(wg, W_JAM, W_JAM + 0.10))
    s = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(wg))])
    s += C.FREEZE_Y - s[-1]
    y = np.interp(w, wg, s)
    # the pull: he tears bicycle and rider out of the hole while the train is an arm's length away
    a, b = T["pull_a"], T["pull_b"]
    pull = smoother(t, a, b)
    settle = np.where(t > b, 0.045 * np.exp(-(t - b) * 5) * np.sin((t - b) * 14), 0)
    y = y + (C.SAFE_Y - C.FREEZE_Y) * pull + settle
    dist = y + ODOMETER
    vw = np.interp(w, wg, v)
    riding = np.clip(vw / C.BIKE_SPEED, 0, 1)
    fear = smoother(t, T["flee"], T["flee"] + 1.0) * (1 - smooth(t, T["brake"], T["brake"] + 0.2))
    x = C.LANE_X + 0.055 * fbm1(w * 0.55, 11) * (1 - smooth(w, W_JAM - 2.2, W_JAM - 0.35))
    latv = np.gradient(x, 1 / C.FPS)
    crank_ph = np.concatenate([[0], np.cumsum(np.diff(s) * (1 - smooth(wg[1:], lw("brake") - 0.25, lw("brake") - 0.05)))]) / BK.GEAR
    cr = np.interp(w, wg, crank_ph)
    cr = cr - cr[-1]                                    # cranks come to rest level
    lean = spring(np.clip(latv * 0.9, -0.1, 0.1) + 0.016 * fbm1(w * 1.1, 12) * riding, 1 / C.FPS, 2.0)
    lean = lean + 0.045 * fear * np.sin(2 * np.pi * cr)  # out of the saddle: the frame rocks under every stroke
    # trapped: the front wheel sits in the hole; she wrenches at the bars and it falls back
    tug = sum(pulse(t, b, b + 0.09, b + 0.14, b + 0.27) * g for b, g in zip(C.TUGS, (1.0, 1.25, 1.0, 1.35, 1.0)))
    tug_b = pulse(t, 22.42, 22.56, 22.62, 22.80)
    stuck = smoother(t, T["jam"], T["jam"] + 0.09) * (1 - smoother(t, a + 0.10, a + 0.30))
    th = -C.HOLE[2] / 1.08                              # front contact one hole-depth down, rear tyre on the deck
    u = np.maximum(TC.local("vehicles", t) - W_JAM, 0)
    hop = np.where(t >= T["jam"], 0.075 * np.exp(-u * 8) * np.sin(np.minimum(u * 15, np.pi)), 0)       # rear end kicks up
    foot = smoother(t, T["jam"] + 0.12, T["jam"] + 0.42)                                               # left foot down
    lean = lean - 0.050 * foot * (1 - 0.4 * smoother(t, 27.2, 28.2)) + 0.028 * (tug - 0.6 * tug_b)
    yank = np.exp(-((t - (a + 0.30)) / 0.22) ** 2)
    lean = lean + 0.040 * yank
    dive = spring(np.where((t > T["brake"]) & (t < T["jam"]), -0.022, 0.0), 1 / C.FPS, 3.0, 0.6) * (t < T["freeze_b"])
    lift = 0.070 * pulse(t, a, a + 0.24, b - 0.22, b + 0.10)       # front wheel comes up as he hauls
    trapped = th * stuck + 0.030 * tug + 0.016 * tug_b
    pitch = dive + trapped - hop + lift
    z_rear = 0.45 * (trapped + lift)                    # rotating about the rear contact patch
    z_front = 0.63 * hop                                # rotating about the front one
    bounce = 0.0030 * fbm1(dist * 1.5, 13) + 0.0016 * fbm1(dist * 6, 14)
    rails = [C.TRACK_GAUGE / 2 + 0.036 + 0.63, C.TRACK_GAUGE / 2 + 0.036 - 0.45]
    for r in rails:                                     # each wheel meets the first rail
        bounce = bounce + 0.012 * np.exp(-((y + r) / 0.08) ** 2) * (t < T["jam"])
    steer = 0.045 * fbm1(w * 1.3, 15) * (0.4 + 0.6 * riding) * (1 + 0.8 * fear) * (1 - 0.8 * foot * (t < b)) + 0.13 * tug - 0.09 * tug_b + 0.05 * yank
    heading = -0.10 * latv + 0.035 * smooth(t, T["brake"] + 0.25, T["jam"]) * (1 - pull)       # the tail steps out as she skids
    speed = vw * TC.rate("vehicles", t)
    return dict(y=y, x=x, lean=lean, pitch=pitch, bounce=bounce + z_rear + z_front, steer=steer, heading=heading, foot=foot, fear=fear,
                crank=cr + 0.25, pedal=riding * (1 - smooth(t, T["brake"] - 0.25, T["brake"])), speed=speed, dist=dist, w=w, pull=pull, world_speed=vw)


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
    q = np.floor(m["w"] * 4) / 4
    disp = np.interp(q, m["w"], m["world_speed"] * 3.6)
    disp = np.where(t < T["jam"] + 0.1, disp, 0).round().astype(int)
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
    hard = smoother(t, T["lock"], T["lock"] + 0.5)                       # all brakes on: it rocks, shudders and buries its nose
    sway = (0.004 + 0.007 * hard) * np.sin(w * 7.3) + (0.003 + 0.004 * hard) * np.sin(w * 11.9)
    dive = hard * (0.0050 + 0.0022 * np.sin(w * 31) + 0.0016 * np.sin(w * 47))
    # that shudder turns about the nose, which is all one sees until it is past; forty metres behind it the same angle would
    # throw the coaches up and down by a hand's length. So the train is let go straight as it tears by, and every vehicle
    # rides its own springs instead: a slow roll and a few millimetres of bounce, each a little later than the one before.
    loose = 1 - smoother(t, PASS_A, PASS_A + 0.60)
    geo.key_transform(train["root"], loc=np.column_stack([x, 0.4 * sway * loose, 0.010 + 0.0015 * np.sin(w * 17) * loose]),
                      rot=np.column_stack([sway, -dive, 0.10 * sway]) * loose[:, None])
    for i, o in enumerate(train["cars"]):
        u = w - 0.75 * i
        roll = 0.0042 * np.sin(2 * np.pi * 0.62 * u + 0.4) + 0.0016 * np.sin(2 * np.pi * 1.05 * u + 1.1 * i)
        geo.key_transform(o, loc=np.column_stack([0 * x, 0 * x, 0.0045 * np.sin(2 * np.pi * 0.95 * u)]) * (1 - loose)[:, None], rot=np.column_stack([roll, 0 * x, 0 * x]) * (1 - loose)[:, None])
    # its light reaches the boards long before she dares to look up: a glow, then a hard rake across the trapped wheel
    gain = np.interp(t, [3.6, 4.15, 4.60, 5.38, 5.70, 6.30, 6.50, 6.72, 7.14, 7.42, 7.88, 8.06, 8.22, 8.46, 8.70, 9.35, 9.75, 13.2, 13.95, 18.0, 19.0, 21.4, 22.2],
                     [0.4, 20.0, 90.0, 60.0, 2.8, 2.2, 5.0, 45.0, 40.0, 2.0, 1.6, 5.0, 40.0, 36.0, 2.0, 0.8, 0.45, 0.40, 0.15, 0.15, 0.40, 0.40, 0.32])      # close up, less glare in the fog: a dark mass behind two eyes
    # while the view is on her face the train is out of frame: one lamp stays the key and the others drop, so the face has a shadow side
    face = smoother(t, 14.05, 14.75) * (1 - smoother(t, 17.3, 18.9))
    for nm, keep in (("LGT_train_L", 0.05), ("LGT_train_R", 0.02), ("LGT_train_top", 0.14), ("LGT_train_spill", 0.10)):
        o = bpy.data.objects[nm]
        g = gain if nm != "LGT_train_spill" else np.ones_like(gain)
        geo.key_array(o.data, "energy", o.data.energy * g * (1 - (1 - keep) * face))
    geo.key_array(bpy.data.objects["LGT_face"].data, "energy", 330 * face)
    rot = C.TRAIN_SPEED * w / 0.46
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
    shiver = np.where(tt < b, 0.004 * np.sin(tt * 23) * smoother(tt, 23.9, 24.5) * (1 - smoother(tt, 27.7, 28.5)), 0)
    shiver = shiver + 0.0035 * np.sin(TC.local("world", tt) * 27) * smoother(tt, T["glow"], T["freeze_a"]) * (1 - smoother(tt, 23.9, 24.5))      # everything loose starts to tremble before the train is seen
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


def animate_deck(d):
    """The board that breaks: swaps to its broken state in the frame of the impact and throws splinters."""
    j = C.t2f(T["jam"])
    geo.key_step(d["whole"], "hide_render", [(1, j - 1)], 0.0, 1.0)
    geo.key_step(d["broken"], "hide_render", [(1, j - 1)], 1.0, 0.0)
    rng = np.random.default_rng(41)
    w = TC.local("simulation", t)
    u = np.maximum(w - W_JAM, 0)
    hx, hy, _ = C.HOLE
    for o in d["chips"]:
        v = np.array([rng.normal(0, 1.0), rng.normal(0.7, 0.9), rng.uniform(1.6, 3.7)])
        p0 = np.array([hx + rng.uniform(-0.12, 0.12), hy + rng.uniform(-0.16, 0.16), 0.0])
        land = (v[2] + math.sqrt(v[2] ** 2 + 2 * 9.81 * 0.004)) / 9.81
        k = np.minimum(u, land)
        slide = 0.10 * (1 - np.exp(-np.maximum(u - land, 0) * 9))
        loc = np.column_stack([p0[0] + v[0] * (k + slide), p0[1] + v[1] * (k + slide), p0[2] + v[2] * k - 4.905 * k * k + 0.004])
        loc[t < T["jam"], 2] = -0.13
        spin = rng.uniform(-22, 22, 3)
        rot = np.column_stack([spin[i] * k for i in range(3)])
        flat = smooth(u, land * 0.8, land)[:, None]
        rot = rot * (1 - flat) + np.array([0, 0, spin[2]]) * flat
        geo.key_transform(o, loc=loc, rot=rot)
        geo.key_step(o, "hide_render", [(1, j - 1)], 1.0, 0.0)


def pendulum(tt, start, amp, freq, damp, phase=0.0):
    u = np.maximum(tt - start, 0)
    return np.where(tt >= start, amp * np.exp(-u * damp) * np.sin(2 * np.pi * freq * u + phase), 0)


def flame(tt, seed, on, off):
    f = 1 + 0.16 * fbm1(tt * 7, seed, 3) + 0.10 * fbm1(tt * 19, seed + 1, 2)
    return f * smoother(tt, on, on + 0.05) * (1 - smoother(tt, off, off + 0.22))


def animate_hut(hut, lamp):
    """Cold lantern on the way in; gone in the freeze; lit and swinging at the end."""
    lit = T["lamp_lit"]
    gone = [(C.t2f(T["freeze_a"]) + 8, C.t2f(lit))]
    for o in lamp["parts"] + [hut["cap"]]:
        geo.key_step(o, "hide_render", gone)
    ws = TC.local("simulation", t)
    wind = 0.030 * np.sin(ws * 3.1) + 0.02 * fbm1(ws * 1.7, 71)
    geo.key_array(lamp["body"], "rotation_euler", wind + pendulum(t, lit, 0.42, 0.95, 0.24, 0.9), 0)
    geo.key_array(lamp["body"], "rotation_euler", 0.4 * wind + pendulum(t, lit, 0.16, 0.95, 0.24, 0.1), 1)
    f = flame(t, 80, lit, T["lantern_out"])
    dip = 1 - 0.55 * pulse(t, T["lantern_out"] - 0.70, T["lantern_out"] - 0.50, T["lantern_out"] - 0.40, T["lantern_out"] - 0.20)               # one small bow before it goes out
    f = f * dip
    node_value(lamp["mat"].node_tree, "Strength", 95 * f)
    geo.key_array(lamp["light"].data, "energy", 26 * f)
    geo.key_array(lamp["flame"], "scale", 0.02 + 1.0 * np.clip(f, 0, 1.3), 2)
    geo.key_array(hut["cap"], "delta_rotation_euler", pendulum(t, lit, 0.16, 1.3, 0.5), 0)


def animate_keeper(k, cam, m):
    """Mirror apparition, then the pull. Position is glued to the rack he is holding."""
    root = k.root
    n = len(t)
    loc = np.zeros((n, 3))
    grip = k.grip
    rack = np.column_stack([m["x"] - 0.045, m["y"] - 0.700, np.zeros(n)])
    loc[:, 0] = rack[:, 0] - grip.x
    loc[:, 1] = rack[:, 1] - grip.y
    gone = T["mirror2_out"] + 0.65                     # after this he is no longer a reflection
    between = T["mirror_out"] + 0.45
    ap = t < gone
    # first glance: a man on the road, following. second glance: he has almost got her
    back = np.where(t < between, -4.1 + 0.25 * smoother(t, T["mirror_in"] + 0.25, T["mirror_in"] + 1.45), -2.55 + 1.15 * smoother(t, T["mirror2_hold"] - 0.30, T["mirror2_out"] - 0.10))
    side = -0.292 - 0.688 * (0.465 - back) / 3.465            # stay on the line the mirror looks along
    drop = np.where(t < between, 0.0, -0.215)
    loc[ap] = np.column_stack([m["x"] + side, m["y"] + back, drop])[ap]
    loc[:, 0] += 0.004 * fbm1(t * 0.5, 91)
    geo.key_transform(root, loc=loc)
    show = [(C.t2f(T["mirror_in"] - .2), C.t2f(T["mirror_out"] - .10)), (C.t2f(T["mirror2_in"] - .1), C.t2f(T["mirror2_out"])), (C.t2f(T["hand_reveal"] - 1.0), C.t2f(T["pull_b"] + .30))]
    for o in k.objects():
        geo.key_step(o, "hide_render", show, 0.0, 1.0)
    # gaze: straight along the pull until the consciousness arrives, then he looks at us
    head_w = root.matrix_world.translation
    turn = smoother(t, T["keeper_turn"], T["keeper_turn"] + 1.35) * (1 - smoother(t, T["ret"] + 0.3, T["back"]))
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
        node_value(nt, "visibility", np.where(ap, 1.45, smoother(t, T["hand_reveal"] - 0.9, T["keeper_reveal"] + 0.1)) * (1 - smoother(t, T["pull_b"] - 0.25, T["pull_b"] + 0.30)))
    WX.set_gn(k.specks[0], k.specks[1], "Time", sup)
    geo.key_transform(k.specks[0], loc=loc)
    k.path = loc
    f = flame(t, 85, C.START - 1, 99)
    vis = np.where(ap, 1.0, smoother(t, T["hand_reveal"] - 1.0, T["hand_reveal"] - 0.1))
    node_value(k.lamp["mat"].node_tree, "Strength", 85 * f * vis)
    geo.key_array(k.lamp["light"].data, "energy", np.where(ap, 24, 15) * f * vis)
    geo.key_array(k.lamp["body"], "rotation_euler", 0.05 * np.sin(sup * 2.1) + 0.03 * fbm1(sup, 94), 0)
    geo.key_array(k.lamp["body"], "rotation_euler", 0.06 * np.sin(sup * 1.7 + 1), 1)


def animate_rider(h, m, cam):
    """Swap what the lens may see of her own body as consciousness leaves and returns."""
    for car in h.carriers:
        SM.key_cache(car, CH.coat_clock(TC.local("simulation", t)))         # the riding sleeves follow it; the held coat needs no playback
    head = np.array(cam["eye"])
    d = np.linalg.norm(cam["pos"] - head, axis=1)
    inside = np.where((t < T["detach"]) | (t >= T["back"]), True, d < 0.50)
    # she stares at the train from the moment she hears it
    turn = smoother(t, T["look1"], T["look1"] + 0.35)
    w = TC.local("simulation", t)
    h.key_head(CH.STARE[0] * turn, CH.STARE[1] * turn, np.array([h.stand(a) for a in w]))
    fr = np.where(~inside)[0] + 1
    rng = [(int(fr[0]), int(fr[-1]))]
    for k in CH.POV_HIDDEN:
        geo.key_step(h.parts[k], "visible_camera", rng)
    # two pairs of sleeves, folded in the two poses her arms take: riding, and standing over the trapped bicycle
    up = C.t2f(T["look1"] + 0.04)                            # swapped while her head whips up and they are out of sight
    geo.key_step(h.parts["sleeves"], "hide_render", [(up, C.FRAMES)])
    for k in ("sleeves_stand", "coat_stand"):
        geo.key_step(h.parts[k], "hide_render", [(1, up - 1)] + rng)
    for k in ("jacket", "trim"):                             # never two coats at once: one would shade the other black
        geo.key_step(h.parts[k], "hide_render", rng, 0.0, 1.0)
    return rng


def animate_weather(scene, rain, splash, cam):
    w = TC.local("world", t)
    r = TC.rate("world", t)
    WX.set_gn(rain[0], rain[1], "Time", w + 20)
    WX.set_gn(rain[0], rain[1], "Rate", np.clip(r, 0, 1))
    # hanging drops catch the lamps; away from the train they are only water again
    node_value(bpy.data.materials["RainWater"].node_tree, "sky_catch", 0.20 + (0.16 - 0.25 * smoother(t, 12.4, 14.2) * (1 - smoother(t, T["ret"], T["back"]))) * (1 - np.clip(r, 0, 1)) ** 2)
    node_value(bpy.data.materials["RainWater"].node_tree, "coverage", 1 - 0.68 * np.clip(r, 0, 1) ** 0.6)
    fwd = np.column_stack([np.sin(cam["yaw"]), np.cos(cam["yaw"])])
    ctr = np.column_stack([cam["pos"][:, 0], cam["pos"][:, 1], np.full(len(t), 3.0)])
    for i in range(3):
        WX.set_gn(rain[0], rain[1], "Centre", ctr[:, i], i)
        WX.set_gn(rain[0], rain[1], "Eye", cam["pos"][:, i], i)
    # the mirror is the first story beat: keep reflected streaks out of it while she looks
    geo.key_step(rain[0], "visible_glossy", [(1, C.t2f(T["mirror3_out"] + 0.2))], 0.0, 1.0)
    WX.set_gn(splash[0], splash[1], "Time", w + 20)
    WX.set_gn(splash[0], splash[1], "CentreY", np.clip(cam["pos"][:, 1], -90, 60))
    node_value(scene.world.node_tree, "env_time", w)
    node_value(bpy.data.materials["WetAsphalt"].node_tree, "env_time", w + 20)


def exposure(scene, base):
    """Iris behaviour: eases down for the headlamps, opens again in the dark that follows."""
    # eyes wide open on the dark road; they close down against the lamps every time she looks up
    ev = base + camera_rig.track(t, [(C.START, 0.75), (T["look1"], 0.75), (T["look1"] + 0.40, -0.10), (T["down1"], -0.10), (T["down1"] + 0.35, 0.45), (T["look2"], 0.45),
                                     (T["look2"] + 0.36, -0.12), (T["down2"], -0.12), (T["down2"] + 0.3, 0.12), (T["head_turn"], 0.12), (9.35, 0.0)])
    ev = ev - 0.60 * smoother(t, 9.0, 9.8) * (1 - smoother(t, 11.6, 13.0))
    ev = ev - 0.35 * smoother(t, 14.2, 14.8) * (1 - smoother(t, 17.3, 18.6))
    ev = ev + 0.30 * smoother(t, 17.6, 18.7) * (1 - smoother(t, 20.9, 21.5))
    ev = ev - 0.12 * smoother(t, 21.6, 22.1) * (1 - smoother(t, 23.9, 24.3))
    ev = ev + 0.25 * smoother(t, 24.0, 24.4) * (1 - smoother(t, 27.0, 27.9))       # the dark flank of the train, a metre from her eyes
    ev = ev + 0.20 * smoother(t, 27.4, 28.9)
    ev = ev - 5.0 * smoother(t, T["lantern_out"] + 0.10, T["end"] - 0.10)     # the lamp was the last light
    return ev


def tunnel():
    """Tunnel vision: how far the edges of sight close in (0..1). Every beat of fear squeezes it."""
    k = 0.30 * beats(t, C.BEATS_FEAR) * smoother(t, T["jam"], T["jam"] + 1.2)
    k = np.maximum(k, 0.42 * beats(t, C.BEATS_HELD, 0.06, 0.32))
    k = np.maximum(k, 0.95 * beats(t, C.BEATS_BULLET, 0.06, 0.28))
    k = np.maximum(k, 0.35 * pulse(t, T["mirror2_in"] + 0.2, T["mirror2_hold"] + 0.2, T["mirror2_out"], T["mirror2_out"] + 0.6))
    return np.clip(k, 0, 1)
