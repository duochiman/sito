# sviluppo e montaggio dei due filmati della nube
import numpy as np,cv2,subprocess,sys,glob
from concurrent.futures import ProcessPoolExecutor
W,H=1280,720; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VI=1-.34*np.clip((np.hypot((xx/W-.5)*1.15,(yy/H-.5)*1.0)-.30)/.42,0,1)**1.4; VI=VI[...,None]
rg=np.random.default_rng(3); GR=cv2.GaussianBlur(rg.normal(0,1,(H+64,W+64,1)).astype(np.float32),(0,0),.7)[...,None]*.0125
def leggi(i): return np.fromfile('finale/%04d.f32'%i,np.float32).reshape(H,W,4)
def grada(a,i,vign=True):
    c,k=a[...,:3],a[...,3:]; m=c.max(2,keepdims=True)+1e-6; fu=np.clip((c[...,:1]-c[...,2:]*1.9)/m,0,1)   # quanto e' fuoco
    c=c*(1+1.35*fu**1.2)*(1-.10*(1-fu)); q=cv2.resize(c,(W//4,H//4),interpolation=cv2.INTER_AREA); al=np.maximum(q-.34,0); g=cv2.GaussianBlur(al,(0,0),5)*.55+cv2.GaussianBlur(al,(0,0),20)*.45; c=c+.42*cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)
    m=c.max(2,keepdims=True)+1e-6; t=(m*(1+m/5.0))/(1+m); r=c/m; r=np.clip(r,1e-5,1)**(1/(1+.55*np.clip(m-.45,0,3))); o=np.clip(r*t*1.12,0,1); o=np.where(o<=.0031308,o*12.92,1.055*o**(1/2.4)-.055)
    o=np.clip(o,0,1); s=o*o*(3-2*o); o=o*.45+s*.55; o=o*(1-.0)-.012*(1-o); dx,dy=(i*37)%64,(i*53)%64; o=o+GR[dy:dy+H,dx:dx+W]*(.35+.65*k)*np.sqrt(np.clip(o,.02,1)); 
    if vign: o=o*VI
    return np.clip(o,0,1),np.clip(k,0,1)
def ciclo(i):
    a=leggi(i)
    if i<24: w=i/24; a=leggi(192+i)*(1-w)+a*w
    o,_=grada(a,i); return (o*255+.5).astype(np.uint8).tobytes()
def apre(i):
    o,k=grada(leggi(214+i),i); o=o*(k>.002); return np.vstack([(o*255+.5).astype(np.uint8),(np.repeat(k,3,2)*255+.5).astype(np.uint8)]).tobytes()
def ff(nome,h,crf): return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{h}','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf',str(crf),'-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-an',nome],stdin=subprocess.PIPE)
if __name__=='__main__':
    n=len(glob.glob('finale/*.f32')); print('fotogrammi',n)
    with ProcessPoolExecutor(2) as ex:
        p=ff('ciclo.mp4',H,24); [p.stdin.write(b) for b in ex.map(ciclo,range(192),chunksize=4)]; p.stdin.close(); p.wait()
        p=ff('apre.mp4',H*2,24); [p.stdin.write(b) for b in ex.map(apre,range(n-214),chunksize=4)]; p.stdin.close(); p.wait()
