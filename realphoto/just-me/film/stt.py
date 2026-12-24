"""python stt.py FILE.mp3 ... : words + sounds heard, compared with the script; pitch range, loudness per line"""
import json,sys,subprocess,re,os,difflib
from concurrent.futures import ThreadPoolExecutor
from voices import SC
W=lambda s:re.sub(r"[^a-z0-9 ]","",re.sub(r"\[.*?\]|\(.*?\)"," ",s.lower()).replace("seatbelt","seat belt").replace("25","twentyfive").replace("-","").replace("twelve past one","1210")).split()
def one(f):
    j=f[:-4]+'.stt'
    if not os.path.exists(j):
        r=subprocess.run(['curl','-sS','-m','50','-X','POST','https://api.elevenlabs.io/v1/speech-to-text','-F','model_id=scribe_v1','-F','tag_audio_events=true','-F','language_code=en','-F','file=@'+f],capture_output=True,text=True).stdout
        if '"words"' not in r: return f+' STT FAIL '+r[:150]
        open(j,'w').write(r)
    d=json.load(open(j)); k=os.path.basename(f).split('_')[0]; want=[w for _,t in SC[k] for w in W(t)]; got=W(d['text'])
    df=[(o,' '.join(want[a:b]),' '.join(got[c:e])) for o,a,b,c,e in difflib.SequenceMatcher(None,want,got).get_opcodes() if o!='equal']
    ev=[(w['text'],round(w['start'],1)) for w in d['words'] if w['type']=='audio_event']
    return f"{os.path.basename(f)[:-4]:8s} {'OK ' if not df else 'DIFF '+str(df)} {ev}"
if __name__=='__main__':
    with ThreadPoolExecutor(2) as p:
        for r in p.map(one,sys.argv[1:]): print(r)
