# dal film a 88 fotogrammi al filmato a 60 al secondo. uso: sintesi.py o|v cartella_uscita [da a]
# posizione nel film (0..87) per ogni fotogramma del filmato: passo costante, e nell'ultimo secondo rallenta fino a fermarsi
from rife import *; import sys,glob,re,math,time
C='/home/claude/cinema/'; V=sys.argv[1]=='v'; OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True)
DUR,FPS,FRENA=6.2,60,1.0; N=round(DUR*FPS); LUNGO=(N-1)/FPS; v0=87/(LUNGO-FRENA/2)
def pos(i):
    t=i/FPS; a=LUNGO-FRENA
    if t<=a: return v0*t
    s=(t-a)/FRENA; return v0*(a+FRENA*(.5*s+math.sin(math.pi*s)/(2*math.pi)))
veri={}
for d,k in ((C+('f_meta_v' if V else 'f_meta'),1.),(C+('f_mez_v' if V else 'f_mez'),.5)):
    for f in glob.glob(d+'/[0-9][0-9][0-9].png'): veri[int(re.search(r'(\d+)\.png',f)[1])*k]=f
K=sorted(veri)
if __name__=='__main__':
    # si rifanno solo i fotogrammi che adesso hanno vicini migliori di prima (coppie.json ricorda da quali immagini vere sono nati)
    import json; R=Rife(); da,a=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (0,N); c={}; t0=time.time(); J=f'{OUT}/coppie_{da}.json'; vecchie={}
    for f in glob.glob(OUT+'/coppie_*.json'): vecchie.update(json.load(open(f)))
    nuove={}; n=0
    def im(k):
        if k not in c:
            if len(c)>3: c.pop(min(c))
            c[k]=cv2.imread(veri[k])
        return c[k]
    for i in range(da,a):
        p=min(87,pos(i)); g=[k for k in K if k<=p+1e-6][-1]; h=[k for k in K if k>=p-1e-6][0]; nuove[str(i)]=[g,h]
        if vecchie.get(str(i))==[g,h] and os.path.exists(f'{OUT}/{i:03d}.png'): continue
        t=0 if h==g else (p-g)/(h-g); o=im(g) if t<.02 else im(h) if t>.98 else R(im(g),im(h),float(t)); cv2.imwrite(f'{OUT}/{i:03d}.png',o,[cv2.IMWRITE_PNG_COMPRESSION,1]); n+=1
        if n%20==0: json.dump({**{k:v for k,v in vecchie.items() if da<=int(k)<a},**nuove},open(J,'w'))
    json.dump(nuove,open(J,'w')); print('rifatti',n,'di',a-da,'in',round(time.time()-t0),'s, veri',len(K),flush=True)
