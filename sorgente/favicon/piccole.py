# le misure piccole si disegnano una per una: oro chiaro senza riflessi, logo piu' spesso, e la posizione che cade meglio sui pixel
from componi import *; import itertools
MO=np.array(Image.open('mono.png').convert('RGBA'))[...,3].astype(np.float32)/255
def fondo(n,ss=16): # disco chiaro con il labbro: calcolato fitto e poi ridotto
    N=n*ss; y,x=np.mgrid[0:N,0:N]; u=(x+.5)/N*2-1; v=(y+.5)/N*2-1; r=np.hypot(u,v); lab=1-1.15/n*2; a=np.clip((1-r)*N/2,0,1)
    k=np.clip(.5+.5*(-u*.35-v*.75),0,1)[...,None]; o=L([222,162,70])*(1-k)+L([255,221,134])*k
    sole=np.exp(-((np.angle(np.exp(1j*2*(np.arctan2(-v,u)-np.deg2rad(48))))/2)/.24)**2)*np.clip(r/.35,0,1); o=o*(1+.10*sole[...,None])
    t=np.clip((r-lab)*N/4,0,1)[...,None]; b=(L([178,116,40])*(1-k)+L([238,190,98])*k); o=o*(1-t)+b*t; return np.clip(o,0,1),a
def segno(n,w,sp,dx,dy,ss=16): # copertura del logo sui pixel
    N=n*ss; W=w*N; H=W*MO.shape[0]/MO.shape[1]; A=np.float32([[W/MO.shape[1],0,(N-W)/2+dx*ss],[0,H/MO.shape[0],(N-H)/2+dy*ss]]); m=cv2.warpAffine(MO,A,(N,N),flags=cv2.INTER_AREA if W<MO.shape[1] else cv2.INTER_LINEAR)
    if sp>0: r=sp*ss; k=int(np.ceil(r))*2+1; yy,xx=np.mgrid[-(k//2):k//2+1,-(k//2):k//2+1]; m=cv2.dilate(m,(np.hypot(yy,xx)<=r).astype(np.uint8))
    return m
def disegna(n,w,sp,dx,dy,ss=16):
    o,a=fondo(n,ss); m=segno(n,w,sp,dx,dy,ss)[...,None]; o=o*(1-m)+L([20,10,6])*m; p=cv2.resize((o*a[...,None]).astype(np.float32),(n,n),interpolation=cv2.INTER_AREA); al=cv2.resize(a.astype(np.float32),(n,n),interpolation=cv2.INTER_AREA); return Image.fromarray((np.dstack([np.clip(p/np.maximum(al,1e-3)[...,None],0,1)**(1/2.2),al])*255+.5).astype(np.uint8))
def cerca(n,W,SP): # vince la posizione in cui i pixel del logo sono piu' netti, o pieni o vuoti
    best=None
    for w,sp in itertools.product(W,SP):
        for dx,dy in itertools.product(np.arange(-.5,.51,.125),repeat=2):
            c=cv2.resize(segno(n,w,sp,dx,dy,8),(n,n),interpolation=cv2.INTER_AREA); q=(c*c).sum()/c.sum()-.35*abs(c.sum()/n/n-.27)
            if best is None or q>best[0]: best=(q,w,sp,dx,dy)
    return best
if __name__=='__main__':
    T={}
    for n,W,SP in ((16,(.84,.87,.90),(.10,.18,.26)),(20,(.84,.87),(.12,.22,.32)),(24,(.83,.86),(.12,.22,.32)),(32,(.82,.85),(.1,.2,.3)),(48,(.81,.83),(.1,.2,.3))): b=cerca(n,W,SP); T[n]=b[1:]; print(n,np.round(b,3))
    import json; json.dump(T,open('piccole.json','w'))
    g=Image.new('RGB',(5*330,2*330+90),(120,120,120))
    for i,(n,p) in enumerate(T.items()):
        q=disegna(n,*p)
        for j,bg in enumerate(((255,255,255),(32,33,36))): t=Image.new('RGB',(n,n),bg); t.paste(q,(0,0),q); g.paste(t.resize((320,320),Image.NEAREST),(i*330+5,j*330+5)); g.paste(t,(i*330+10+j*80,670))
    g.save('/tmp/piccole.png')
