# Dalle copie grandi (2000-2600 px, senza dati personali) alle immagini del sito. Le foto originali restano sul PC di Marco, in sito/foto:
# D_ = «Foto disco», B_ = primo fotografo (Bari, aprile 2025), L_ = Lecce (novembre 2025), N_ = registrazione del 14/12/2026 (Barletta, studio di Nicola Monopoli). Il numero e' quello del file.
import sys,pathlib,cv2,numpy as np
from PIL import Image
G=pathlib.Path('/home/claude/sito/grandi'); D=pathlib.Path('/home/claude/sito-github/img')
def apri(k): return Image.open(G/(k+'.jpg')).convert('RGB')
def taglia(im,r):
    w,h=im.size; return im.crop(tuple(round(v) for v in (r[0]*w,r[1]*h,r[2]*w,r[3]*h)))
def salva(im,nome,lato_w=None,lato_h=None,q=82):
    if lato_w and im.width>lato_w: im=im.resize((lato_w,round(im.height*lato_w/im.width)),Image.LANCZOS)
    if lato_h and im.height>lato_h: im=im.resize((round(im.width*lato_h/im.height),lato_h),Image.LANCZOS)
    p=D/(nome+'.webp'); im.save(p,quality=q,method=6); print(f'{nome:22s} {im.width}x{im.height} {p.stat().st_size/1024:6.0f} KB'); return im
# --- foto delle pagine: nome, foto, taglio (sinistra, alto, destra, basso), larghezza
P=[('fronte','D_FRONTE_DEFINITIVA',(0,0,1,1),1900),('fronte-q','D_FRONTE_DEFINITIVA',(.125,.03,.815,1),1000),
('cassaforte','D_RETRO',(.10,.10,.525,.665),1000),('prog-oro','D_RETRO',(0,.15,.556,.62),1240),
('porta-oro','D_RETRO',(.075,.135,.545,.70),1240),('blu','D_INTERNO',(0,.045,1,.932),1000),
('nero','D_INTERNO_NERO_2',(0,0,1,1),1900),('nero-v','D_INTERNO_NERO',(0,.05,1,.883),900),
('sorriso','D_INTERNO_2',(0,.04,1,.90),1200),('sorriso-v','D_INTERNO_2',(.03,.115,1,.923),900),
('due-sax','D_INTERNO_SINGOLO_2',(0,0,1,1),1500),
('fogli','B_A_0855_Migliorata',(0,0,1,1),1900),('fogli-q','B_A_0855_Migliorata',(.17,.02,.85,1),1000),('prog-fogli','B_A_0855_Migliorata',(.035,.035,.965,.821),1240),
('sopra','L_09352',(0,0,1,1),1900),('sopra-v','L_09346',(0,.03,1,.863),900),
('alto','L_09086',(.105,.045,.875,1),1300),
('applausi','L_09487',(.265,.12,.734,1),938),
('video-fuzzy','N_189',(.035,.055,.805,.7),1540),('nube','N_183',(0,.03,1,.873),1900),('nube-tel','N_183',(.02,.03,.775,1),1200),
('tesa','B_A_0881_Migliorata',(0,0,1,1),2200),('tesa-v','B_A_0881_Migliorata',(.07,0,.80,.885),1100),
('marco','N_96',(.03,.025,.97,.808),900),('camilla','N_138',(0,.15,1,.983),900)]
# --- colore: due foto portate vicino al nero caldo della pagina; volti e oro non cambiano
def neutro(im,forza=.62):
    a=cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2BGR); h=cv2.cvtColor(a,cv2.COLOR_BGR2HSV).astype(np.float32); H,S,V=h[...,0],h[...,1],h[...,2]
    m=cv2.GaussianBlur(np.clip(1-np.abs(H-112)/26,0,1),(0,0),6)*np.clip((150-V)/90,0,1); S*=1-forza*m; V*=1-.16*m
    return Image.fromarray(cv2.cvtColor(np.clip(np.dstack([H,S,V]),0,255).astype(np.uint8),cv2.COLOR_HSV2RGB))
def sala(im):
    a=np.asarray(im); f=a.astype(np.float32)/255; h,w=a.shape[:2]; g=cv2.cvtColor(a,cv2.COLOR_RGB2HSV).astype(np.float32)
    b=cv2.GaussianBlur(np.clip(1-np.abs(g[...,0]-118)/34,0,1)*np.clip((120-g[...,2])/70,0,1),(0,0),5)[...,None]
    f=f*(1-.6*b)+f.mean(2,keepdims=True)*np.array([1.04,.99,.96],np.float32)*.6*b; f=np.clip(f,0,1); f=f**1.06*(1-.06*(1-f))
    oro=cv2.GaussianBlur(np.clip(1-np.abs(g[...,0]-13)/11,0,1)*np.clip((g[...,1]-95)/70,0,1),(0,0),4)[...,None]; f=f*(1+.20*oro*(1-f))
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32); d=np.hypot((xx/w-.5)*1.02,(yy/h-.48)*1.06); v=1-.30*np.clip((d-.44)/.32,0,1)**1.5
    v*=1-.80*np.clip(1-yy/(h*.036),0,1)**.6*np.clip(1-(xx/w-.105)/.05,0,1)   # il bordo bianco in alto a sinistra
    return Image.fromarray((np.clip(f*v[...,None],0,1)*255+.5).astype(np.uint8))
COLORE={'tesa':neutro,'tesa-v':neutro,'alto':sala}
# --- galleria: per ogni fila (computer) nome, foto, descrizione. Sul telefono le verticali vanno a due a due: in ogni gruppo sono in numero pari
S=pathlib.Path('/home/claude/sito/foto_sito')
GALLERIA=[('Ritratti',[[('g-cassaforte','D_FRONTE_DEFINITIVA','Marco apre una piccola cassaforte con dentro strumenti in miniatura, Camilla lo guarda con il sax soprano in mano'),('g-blu','D_INTERNO','Camilla con il sax soprano e Marco con il contralto'),('g-sorriso','D_INTERNO_2','Camilla sorride con il soprano in mano, Marco si volta verso di lei')],
 [('g-nero','D_INTERNO_NERO_2','Camilla e Marco schiena contro schiena, il sax contralto in primo piano'),('g-due-sax','D_INTERNO_SINGOLO_2','Marco fra il sax soprano e il contralto')],
 [('g-sguardo','B_A_0889_Migliorata','Camilla e Marco guardano verso chi guarda, il sax soprano puntato in avanti'),('g-fogli','B_A_0855_Migliorata','Camilla e Marco lanciano i fogli di una partitura')]]),
('Dal vivo',[[('g-lecce-1','L_09179','Il duo suona davanti ai polittici del Museo Castromediano di Lecce'),('g-lecce-2','L_09403','Camilla al pianoforte e Marco al sax contralto, davanti a un polittico dorato')],
 [('g-lecce-4','L_09346','Il duo e il pubblico a semicerchio, visti dall’alto'),('g-lecce-5','L_09362','Il duo in concerto visto dalla balconata del museo'),('g-lecce-6','L_09212','Camilla al pianoforte davanti a un polittico')],
 [('g-lecce-3','L_09355','Camilla al pianoforte, vista dall’alto'),('g-lecce-7','L_09487','Camilla e Marco ridono fra gli applausi, in bianco e nero'),('g-lecce-8','L_09552','Camilla e Marco sorridono al pubblico')],
 [('g-manfredonia','=manfredonia','Camilla e Marco dopo il concerto di Manfredonia'),('g-palco','=palco','Il duo a Il Palco in una Stanza, a Manfredonia'),('g-foggia','=foggia','Il duo sul palco dell’Auditorium Santa Chiara di Foggia, visto dalla galleria')]]),
('In studio',[[('g-studio-1','N_126','Marco con il contralto e Camilla che ride al pianoforte, in una pausa della registrazione'),('g-studio-2','N_165','Marco suona davanti ai microfoni')],
 [('g-studio-3','N_195','Marco al sax contralto'),('g-studio-4','N_54','Camilla al pianoforte di spalle, Marco sullo sfondo'),('g-studio-5','N_204','Le mani di Camilla sulla tastiera')],
 [('g-studio-6','N_147','Le mani di Marco sul sax contralto'),('g-studio-7','N_219','Camilla al pianoforte, un braccio sollevato'),('g-studio-8','N_45','Camilla al pianoforte e Marco di fronte a lei')],
 [('g-studio-9','N_156','Il sax in primo piano, Camilla a fuoco sullo sfondo'),('g-studio-10','N_189','Il duo in studio, pianoforte a coda e sax')]])]
def foto(k): return Image.open(S/(k[1:]+'.jpg')).convert('RGB') if k[0]=='=' else apri(k)
if __name__=='__main__':
    solo=sys.argv[1:]
    for n,k,r,w in P:
        if not solo or n in solo: salva(COLORE.get(n,lambda x:x)(taglia(apri(k),r)),n,w)
    if not solo or 'video-nuee' in solo:   # la copertina di Nuée ardente in Media: un fotogramma del video stesso, il sax da vicino
        c=cv2.VideoCapture(str(D.parent/'video/nuee.mp4')); c.set(cv2.CAP_PROP_POS_FRAMES,7); salva(Image.fromarray(cv2.cvtColor(c.read()[1],cv2.COLOR_BGR2RGB)),'video-nuee',1540)
    if not solo or 'galleria' in solo:
        for _,file in GALLERIA:
            for f in file:
                for n,k,_ in f:
                    im=foto(k); salva(im,n,lato_h=600,q=78); im.thumbnail((1800,1800),Image.LANCZOS); salva(im,n+'-g',q=80)
