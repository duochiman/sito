# Un solo filmato di fumo, in ciclo: colore, spessore ottico e «trama» (quanto ogni filo resiste quando il fumo si assottiglia).
# La dissolvenza la fa la pagina, mentre il filmato continua: il fumo si apre muovendosi sempre allo stesso modo, da qualunque punto del ciclo.
# orizzontale: colore 1280x720, sotto le due mappe 640x360; verticale: colore 608x1080, a destra le due mappe 304x540
import numpy as np,cv2,sys,json,os
from concurrent.futures import ProcessPoolExecutor
import monta3 as M
TMAX=6.0; E0,E1=-3.5,2.5; D1,D2=2.0,1.4; S=.0389   # raggio della trama, in altezze dell'orizzontale
def foto(a):
    q,i=a; d=M.leggi(q,i)
    if i<M.X: u=i/M.X; u=u*u*(3-2*u); d=M.leggi(q,M.C+i)*(1-u)+d*u
    o,k=M.svil(d,M.vampa(i),i); h,w=o.shape[:2]; W,H=w//2,h//2
    c=cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA); k=cv2.resize(k[...,0],(W,H),interpolation=cv2.INTER_AREA)
    tau=-np.log(np.maximum(1-k,1e-4)); L=c.max(2); s=S*360*(1 if not q else 304/360*1.0)
    e=D1*np.log((L+.02)/(cv2.GaussianBlur(L,(0,0),s)+.02))+D2*np.log((tau+.05)/(cv2.GaussianBlur(tau,(0,0),s)+.05))
    m1=np.sqrt(np.minimum(tau,TMAX)/TMAX); m2=np.clip((e-E0)/(E1-E0),0,1)
    m=(np.vstack if q else np.hstack)([m1,m2]); m=np.repeat(m[...,None],3,2)
    return ((np.hstack if q else np.vstack)([o,m])*255+.5).astype(np.uint8).tobytes()
if __name__=='__main__':
    crf=int(sys.argv[1]) if len(sys.argv)>1 else 24; M.GUAD.update({int(k):v for k,v in json.load(open('guadagni.json')).items()})
    with ProcessPoolExecutor(2) as ex:
        list(ex.map(abs,range(8)))
        for q,(w,h) in {'-v':(912,1080),'':(1280,1080)}.items():
            p=M.ff(f'pronti/fumo{q}.mp4',w,h,crf); [p.stdin.write(b) for b in ex.map(foto,[('-v' if q else '',i) for i in range(M.C)],chunksize=4)]; p.stdin.close(); p.wait(); print(q or 'orizzontale',os.path.getsize(f'pronti/fumo{q}.mp4')//1024,'KB',flush=True)
