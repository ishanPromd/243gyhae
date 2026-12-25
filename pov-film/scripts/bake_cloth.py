"""Bake the cloth caches in isolation (much faster than inside the full scene).
python scripts/bake_cloth.py rider   |   python scripts/bake_cloth.py keeper"""
import os
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
from film import geo, bicycle, characters as CH, supernatural as SN, config as C
from film.timeline import TC

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
who = args[0] if args else "rider"
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
bike = bicycle.build(geo.collection("VEHICLES"))
for o in list(bpy.data.objects):
    if o.type == "MESH" and o.name.startswith("BIKE"):
        o.hide_viewport = "wheel" in o.name or "seg" in o.name
if who == "rider":
    h = CH.build_rider(geo.collection("CHARACTERS"), bike)
    CH.rider_cloth(h, geo.collection("CHARACTERS"), float(TC.local("simulation", C.DURATION)) + 0.2)
else:
    k = SN.Keeper(geo.collection("SUPERNATURAL"), bike)
    k.simulate(15.5)
print("baked", who, round(time.time() - t0, 1), "s")
