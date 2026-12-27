"""Builds the complete scene. Called by scripts/build_scene.py and by the tests."""
import os
import time
import numpy as np
import bpy
from . import (config as C, geo, environment as ENV, vegetation, weather, bicycle, train as TR, characters as CH,
               supernatural as SN, wildlife, lighting, camera_rig, director as D, post, arrival, sleeves)
from .timeline import TC, W_FREEZE

BASE_EXPOSURE = 0.75


def build(profile="preview", verbose=True):
    t0 = time.time()

    def log(m):
        if verbose:
            print(f"[build {time.time() - t0:6.1f}s] {m}", flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    S.name = "STILL_ON_DUTY"
    S.render.fps = C.FPS
    os.makedirs(C.OUTPUT, exist_ok=True)
    env, veg, fx = geo.collection("ENVIRONMENT"), geo.collection("VEGETATION"), geo.collection("ATMOSPHERE")
    veh, chars, sup = geo.collection("VEHICLES"), geo.collection("CHARACTERS"), geo.collection("SUPERNATURAL")
    cams, lgt, wild = geo.collection("CAMERA"), geo.collection("LIGHTS"), geo.collection("WILDLIFE")

    ENV.terrain(env)
    ENV.road(env)
    ENV.railway(env)
    boards = ENV.deck(env)
    ENV.ballast(env)
    x = ENV.crossing(env)
    hut = ENV.hut(env)
    ENV.poles(env)
    log("environment")
    vegetation.build(veg)
    log("vegetation")
    weather.sky(S)
    weather.fog(fx)
    rain, splash = weather.rain(fx), weather.splashes(fx)
    log("weather")
    bike = bicycle.build(veh)
    train = TR.build(veh)
    log("vehicles")
    rider = CH.build_rider(chars, bike)
    end = float(TC.local("simulation", C.END))
    CH.rider_cloth(rider, chars, end + 0.15)      # replays cache/rider_coat.pc2, bakes it if missing
    CH.pov_sleeves(rider, chars)
    CH.pov_sleeves(rider, chars, "sleeves_stand", rider.held_frame, "held", "arms")
    CH.pov_sleeves(rider, chars, "coat_stand", rider.held_frame, "held", "body")
    log("rider + cloth")
    keeper = SN.Keeper(sup, bike)
    keeper.simulate(15.5)
    log("keeper + cloth")
    lamp = CH.lantern("HUT_lantern", env, C.LANTERN)
    cam = camera_rig.build(cams)
    spirit = SN.Spirit(sup, cam)
    lights = lighting.build(lgt, bike, train, x)
    log("spirit, lights")

    # ---- performance
    m = D.bicycle_motion()
    D.animate_bicycle(bike, m)
    nose = D.animate_train(train)
    camd = camera_rig.animate(cam, D.t, m)
    out_of_body = D.animate_rider(rider, m, camd)
    up = C.t2f(C.T["look1"] + 0.04)               # the standing pair takes over with the first look at the train
    sleeves.build(rider, chars, m["dist"], hidden=[(up, C.FRAMES)])
    sleeves.build(rider, chars, m["dist"], "stand", C.t2f(C.T["back"] + 1.0), "sleeves_stand", [(1, up - 1)] + out_of_body)
    D.animate_crossing(x, lights)
    D.animate_deck(boards)
    D.animate_hut(hut, lamp)
    D.animate_keeper(keeper, camd, m)
    spirit.animate(D.t)
    for o in spirit.parts.values():
        geo.key_step(o, "hide_render", [(C.t2f(C.T["hands_in"]), C.t2f(C.T["hands_out"] + .1))], 0.0, 1.0)
    for nm in ("SpiritSelf", "SpiritCoat"):
        D.node_value(bpy.data.materials[nm].node_tree, "sup_time", TC.local("supernatural", D.t))
    D.animate_weather(S, rain, splash, camd)
    tw = TC.local("world", D.t)
    wildlife.build(wild, tw, tw)
    wildlife.blown_leaves(fx, tw, W_FREEZE, keepout=camd["pos"][(D.t > 7.6) & (D.t < 24.6)][::4])
    arrival.build(fx, lgt, tw, camd["pos"][(D.t > C.T["freeze_a"]) & (D.t < C.T["pull_a"])][::3])
    log("animation")
    np.savez(os.path.join(C.CACHE, "motion.npz"), cam_pos=camd["pos"], cam_yaw=camd["yaw"], cam_pitch=camd["pitch"], y=m["y"], x=m["x"], w=m["w"],
             world_speed=m["world_speed"], nose=nose, dist=m["dist"], keeper=keeper.path)
    post.render_settings(S, profile)
    post.compositor(S, D.exposure(S, BASE_EXPOSURE), D.tunnel())
    for nm in ("mirror", "mirror2", "flee", "mirror3", "hut", "brake", "jam", "look1", "horn", "look2", "head_turn", "freeze_b", "detach", "face", "hand_reveal", "keeper_reveal", "restore_a", "pull_a", "restore_b", "barrier", "lantern_out"):
        key = nm if nm in C.T else nm + "_in"
        S.timeline_markers.new(nm.upper(), frame=C.t2f(C.T[key]))
    S.frame_set(1)
    log("done")
    return dict(scene=S, bike=bike, train=train, rider=rider, keeper=keeper, spirit=spirit, cam=cam, motion=m, nose=nose, camdata=camd, xing=x, hut=hut, lamp=lamp)
