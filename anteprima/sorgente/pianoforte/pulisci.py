# dove l'immagine e' molto fuori fuoco non puo' esserci disegno fine: quello che c'e' e' uno scarto del filtro del rumore, e cambia da un fotogramma all'altro. Si toglie sfumando in proporzione alla sfocatura
from prof import *
def pulito(S,k,v=False,forza=.24):
    C=S.colore(k).copy(); C[:,:3]=C[:,3:4]; C[:,-3:]=C[:,-4:-3]; C[:3]=C[3:4]; C[-3:]=C[-4:-3]
    w,_,_=profonda(S,k,v); W,H=S.W,S.H; r=cv2.resize(raggio(w,k/75,W,H,v).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR); r=minimum_filter(r,11); s=cv2.GaussianBlur(np.clip((r-4)*forza,0,8).astype(np.float32),(0,0),6)
    P=[C]+[cv2.GaussianBlur(C,(0,0),q,borderType=cv2.BORDER_REFLECT_101) for q in (1,2,4,8)]; l=np.where(s<1,s,1+np.log2(np.maximum(s,1))); i=np.clip(l.astype(int),0,3); f=(l-i)[...,None]; X=np.stack(P); y,x=np.mgrid[0:H,0:W]; return X[i,y,x]*(1-f)+X[i+1,y,x]*f
if __name__=='__main__':
    s=oriz(); L=[]
    for k in (16,20,28): a,b=s.colore(k),pulito(s,k); L.append(np.hstack([a[:,:760],b[:,:760]]))
    cv2.imwrite('/tmp/puliti.png',np.vstack(L).astype(np.uint8))
