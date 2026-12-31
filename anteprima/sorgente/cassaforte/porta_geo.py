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
