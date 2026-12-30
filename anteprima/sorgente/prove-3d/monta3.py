# sviluppo e montaggio: ciclo della nube e dissolvenza, in orizzontale (trasparenza sotto) e in verticale (trasparenza a destra)
import numpy as np,cv2,subprocess,sys,glob,os,json
from concurrent.futures import ProcessPoolExecutor
from svil4 import curva
C=180; X=36                      # ciclo di 7,5 secondi, con 1,5 secondi di passaggio fra la fine e l'inizio
FORME={'':(1280,720,''),'-v':(608,1080,'v')}
rg=np.random.default_rng(3); GR=cv2.GaussianBlur(rg.normal(0,1,(1080+64,1280+64)).astype(np.float32),(0,0),.7)[...,None]*.013
def crudo(q,i): w,h,p=FORME[q]; return np.fromfile(f'fin/{p}{i:04d}.f32',np.float32).reshape(h,w,4)
# a ogni ripresa del calcolo la luce diffusa riparte da zero per qualche fotogramma: qui si riporta al livello dei vicini
SALTI=[(None,14),(95,112),(135,154)]; GUAD={}
if os.path.exists('guadagni.json'): GUAD={int(k):v for k,v in json.load(open('guadagni.json')).items()}
def misura():
    m=lambda i:crudo('',i)[...,:2].mean((0,1)); g={}
    for a,b in SALTI:
        B=m(b); A=m(a) if a is not None else B*2-m(2*b)
        for i in range((a if a is not None else -1)+1,b):
            u=(i-(a if a is not None else 0))/(b-(a or 0)); g[i]=[float(x) for x in (A*(1-u)+B*u)/m(i)]
    json.dump(g,open('guadagni.json','w')); return g
def leggi(q,i):
    d=crudo(q,i); g=GUAD.get(i)
    if g: d[...,0]*=g[0]; d[...,1]*=g[1]
    return d
def vampa(t): return 1+.085*np.sin(2*np.pi*3*t/C)+.05*np.sin(2*np.pi*7*t/C+1.1)
def svil(d,b,i):
    o,k=curva(d,k1=1.1,k2=1.15*b,contr=.78); h,w=o.shape[:2]; dx,dy=(i*37)%64,(i*53)%64
    return np.clip(o+GR[dy:dy+h,dx:dx+w]*(.3+.7*k)*np.sqrt(np.clip(o,.015,1)),0,1),k
def ciclo(a):
    q,i=a; d=leggi(q,i)
    if i<X: u=i/X; u=u*u*(3-2*u); d=leggi(q,C+i)*(1-u)+d*u
    return (svil(d,vampa(i),i)[0]*255+.5).astype(np.uint8).tobytes()
def apre(a):
    q,i=a; o,k=svil(leggi(q,216+i),1+(vampa(36)-1)*max(0,1-i/20),i); o=o*(k>.002); c=(o*255+.5).astype(np.uint8); t=(np.repeat(k,3,2)*255+.5).astype(np.uint8)
    return (np.hstack if q else np.vstack)([c,t]).tobytes()
def ff(nome,w,h,crf): return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf',str(crf),'-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-an',nome],stdin=subprocess.PIPE)
if __name__=='__main__':
    os.makedirs('pronti',exist_ok=True); crf=int(sys.argv[1]) if len(sys.argv)>1 else 25; n=216+96; g=misura(); GUAD.update(g); print('correzioni della brace',round(min(v[1] for v in g.values()),3),round(max(v[1] for v in g.values()),3))
    with ProcessPoolExecutor(2) as ex:
        list(ex.map(abs,range(8)))   # i processi nascono prima di ffmpeg: se no tengono aperto il suo ingresso e il montaggio non finisce mai
        for q,(w,h,_) in FORME.items():
            p=ff(f'pronti/ciclo{q}.mp4',w,h,crf); [p.stdin.write(b) for b in ex.map(ciclo,[(q,i) for i in range(C)],chunksize=4)]; p.stdin.close(); p.wait()
            p=ff(f'pronti/apre{q}.mp4',w*2 if q else w,h if q else h*2,crf-1); [p.stdin.write(b) for b in ex.map(apre,[(q,i) for i in range(n-216)],chunksize=4)]; p.stdin.close(); p.wait()
