import numpy as np,cv2
from PIL import Image
S=1024; L=lambda c:(np.asarray(c,float)/255)**2.2
def tono(p='disco.png',esp=2.0): # luce morbida: i chiari vanno verso il crema invece di bruciarsi nel giallo
    a=cv2.imread(p,cv2.IMREAD_UNCHANGED).astype(np.float32)/65535; rgb=a[...,2::-1]; al=a[...,3]; f=np.maximum(rgb,0)**2.2/np.maximum(al,1e-3)[...,None]*esp; y=(f*[.2126,.7152,.0722]).sum(-1,keepdims=True); k=y/(1+y*.55)*1.12; f=f*k/np.maximum(y,1e-4); ec=np.clip((f.max(-1,keepdims=True)-.92)/.9,0,1); f=f*(1-ec*.55)+k*np.array([1.05,.98,.80])*ec*.55; q=np.clip(f,0,1)**(1/2.2); y=(q*[.3,.59,.11]).sum(-1,keepdims=True); q=np.clip(y+(q-y)*.93,0,1)*np.array([.985,1.012,1.03]); y=(q*[.3,.59,.11]).sum(-1,keepdims=True); t=np.clip((y-.74)/.20,0,1); t=t*t*(3-2*t)*.8; q=q*(1-t)+t*np.array([1.,.93,.735]); return np.clip(q,0,1),al   # i riflessi verso il crema, e tutto un passo verso lo champagne del sito
def maschera(w,spess=0.): # il monogramma centrato, largo w (frazione), ingrossato di spess (frazione)
    a=np.array(Image.open('mono.png').convert('RGBA'))[...,3]; W=int(S*w); H=int(W*a.shape[0]/a.shape[1]); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA if W<a.shape[1] else cv2.INTER_CUBIC); m=np.zeros((S,S),np.uint8); y,x=(S-H)//2,(S-W)//2; m[y:y+H,x:x+W]=a
    if spess>0: r=S*spess; k=int(np.ceil(r))*2+1; yy,xx=np.mgrid[-(k//2):k//2+1,-(k//2):k//2+1]; m=cv2.dilate(m,(np.hypot(yy,xx)<=r).astype(np.uint8))
    return cv2.GaussianBlur(m,(0,0),.8).astype(np.float32)/255
def medaglia(w=.80,spess=.0,rilievo=True,dx=0,dy=0,ink=(22,12,7)):
    g,al=tono(); m=maschera(w,spess); m=np.roll(np.roll(m,int(dx*S),1),int(dy*S),0); o=g.copy()
    if rilievo: # incavo: ombra dentro in alto, filo di luce fuori in basso
        lu=np.clip(np.roll(np.roll(m,4,0),3,1)-m,0,1); lu=cv2.GaussianBlur(lu,(0,0),1.6); o=o+(1-o)*lu[...,None]*.75; om=np.clip(np.roll(np.roll(m,-4,0),-3,1)-m,0,1); om=cv2.GaussianBlur(om,(0,0),2.2); o=o*(1-om[...,None]*.45)
    y=np.linspace(0,1,S)[:,None]; sm=np.stack([(ink[i]+(34-i*8)*y)/255 for i in range(3)],-1)*np.ones((S,S,1)); 
    if rilievo: inn=np.clip(m-np.roll(np.roll(m,5,0),4,1),0,1); sm=sm*(1-cv2.GaussianBlur(inn,(0,0),2.)[...,None]*.8)
    o=o*(1-m[...,None])+sm*m[...,None]; return Image.fromarray((np.dstack([np.clip(o,0,1),al])*255+.5).astype(np.uint8))
if __name__=='__main__':
    A=medaglia(.80); B=medaglia(.83,.010); C=medaglia(.86,.020,False); g=Image.new('RGB',(3*700+40,700),(70,70,72))
    for i,q in enumerate((A,B,C)): q=q.resize((690,690),Image.LANCZOS); g.paste(q,(10+i*710,5),q)
    g.save('/tmp/med.png')
