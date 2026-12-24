"""Pack the MIT KEMAR ear measurements (as shipped with the `slab` package) for audio3d.py. python kemar.py OUT.npz"""
import sys, types, numpy as np
sys.modules['sounddevice'] = types.ModuleType('sounddevice')          # slab imports it, playback is not needed
import slab
h = slab.HRTF.kemar(); pos = np.array([[*np.ravel(x)] for x in h.sources.vertical_polar])
np.savez(sys.argv[1], pos=pos, ir=np.stack([np.asarray(f.data) for f in h.data]).astype('f4'), sr=h.samplerate)
