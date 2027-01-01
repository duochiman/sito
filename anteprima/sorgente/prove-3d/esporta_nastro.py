# Dal programma di Marco: nastro di partitura, note e istanti di un tratto di «Run, bird», per la scena 3D della prova
import os,sys,json; sys.path.insert(0,'/home/claude/p12b'); os.chdir('/home/claude/p12bw')
import numpy as np, cv2
from chiman import archivio as AV, render_v5 as R5
a,b=float(sys.argv[1]),float(sys.argv[2]); R5.P['scale']=.72
d,omr,video,v=AV.render_data('fuzzy-bird-intera','h-run-bird-048-205')
R=R5.Renderer(d,omr,'Ag',start=0,end=d['duration'])
s=R.s; x=lambda t:float(np.interp(t,R.tf,R.xs)); print('nastro',R.ink_s.shape,'scala',s,'durata',R.dur,'x',x(a),x(b),'note',len(R.masks))
W=R5.W; m0,m1=int(x(a)-760),int(x(b)+860); m0=max(0,m0); m1=min(R.ink_s.shape[1],m1)
ink=R.ink_s[:,m0:m1]; lin=np.maximum(np.broadcast_to(R.line_prof[:,None],ink.shape),R.ledg_s[:,m0:m1])
im=np.dstack([np.zeros_like(ink),np.clip(lin,0,1),np.clip(ink,0,1)])  # BGR: rosso=segni, verde=righi
cv2.imwrite('/home/claude/cinema/nastro.png',(im*255+.5).astype(np.uint8))
N=[[round(t0-a,3),round(t1-a,3),x0-m0,y0,m.shape[1],m.shape[0],1 if r=='sax' else 0] for t0,t1,x0,y0,m,tie,r in R.masks if x0+m.shape[1]>m0 and x0<m1 and t1>a-1 and t0<b+1]
S=[[round(t-a,3),round(x(t)-m0,2)] for t in np.arange(a-.5,b+.51,.1)]
json.dump(dict(w=m1-m0,h=int(ink.shape[0]),note=N,scorri=S,dur=round(b-a,3),righe=[float(q) for q in np.flatnonzero(R.line_prof>.3)]),open('/home/claude/cinema/nastro.json','w'))
print('ritaglio',m1-m0,ink.shape[0],'note',len(N),'sax',sum(n[6] for n in N),video)
