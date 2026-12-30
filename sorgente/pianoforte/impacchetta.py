# prepara per il sito i 39 fotogrammi veri del pianoforte e l'atlante della profondita'. impacchetta.py o|v destinazione [qualita']
from prof import *; from pulisci import pulito; from PIL import Image; import glob,time
v=sys.argv[1]=='v'; dest=sys.argv[2]; q=int(sys.argv[3]) if len(sys.argv)>3 else 88; s=vert() if v else oriz(); W,H=s.W,s.H; C,R=(13,3) if v else (7,6); tw,th=W//2,H//2
os.makedirs(dest,exist_ok=True); [os.remove(f) for f in glob.glob(dest+'/*.webp')]
at=np.zeros((R*th,C*tw),np.float32); tot=0; lim=[9,0]
for i,k in enumerate(CH):
    m=profonda(s,k,v)[2]; lim=[min(lim[0],float(m.min())),max(lim[1],float(m.max()))]; at[i//C*th:(i//C+1)*th,i%C*tw:(i%C+1)*tw]=m
    c=np.clip(pulito(s,k,v),0,255); f=f'{dest}/{i:03d}.webp'; Image.fromarray((c[...,::-1]+.5).astype(np.uint8)).save(f,quality=q,method=6); tot+=os.path.getsize(f)
u=np.clip((np.sqrt(at)-.6)/3.2,0,1); f=dest+'/fondo.webp'; Image.fromarray(np.round(u*255).astype(np.uint8)).convert('RGB').save(f,quality=92,method=6)
z=np.array(Image.open(f).convert('RGB')).astype(np.float32)[...,0]/255*3.2+.6; print(sys.argv[1],'fotogrammi KB',round(tot/1024),'fondo KB',round(os.path.getsize(f)/1024),at.shape,'1/z',[round(x,2) for x in lim],'errore 1/z tipico',round(float(np.abs(z*z-at).mean()),4))
