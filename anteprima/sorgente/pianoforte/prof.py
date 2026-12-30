from interp import *; import ctypes,math
_c=ctypes.CDLL('/home/claude/piano30/morbida.so'); F=np.ctypeslib.ndpointer(np.float32,flags='C')
_c.morbida.argtypes=[F,F,ctypes.c_int,ctypes.c_int,F,ctypes.c_int]
def fuoco(x,vert=False):   # distanza di messa a fuoco (m), diaframma, focale (mm)
    li=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a)))); do=lambda a,b,x:(lambda t:t*t*t*(t*(t*6-15)+10))(max(0,min(1,(x-a)/(b-a)))); e=do(0,.80,x); g=do(.55,1,x); M,l=camera(x,vert); p=M[:3,3]*100; d=-M[:3,2]
    fu=np.array((-16,-15,1.6))*(1-li(.18,.60,x))+np.array((-.4,2,.3))*li(.18,.60,x) if vert else np.array((-14.0,-15.2,1.6))*(1-li(.18,.60,x))+np.array((-.6,2.0,.3))*li(.18,.60,x)
    N=(5.0-1.4*e if vert else 5.6-2.2*e)+.8*g; return max(.02,float((fu-p)@d)*.01),N,l
def raggio(w,x,W,H,vert=False):   # raggio della sfocatura in pixel
    s,N,l=fuoco(x,vert); f=l/1000; return .5*f*f/N*s/(s-f)*np.abs(1/s-w)/.036*max(W,H)
def morbida(w,r,thr=2):
    o=np.empty(w.shape,np.float32); w=np.ascontiguousarray(w,np.float32); _c.morbida(w,np.ascontiguousarray(r,np.float32),w.shape[1],w.shape[0],o,thr); return o
def fascia(S,k):
    f=f'{S.z}/{k:03d}_fascia.npy'; w=np.load(f) if os.path.exists(f) else S.inv(k).astype(np.float32); m=w>0
    return np.where(m,w,.45).astype(np.float32)
def riempi(w,ok):   # i vuoti neri fra le corde prendono la profondita' delle corde vicine: li' non c'e' niente da vedere, e tutto si muove insieme
    P=[(w*ok,ok.astype(np.float32))]
    while min(P[-1][0].shape)>4: P.append(tuple(cv2.resize(q,(max(1,(q.shape[1]+1)//2),max(1,(q.shape[0]+1)//2)),interpolation=cv2.INTER_AREA) for q in P[-1]))
    v=P[-1][0]/np.maximum(P[-1][1],1e-6)
    for q,m in P[-2::-1]:
        su=cv2.resize(v,(q.shape[1],q.shape[0]),interpolation=cv2.INTER_LINEAR); c=np.clip(m*1.0,0,1); v=np.where(m>1e-4,q/np.maximum(m,1e-6)*c+su*(1-c),su)
    return np.where(ok,w,v).astype(np.float32)
def profonda(S,k,vert=False,vuoti=True):
    f=f'{S.z}/{k:03d}_fascia.npy'; w=np.load(f) if os.path.exists(f) else S.inv(k).astype(np.float32); W,H=S.W,S.H; q=w.reshape(H//2,2,W//2,2).transpose(0,2,1,3).reshape(H//2,W//2,4); w=np.partition(q,2,-1)[...,2]
    ok=w>.62; w=riempi(w,ok) if vuoti else np.where(ok,w,.45).astype(np.float32); w=maximum_filter(w,int(os.environ.get('ALLARGA','7'))); r=raggio(w,k/75,W,H,vert)*.5; return w,r,morbida(w,r)   # il filo chiaro sul bordo delle corde deve muoversi con la corda, non con il vuoto dietro
if __name__=='__main__':
    s=oriz(); T=[]
    import time
    for k in (0,20,22,40,75):
        t=time.time(); w,r,m=profonda(s,k); print(k,'raggio px da',round(float(r.min()*2),2),'a',round(float(r.max()*2),1),'mediano',round(float(np.median(r)*2),1),round(time.time()-t,1),'s'); n=lambda a:np.clip((np.sqrt(a)-.6)/(3.2-.6)*255,0,255).astype(np.uint8); T.append(np.hstack([n(w),n(m)]))
    cv2.imwrite('/tmp/prof.png',np.vstack(T))
