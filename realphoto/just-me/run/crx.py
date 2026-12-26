from stage import *
import json; open_(1,2,64,64); o=bpy.data.objects['CRACK']; M=np.array(o.matrix_world); v=np.array([p.co for p in o.data.vertices]); v=v@M[:3,:3].T+M[:3,3]; f=np.array([list(p.vertices) for p in o.data.polygons]); np.savez('crack.npz',v=v,f=f); print('CR',v.min(0),v.max(0),len(f),o.hide_render)
