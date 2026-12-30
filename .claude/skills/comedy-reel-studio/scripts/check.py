"""Check a finished reel.  python check.py reel.mp4 FRAMES [--silent 150-168 ...] [--hit 24 80 ...]"""
import sys,argparse,subprocess,json,numpy as np
p=argparse.ArgumentParser();p.add_argument('video');p.add_argument('frames',type=int);p.add_argument('--silent',nargs='*',default=[]);p.add_argument('--hit',nargs='*',type=int,default=[]);a=p.parse_args();bad=0
def say(ok,t):
    global bad
    bad+=not ok;print('PASS' if ok else 'FAIL',t)
run=lambda c:subprocess.run(c,capture_output=True,check=True)
S=json.loads(run(['ffprobe','-v','error','-count_packets','-show_streams','-of','json',a.video]).stdout)['streams'];v=[s for s in S if s['codec_type']=='video'][0];u=[s for s in S if s['codec_type']=='audio'][0]
say((v['codec_name'],v['width'],v['height'],v['pix_fmt'],v['r_frame_rate'])==('h264',1080,1920,'yuv420p','24/1'),f"video {v['codec_name']} {v['width']}x{v['height']} {v['pix_fmt']} {v['r_frame_rate']}")
say(int(v['nb_read_packets'])==a.frames,f"{v['nb_read_packets']} frames, wanted {a.frames}")
say((u['codec_name'],u['sample_rate'],u['channels'])==('aac','48000',2),f"audio {u['codec_name']} {u['sample_rate']} Hz {u['channels']} ch")
e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',a.video,'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary:')[1];g=lambda k:float(e.split(k)[1].split()[0])
say(-16.2<=g('I:')<=-13.5,f"loudness {g('I:')} LUFS (want -16 to -14)");say(g('Peak:')<=-1,f"true peak {g('Peak:')} dBTP (want -1 or lower)")
x=np.frombuffer(run(['ffmpeg','-v','error','-i',a.video,'-ac','1','-ar','48000','-f','f32le','-']).stdout,np.float32)
for r in a.silent:
    s,f=map(int,r.split('-'));d=20*np.log10(abs(x[s*2000+300:f*2000-300]).max()+1e-9);say(d<-55,f'silence f{s}-{f}: {d:.0f} dB')
for f in a.hit:
    y=abs(x[max(0,f-2)*2000:(f+2)*2000]);q=y.max()*.35;t=max(0,f-2)+np.argmax(y>=q)/2000;say(abs(t-f)<=1,f'hit f{f}: sound at f{t:.2f}')
V=np.frombuffer(run(['ffmpeg','-v','error','-i',a.video,'-vf','scale=108:192','-pix_fmt','rgb24','-f','rawvideo','-']).stdout,np.uint8).reshape(-1,192,108,3).astype(int)
fl=[i for i in range(len(V)) if V[i].std()<6];say(not fl,f'blank frames: {fl or "none"}');print('INFO cuts near',[i for i in range(1,len(V)) if abs(V[i]-V[i-1]).mean()>12]);print('INFO listening, acting and jokes still need human eyes and ears');sys.exit(bool(bad))
