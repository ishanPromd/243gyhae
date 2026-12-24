import sys,os; sys.path.insert(0,'.'); from car import *
k=float(sys.argv[2]); spp=int(sys.argv[3]); reset(); build(); camera(int(CW*k),int(CH*k),CF*k); s=cycles(spp,denoise=False); night(); exr(sys.argv[1]); bpy.ops.render.render(write_still=True)
