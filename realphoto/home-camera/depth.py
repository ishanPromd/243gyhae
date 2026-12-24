import numpy as np,cv2,onnxruntime as ort
from cam import *
s=ort.InferenceSession('dep/da.onnx',providers=['CPUExecutionProvider']); inp=s.get_inputs()[0]; print(inp.name,inp.shape)
VW=dict(living=('kiara_interior',-78,-12,92),bed=('lythwood_room',-120,-14,92),stairs=('church_stairway',150,-10,92))
for n,(p,y,pi,f) in VW.items():
    a=np.maximum(grab(load(f'hd/{p}.exr'),rays(y,pi,f)),0); im=tone(a); x=cv2.resize(im,(616,770),interpolation=cv2.INTER_AREA); x=(x-[.485,.456,.406])/[.229,.224,.225]; z=s.run(None,{inp.name:x.transpose(2,0,1)[None].astype('f4')})[0].squeeze(); z=(z-z.min())/(z.max()-z.min()); z=cv2.resize(z,(W,H),interpolation=cv2.INTER_CUBIC)
    np.savez_compressed(f'v_{n}.npz',lin=a.astype('f4'),disp=z.astype('f4')); print(n,z.shape)
