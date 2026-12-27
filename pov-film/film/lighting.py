"""Motivated lights only: sky, bicycle lamp, train lamps, the lantern and the wig-wags."""
import math
import numpy as np
import bpy
from mathutils import Vector
from . import geo, config as C


def spot(name, col, parent, loc, rot, energy, color, size, blend=0.6, soft=0.05):
    l = bpy.data.lights.new(name, "SPOT")
    l.energy, l.color, l.spot_size, l.spot_blend, l.shadow_soft_size = energy, color, math.radians(size), blend, soft
    o = geo.add(name, l, col, loc, rot, parent=parent)
    return o


def build(col, bike, train, xing):
    L = {}
    # bicycle dynamo lamp, dipped at the road 9 m ahead
    b = spot("LGT_bike", col, None, (0, 0.535, 0.985), (math.radians(90 - 6.5), 0, 0), 85, (0.86, 0.94, 1.0), 54, 1.0, 0.03)
    from .bicycle import attach
    L["bike"] = attach(b, bike["steer"])
    # train: two ditch lamps and the roof pair, aimed down the line (-X)
    warm = (1.0, 0.90, 0.74)
    for s in (-1, 1):
        spot(f"LGT_train_{'L' if s < 0 else 'R'}", col, train["root"], (-0.04, s * 0.815, 1.70), (math.radians(90 - 2.0), 0, math.pi / 2), 1500, warm, 34, 0.85, 0.075)
    spot("LGT_train_top", col, train["root"], (0.60, 0, 3.42), (math.radians(90 - 5.0), 0, math.pi / 2), 2200, warm, 30, 0.85, 0.11)
    # wide spill so the nose glows in fog and the hut catches light early
    spot("LGT_train_spill", col, train["root"], (-0.10, 0, 2.0), (math.radians(90), 0, math.pi / 2), 260, warm, 120, 1.0, 0.25)
    # the same headlamp glare, moved aside while the lens stands in its way: her face gets a lit and a dark side
    f = spot("LGT_face", col, None, (2.1, -2.75, 2.15), (0, 0, 0), 0, warm, 30, 1.0, 0.10)
    f.rotation_mode = "QUATERNION"
    f.rotation_quaternion = (Vector((-1.43, -0.55, 1.45)) - f.location).to_track_quat("-Z", "Y")
    t = bpy.data.lights.new("LGT_tail", "POINT")
    t.energy, t.color, t.shadow_soft_size = 26, (1.0, 0.015, 0.02), 0.08
    geo.add("LGT_tail", t, col, (train["length"] + 0.22, 0, 1.35), parent=train["root"])
    # interior light thrown from the carriage windows
    for i in range(C.COACHES):
        a = bpy.data.lights.new(f"LGT_coach_{i}", "AREA")
        a.shape, a.size, a.size_y, a.energy, a.color = "RECTANGLE", C.COACH_LEN - 3, 0.6, 26, (0.90, 0.93, 1.0)
        x = C.LOCO_LEN + C.COUPLING + i * (C.COACH_LEN + C.COUPLING) + C.COACH_LEN / 2
        geo.add(f"LGT_coach_{i}", a, col, (x, -C.TRAIN_HALF_W - 0.06, 2.35), (math.radians(68), 0, 0), parent=train["root"])
    # crossing lamps (dead until the end)
    L["wig"] = {}
    for mt, side, s in xing["lamps"]:
        p = bpy.data.lights.new(f"LGT_wig_{side}_{s}", "POINT")
        p.color, p.energy, p.shadow_soft_size = (1.0, 0.02, 0.03), 0.0, 0.09
        par = bpy.data.objects["XING_near" if side > 0 else "XING_far"]
        geo.add(p.name, p, col, (-0.52 + s * 0.25, -0.26, 2.18), parent=par)
        L["wig"][(side, s)] = (mt, p)
    return L
