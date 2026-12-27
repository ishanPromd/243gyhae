"""events in a recording: start, length, peak, how dark (centroid)"""
import sys,subprocess,numpy as np; from scipy.ndimage import uniform_filter1d as U
for f in sys.argv[1:]:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'lib/{f}.mp3','-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,'<f4').astype(float); e=np.sqrt(np.maximum(U(x**2,480),0)); pk=e.max(); o=[]; i=0; th=.12*pk
    while i<len(e):
        if e[i]>th:
            j=i
            while j<len(e) and e[j:j+9600].max()>th*.6 and j-i<48000*6: j+=2400
            s=x[i:j]; S=np.abs(np.fft.rfft(s))**2; fr=np.fft.rfftfreq(len(s),1/48000); o.append((round(i/48000,2),round((j-i)/48000,2),round(20*np.log10(np.abs(s).max()+1e-9)),int((S*fr).sum()/S.sum()))); i=j
        else: i+=240
    print(f,round(len(x)/48000,1),'peak',round(20*np.log10(np.abs(x).max()),1),o[:12])
