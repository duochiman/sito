import sys; from base import *; from sim import camera,proi
from scipy.ndimage import maximum_filter,minimum_filter
def campiona(t,x,y,cub=False): return cv2.remap(t.astype(np.float32),(x-.5).astype(np.float32),(y-.5).astype(np.float32),cv2.INTER_CUBIC if cub else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
class Vista:
    def __init__(s,S,k,M,l,D):   # dal fotogramma k alla macchina (M,l)
        W,H=S.W,S.H; s.W,s.H,s.D=W,H,D; a,b=S.P[k][0,0],S.P[k][1,1]; a2,b2=proi(l,W,H); R=np.linalg.inv(M)@S.M[k]
        # pixel del fotogramma -> raggio (x,y,-1) con z=1 ; X=raggio/w
        Ki=np.array([[2/(a*W),0,-1/a],[0,-2/(b*H),1/b],[0,0,-1]]); K=np.array([[a2*W/2,0,-W/2],[0,-b2*H/2,-H/2],[0,0,-1]])
        s.A=K@R[:3,:3]@Ki; s.b=K@R[:3,3]; s.Ai=np.linalg.inv(s.A)
    def va(s,x,y,w):   # dove finisce il pixel (x,y) del fotogramma che ha inverso di profondita' w; e il suo nuovo inverso
        A,b=s.A,s.b; u=A[0,0]*x+A[0,1]*y+A[0,2]+b[0]*w; v=A[1,0]*x+A[1,1]*y+A[1,2]+b[1]*w; q=A[2,0]*x+A[2,1]*y+A[2,2]+b[2]*w; return u/q,v/q,w/q
    def punto(s,X,Y,w2):  # per il pixel (X,Y) della vista nuova con inverso w2: dove cade nel fotogramma e che inverso avrebbe li'
        # q*(X,Y,1)=A p + b w ; w2=w/q  -> A p = q((X,Y,1)-b w2)
        a,b=s.Ai,s.b; e0,e1,e2=X-b[0]*w2,Y-b[1]*w2,1-b[2]*w2; u=a[0,0]*e0+a[0,1]*e1+a[0,2]*e2; v=a[1,0]*e0+a[1,1]*e1+a[1,2]*e2; q=a[2,0]*e0+a[2,1]*e1+a[2,2]*e2; return u/q,v/q,w2/q
def fisso(V,X,Y,giri=4):
    x,y=X.copy(),Y.copy()
    for _ in range(giri):
        w=campiona(V.D,x,y); u,v,w2=V.va(x,y,w); x=x+(X-u); y=y+(Y-v)
    w=campiona(V.D,x,y); u,v,w2=V.va(x,y,w); return x,y,w2,np.hypot(u-X,v-Y)
def marcia(V,X,Y,wmin,wmax,n=14,raff=4):
    # dal vicino al lontano lungo la retta: il primo punto in cui la superficie del fotogramma e' davanti al raggio
    lo=np.full(X.shape,wmax); hi=np.full(X.shape,wmin); preso=np.zeros(X.shape,bool); prec=np.full(X.shape,wmax)
    for i in range(1,n+1):
        w2=wmax+(wmin-wmax)*i/n; x,y,wk=V.punto(X,Y,w2); d=campiona(V.D,x,y); c=(d>=wk)&~preso; lo=np.where(c,prec,lo); hi=np.where(c,w2,hi); preso|=c; prec=np.where(preso,prec,w2)
    for _ in range(raff):
        m=(lo+hi)/2; x,y,wk=V.punto(X,Y,m); d=campiona(V.D,x,y); c=d>=wk; hi=np.where(c,m,hi); lo=np.where(c,lo,m)
    x,y,wk=V.punto(X,Y,hi); d=campiona(V.D,x,y); return x,y,hi,np.abs(d-wk)/np.maximum(d,1e-6)
def psnr(a,b,m=None):
    e=((a-b)**2).mean(-1); return 10*np.log10(65025/(e.mean() if m is None else e[m].mean()))
