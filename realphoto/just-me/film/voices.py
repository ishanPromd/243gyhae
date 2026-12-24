"""python dl.py SCENE SEED ... : one scene as a real conversation (Eleven v4), with the time of every line"""
import json,sys,subprocess,base64,os
V=dict(N='XrExE9yKIg1WjnnlVkGX',D='iP95p4xoKVk53GoZ742B',O='cjVigY5qzO86Huf0OWal',M='pqHfZKP75CvOlQylNhV4',R='hpp4J3VqNfWAUOO0d1Us')
SC=dict(
 s1=[('N',"[tired but friendly, night shift, on the phone] Roadside help, this is Nina. Are you safe where you are?"),('D',"[tired, dry, talking to a phone in a parked car] Yeah, I'm fine. The car's not."),('N',"[small laugh] Okay. How many of you in there?"),('D',"[casual] Just me."),
     ('N',"[typing, half listening] And what's it doing?"),('D',"[annoyed, sighs] Nothing. It said \"key not found\", so I pulled over. Now it won't start."),('N',"[helpful] Where do you keep the key?"),('D',"[casual] Jacket pocket. It's on the back seat. Hang on.")],
 s2=[('D',"[puzzled, quiet] Huh."),('N',"Got it?"),('D',"[confused, slow] No... The jacket's warm."),('N',"[curious] Warm?"),('D',"[thinking out loud, not worried yet] Like somebody just took it off... [shrugging it off] Must be the heater."),
     ('N',"[businesslike, friendly] Okay, I've got you on the map. The truck is twenty-five minutes away."),('D',"[flat, sighs] Twenty-five. Great."),('N',"[friendly] Lock your doors for me.")],
 s3=[('D',"[casual] Done."),('N',"[reassuring, warm] Good. Nobody's getting in now."),('D',"[pleased, surprised] Oh. That was quick. There's a light."),('N',"[surprised] The truck?"),('D',"[less sure] No. Just one light... [uneasy] It's somebody walking."),('N',"[careful, serious] That's not us, Daniel."),
     ('D',"[nervous, quiet] He's got a flashlight. He's coming straight at me."),('N',"[firm, calm] Stay in the car. Whatever he says.")],
 s4=[('N',"[slow, suddenly worried] Daniel... Am I on speaker?"),('D',"[casual, confused] Yeah. Why?"),('N',"[trying to sound normal, tense] Take me off. Hold me to your ear.")],
 s5=[('N',"[very quiet, close to the phone] Now just say yes or no. Nothing else. Okay?"),('D',"[confused, quiet] Yes."),('N',"[quiet] Is there a child seat in the back?"),('D',"[quiet] No."),('N',"[quiet, tense] A dog?... Groceries?"),('D',"[quiet, half a laugh] No."),('N',"[quiet, slow, careful] Your car says two seat belts are fastened.")],
 s6=[('D',"[quiet, too quickly] Then it's broken."),('N',"[quiet, firm] Yes or no, Daniel. The second one clicked in at twelve past one. Were you driving?"),('D',"[quiet, unsure] No."),('N',"[quiet] Were you getting gas?"),('D',"[quieter, scared] Yes."),('N',"[almost whispering, afraid of the answer] Did you lock the car when you went in to pay?"),('D',"[barely any voice, realizing, terrified] No.")],
 s7=[('D',"[whispers, shaking] Why would he put a seat belt on?"),('N',"[whispers, after a breath] So the car wouldn't beep.")],
 s8=[('N',"[whispers, urgent] Don't turn around... Where's the man with the flashlight?"),('D',"[whispers, scared] I can't see him.")],
 s9=[('D',"[gasps, whispering fast, panicking] What... he's here. He's right here."),('N',"[tense, quiet] Daniel, what's he doing?"),('D',"[whispers, shaking] He's pointing the light at... [very small, terrified] Nina. He's not looking at me.")],
 s10=[('N',"[voice breaking, scared] The second belt just came off. Go. [shouting] Go!")],
 s11=[('N',"[scared, calling out] Daniel?... Daniel, are you okay?")],
 s12=[('N',"[holding her breath, scared] Are you safe?"),('O',"[soft, calm, ordinary] Yes."),('N',"[relieved, breathing out] Okay. Okay, good. The police are coming... [careful] Is he still in the car?"),('O',"[soft, calm, almost kind] Yes.")],
 s13=[('N',"[one sharp frightened gasp, then silence] Oh...")],
 s14=[('R',"[cheerful automated phone recording] Thank you for calling. From one to five, how safe did you feel tonight?"),('O',"[soft, calm, pleased] Five.")],
 m1=[('M',"[shouting, hoarse, desperate, outside in the rain] Get out! Get out of the car!")],
 b1=[('D',"[fast scared breathing through the nose, trying to be silent] Hh... hh... hh...")])
if __name__=='__main__':
    for a in sys.argv[1:]:
        k,seed=a.split(':')[:2]; B=a.endswith(':B'); o=f'dl/{k}_{seed}'+('b' if B else '')
        if B: V.update(N='EXAVITQu4vr4xnSDxMaL',D='bIHbv24MWmeRgasZH58o')
        if os.path.exists(o+'.json'): continue
        b=dict(model_id='eleven_v4',seed=int(seed),inputs=[dict(voice_id=V[v],text=t) for v,t in SC[k]],settings=dict(stability=.5))
        r=subprocess.run(['curl','-sS','-m','55','-X','POST','https://api.elevenlabs.io/v1/text-to-dialogue/with-timestamps?output_format=mp3_44100_128','-H','Content-Type: application/json','--data-binary','@-','-D',o+'.h'],input=json.dumps(b),capture_output=True,text=True).stdout; c=[l.split(':')[1].strip() for l in open(o+'.h') if l.lower().startswith('character-cost:')]
        try: d=json.loads(r); open(o+'.mp3','wb').write(base64.b64decode(d.pop('audio_base64'))); json.dump(d,open(o+'.json','w')); print(k,seed,'cost',c,[(s['dialogue_input_index'],round(s['start_time_seconds'],2),round(s['end_time_seconds'],2)) for s in d['voice_segments']])
        except Exception as e: print(k,seed,'FAIL',r[:300])
