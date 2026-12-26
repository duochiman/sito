# dettaglio della cassaforte senza la porta aperta: la porta la disegna il 3D
import cv2, numpy as np, json
from porta_geo import W,pr   # coordinate nel dettaglio
im=cv2.imread('cassaforte_grande.jpg'); H,Wd=im.shape[:2]
L=json.load(open('camera.json'))['L']; q=json.load(open('camera.json')); b=json.load(open('blocco.json'))
def pol(P): return cv2.convexHull(np.array(P,np.float32).reshape(-1,1,2)).astype(np.int32)
m=np.zeros((H,Wd),np.uint8)
yt,yb=q['yt'],q['yb']
lastra=[W(a,n,y) for a in (0,L) for n in (-.02,.27) for y in (yb,yt)]
blocco=[W(a,n,y) for a in (b['a0'],b['a1']+1.05) for n in (.2,b['n1']) for y in (b['y0'],b['y1'])]
dadi=[W(a,n,y) for a in (8.2,18.4) for n in (b['n1'],b['n1']+1.05) for y in (-2.9,5.3)]
for P in (lastra,blocco): cv2.fillPoly(m,[pol(pr(np.array(P)))],255)
for a,y in ((9.0,4.85),(17.55,4.25),(17.5,-2.3),(13,4.6)): 
    for n in np.linspace(2.8,3.75,6):
        c=pr(W(a,n,y))[0]; cv2.circle(m,(int(c[0]),int(c[1])),27,255,-1)
cv2.line(m,(1300,1300),(1390,1302),255,34)   # gambo della chiave
m=cv2.dilate(m,np.ones((15,15),np.uint8)); cv2.imwrite('/tmp/sez/maschera.png',m)
g=lambda a,k:cv2.GaussianBlur(a,(0,0),k)
yy,xx=np.mgrid[0:H,0:Wd].astype(np.float32); f=im.astype(np.float32); libero=(m==0).astype(np.float32)
rng=np.random.default_rng(3); grana=g(rng.normal(0,1,(H,Wd)).astype(np.float32),.8)[:,:,None]
def media(w,k): return g(f*w[:,:,None],k)/np.maximum(g(w,k),1e-4)[:,:,None]
bordo=1394+(xx-451)*(1408-1394)/(1459-451)          # dove la cassaforte tocca la tovaglia
soglia=1307+(xx-540)*(1328-1307)/(1361-540)         # orlo basso dell'apertura
# 1. tovaglia
sotto=(yy>bordo+3); w=libero*sotto; luce=media(w,34)*.35+media(w,80)*.65
def sposta(a,dx,dy): return cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(Wd,H),borderMode=cv2.BORDER_REFLECT)
tr=sposta(f/np.maximum(luce,4),236,0); cloth=luce*np.clip(tr,.55,1.5)
# 2. barra bassa del telaio, copiata da sinistra lungo la stessa linea
barra=sposta(f,420,420*.0256)
# 3. interno: parete nera, pavimento grigio che sfuma a destra
striscia=g(np.repeat(np.median(f[:,880:1010],axis=1)[:,None,:],Wd,axis=1).astype(np.float32),5)
dentro=striscia*np.clip(1.15-(xx-1000)/420,.12,1)[:,:,None]+grana*3.0
nero=np.float32([9,9,10])+grana*2.6
r=np.where((yy>soglia)[:,:,None],barra,np.where((xx<1352)[:,:,None],dentro,nero)); r=np.where(sotto[:,:,None],cloth,r)
k=g(m.astype(np.float32)/255,2.2)[:,:,None]; out=f*(1-k)+r*k
cv2.imwrite('pulita.png',np.clip(out,0,255).astype(np.uint8))
a=np.clip(out[620:1800,350:1650],0,255).astype(np.uint8); cv2.imwrite('/tmp/sez/pulita.jpg',cv2.resize(np.hstack([a,cv2.convertScaleAbs(a,alpha=2.4)]),None,fx=.62,fy=.62,interpolation=cv2.INTER_AREA),[1,90])
