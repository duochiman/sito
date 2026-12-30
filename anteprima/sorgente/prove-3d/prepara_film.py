# dai fotogrammi calcolati alla pagina delle prove. Se mancano i fotogrammi dispari li ricava da quelli vicini seguendo il movimento (flusso ottico nei due versi).
import sys,os,re,shutil,cv2,numpy as np
from PIL import Image
DIS=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); DIS.setFinestScale(1)
def mezzo(a,b):   # il fotogramma a meta' strada
    ga,gb=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY),cv2.cvtColor(b,cv2.COLOR_BGR2GRAY); f,g=DIS.calc(ga,gb,None),DIS.calc(gb,ga,None); h,w=ga.shape; X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    ta=-.25*f+.25*g; tb=.25*f-.25*g; A=cv2.remap(a,X+ta[...,0],Y+ta[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); B=cv2.remap(b,X+tb[...,0],Y+tb[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); return np.clip((A+B)*.5+.5,0,255).astype(np.uint8)
def grado(a):     # un filo di luce in piu' nei mezzi toni
    x=np.linspace(0,1,256); y=x**.86; y=np.where(x<.06,y*(np.maximum(x,1e-6)/.06)**.25,y)-.021*np.sin(2*np.pi*x**.86); return cv2.LUT(a,np.clip(y*255+.5,0,255).astype(np.uint8))
def film(sorg,cart,n,id_,q=74,voce='n',luce=False,passo=1,interpola=True,veri=()):   # veri: i dispari che non si possono ricavare; se manca il calcolo si usa una sfumatura
    c={i for i in range(n) if os.path.exists(f'{sorg}/{i:03d}.png')}; p=next((s for s in (1,2,4,8) if all(i in c for i in [*range(0,n,s),n-1])),None)
    if p is None: print(cart,'non pronto',len(c)); return 0
    base=[i for i in range(n) if i%p==0 or i==n-1]; im={i:cv2.imread(f'{sorg}/{i:03d}.png') for i in base}
    if interpola and p==2:
        for a,b in zip(base,base[1:]):
            if b-a==2 and a+1 not in im: im[a+1]=cv2.imread(f'{sorg}/{a+1:03d}.png') if a+1 in c else cv2.addWeighted(im[a],.5,im[b],.5,0) if a+1 in veri else mezzo(im[a],im[b])
    scelti=[i for i in sorted(im) if i%passo==0 or i==n-1]; d=f'pagina/{cart}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d); tot=0
    for k,i in enumerate(scelti): v=grado(im[i]) if luce else im[i]; Image.fromarray(cv2.cvtColor(v,cv2.COLOR_BGR2RGB)).save(f'{d}/{k:03d}.webp',quality=q,method=5); tot+=os.path.getsize(f'{d}/{k:03d}.webp')
    f='pagina/index.html'; t=open(f,encoding='utf-8').read(); t,k=re.subn(rf'(id="{id_}"[^>]* data-{voce}=")\d+',rf'\g<1>{len(scelti)}',t); assert k==1; open(f,'w',encoding='utf-8').write(t); print(cart,len(scelti),'fotogrammi, veri uno su',p,round(tot/1e6,2),'MB'); return len(scelti)
if __name__=='__main__':
    for a in sys.argv[1:]:
        if a=='disco': film('f_disco2','disco',48,'c6',80,luce=True)
        if a=='meta': film('f_meta','metamorfosi',88,'c3',76,veri=(17,19,21,23,25,*range(53,81,2)))
        if a=='piano': film('f_piano2','piano',76,'c1',76)
        if a=='disco-v': film('f_disco_v','disco-v',48,'c6',76,'nv',True,interpola=False)
        if a=='meta-v': film('f_meta_v','metamorfosi-v',88,'c3',72,'nv',interpola=False)
        if a=='piano-v': film('f_piano_v','piano-v',76,'c1',72,'nv',interpola=False)
