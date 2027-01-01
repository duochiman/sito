# simula il disegno di una posizione intermedia a partire dai due fotogrammi vicini
import sys; from base import *
from scipy.ndimage import gaussian_filter
def camera(x,vert=False):   # stessi conti di film_piano2.py: matrice della macchina (4x4) e focale, per x da 0 a 1
    import math
    li=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a)))); do=lambda a,b,x:(lambda t:t*t*t*(t*(t*6-15)+10))(max(0,min(1,(x-a)/(b-a)))); mi=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t
    e=do(0,.80,x); g=do(.55,1,x)
    if vert:
        K=dict(p0=(-29,-18,6),m0=(-10,-13.6,1.2),l0=56,r0=0,p1=(-6,-34,33),m1=(0,-1.5,.2),p2=(-3.4,-36,36),m2=(0,-1.2,.2),l1=38.5,r1=.03); p=mi(mi(K['p0'],K['p1'],e),K['p2'],g); m=mi(mi(K['m0'],K['m1'],li(.04,.70,x)),K['m2'],g); l=K['l0']+(K['l1']-K['l0'])*e; ro=K['r0']+(K['r1']-K['r0'])*e
    else: p=mi(mi((-22.5,-21.3,5.2),(-12.4,-21.6,13.0),e),(-7.2,-22.6,16.4),g); m=mi(mi((-10.6,-12.2,1.4),(-1.2,2.2,.3),li(.04,.70,x)),(-.1,1.7,.2),g); l=50-9.5*e-1.5*g; ro=-.03+.02*e+.012*g
    z=p-m; z/=np.linalg.norm(z); d=np.cross((0,0,1),z); d/=np.linalg.norm(d); s=np.cross(z,d); c,n=math.cos(ro),math.sin(ro); M=np.eye(4); M[:3,0]=c*d+n*s; M[:3,1]=-n*d+c*s; M[:3,2]=z; M[:3,3]=p*.01; return M,l
def proi(l,W,H): q=2*l/36; return (q,q*W/H) if W>=H else (q*H/W,q)
if __name__=='__main__':
    for v,s in ((False,oriz()),(True,vert())):
        E=[]
        for k in CH:
            M,l=camera(k/75,v); a,b=proi(l,s.W,s.H); E.append((np.abs(M-s.M[k]).max(),abs(a-s.P[k][0,0]),abs(b-s.P[k][1,1])))
        print('verticale' if v else 'orizzontale','scarto massimo dalla macchina di Blender',np.max(E,0))
