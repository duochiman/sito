# Un violino vero, in centimetri: contorno e bombatura della cassa, filetti, effe con lo spessore della tavola, ponticello, corde, cordiera e tastiera.
# x verso destra di chi guarda, y verso il riccio (0 = fondo della cassa), z fuori dalla tavola.
import sys,math; sys.path.insert(0,'/home/claude/cinema'); from pianoforte import *
import numpy as np, cv2
from scipy.spatial import Delaunay
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from scipy.ndimage import map_coordinates, gaussian_filter, distance_transform_edt
from shapely.geometry import Polygon, Point, LineString, MultiPoint
from shapely.ops import unary_union
from shapely import contains_xy
QUI='/home/claude/cinema/meta/'
def bez(a,b,c,d,n=60):
    t=np.linspace(0,1,n)[:,None]; a,b,c,d=map(np.array,(a,b,c,d)); return (1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d
def catena(P):
    o=[P[0]]
    for p in P[1:]: o.append(p[1:])
    return np.vstack(o)
def ricampiona(P,passo,chiuso=True):
    P=np.asarray(P,float); 
    if chiuso: P=np.vstack([P,P[:1]])
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; n=max(8,int(round(d[-1]/passo))); s=np.linspace(0,d[-1],n,endpoint=not chiuso); return np.c_[np.interp(s,d,P[:,0]),np.interp(s,d,P[:,1])]
def contorno(): # mm, meta' destra poi specchiata
    D=catena([bez((0,0),(48,0),(104,28),(104,77)),bez((104,77),(104,98),(92.6,109),(89.8,121.5)),bez((89.8,121.5),(88.4,128),(89.8,134.5),(93.6,140.4)),np.array([(93.6,140.4),(88.7,143.9)]),
      bez((88.7,143.9),(74.5,133.2),(56.0,157),(55.4,190)),bez((55.4,190),(55.0,213),(62.0,240.0),(73.4,232.0)),np.array([(73.4,232.0),(78.3,235.9)]),bez((78.3,235.9),(74.6,241),(73.6,247),(74.6,254)),bez((74.6,254),(75.9,263),(84,274),(84,292)),bez((84,292),(84,331),(45,355),(0,355))])
    S_=D[::-1][1:-1]*np.array([-1,1]); return Polygon(np.vstack([D,S_])).buffer(-.9).buffer(1.8).buffer(-.9)
def cr(P,n=14): # curva liscia che passa per i punti (Catmull-Rom centripeta)
    P=np.array(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[P[:1]]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1],Q[i],Q[i+1],Q[i+2]; t0=0; t1=t0+np.linalg.norm(b-a)**.5; t2=t1+np.linalg.norm(c-b)**.5; t3=t2+np.linalg.norm(d-c)**.5; u=np.linspace(t1,t2,n+1)[1:,None]
        A1=(t1-u)/(t1-t0)*a+(u-t0)/(t1-t0)*b; A2=(t2-u)/(t2-t1)*b+(u-t1)/(t2-t1)*c; A3=(t3-u)/(t3-t2)*c+(u-t2)/(t3-t2)*d; B1=(t2-u)/(t2-t0)*A1+(u-t0)/(t2-t0)*A2; B2=(t3-u)/(t3-t1)*A2+(u-t1)/(t3-t1)*A3; o.append((t2-u)/(t2-t1)*B1+(u-t1)/(t2-t1)*B2)
    return np.vstack(o)
def effe(): # effe di sinistra (forma di «f») intorno al centro delle tacche; mm
    giu=cr([(9.9,28.6),(7.0,24.2),(5.2,19.5),(4.0,12),(3.3,3),(3.1,-5),(2.8,-12),(2.2,-19),(.7,-26.2),(-2.5,-32.4),(-7.2,-36.6),(-12.4,-38.0),(-17.2,-36.4),(-19.7,-32.4),(-20.0,-29.2)])
    su=cr([(-10.4,-27.4),(-7.2,-23.0),(-5.2,-18.2),(-4.0,-11),(-3.4,-3),(-3.2,5),(-2.9,12),(-2.3,19),(-.9,25.8),(1.9,31.6),(6.2,35.6),(11.0,37.0),(15.2,35.9),(17.6,32.8),(18.0,30.4)])
    basso=np.vstack([[(-15.4,-29.2)],cr([(-12.2,-32.6),(-10.6,-34.5),(-8.9,-34.5),(-8.6,-33.0)]),[(-10.4,-27.4)]]); alto=np.vstack([[(14.8,30.4)],cr([(12.8,33.0),(11.0,34.6),(9.0,34.3),(8.3,32.9)]),[(9.9,28.6)]])
    f=unary_union([Polygon(np.vstack([giu,basso,su,alto])).buffer(0),Point(14.8,30.4).buffer(3.2,64),Point(-15.4,-29.2).buffer(4.6,64),Polygon([(-3.0,1.5),(-3.0,-1.5),(-5.1,0)]),Polygon([(3.0,1.5),(3.0,-1.5),(5.1,0)])]); return f.buffer(.22).buffer(-.44).buffer(.22)
def sposta(p,dx,dy,sx=1): from shapely.affinity import affine_transform as at; return at(p,[sx,0,0,1,dx,dy])
class Cassa:
    def __init__(s,q=.5):
        s.q=q; s.C=contorno(); f=effe(); s.F=[sposta(f,-39,160),sposta(f,39,160,-1)]
        x0,y0,x1,y1=s.C.bounds; s.x0,s.y0=x0-6,y0-6; s.nx=int((x1-x0+12)/q)+1; s.ny=int((y1-y0+12)/q)+1
        X,Y=np.meshgrid(s.x0+np.arange(s.nx)*q,s.y0+np.arange(s.ny)*q); M=contains_xy(s.C,X,Y); s.dist=(distance_transform_edt(M)*q).astype(np.float32)
        idx=-np.ones(M.shape,int); idx[M]=np.arange(M.sum()); n=M.sum(); r=[np.arange(n)]; c=[np.arange(n)]; v=[4*np.ones(n)]
        for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
            j=np.roll(idx,(-dy,-dx),(0,1))[M]; ok=j>=0; r.append(np.arange(n)[ok]); c.append(j[ok]); v.append(-np.ones(ok.sum()))
        u=np.zeros(M.shape); u[M]=spsolve(coo_matrix((np.concatenate(v),(np.concatenate(r),np.concatenate(c))),shape=(n,n)).tocsc(),np.ones(n)); ic=int(round((0-s.x0)/q)); uc=np.maximum(u[:,ic],1e-9)
        rap=np.clip(u/uc[:,None],0,1.05); y=Y[:,0]; e=np.clip(np.where(y<175,(175-y)/175,(y-175)/180),0,1); H=15.2*(1-e**2.7)**.92
        ar=(rap**1.18)*H[:,None]; d=s.dist; ar=ar*(1-np.exp(-(np.maximum(d-4,0)/9.0)**1.15)); bordo=1.15*np.clip((7.2-d)/5.0,0,1)**2*(3-2*np.clip((7.2-d)/5.0,0,1)); s.z=gaussian_filter(np.where(M,ar+bordo,1.15),1.3)
    def a(s,P,campo=None): P=np.asarray(P,float); return map_coordinates(s.z if campo is None else campo,[(P[:,1]-s.y0)/s.q,(P[:,0]-s.x0)/s.q],order=1,mode='nearest')
    def norm(s,P):
        e=.6; gx=(s.a(P+[e,0])-s.a(P-[e,0]))/(2*e); gy=(s.a(P+[0,e])-s.a(P-[0,e]))/(2*e); n=np.c_[-gx,-gy,np.ones(len(P))]; return n/np.linalg.norm(n,axis=1)[:,None]
def maglia(nome,V_,F,m,N=None,uv=None,liscio=True,par=None):
    V_=np.asarray(V_,np.float64)*S; F=np.asarray(F,np.int32); k=F.shape[1]; me=bpy.data.meshes.new(nome); me.vertices.add(len(V_)); me.vertices.foreach_set('co',V_.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32))
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.full(len(F),liscio))
    if uv is not None: u=me.uv_layers.new(name='UV'); u.data.foreach_set('uv',np.asarray(uv,np.float32)[F.ravel()].ravel())
    me.validate()
    if N is not None: me.normals_split_custom_set_from_vertices([tuple(x) for x in N])
    o=aggiungi(bpy.data.objects.new(nome,me),m); o.parent=par; return o
def striscia(A,chiuso=True): # A: (righe, colonne, 3) -> vertici e quadrilateri
    r,c,_=A.shape; V_=A.reshape(-1,3); I=np.arange(r*c).reshape(r,c); J=np.roll(I,-1,1) if chiuso else I[:,1:]; I2=I if chiuso else I[:,:-1]; return V_,np.stack([I2[:-1],J[:-1],J[1:],I2[1:]],-1).reshape(-1,4)
def tavola(cs,m,m_taglio,par=None):
    R=1.75; C=cs.C; anelli=[]
    for d in (R,2.2,2.8,3.4,4.1,4.9,5.8,6.8,8.0): 
        g=C.buffer(-d); 
        for p in (g.geoms if hasattr(g,'geoms') else [g]): anelli.append(ricampiona(np.array(p.exterior.coords)[:-1],.75))
    for f in cs.F:
        for d in (0.,.22,.5,.9,1.5): anelli.append(ricampiona(np.array(f.buffer(d).exterior.coords)[:-1],.32 if d<.3 else .5))
    gx,gy=np.meshgrid(np.arange(-104,104.1,1.15),np.arange(0,355.1,1.0)); gx[1::2]+=.57; G=np.c_[gx.ravel(),gy.ravel()]; dentro=C.buffer(-8.6); vuoti=unary_union([f.buffer(1.9) for f in cs.F]); G=G[contains_xy(dentro,G[:,0],G[:,1])&~contains_xy(vuoti,G[:,0],G[:,1])]
    P=np.vstack(anelli+[G]); P=P+np.random.default_rng(1).normal(0,1e-5,P.shape); T=Delaunay(P).simplices; c=P[T].mean(1); Ci=C.buffer(-R+.02); F_=unary_union([f.buffer(-.01) for f in cs.F]); T=T[contains_xy(Ci,c[:,0],c[:,1])&~contains_xy(F_,c[:,0],c[:,1])]
    a=P[T]; s=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0]); T[s<0]=T[s<0][:,::-1]; T=T[np.abs(s)>1e-6]
    uv=np.c_[(P[:,0]+110)/220,(P[:,1]+5)/365]; o=[maglia('tavola',np.c_[P,cs.a(P)]/10,T,m,cs.norm(P),uv,par=par)]
    # bordo tondo tutto intorno
    B=ricampiona(np.array(C.exterior.coords)[:-1],.55); t=np.roll(B,-1,0)-np.roll(B,1,0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.c_[t[:,1],-t[:,0]]; 
    if not C.contains(Point(*(B[0]-n[0]*.5))): n=-n
    ze=cs.a(B-n*R); righe=[]; NN=[]
    for k in range(13): f=math.pi*k/12; righe.append(np.c_[B-n*(R-R*math.sin(f)),ze-R*1.02+R*1.02*math.cos(f)]); NN.append(np.c_[n*math.sin(f),np.full(len(B),math.cos(f))])
    A=np.stack(righe); V_,F=striscia(A); uv=np.tile(np.c_[(B[:,0]+110)/220,(B[:,1]+5)/365],(13,1)); o.append(maglia('bordo',V_/10,F,m,np.vstack(NN),uv,par=par))
    # taglio delle effe: lo spessore della tavola
    for f in cs.F:
        E=ricampiona(np.array(f.exterior.coords)[:-1],.32); z=cs.a(E); A=np.stack([np.c_[E,z],np.c_[E,z-.12],np.c_[E,z-1.4],np.c_[E,z-2.9]]); V_,F=striscia(A); o.append(maglia('taglio',V_/10,F,m_taglio,par=par))
    return o
def fasce(cs,m,par=None): # fasce e fondo, quanto basta per chiudere la cassa
    B=ricampiona(np.array(cs.C.buffer(-3.0).exterior.coords)[:-1],1.2); L=np.r_[0,np.cumsum(np.hypot(*np.diff(B,axis=0).T))]; A=np.stack([np.c_[B,np.full(len(B),z)] for z in (-1.0,-31.0)]); V_,F=striscia(A); uv=np.vstack([np.c_[L/60,np.zeros(len(B))],np.c_[L/60,np.full(len(B),.5)]]); a=maglia('fasce',V_/10,F,m,None,uv,par=par)
    P=np.array(cs.C.exterior.coords)[::3]; T=Delaunay(P).simplices; c=P[T].mean(1); T=T[contains_xy(cs.C,c[:,0],c[:,1])]; b=maglia('fondo',np.c_[P,np.full(len(P),-31.)]/10,T,m,None,P/60,par=par); return [a,b]
def ponticello(cs,m,par=None,y=160.):
    D=np.vstack([[(0,33.2)],bez((0,33.2),(6,33.2),(12,31.9),(17.0,29.6),20)[1:],bez((17.0,29.6),(18.2,29.0),(18.0,27.2),(17.5,25.4),10)[1:],bez((17.5,25.4),(16.7,22.4),(18.6,20.6),(17.9,19.6),12)[1:],bez((17.9,19.6),(16.6,18.6),(13.2,20.2),(11.0,19.2),12)[1:],bez((11.0,19.2),(8.4,18.0),(8.6,15.2),(11.2,14.8),14)[1:],bez((11.2,14.8),(13.4,14.5),(14.6,16.6),(17.4,16.4),12)[1:],bez((17.4,16.4),(20.6,16.2),(20.6,12.6),(17.6,10.6),14)[1:],bez((17.6,10.6),(15.4,9.2),(15.0,6.8),(17.2,4.6),12)[1:],bez((17.2,4.6),(19.4,2.8),(20.8,2.6),(20.9,1.0),10)[1:],[(20.7,-.2),(9.6,-.2),(9.3,.8)],bez((9.3,.8),(9.0,3.6),(6.8,8.8),(0,9.2),16)[1:]])
    P=np.vstack([D,D[::-1][1:-1]*[-1,1]]); cuore=np.vstack([bez((0,18.4),(1.4,20.4),(4.2,21.6),(4.2,24.2),16),bez((4.2,24.2),(4.2,26.6),(.9,26.8),(0,24.6),16)[1:]]); cuore=np.vstack([cuore,cuore[::-1][1:-1]*[-1,1]])
    z0=float(cs.a(np.array([[0,y]]))[0]); forma=Polygon(P,[cuore]).buffer(-.12).buffer(.12); an=[ricampiona(np.array(r.coords)[:-1],.35) for r in [forma.exterior,*forma.interiors]]
    gx,gy=np.meshgrid(np.arange(-21,21.1,.6),np.arange(-1,34,.6)); G=np.c_[gx.ravel(),gy.ravel()]; G=G[contains_xy(forma.buffer(-.35),G[:,0],G[:,1])]; Q=np.vstack(an+[G]); Q=Q+np.random.default_rng(2).normal(0,1e-6,Q.shape); T=Delaunay(Q).simplices; c=Q[T].mean(1); T=T[contains_xy(forma,c[:,0],c[:,1])]
    a=Q[T]; s=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0]); T[s<0]=T[s<0][:,::-1]
    piede=lambda q: np.where(q[:,1]<4, cs.a(np.c_[q[:,0],np.full(len(q),y)])*(1-np.clip(q[:,1]/4,0,1))+z0*np.clip(q[:,1]/4,0,1), z0)
    sp=lambda h: 2.15-1.45*np.clip(h/33,0,1)**.8 # mezzo spessore
    o=[]
    for l in (1,-1): # verso la tastiera e verso la cordiera
        Y=y+l*sp(Q[:,1]); V_=np.c_[Q[:,0],Y,piede(Q)+Q[:,1]]; o.append(maglia('ponte',V_/10,T if l<0 else T[:,::-1],m,None,np.c_[Q[:,0]/45+.5,Q[:,1]/45],liscio=False,par=par))
    for E in an: z=piede(E)+E[:,1]; A=np.stack([np.c_[E[:,0],y+k*sp(E[:,1]),z] for k in (1,.86,-.86,-1)]); V_,F=striscia(A); o.append(maglia('ponte_t',V_/10,F,m,None,np.tile(np.c_[E[:,0]/45+.5,E[:,1]/45],(4,1)),par=par))
    return o,z0
def corde(z0,m,par=None,yp=160.):
    # x al ponte, x al capotasto, raggio; dal violino chi guarda: sol a sinistra, mi a destra
    R=42.; o=[]; dati=[('sol',-17.0,-8.2,.40),('re',-5.7,-2.75,.40),('la',5.7,2.75,.34),('mi',17.0,8.2,.13)]
    for nome,xb,xn,r in dati:
        zb=z0+33.2-(R-math.sqrt(R*R-xb*xb))+r*.4; zn=-6.2-(42-math.sqrt(42*42-xn*xn))+1.0; P=[]
        yc,zc=101.5,33.8-(abs(xb)/17)**2*1.6; xc=xb*.80
        for k in range(24): t=k/23; P.append((xc+(xb-xc)*t,yc+(yp-yc)*t,zc+(zb-zc)*t))
        for k in range(1,60): t=k/59; P.append((xb+(xn-xb)*t,yp+(486-yp)*t,zb+(zn-zb)*t))
        o.append((nome,[tuple(v/10 for v in p) for p in P],r/10))
    G={}
    for nome,P,r in o: G[nome]=tubo('corda_'+nome,P,r,m['corda_'+nome],10); G[nome].parent=par
    # seta colorata alle estremita', vicino alla cordiera
    for (nome,P,r),col in zip(o,('seta1','seta2','seta1','seta2')):
        a,b=V(P[0]),V(P[23]); q=[tuple(a+(b-a)*t) for t in np.linspace(.0,.34,8)]; k=tubo('seta_'+nome,q,r*1.10+.002,m[col],10); k.parent=par
    return G,dati
def cordiera(m,m2,par=None): # ebano, sagoma francese; dal bordo basso a 10 cm
    ys=np.linspace(-1.5,104,70); W=np.interp(ys,[-1.5,0,4,20,60,88,97,102,104],[4,7.5,9.3,10.2,14.2,19.2,20.6,20.4,19.0]); zc=np.interp(ys,[-1.5,104],[12.5,33.0]); al=np.interp(ys,[-1.5,60,104],[5.4,6.8,8.4]); A=[]
    for y,w,z,h_ in zip(ys,W,zc,al): f=np.linspace(-1,1,33); A.append(np.c_[f*w,np.full(33,y),z+h_*(1-np.abs(f)**2.3)*.72-2.2])
    A=np.stack(A); V_,F=striscia(A,False); o=[maglia('cordiera',V_/10,F[:,::-1],m,par=par)]
    sotto=A.copy(); sotto[:,:,2]=zc[:,None]-3.2; V_,F=striscia(sotto,False); o.append(maglia('cordiera_s',V_/10,F,m,par=par))
    for lato in (0,-1): B=np.stack([A[:,lato],sotto[:,lato]]); V_,F=striscia(B,False); o.append(maglia('cordiera_l',V_/10,F,m,par=par))
    B=np.stack([A[-1],sotto[-1]]); V_,F=striscia(B,False); o.append(maglia('cordiera_f',V_/10,F,m,par=par)); return o
def tastiera(m,par=None): # ebano, raggio 42 mm; finisce sospesa a y=216
    ys=np.linspace(216,486,40); A=[]; sotto=[]
    for y in ys:
        w=np.interp(y,[216,486],[21.4,12.0]); zt=34.4+(y-216)*(-6.8-34.4)/(486-216); f=np.linspace(-1,1,41)*w; z=zt-(42-np.sqrt(42*42-f*f)); A.append(np.c_[f,np.full(41,y),z]); sotto.append(np.c_[f,np.full(41,y),np.full(41,zt-9.5)])
    A,B=np.stack(A),np.stack(sotto); o=[]
    for X in (A,B): V_,F=striscia(X,False); o.append(maglia('tastiera',V_/10,F,m,par=par))
    for X in (np.stack([A[0],B[0]]),np.stack([A[:,0],B[:,0]]),np.stack([A[:,-1],B[:,-1]])): V_,F=striscia(X,False); o.append(maglia('tastiera_l',V_/10,F,m,liscio=False,par=par))
    # manico sotto la tastiera
    M=[]
    for y in np.linspace(330,486,12): w=np.interp(y,[330,486],[15,11.5]); zt=34.4+(y-216)*(-6.8-34.4)/270-9; a=np.linspace(0,math.pi,21); M.append(np.c_[-np.cos(a)*w,np.full(21,y),zt-np.sin(a)*14]); 
    V_,F=striscia(np.stack(M),False); o.append(maglia('manico',V_/10,F,bpy.data.materials.get('acero') or m,par=par)); return o
def tessuti(cs,px=11): # colore, rilievo e lucentezza della tavola di abete verniciata
    W_,H_=220,365; w,h=int(W_*px),int(H_*px); X=(np.arange(w)+.5)/px-110; Y=(np.arange(h)+.5)/px-5; rg=np.random.default_rng(7); XX,YY=np.meshgrid(X.astype(np.float32),Y.astype(np.float32))
    def rumore(sx,sy,s): g=rg.normal(size=(max(2,int(H_/sy)+3),max(2,int(W_/sx)+3))).astype(np.float32); r=cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC); return r*s
    ax=np.abs(XX); xr=ax+rumore(60,120,.55)+rumore(18,90,.16)+rumore(7,50,.05)
    # anelli: fitti al centro, piu' larghi ai lati
    pos=[0.]; 
    while pos[-1]<125: pos.append(pos[-1]+(.72+.0075*pos[-1])*rg.uniform(.72,1.28))
    pos=np.array(pos); forza=rg.uniform(.45,1.,len(pos)); k=np.clip(np.searchsorted(pos,xr)-1,0,len(pos)-2); u=(xr-pos[k])/(pos[k+1]-pos[k]); anello=np.clip((u-.38)/.52,0,1)**2.0*(1-np.clip((u-.93)/.07,0,1))*forza[k]
    fibra=rumore(.16,9,.5)+rumore(.32,22,.5)+rumore(.10,3,.35); seta=np.clip(rumore(1.6,.45,1.)-1.2,0,2)*.10
    kk=np.zeros((h*2,w*2),np.uint8); cv2.fillPoly(kk,[np.round((np.array(cs.C.exterior.coords)+[110,5])*px*2*16).astype(np.int32)],255,cv2.LINE_AA,4); d=cv2.resize(cv2.distanceTransform((kk>127).astype(np.uint8),cv2.DIST_L2,cv2.DIST_MASK_PRECISE),(w,h),interpolation=cv2.INTER_AREA)/(px*2)
    f=np.zeros((h,w),np.uint8)
    for q in cs.F: cv2.fillPoly(f,[np.round((np.array(q.exterior.coords)+[110,5])*px*16).astype(np.int32)],255,cv2.LINE_AA,4)
    df=cv2.distanceTransform((f<128).astype(np.uint8),cv2.DIST_L2,5)/px
    usura=np.clip(rumore(60,80,.22)+rumore(14,26,.10)+rumore(3.5,7,.06)+.60*np.exp(-((ax-50)**2/900+(YY-292)**2/2200))+.62*np.exp(-(ax**2/420+(YY-190)**2/7000))+.25*np.exp(-((ax-30)**2/500+(YY-70)**2/1600))-.35,-1,1.4)
    sporco=.62*np.exp(-((d-7)/3.6)**2)+.38*np.exp(-df/3.2)+.25*np.clip(rumore(9,12,.5),0,2)
    caldo=np.array([.335,.098,.018]); bruno=np.array([.120,.029,.0075]); ambra=np.array([.52,.215,.052]); t=np.clip(.46+.55*usura,0,1)[...,None]; base=bruno*(1-t)**1.6+caldo*(2*t*(1-t))+ambra*t**1.7; base=base*(1/np.maximum(((1-t)**1.6+2*t*(1-t)+t**1.7),1e-3))
    c=base*(1-.46*anello[...,None]*np.array([.75,1.,1.1]))*(1+.085*fibra[...,None])*(1+seta[...,None])*(1-.46*np.clip(sporco,0,1)[...,None])
    # colofonia fra ponte e tastiera
    pol=np.exp(-(ax/21)**4)*np.exp(-((YY-192)/21)**4)*np.clip(.55+rumore(2.2,2.2,.3)+rumore(.5,.5,.35),0,1.6)*.085; c=c*(1-pol[...,None])+np.array([.62,.55,.46])*pol[...,None]
    # filetto: nero, chiaro, nero
    n1=np.clip(1-np.abs(d-4.10)/.27,0,1)**.4+np.clip(1-np.abs(d-5.02)/.27,0,1)**.4; ch=np.clip(1-np.abs(d-4.56)/.30,0,1)**.4; n1=np.clip(n1,0,1)[...,None]; ch=ch[...,None]; c=c*(1-ch)+np.array([.52,.30,.115])*(1+.2*fibra[...,None])*ch; c=c*(1-n1)+np.array([.012,.009,.007])*n1
    # graffi sottili
    g=np.zeros((h,w),np.uint8)
    for _ in range(230):
        x,y=rg.uniform(0,w),rg.uniform(0,h); a=rg.normal(math.pi/2,.55); l=rg.exponential(7)*px; b=rg.normal(0,.0016); P=[(x+math.cos(a+b*s)*s,y+math.sin(a+b*s)*s) for s in np.linspace(0,l,14)]; cv2.polylines(g,[np.round(np.array(P)*16).astype(np.int32)],False,int(rg.uniform(60,210)),1,cv2.LINE_AA,4)
    gr=g.astype(np.float32)/255; c=c*(1+.35*gr[...,None])
    ril=.5+.20*anello+.035*fibra-.22*gr-.10*n1[...,0]+.02*rumore(3,3,1.); rug=np.clip(.20+.07*rumore(24,30,1.)+.05*rumore(5,6,1.)+.35*np.clip(pol*8,0,1)+.10*np.clip(sporco,0,1),.10,.75)
    s=np.clip(c,0,1); s=np.where(s<=.0031308,s*12.92,1.055*s**(1/2.4)-.055); cv2.imwrite(QUI+'t_colore.png',(s[::-1,:,::-1]*255+.5).astype(np.uint8)); cv2.imwrite(QUI+'t_rilievo.png',(np.clip(ril[::-1],0,1)*65535).astype(np.uint16)); cv2.imwrite(QUI+'t_rug.png',(np.clip(rug[::-1],0,1)*255).astype(np.uint8))
if __name__=='__main__':
    import time; t=time.time(); cs=Cassa(); print('cassa',round(time.time()-t,1),cs.z.max()); tessuti(cs); print('tessuti',round(time.time()-t,1))
    im=cv2.imread(QUI+'t_colore.png'); k=np.zeros(im.shape[:2],np.uint8)
    cv2.fillPoly(k,[np.round((np.array(cs.C.exterior.coords)+[110,5])*11).astype(np.int32)],255)
    for q in cs.F: cv2.fillPoly(k,[np.round((np.array(q.exterior.coords)+[110,5])*11).astype(np.int32)],0)
    im[k[::-1]==0]=12; cv2.imwrite('/tmp/viol.png',cv2.resize(im,None,fx=.30,fy=.30,interpolation=cv2.INTER_AREA)); cv2.imwrite('/tmp/viol2.png',im[int((365-215)*11):int((365-115)*11),int(110*11):int(215*11)])
