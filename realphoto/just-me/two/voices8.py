"""new lines of the second half: python voices8.py SCENE:SEED ... (Eleven v4 dialogue, with the time of every line)"""
import json,sys,subprocess,base64,os; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/vox')
V=dict(N='XrExE9yKIg1WjnnlVkGX',D='iP95p4xoKVk53GoZ742B')
D1=('D',"[uneasy, listening, voice getting lower] He's walking. He's dragging something... [worried] like a steel pipe.")
SC=dict(
 # the final script
 q1=[('N',"[friendly, half listening] Lock your doors for me."),('D',"[casual] Done."),('N',"[typing, a little confused] Huh. Your car says two seat belts are fastened."),('D',"[tired, small laugh] Two? It's just me in here. Must be a fault."),('N',"[easy, moving on, friendly] Yeah. Probably a fault. Anyway, nobody's getting in now.")],
 q4=[('D',"[whispering, breathless, more scared than before] He's gone. Nina... he's gone."),('N',"[whispers, afraid] Can you still hear him?"),('D',"[barely any voice, terrified, slow] He's going around the car.")],
 q6=[('D',"[screaming in panic, out of breath] He's coming in! He's coming in!"),('N',"[horrified, slow, her voice shaking] Daniel... the second belt just opened. [barely able to say it] Who's in there with you?")],
 q8=[('D',"[grabbed from behind, choking, struggling, fighting to breathe, no words] Ngh! ... Hhk... get off! Get off me!")],
 q9=[('D',"[running for his life, gasping, panting hard, terrified, no words] Hah... hah... hah... hah... hah... hah...")],
 # the rule, in three directions
 ra=[D1,('N',"[stops, suddenly serious, quiet] Daniel... this happened before. On that road."),('D',"[nervous, trying to laugh it off] What happened?"),('N',"[takes a breath, calm but worried, like a caring warning] Daniel. Never get out of the car. [softer, serious] Whatever happens.")],
 rb=[D1,('N',"[her voice drops, scared, slow] Daniel... this happened before. On that road."),('D',"[nervous, quiet] What happened?"),('N',"[shaky breath, afraid, almost crying, begging him] Daniel, never get out of the car. [voice breaking] Whatever happens.")],
 rc=[D1,('N',"[whispers, frightened, as if somebody could hear her] Daniel... this happened before. On that road."),('D',"[whispers, nervous] What happened?"),('N',"[long pause, whispers, slow, very serious] Daniel... never get out of the car. [whispers, colder] Whatever happens.")],
 # the other big moments
 # the short new line (asked for after test 5)
 sn=[('D',"[stops, confused, quiet, slow] Huh... There's somebody standing on the road."),('D',"[uneasy, quiet, looking closer] He's holding something. [quieter] Something long."),('N',"[surprised] On the road?")],
 s1=[('D',"[stops, confused, quiet, slow] Huh... There's somebody standing on the road."),('N',"[surprised] On the road?"),('D',"[uneasy, quiet] He wasn't there before.")],
 s2=[('D',"[whispering, scared, short breaths] The lights just died."),('N',"[quiet, firm, hiding her fear] Stay where you are. He can't get in."),('D',"[whispering fast, shaking] He's coming straight at me."),('D',"[barely any voice, more scared than before] He's gone. Nina... he's gone.")],
 s3=[('N',"[shouting, scared] Daniel! What was that?"),('D',"[full panic, shouting, out of breath] He's breaking the glass!"),('N',"[screaming, helpless, terrified] Stay in the car! Don't get out!")],
 s4=[('D',"[whispering, shaking, almost no air] He stopped... He's not looking at me."),('N',"[slow, horrified, understanding it while she says it] Daniel... your car says two seat belts are fastened.")],
 s5=[('N',"[screaming, desperate, voice cracking] Daniel, don't get out! Don't get out!"),('D',"[on the ground, begging, crying, out of breath] No. No, no... please."),('N',"[tiny, broken, crying quietly] Daniel? ... Tell me you're still in the car.")])
def one(a):
    k,seed=a.split(':'); o=f'{k}_{seed}'
    if os.path.exists(o+'.json'): return
    b=dict(model_id='eleven_v4',seed=int(seed),inputs=[dict(voice_id=V[v],text=t) for v,t in SC[k]],settings=dict(stability=.5))
    r=subprocess.run(['curl','-sS','-m','55','-X','POST','https://api.elevenlabs.io/v1/text-to-dialogue/with-timestamps?output_format=mp3_44100_128','-H','Content-Type: application/json','--data-binary','@-','-D',o+'.h'],input=json.dumps(b),capture_output=True,text=True).stdout
    try: d=json.loads(r); d["audio_base64"]; open(o+'.mp3','wb').write(base64.b64decode(d.pop('audio_base64'))); json.dump(d,open(o+'.json','w')); print(k,seed,[(s['dialogue_input_index'],round(s['start_time_seconds'],2),round(s['end_time_seconds'],2)) for s in d['voice_segments']],flush=True)
    except Exception: print(k,seed,'FAIL',r[:300],flush=True)
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor as P
    list(P(3).map(one,sys.argv[1:]))
