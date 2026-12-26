# posa della macchina fotografica dalla cassaforte: spigoli misurati sull'originale 6048x4024
import numpy as np, json
from scipy.optimize import least_squares
O=np.array([1814,2012.]); C=np.array([3024,2012.])
P={ # nome: (punto nel dettaglio)
'TL':(431,687.5),'TR':(1465,700),'BL':(451,1394),'BR':(1459,1408),'RTL':(539,475),'RTR':(1452,485),
'ITL':(529,774),'IBL':(540,1307),'ITR':(1365,781),'IBR':(1361,1328),
'PFT':(1294,1096),'PFB':(1288,1689)}  # P..: bordo libero della porta, faccia esterna, in alto e in basso
W=23.
def R(v):
    a=np.linalg.norm(v); k=v/a if a>1e-9 else np.array([1,0,0.]); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def proj(X,q):
    X=np.atleast_2d(X); Y=(R(q[:3])@X.T).T+q[3:6]; return np.c_[q[6]*Y[:,0]/Y[:,2],q[6]*Y[:,1]/Y[:,2]]+C
# mondo: x a destra, y in alto, z verso chi guarda; origine al centro della faccia davanti. Macchina: asse +z in avanti -> si ruota di 180 gradi attorno a x nel punto di partenza
def punti(q):
    H,D,il,ir,it,ib,xh,L,th,yt,yb=q[7:18]; w,h=W/2,H/2
    f=lambda a,y:(xh-L*np.cos(a),y,L*np.sin(a))
    return {'TL':(-w,h,0),'TR':(w,h,0),'BL':(-w,-h,0),'BR':(w,-h,0),'RTL':(-w,h,-D),'RTR':(w,h,-D),'ITL':(il,it,0),'IBL':(il,ib,0),'ITR':(ir,it,0),'IBR':(ir,ib,0),'PFT':f(th,yt),'PFB':f(th,yb)}
def res(q,sep=False):
    X=punti(q); n=list(P); a=proj(np.array([X[k] for k in n]),q); b=np.array([P[k] for k in n])+O; r=a-b
    if sep: return dict(zip(n,np.round(r,1)))
    pr=[(q[8]-17)*3,(q[7]-17)*3,(q[13]-q[10])*8,(q[16]-q[11])*6,(q[17]-q[12])*6,(q[14]-(q[10]-q[9]))*6]   # misure ragionevoli: porta larga come l'apertura
    return np.r_[r.ravel(),pr]
best=None
for f0 in (7000,9000,12000):
    for tilt,s_ in ((.3,1),(.4,-1),(.5,1),(.2,-1)):
        Rx=np.array([np.pi+tilt*s_,0,0]); q0=np.r_[Rx,0,-1,f0*W/1034,f0,17,17,-9.3,9.2,6.4,-6.3,9.2,18.5,1.5,6.3,-6.3]
        s=least_squares(res,q0,x_scale=np.r_[.1,.1,.1,1,1,10,1000,np.ones(11)],max_nfev=4000)
        if best is None or s.cost<best.cost: best=s
q=best.x; print('costo',best.cost); print('errori',res(q,True)); n=['rx','ry','rz','tx','ty','tz','f','H','D','il','ir','it','ib','xh','L','th','yt','yb']; print({k:round(float(v),3) for k,v in zip(n,q)}); print('focale mm',q[6]/6048*35.9,'angolo porta',np.degrees(q[15]),'camera',(-R(q[:3]).T@q[3:6]).round(1))
json.dump({k:float(v) for k,v in zip(n,q)},open('camera.json','w'))
