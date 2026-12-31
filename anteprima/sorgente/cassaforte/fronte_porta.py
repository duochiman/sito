# faccia davanti della porta: filetto e monogramma dorati. R = oro, G e B = pendenza del rilievo
import cv2, numpy as np, json, pathlib
from PIL import Image
q=json.load(open('camera.json')); L=q['L']; hh=q['yt']-q['yb']; k=60; W,H=round(L*k),round(hh*k); s=2
a=np.asarray(Image.open('/home/claude/regia/logo_champagne_verticale.png').convert('RGBA'))[18:553,216:1045,3]
m=np.zeros((H*s,W*s),np.float32); w=round(9.7*k*s); h=round(w*a.shape[0]/a.shape[1]); g=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
x,y=(W*s-w)//2+round(.25*k*s),(H*s-h)//2; m[y:y+h,x:x+w]=g
def tondo(inset,r,sp):
    yy,xx=np.mgrid[0:H*s,0:W*s].astype(np.float32); cx,cy=W*s/2,H*s/2; bx,by=cx-inset*k*s-r*k*s,cy-inset*k*s-r*k*s
    d=np.hypot(np.maximum(np.abs(xx-cx)-bx,0),np.maximum(np.abs(yy-cy)-by,0))+np.minimum(np.maximum(np.abs(xx-cx)-bx,np.abs(yy-cy)-by),0)-r*k*s
    return np.clip(sp*k*s/2-np.abs(d)+.5,0,1)
m=np.maximum(m,np.maximum(tondo(.62,.55,.085),tondo(.86,.42,.035)))
d=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5); z=np.clip(d/(.11*k*s),0,1); z=np.sin(z*np.pi/2); z=cv2.GaussianBlur(z,(0,0),2.2)
gx=cv2.Sobel(z,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(z,cv2.CV_32F,0,1,ksize=3)/8; f=5.2
t=np.dstack([m*255,127.5-np.clip(gx*f,-1,1)*127.5,127.5+np.clip(gy*f,-1,1)*127.5]); t=cv2.resize(t,(W,H),interpolation=cv2.INTER_AREA)
im=Image.fromarray(np.clip(cv2.resize(t,(1024,1024),interpolation=cv2.INTER_AREA),0,255).astype(np.uint8)); p=pathlib.Path('/home/claude/sito-github/img/porta.webp'); im.save(p,lossless=True,method=6); print(im.size,p.stat().st_size//1024,'KB'); im.save('/tmp/sez/porta.png')
