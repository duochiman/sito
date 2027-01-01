# stacchi al fotogramma nei tratti a 30 fps, in secondi del video intero (primo fotogramma della nuova inquadratura)
import subprocess,json,numpy as np
I=json.load(open('inizi.json'))
for n,s in I.items():
    p=subprocess.run(['ffmpeg','-v','error','-ignore_editlist','1','-i',f'alti/{n}.mp4','-vf','scale=192:108:flags=area','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    F=np.frombuffer(p,np.uint8).reshape(-1,108,192,3).astype(np.int16); d=np.abs(F[1:]-F[:-1]).mean((1,2,3))
    c=[i+1 for i in range(len(d)) if d[i]>7 and d[i]>3.2*np.median(d[max(0,i-12):i+13])]
    print(n,s,len(F),[(k,round(s+k/30,3)) for k in c])
