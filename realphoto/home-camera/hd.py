import OpenEXR,numpy as np
def load(p):
    with OpenEXR.File(p) as f:
        c=f.channels(); k=list(c)
        if len(k)==1 or 'RGB' in c or 'RGBA' in c: return np.asarray(c[k[0]].pixels)[...,:3].astype('f4')
        return np.stack([np.asarray(c[x].pixels) for x in 'RGB'],-1).astype('f4')
