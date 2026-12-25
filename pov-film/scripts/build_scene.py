"""Build and save the editable .blend.
Run with Blender:  blender -b -P scripts/build_scene.py -- [profile]
or with the module: python scripts/build_scene.py [profile]"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
from film import assemble, config as C

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
profile = args[0] if args else "preview"
assemble.build(profile)
bpy.ops.wm.save_as_mainfile(filepath=C.BLEND, compress=True, relative_remap=True)
print("saved", C.BLEND, round(os.path.getsize(C.BLEND) / 1e6, 1), "MB")
