# tutte le icone: 16-48 disegnate a mano sui pixel, da 64 in su la medaglia calcolata, 180 a tutto quadro per l'iPhone
import json,os; from componi import *; import componi; from piccole import disegna,cerca
D=os.environ.get('USCITA','uscita'); os.makedirs(D,exist_ok=True); T={int(k):v for k,v in json.load(open('piccole.json')).items()}
def riduci(q,n,nit=.25):
    a=np.array(q).astype(np.float32)/255; al=a[...,3:]; p=(a[...,:3]**2.2)*al; p=cv2.resize(p,(n,n),interpolation=cv2.INTER_AREA); al=cv2.resize(al,(n,n),interpolation=cv2.INTER_AREA)[...,None]; c=np.clip(p/np.maximum(al,1e-3),0,1)**(1/2.2); b=cv2.GaussianBlur(c,(0,0),.8); c=np.clip(c+nit*(c-b),0,1); return Image.fromarray((np.dstack([c,al[...,0]])*255+.5).astype(np.uint8))
P={n:disegna(n,*T[n]) for n in (16,20,24,32,48)}
P[64]=riduci(medaglia(.82,.003),64); P[96]=riduci(medaglia(.81,.002),96); P[192]=riduci(medaglia(.80),192,.2); P[512]=riduci(medaglia(.80),512,.1)
_t=componi.tono; componi.tono=lambda *a,**k:(lambda r:(r[0],np.ones_like(r[1])))(_t('pieno.png',2.0)); Q=componi.medaglia(.80); Q=Q.convert('RGB'); P[180]=Q.resize((180,180),Image.LANCZOS); Q.save('pieno_logo.png')
if __name__=='__main__':
    for n in (48,96,192,512): P[n].save(f'{D}/icona-{n}.png',optimize=True)
    P[180].save(f'{D}/icona-180.png',optimize=True)
    im=[P[n] for n in (48,32,24,20,16)]; im[0].save(f'{D}/icona.ico',format='ICO',sizes=[(i.width,i.width) for i in im],append_images=im[1:])
    for f in sorted(os.listdir(D)): print(f,os.path.getsize(f'{D}/{f}'))
    i=Image.open(f'{D}/icona.ico'); print('ico',sorted(i.ico.sizes())); ok=all(np.array_equal(np.array(i.ico.getimage((n,n)).convert('RGBA')),np.array(P[n])) for n in (16,20,24,32,48)); print('dentro il .ico le immagini sono quelle disegnate:',ok)
    g=Image.new('RGB',(1500,540),(40,40,42)); g.paste(P[512],(10,14),P[512]); m=Image.new('L',(1024,1024),0)
    from PIL import ImageDraw; ImageDraw.Draw(m).rounded_rectangle((0,0,1023,1023),radius=230,fill=255); q=Image.open('pieno_logo.png').resize((512,512),Image.LANCZOS); g.paste(q,(540,14),m.resize((512,512),Image.LANCZOS)); x=1080
    for n in (192,96,64,48,32,24,20,16): g.paste(P[n],(x,20 if n==192 else 230),P[n]); x+=0 if n==192 else n+12
    g.save('/tmp/icone.png')
