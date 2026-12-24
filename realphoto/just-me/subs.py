"""captions: the script's own words, timed by the voice service's letter times. python subs.py VOICEDIR -> caps.json   (or: ... OUT.ass)"""
import json,re,os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import tl as T
CAP=dict(n01="Roadside help, this is Nina.|Are you safe where you are?",d01="Yeah, I'm fine.|The car's not.",n02="Okay.|How many of you in there?",d02="Just me.",n03="And what's it doing?",d03="Nothing. It said \"key not found\",|so I pulled over.|Now it won't start.",n04="Where do you keep the key?",d04="Jacket pocket.|It's on the back seat.|Hang on.",
d05="Huh.",n05="Got it?",d06="No...|The jacket's warm.",n06="Warm?",d07="Like somebody just took it off...|Must be the heater.",n07="Okay, I've got you on the map.|The truck is twenty-five minutes away.",d08="Twenty-five.|Great.",n08="Lock your doors for me.",d09="Done.",n09="Good.|Nobody's getting in now.",
d10="Oh. That was quick.|There's a light.",n10="The truck?",d11="No. Just one light...|It's somebody walking.",n11="That's not us, Daniel.",d12="He's got a flashlight.|He's coming straight at me.",n12="Stay in the car.|Whatever he says.",n13="Daniel...|Am I on speaker?",d13="Yeah. Why?",n14="Take me off.|Hold me to your ear.",
n15="Now just say yes or no.|Nothing else. Okay?",d14="Yes.",n16="Is there a child seat in the back?",d15="No.",n17="A dog?...|Groceries?",d16="No.",n18="Your car says|two seat belts are fastened.",d17="Then it's broken.",n19="Yes or no, Daniel.|The second one clicked in|at twelve past one.|Were you driving?",d18="No.",n20="Were you getting gas?",d19="Yes.",n21="Did you lock the car|when you went in to pay?",d20="No.",
d21="Why would he put a seat belt on?",n22="So the car wouldn't beep.",n23="Don't turn around...|Where's the man with the flashlight?",d22="I can't see him.",d23="What... he's here.|He's right here.",m01="Get out!|Get out of the car!",n24="Daniel, what's he doing?",d24="He's pointing the light at...|Nina.|He's not looking at me.",
n25="The second belt just came off.|Go.|Go!",n26="Daniel?...|Daniel, are you okay?",n27="Are you safe?",o01="Yes.",n28="Okay. Okay, good.|The police are coming...|Is he still in the car?",o02="Yes.",r01="Thank you for calling.|From one to five,|how safe did you feel tonight?",o03="Five.")
def caps(vo):
    out=[]
    for l,k,tk,i,_,c in T.L:
        if l not in CAP: continue
        d=json.load(open(f"{vo}/{T.C[l]['take']}.json")); s=[q for q in d['voice_segments'] if q['dialogue_input_index']==i][0]; a,b=s['character_start_index'],s['character_end_index']; al=d['alignment']; tx=''.join(al['characters'][a:b]); st=al['character_start_times_seconds'][a:b]; en=al['character_end_times_seconds'][a:b]; p=0; Q=CAP[l].split('|'); R=[]
        for j,q in enumerate(Q):
            p=tx.index(q,p); R.append([T.AT[l] if j==0 else T.film(l,st[p]),T.film(l,en[p+len(q)-1]),q.replace('...','…').replace("'",'’')]); p+=len(q)
        R[-1][1]=T.END[l]; out+=[[l]+r for r in R]
    out.sort(key=lambda r:r[1])
    for r,s in zip(out,out[1:]): r[2]=min(max(r[2]+.30,r[1]+.55),s[1]-.02)
    out[-1][2]+=.5; return [[l,round(a,2),round(b,2),x] for l,a,b,x in out]
if __name__=='__main__':
    X=caps(sys.argv[1]); json.dump(X,open(os.path.join(HERE,'caps.json'),'w'),ensure_ascii=False,indent=0); print(len(X),'captions; shortest',min((b-a,x) for _,a,b,x in X),'longest text',max((len(x),x) for *_,x in X)); print(' / '.join(f'{a:.1f} {x}' for _,a,b,x in X if a>85 and a<150))
    if len(sys.argv)>2:
        f=lambda s:f'{int(s//3600)}:{int(s//60)%60:02d}:{s%60:05.2f}'; C=dict(n='&HFFD9B0&',d='&HFFFFFF&',m='&HFFFFFF&',o='&H8080FF&',r='&HB0B0B0&'); o=open(sys.argv[2],'w')
        o.write('[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV\nStyle: n,Inter,46,&H00FFFFFF,&H64000000,&H64000000,1,1,2,1,5,80,80,0\nStyle: t,Inter,34,&H00B0B0B0,&H64000000,&H64000000,0,1,1,0,5,80,80,0\n[Events]\nFormat: Layer,Start,End,Style,Text\n'+f'Dialogue: 0,{f(0)},{f(T.DUR)},t,{{\\pos(540,560)}}JUST ME\\NSound test. The picture comes next.\\NUse headphones.\n'+''.join(f"Dialogue: 1,{f(a)},{f(b)},n,{{\\pos(540,1130)\\c{C[l[0]]}}}{x}\n" for l,a,b,x in X))
