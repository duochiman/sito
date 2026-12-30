# dai fotogrammi al filmato: pareggia la nitidezza (le immagini intermedie sono un filo piu' morbide di quelle vere) e codifica. codifica.py o|v cartella uscita.mp4 crf [preset]
import sys,subprocess,json,glob; arg=sys.argv[:]; sys.argv=['x',arg[1],'/tmp/x']; exec(open('/home/claude/meta30/sintesi.py').read().split("if __name__")[0]); D,U,CRF=arg[2],arg[3],arg[4]; PRE=arg[5] if len(arg)>5 else 'slow'; w,h=(540,960) if V else (1120,630)
lap=lambda a:cv2.Laplacian(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY),cv2.CV_32F).var(); S={}; C2={}
for f in glob.glob(D+'/coppie_*.json'): C2.update(json.load(open(f)))
def nit(k):
    if k not in S: S[k]=lap(cv2.imread(veri[k]))
    return S[k]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r','60','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p','-c:v','libx264','-profile:v','high','-preset',PRE,'-crf',CRF,'-g','15','-bf','2','-x264-params','aq-mode=3:aq-strength=0.9:deblock=-1,-1','-colorspace','bt709','-color_primaries','bt709','-color_trc','iec61966-2-1','-movflags','+faststart',U],stdin=subprocess.PIPE); L=[]
for i in range(N):
    a=cv2.imread(f'{D}/{i:03d}.png'); g,q=C2.get(str(i),[None,None]); x=min(87,pos(i)); k=0.
    if g is not None and q>g and .02<=(x-g)/(q-g)<=.98:
        t=(x-g)/(q-g); vuole=nit(g)*(1-t)+nit(q)*t; ha=lap(a); 
        if ha<vuole*.985: # si cerca la quantita' che riporta la nitidezza a quella delle immagini vere, senza esagerare
            m=cv2.GaussianBlur(a,(0,0),.8).astype(np.float32); f=a.astype(np.float32); lo,hi=0.,.9
            for _ in range(6):
                k=(lo+hi)/2; b=np.clip(f+k*(f-m),0,255); lo,hi=(k,hi) if lap(b.astype(np.uint8))<vuole else (lo,k)
            a=np.clip(f+k*(f-m)+.5,0,255).astype(np.uint8)
    L.append(k); p.stdin.write(a.tobytes())
p.stdin.close(); p.wait(); print(U,round(os.path.getsize(U)/1e6,2),'MB; nitidezza aggiunta media',round(float(np.mean(L)),2),'massima',round(max(L),2))
