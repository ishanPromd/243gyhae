"""read a multi-layer EXR; clean render noise with Open Image Denoise (the copy inside Blender)"""
import numpy as np,ctypes as C,os,glob,sys
def load(p):
    import OpenEXR
    f=OpenEXR.File(p); return {n.split('.',1)[1]:np.asarray(c.pixels).astype('f4') for pt in f.parts for n,c in pt.channels.items()}
_L=None
def lib():
    global _L
    if _L is None:
        d=glob.glob(os.path.join(sys.prefix,'lib/python3*/site-packages/bpy/lib'))[0]; C.CDLL(d+'/libtbb.so.12',C.RTLD_GLOBAL); _L=C.CDLL(d+'/libOpenImageDenoise.so.2',C.RTLD_GLOBAL)
        for n in ('oidnNewDevice','oidnNewFilter'): getattr(_L,n).restype=C.c_void_p
        _L.oidnGetDeviceError.restype=C.c_int
    return _L
def clean(col,alb=None,nor=None,hdr=True):
    L=lib(); h,w=col.shape[:2]; P=C.c_void_p; d=P(L.oidnNewDevice(1)); L.oidnCommitDevice(d); f=P(L.oidnNewFilter(d,b'RT')); keep=[]
    k=float(1/max(np.percentile(col.max(-1),99.5),1e-7))                                    # each lamp's layer gets its own brightness
    def img(n,a): a=np.ascontiguousarray(a[...,:3],dtype='f4'); keep.append(a); L.oidnSetSharedFilterImage(f,n,a.ctypes.data_as(P),3,C.c_size_t(w),C.c_size_t(h),C.c_size_t(0),C.c_size_t(0),C.c_size_t(0))
    img(b'color',np.minimum(col*k,1e4))
    if alb is not None: img(b'albedo',np.clip(alb,0,1)); img(b'normal',nor)
    out=np.zeros((h,w,3),'f4'); keep.append(out); L.oidnSetSharedFilterImage(f,b'output',out.ctypes.data_as(P),3,C.c_size_t(w),C.c_size_t(h),C.c_size_t(0),C.c_size_t(0),C.c_size_t(0)); L.oidnSetFilterBool(f,b'hdr',C.c_bool(hdr)); L.oidnCommitFilter(f); L.oidnExecuteFilter(f); m=C.c_char_p(); e=L.oidnGetDeviceError(d,C.byref(m)); assert e==0,m.value; L.oidnReleaseFilter(f); L.oidnReleaseDevice(d); return out/k
def layers(p,G):
    c=load(p); a=c['Denoising Albedo']; n=np.stack([c['Denoising Normal.'+k] for k in 'XYZ'],-1); return {g:clean(c['Combined_'+g],a,n) for g in G},c['Combined'][...,3]
