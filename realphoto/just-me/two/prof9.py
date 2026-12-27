"""loudness of every kind of sound, second by second (dB), for the test pieces"""
import numpy as np,sys; z=np.load(sys.argv[1]); ks=[k for k in ('mix','me','nina','truck','steel','steps','hit','grab','belt','behind','heart','breath','rain','dread','hands','hazard') if k in z.files]; st=float(sys.argv[4]) if len(sys.argv)>4 else 1.; print('  F   ',' '.join('%6s'%k[:6] for k in ks))
for F in np.arange(float(sys.argv[2]),float(sys.argv[3]),st): i=int(round((F-57)*10)); k_=max(1,int(st*10)); print('%6.1f'%F,' '.join('%6.0f'%(10*np.log10((10**(z[k][:,i:i+k_]/10)).mean()+1e-9)) for k in ks))
