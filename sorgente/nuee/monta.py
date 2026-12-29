# tratto muto per la nube: inquadrature ravvicinate del video intero, unite con dissolvenze brevi, in ciclo senza salto
# uso: monta.py schermo|telefono uscita.mp4 CRF ; le inquadrature: (inizio, fine) nel video intero, poi centro x, centro y e ingrandimento per schermo e telefono
import subprocess,json,sys,numpy as np
from PIL import Image
I=json.load(open('/home/claude/cinema/nuee/multi/inizi.json')); D='/home/claude/cinema/nuee/multi/alti/'
Q=json.load(open(sys.argv[4] if len(sys.argv)>4 else 'scelta.json')); modo,uscita,crf=sys.argv[1],sys.argv[2],sys.argv[3]
W,H=(1600,900) if modo=='schermo' else (864,960); X=Q['dissolvenza']   # fotogrammi di dissolvenza fra un'inquadratura e l'altra
def leggi(a,b):
    n=max((n for n,s in I.items() if s<=a+1e-6),key=lambda n:I[n]); k0,k1=round((a-I[n])*30),round((b-I[n])*30)
    p=subprocess.Popen(['ffmpeg','-v','error','-ignore_editlist','1','-i',D+n+'.mp4','-vf',f'select=between(n\\,{k0}\\,{k1-1}),setpts=N/30/TB','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    for _ in range(k1-k0): yield np.frombuffer(p.stdout.read(1920*1080*3),np.uint8).reshape(1080,1920,3)
    p.wait()
def taglio(q,modo,u,t):
    m=q[modo]
    if isinstance(m,dict): cx=float(np.interp(t,[k[0] for k in m['x']],[k[1] for k in m['x']])); cy,z=m.get('y',.5),m.get('z',1.0)   # il ritaglio segue la macchina
    else: cx,cy,z,dx,dz=m; z=z*(1+dz*u); cx=cx+dx*u
    w=min(1920,1080*W/H)/z; h=w*H/W
    if h>1080: h=1080; w=h*W/H
    x=min(max(cx*1920-w/2,0),1920-w); y=min(max(cy*1080-h/2,0),1080-h); return (x,y,x+w,y+h)
seq=[]
for q in Q['inquadrature']:
    if modo not in q: continue
    a,b=q['tempo']; N=round((b-a)*30); L=[]
    for i,f in enumerate(leggi(a,b)): L.append(np.asarray(Image.fromarray(f).resize((W,H),Image.LANCZOS,box=taglio(q,modo,i/max(1,N-1),a+i/30))))
    seq.append(L); print(q['nome'],len(L))
# ciclo: ogni inquadratura cede il posto alla seguente in X fotogrammi, e l'ultima alla prima
out=[]; n=len(seq)
for i,L in enumerate(seq):
    P=seq[(i-1)%n]
    for k in range(len(L)-X):
        if k<X: t=(k+1)/(X+1); t=t*t*(3-2*t); a=P[len(P)-X+k].astype(np.float32); b=L[k].astype(np.float32); out.append(np.clip(np.sqrt(a*a*(1-t)+b*b*t)+.5,0,255).astype(np.uint8))
        else: out.append(L[k])
# il ciclo comincia a immagine piena, non dentro una dissolvenza
out=out[X:]+out[:X]
c=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-profile:v','high','-preset','veryslow','-crf',crf,'-tune','film','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-map_metadata','-1','-movflags','+faststart','-an',uscita]
p=subprocess.Popen(c,stdin=subprocess.PIPE)
for f in out: p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); print(uscita,len(out),'fotogrammi',round(len(out)/30,2),'s')
