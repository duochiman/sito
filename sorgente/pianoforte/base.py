# dati dei fotogrammi del pianoforte: colore, posizione nello spazio, macchina da presa
import json,numpy as np,cv2,OpenEXR,os
CH=[*range(0,75,2),75]
class Serie:
    def __init__(s,col,z):
        s.col,s.z=col,z; d=json.load(open(f'{z}/camera.json')); s.M={int(k):np.array(v['M'],float) for k,v in d.items()}; s.P={int(k):np.array(v['P'],float) for k,v in d.items()}; s._c={}; s._p={}
        s.H,s.W=s.colore(0).shape[:2]
    def colore(s,k):
        if k not in s._c: s._c[k]=cv2.imread(f'{s.col}/{k:03d}.png').astype(np.float32)
        return s._c[k]
    def posiz(s,k):
        if k not in s._p:
            f=OpenEXR.File(f'{s.z}/{k:03d}.exr'); c=[p for p in f.parts if any('Position' in n for n in p.channels)][0].channels; s._p[k]=np.dstack([c[[n for n in c if n.endswith('Position.'+a)][0]].pixels for a in 'XYZ']).astype(np.float64)
        return s._p[k]
    def in_cam(s,k,j):   # i punti visti dal fotogramma k, nel riferimento della macchina j
        I=np.linalg.inv(s.M[j]); return s.posiz(k)@I[:3,:3].T+I[:3,3]
    def inv(s,k):        # inverso della profondita' lungo l'asse
        z=-s.in_cam(k,k)[...,2]; return np.where(np.abs(s.posiz(k)).sum(-1)<1e-9,0,1/np.maximum(z,1e-6))
    def pix(s,X,j):
        P=s.P[j]; z=-X[...,2]; return np.dstack([(P[0,0]*X[...,0]/z*.5+.5)*s.W,(.5-.5*P[1,1]*X[...,1]/z)*s.H])
A='/home/claude/cinema/'
oriz=lambda:Serie(A+'f_piano2',A+'f_piano_z')
vert=lambda:Serie(A+'f_piano_v',A+'f_piano_zv')
