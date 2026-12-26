# immagini dell'apertura: foto intera, dettaglio senza porta con la maschera del fondo interno, monogramma per la porta
import cv2, numpy as np, json, pathlib
from PIL import Image
from porta_geo import W,pr
D=pathlib.Path('/home/claude/sito-github/img'); q=json.load(open('camera.json')); O=np.array([1814,2012.])
c=cv2.imread('pulita.png'); H,Wd=c.shape[:2]
x0,y0,x1,y1=330,440,1650,1840
# il fondo che si illumina: apertura meno violino, archetto, flauto, spartito
ap=np.zeros((H,Wd),np.uint8); cv2.fillPoly(ap,[np.array([(531,776),(1361,782),(1358,1325),(543,1305)],np.int32)],255)
mx=c.max(2); g=cv2.GaussianBlur(mx,(0,0),1.2); og=((g>27)&(ap>0)).astype(np.uint8)
og=cv2.morphologyEx(og,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))
# manico e riccio del violino, archetto, gambo del flauto: linee
for a,b,s in (((888,1078),(950,1000),15),((946,1002),(958,988),24),((722,1030),(760,1120),16),((1041,915),(1075,1230),16)): cv2.line(og,a,b,1,s)
og[(np.mgrid[0:H,0:Wd][0]>1112)]=1           # il pavimento resta com'è
fondo=((ap>0)&(og==0)).astype(np.uint8); k,lab,st,_=cv2.connectedComponentsWithStats(fondo)
for i in range(1,k):
    if st[i,4]<900: fondo[lab==i]=0
fondo=cv2.GaussianBlur(fondo.astype(np.float32),(0,0),2.2); lat=np.clip((np.mgrid[0:H,0:Wd][1]-548)/26,0,1); fondo*=lat
t=np.dstack([c[:,:,::-1],np.clip(255*(1-fondo*.0),0,255).astype(np.uint8)])[y0:y1,x0:x1]
rgb=Image.fromarray(t[:,:,:3]); mk=Image.fromarray((fondo[y0:y1,x0:x1]*255).astype(np.uint8))
w=1000; h=round(w*(y1-y0)/(x1-x0)); rgb=rgb.resize((w,h),Image.LANCZOS); mk=mk.resize((w//2,h//2),Image.LANCZOS)
rgb.save(D/'cassa.webp',quality=84,method=6); pm=np.zeros((H,Wd),np.uint8); pol=lambda P: cv2.convexHull(np.array(pr(np.array(P)),np.float32).reshape(-1,1,2)).astype(np.int32); bl=json.load(open('blocco.json'))
cv2.fillPoly(pm,[pol([W(a,n,y) for a in (0,q['L']) for n in (0,.25) for y in (q['yb'],q['yt'])])],255); cv2.fillPoly(pm,[pol([W(a,n,y) for a in (bl['a0'],bl['a1']) for n in (.2,bl['n1']) for y in (bl['y0'],bl['y1'])])],255)
for x_,y_,r_ in ((1187,992,19),(1139,1178,21),(1137,1489,20)): cv2.circle(pm,(x_,y_),r_,255,-1)
pm[:,1362:]=0
o0=cv2.imread('cassaforte_grande.jpg'); gb=np.full((H,Wd),cv2.GC_BGD,np.uint8); gb[960:1700,1375:1800]=cv2.GC_PR_BGD
hsv=cv2.cvtColor(o0,cv2.COLOR_BGR2HSV); pelle=((o0[:,:,2]>70)&(o0[:,:,2].astype(int)-o0[:,:,0]>38)&(hsv[:,:,1]>70)&(hsv[:,:,0]<18)); sotto=gb==cv2.GC_PR_BGD; gb[pelle&sotto]=cv2.GC_PR_FGD
cv2.grabCut(o0,gb,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); mano=((gb==1)|(gb==3)).astype(np.uint8)*255; mano=cv2.morphologyEx(mano,cv2.MORPH_CLOSE,np.ones((15,15))); mano=cv2.morphologyEx(mano,cv2.MORPH_OPEN,np.ones((9,9)))
blu=np.maximum(pm,mano); cv2.imwrite('/tmp/sez/blu.png',blu[y0:y1,x0:x1]); blu=Image.fromarray(cv2.GaussianBlur(blu,(0,0),2.0)[y0:y1,x0:x1]).resize((w//2,h//2),Image.LANCZOS)
ap2=Image.fromarray(cv2.GaussianBlur(ap,(0,0),2.0)[y0:y1,x0:x1]).resize((w//2,h//2),Image.LANCZOS); Image.merge('RGB',(mk,ap2,blu)).save(D/'cassa-luce.webp',lossless=True,method=6)
print('uv dettaglio',[round(v,5) for v in ((x0+O[0])/6048,(y0+O[1])/4024,(x1+O[0])/6048,(y1+O[1])/4024)],(w,h))
f=Image.open('fronte_3024.jpg').convert('RGB'); f.resize((2100,1397),Image.LANCZOS).save(D/'disco-g.webp',quality=80,method=6); f.resize((1300,865),Image.LANCZOS).save(D/'disco.webp',quality=80,method=6)
import shutil; shutil.copy('rilievo.webp',D/'rilievo-disco.webp')
v=np.asarray(rgb).astype(np.float32); m2=np.asarray(mk.resize((w,h))).astype(np.float32)[:,:,None]/255
lin=(v/255)**2.2; lin=lin+m2*np.float32([1.0,.62,.22])*.5; o=(np.clip(lin,0,1)**(1/2.2)*255).astype(np.uint8); Image.fromarray(np.hstack([o,np.repeat((m2*255).astype(np.uint8),3,2)])).resize((1500,int(1500*h/w/2))).save('/tmp/sez/int.jpg',quality=90)
for n in ('disco-g','disco','cassa','cassa-luce','rilievo-disco'): print(n,(D/f'{n}.webp').stat().st_size//1024,'KB')
