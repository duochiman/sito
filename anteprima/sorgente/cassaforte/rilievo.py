import sys; sys.path.insert(0,'/home/claude/luci')
import cv2, numpy as np, math
import modelli as MO
from scena import Scena, G
from viso import Viso, punti
im0=cv2.imread('fronte_3024.jpg'); s=1400/im0.shape[1]; im=cv2.resize(im0,(1400,round(im0.shape[0]*s)),interpolation=cv2.INTER_AREA); H,W=im.shape[:2]
u2=MO.sagoma(im); se=MO.sagoma_vicina(im); p=np.clip(np.maximum(u2,0),0,1)
g0=np.where(p>.5,cv2.GC_PR_FGD,cv2.GC_PR_BGD).astype(np.uint8)
g0[cv2.erode((u2>.9).astype(np.uint8),np.ones((11,11)))>0]=cv2.GC_FGD; g0[cv2.dilate((np.maximum(u2,se)>.08).astype(np.uint8),np.ones((25,25)))==0]=cv2.GC_BGD
cv2.grabCut(im,g0,None,np.zeros((1,65)),np.zeros((1,65)),5,cv2.GC_INIT_WITH_MASK)
m=((g0==1)|(g0==3)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3))); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9)))
S=Scena(im,pers=p,fondo=.25,gonfia=.10)
d=MO.profondita(im); d=G(MO.raffina(im,d,30,2e-3),4)
rel=S.rilievo/max(S.rilievo.max(),1e-6)
z=(.10+.6*np.clip(d,0,1)+.16*rel*G(u2,3)).astype(np.float32)
n=S.normali(z*.34+(G(S.lum,1.0)-G(S.lum,W/90))*.007)
f=cv2.FaceDetectorYN.create(MO.QUI+'/modelli/face_detection_yunet_2023mar.onnx','',(W,H),.5); _,ff=f.detect(im); print('visi',0 if ff is None else len(ff))
for q in (ff if ff is not None else []):
    x,y,ww,hh=q[:4]; og=q[4:8]; a=math.degrees(math.atan2(og[3]-og[1],og[2]-og[0])); a=a if abs(a)<60 else a-180*np.sign(a); box=(x+ww/2,y+hh/2,1.5*max(ww,hh)); print('viso',[round(float(v)) for v in q[:4]],round(float(q[14]),2))
    try:
        for _ in range(3):
            pp,sc=punti(im,box,a); lo,hi=pp[:,:2].min(0),pp[:,:2].max(0); box=(float(lo[0]+hi[0])/2,float(lo[1]+hi[1])/2,1.5*float(max(hi-lo))); v=pp[263,:2]-pp[33,:2]; a=math.degrees(math.atan2(v[1],v[0]))
        V=Viso(im,box,a); k=V.peso[:,:,None]*(.55 if sc>10 else 0); n=n*(1-k)+V.n*k; print('  ok',round(float(sc),1),round(float(V.az)))
    except Exception as e: print('  no',e)
n/=np.linalg.norm(n,axis=2,keepdims=True)
dentro=np.clip((G(cv2.dilate(m,np.ones((3,3))).astype(np.float32),1.6)),0,1)[:,:,None]
# sotto: tavolo e cassaforte restano com'è la profondita'; sopra: fuori dalle persone il fondo e' piatto
yy=np.mgrid[0:H,0:W][0][:,:,None]/H; tieni=np.maximum(dentro,np.clip((yy-.60)/.05,0,1)); n=n*tieni+np.array([0,0,1],np.float32)*(1-tieni); n/=np.linalg.norm(n,axis=2,keepdims=True)
o=np.clip(np.dstack([z*tieni[:,:,0]+.05*(1-tieni[:,:,0]),n[:,:,1]*.5+.5,n[:,:,0]*.5+.5])*255,0,255).astype(np.uint8)
cv2.imwrite('rilievo_grande.png',o); np.save('persone.npy',(dentro[:,:,0]*255).astype(np.uint8))
r=cv2.resize(o,(720,round(720*H/W)),interpolation=cv2.INTER_AREA); cv2.imwrite('rilievo.webp',r,[cv2.IMWRITE_WEBP_QUALITY,88]); print(r.shape)
# prova: luce dorata dalla cassaforte
nn=(o[:,:,::-1].astype(np.float32)/127.5-1); nn[:,:,2]=np.sqrt(np.clip(1-nn[:,:,0]**2-nn[:,:,1]**2,0,1)); yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
c=(.452*W,.80*H); L=np.dstack([(c[0]-xx)/W,-(c[1]-yy)/W,np.full_like(xx,.30)]); dist=np.linalg.norm(L,axis=2,keepdims=True); L/=dist
seg=1.0; nl=np.clip(((nn*np.array([1,seg,1])*L).sum(2,keepdims=True)+.3)/1.3,0,None)
lin=(im.astype(np.float32)/255)**2.2; luce=nl*np.float32([.42,.72,1.15])*1.7/(1+(dist/.42)**2)*1.6
out=(np.clip(lin*luce*1.9,0,1)**(1/2.2)*255).astype(np.uint8)
cv2.imwrite('/tmp/sez/ril.jpg',np.vstack([np.hstack([im,o]),np.hstack([out,cv2.cvtColor((dentro[:,:,0]*255).astype(np.uint8),8)])])[::2,::2],[1,88])
