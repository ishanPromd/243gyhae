"""Timeline of "Just Me", driven by the voices. python tl.py VOICEDIR -> writes lines.json (cut points of every line) and prints the story clock.
Everything else (sound, picture, captions) reads its times from here."""
import json,os,sys,subprocess,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); J=os.path.join(HERE,'lines.json'); FPS=30
# (line, scene, take, index in scene, pause before it [s], cut inside: (from,to) seconds of the take or None)
L=[('n01','s1',1,0,None,None),('d01','s1',1,1,.22,None),('n02','s1',1,2,.15,None),('d02','s1',1,3,.20,None),('n03','s1',1,4,.55,None),('d03','s1',1,5,.15,None),('n04','s1',1,6,.12,None),('d04','s1',1,7,.15,None),
('d05','s2',2,0,3.55,None),('n05','s2',1,1,.35,None),('d06','s2',1,2,.35,None),('n06','s2',1,3,.15,None),('d07','s2',1,4,.35,None),('n07','s2',1,5,.45,None),('d08','s2',1,6,.12,None),('n08','s2',1,7,.30,None),
('d09','s3',1,0,1.05,None),('n09','s3',1,1,.15,None),('d10','s3',1,2,5.25,None),('n10','s3',1,3,.10,None),('d11','s3',1,4,.35,None),('n11','s3',1,5,.40,None),('d12','s3',1,6,1.35,None),('n12','s3',1,7,.24,None),
('n13','s4',1,0,1.45,None),('d13','s4',1,1,.25,None),('n14','s4',1,2,.30,None),('n15','s5',1,0,1.25,None),('d14','s5',1,1,.25,None),('n16','s5',1,2,.45,None),('d15','s5',1,3,.30,None),('n17','s5',1,4,.35,None),('d16','s5',1,5,.25,None),('n18','s5',1,6,.75,None),
('d17','s6',1,0,1.4,None),('n19','s6',1,1,.30,None),('d18','s6',1,2,.30,None),('n20','s6',1,3,.30,None),('d19','s6',1,4,.40,None),('n21','s6',1,5,.55,None),('d20','s6',1,6,1.95,None),
('d21','s7',1,0,1.9,None),('n22','s7',1,1,.80,None),('n23','s8',1,0,3.35,None),('d22','s8',1,1,.35,None),('d23','s9',2,0,1.05,None),('n24','s9',2,1,2.05,None),('d24','s9',2,2,.25,None),
('n25','s10',1,0,1.55,None),('n26','s11',1,0,2.05,None),('n27','s12',1,0,5.0,None),('o01','s12',1,1,1.0,None),('n28','s12',1,2,.45,None),('o02','s12',1,3,.95,None),('n29','s13',1,0,.55,(0,.95)),
('r01','s14',1,0,1.9,None),('o03','s14',1,1,1.5,(5.35,6.35)),('m01','m1',1,0,None,None)]
def build(vo):
    sr=48000; out={}; cache={}
    for l,k,tk,i,_,c in L:
        f=os.path.join(vo,f'{k}_{tk}')
        if f not in cache: cache[f]=(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f+'.mp3','-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True,check=True).stdout,'<f4'),json.load(open(f+'.json'))['voice_segments'])
        x,sg=cache[f]; s=[q for q in sg if q['dialogue_input_index']==i][0]; a,b=c or (s['start_time_seconds'],s['end_time_seconds']); a=max(0,a); b=min(b,len(x)/sr); y=x[int(a*sr):int(b*sr)]
        e=np.sqrt(np.convolve(y**2,np.ones(960)/960,'same')); on=np.flatnonzero(e>max(e.max()*.035,2e-4)); p,q=max(0,on[0]/sr-.03),min(len(y)/sr,on[-1]/sr+.09); P=[[a+p,a+q]]
        if l in('n01','d01','n02','d03','d04','d06','d07','n07','d08','n09','d10','d11','n28'):                 # casual talk: silences inside a line are never longer than .30 s
            m=e[int(p*sr):int(q*sr)]>max(e.max()*.03,2e-4); z=np.flatnonzero(np.diff(np.r_[1,m.astype(int),1])); P=[]; o=a+p
            for u,v in zip(z[::2],z[1::2]):
                if (v-u)/sr>.36: P.append([o,a+p+u/sr+.16]); o=a+p+v/sr-.14
            P.append([o,a+q])
        if l=='d24': w=[w for w in json.load(open(f+'.stt'))['words'] if w['text'].startswith('Nina')][0]['start']-.10; P=[[a+p,w],[w,a+q]]
        out[l]=dict(take=f'{k}_{tk}',cut=[[round(u,3),round(v,3)] for u,v in P])
    json.dump(out,open(J,'w'),indent=0); return out
C=build(sys.argv[1]) if __name__=='__main__' and len(sys.argv)>1 else json.load(open(J))
GAP=.75                                                                    # extra silence put inside d24, before "Nina"
LEN=lambda l:sum(b-a for a,b in C[l]['cut'])+(GAP if l=='d24' else 0)
AT={}; END={}; t=.55
for l,k,tk,i,g,c in L:
    if l=='m01': continue
    d=LEN(l); t=t+(g or 0); AT[l]=round(t,3); t+=d; END[l]=round(t,3)
AT['m01']=END['d23']-.25; END['m01']=AT['m01']+LEN('m01')
A,E=AT,END
TITLE=(.35,3.7)
REACH=E['d04']-.15; LOCK=E['n08']+.45; PASS=E['n09']+1.35; WIPE0=PASS+1.30; LIGHTS=PASS+2.3; LAMP=LIGHTS+.70          # hand on the jacket, doors, headlights off, first light on the road
WIPE1=E['n11']+.45; TYPE_END=E['n12']+1.0; EAR=E['n14']+.45; BREATH=E['n22']+1.05; WIPE2=E['d22']+.25; SEEN=WIPE2+.45
TORCH=SEEN+.30; HIT=(A['m01']-.04,A['m01']+1.12); CLICK=E['d24']+.75; KNOCK=tuple(CLICK+q for q in (1.95,2.17,2.40)); GONE=CLICK+.95          # flashlight on, hands on the hood; he leaves the picture and bangs on your window
RUN=E['n25']-.75; OPEN=RUN+.35; SIT=E['n26']+.55; SHUT=SIT+2.15; PICK=SHUT+.75; BUCKLE=PICK+1.05
DEAD=E['n29']+.05; START=DEAD+.85; WIPE3=START+2.3; ROLL=A['o03']+.1; BLACK=E['o03']+1.6; DUR=round((BLACK+1.1)*FPS)/FPS
def film(l,x):                                                             # a moment of the take -> a moment of the film
    t=AT[l]
    for i,(a,b) in enumerate(C[l]['cut']):
        if i and l=='d24': t+=GAP
        if x<=b: return t+max(0,x-a)
        t+=b-a
    return t
if __name__=='__main__':
    m=lambda s:f'{int(s//60)}:{s%60:05.2f}'
    ev=sorted([(v,l,'') for l,v in A.items()]+[(globals()[k],'  * '+k,'') for k in 'REACH LOCK PASS WIPE0 LIGHTS LAMP WIPE1 TYPE_END EAR BREATH WIPE2 SEEN CLICK RUN OPEN SIT SHUT PICK BUCKLE DEAD START ROLL BLACK DUR'.split()])
    print(' | '.join(f'{m(v)} {l}'+(f' -{m(E[l])[2:]}' if l in E else '') for v,l,_ in ev))
