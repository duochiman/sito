# sviluppo: tre luci separate (chiaro, brace, cielo) -> colore, curva da pellicola, alone
import numpy as np,cv2,sys
CHIARO=np.array([1.0,.93,.835],np.float32); CIELO=np.array([.72,.88,1.10],np.float32)
def leggi(p,w,h): return np.fromfile(p,np.float32).reshape(h,w,4)
def curva(d,k1=1.0,k2=1.0,k3=1.0,esp=1.0,alone=.32,contr=.62,sat=1.0,nero=.012):
    h,w=d.shape[:2]; a,b,c,k=[d[...,i:i+1] for i in range(4)]; a=a*k1*esp; b=b*k2*esp; c=c*k3*esp
    m=np.minimum(1,b*1.5); C=a*CHIARO+c*CIELO+np.concatenate([b,b*(.235+.20*m),b*(.028+.085*m)],2)
    q=cv2.resize(C,(w//4,h//4),interpolation=cv2.INTER_AREA); al=np.maximum(q-.22,0); s=w/1280*max(1,h/w*.75); g=cv2.GaussianBlur(al,(0,0),4.5*s)*.45+cv2.GaussianBlur(al,(0,0),20*s)*.55; C=C+alone*cv2.resize(g,(w,h),interpolation=cv2.INTER_LINEAR)
    m=C.max(2,keepdims=True)+1e-6; t=1-np.exp(-m*1.55); r=np.clip(C/m,1e-4,1)**(1/(1+.38*np.clip(m-.55,0,3))); o=np.clip(r*t*1.05,0,1)
    o=np.where(o<=.0031308,o*12.92,1.055*np.maximum(o,1e-6)**(1/2.4)-.055); o=np.clip(o,0,1); s_=o*o*(3-2*o); o=o*(1-contr)+s_*contr; o=np.clip((o-nero)/(1-nero),0,1)
    if sat!=1: y=(o*np.array([.2126,.7152,.0722],np.float32)).sum(2,keepdims=True); o=np.clip(y+(o-y)*sat,0,1)
    return o,np.clip(k,0,1)
if __name__=='__main__':
    w,h,col=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); kw=eval('dict('+sys.argv[4]+')'); out=sys.argv[5]; im=[]
    for f in sys.argv[6:]:
        o,k=curva(leggi(f,w,h),**kw); o=o+np.array([9,8,7],np.float32)/255*(1-k); im.append((np.clip(o,0,1)*255+.5).astype(np.uint8))
    while len(im)%col: im.append(np.zeros_like(im[0]))
    cv2.imwrite(out,np.vstack([np.hstack(im[i:i+col]) for i in range(0,len(im),col)])[...,::-1])
