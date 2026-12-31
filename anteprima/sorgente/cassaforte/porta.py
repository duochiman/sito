import json, numpy as np
from scipy.optimize import least_squares
import importlib.util,io,contextlib
q=json.load(open('camera.json')); v=[q[k] for k in ('rx','ry','rz')]; T=np.array([q[k] for k in ('tx','ty','tz')]); F=q['f']; O=np.array([1814,2012.]); C=np.array([3024,2012.])
def R(v):
    v=np.array(v); a=np.linalg.norm(v); k=v/a; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
M=R(v)
def pr(X): Y=(M@np.atleast_2d(X).T).T+T; return np.c_[F*Y[:,0]/Y[:,2],F*Y[:,1]/Y[:,2]]+C-O
th=q['th']; xh=q['xh']
def W(a,n,y,t=th): return np.array([xh-a*np.cos(t)-n*np.sin(t),y,a*np.sin(t)-n*np.cos(t)])
# blocco rosso
obs=[((1154,1155),'1n1'),((1281,1162),'1n0'),((1277,1572),'0n0'),((1153,1566),'0n1'),((1218,935),'b1'),((1318,940),'b0')]
def r(p):
    a0,n1,y0,y1=p; a1=16.9; n0=.25; X=[W(a1,n1,y1),W(a1,n1,y0),W(a0,n1,y1)]; return (pr(X)-np.array([obs[0][0],obs[3][0],obs[4][0]])).ravel()
s=least_squares(r,[5,3,-4,4]); print('blocco a0,n1,y0,y1',s.x.round(2),'errore',np.abs(s.fun).max().round(1))
B=[16.9,s.x[0],.25,s.x[1],s.x[2],s.x[3]]
# raggio dal punto dell'immagine
cam=-M.T@T
def raggio(p): d=M.T@np.array([(p[0]+O[0]-C[0])/F,(p[1]+O[1]-C[1])/F,1]); return d/np.linalg.norm(d)
def piano(p,P0,N): d=raggio(p); return cam+d*((P0-cam)@N/(d@N))
Ni=np.array([-np.sin(th),0,-np.cos(th)]); A=np.array([-np.cos(th),0,np.sin(th)]); H0=np.array([xh,0,0])
def loc(X): return ((X-H0)@A,(X-H0)@Ni,X[1])
print('chiave foro',np.round(loc(piano((1302,1299),H0,Ni)),2))
for p in ((1209,1305),(1207.5,1396),(1207,1484)):
    for sp in (0,.6,1.0): X=piano(p,W(B[0]+sp,0,0),A); 
    print('bullone',p,[tuple(np.round(loc(piano(p,W(B[0]+sp,0,0),A)),2)) for sp in (0,.8)])
for p in ((1196,992),(1150,1178),(1150,1490)): print('dado',p,np.round(loc(piano(p,W(0,B[3],0),Ni)),2))
print('scala px/cm vicino al bordo libero',F/np.linalg.norm(cam-W(18,0,0)))
json.dump({'a1':B[0],'a0':B[1],'n0':B[2],'n1':B[3],'y0':B[4],'y1':B[5]},open('blocco.json','w'))
print('camera',cam.round(2)); print('M',M.round(4).tolist(),'T',T.round(3).tolist())
