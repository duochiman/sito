# Genera le pagine del sito. Uso: python3 genera.py <cartella> [--online | --anteprima] [--html]
#   --online: il sito vero, su duochiman.com (visibile ai motori di ricerca). --anteprima: la copia da mostrare a Marco prima di pubblicare, nascosta ai motori di ricerca e con un cartellino. Di solito lo chiama pubblica.sh
#   --html mette .html nei collegamenti (per guardare le pagine fuori da GitHub)
import sys,re,json,shutil,pathlib,html
D=pathlib.Path(sys.argv[1]); ONLINE='--online' in sys.argv; PROVA='--anteprima' in sys.argv; HTML='--html' in sys.argv; Q=pathlib.Path(__file__).parent
SITO='https://duochiman.com'
NO='' if ONLINE else '<!-- copia di prova: non va nei motori di ricerca -->\n<meta name="robots" content="noindex">\n'
# le icone del sito (sorgente/favicon/leggimi.txt): il numero dopo ?v= cambia quando cambia il disegno, se no i browser tengono quella vecchia per settimane
import hashlib
def ic(f): return f'img/{f}?v='+hashlib.md5((D/'img'/f).read_bytes()).hexdigest()[:6]
ICONE=f'<link rel="icon" href="{ic("icona.ico")}" sizes="16x16 20x20 24x24 32x32 48x48"><link rel="icon" type="image/png" href="{ic("icona-96.png")}" sizes="96x96"><link rel="icon" type="image/png" href="{ic("icona-192.png")}" sizes="192x192"><link rel="apple-touch-icon" href="{ic("icona-180.png")}"><meta name="apple-mobile-web-app-title" content="Duo Chiman">'   # l'ultimo e' il nome sotto l'icona se uno mette il sito fra le app dell'iPhone (documentazione Apple, «Configuring Web Applications»)
CARTELLINO='<div style="position:fixed;left:8px;bottom:8px;z-index:999;padding:3px 9px;border-radius:99px;background:#62161a;color:#f5efe4;font:600 11px/1.5 system-ui,sans-serif;letter-spacing:.04em;opacity:.85;pointer-events:none" aria-hidden="true">Anteprima</div>\n' if PROVA else ''   # per non confondere l'anteprima con il sito vero, soprattutto sul telefono, dove l'indirizzo si vede a meta'
VOCI=[('chi-siamo','Il Duo'),('progetti','Progetti'),('discografia','Discografia'),('concerti','Concerti'),('media','Media'),('app','L’App'),('contacts','Contatti')]
RETI='<a class="tasto" href="https://www.instagram.com/duochiman">Instagram</a><a class="tasto" href="https://www.youtube.com/@duochiman">YouTube</a><a class="tasto" href="https://www.facebook.com/share/1D6CiiQRPR/">Facebook</a>'
INVITO='<section class="invito"><div class="largo sale"><h2>Per proposte e collaborazioni, scriveteci</h2><a class="tasto pieno" href="mailto:duochiman@gmail.com">duochiman@gmail.com</a></div></section>'
# GitHub tiene i file in memoria dieci minuti: il numero dopo ?v= cambia quando cambia il file, così nessuno vede pezzi vecchi e nuovi insieme
V={f:hashlib.md5((Q/f).read_bytes()).hexdigest()[:8] for f in ('stile.css','sito.js','apertura.js','nuvola.js','corde.js','filmato.js','nastro/partitura.js','nastro/nastro.js')}
# dalla soglia si entra senza stacco: dove il browser lo sa fare la foto resta ferma e cambia solo quello che c'è intorno
PASSA='<style>@media (prefers-reduced-motion:no-preference){@view-transition{navigation:auto}}</style>\n'
def ico(n):
    s=(Q/f'icone/{n}.svg').read_text(encoding='utf-8'); return '<svg width="20" height="20" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true">'+''.join(re.findall(r'<path[^>]*/>',s))+'</svg>'
SOCIAL=''.join(f'<a href="{h}" aria-label="{a}" title="{n}">{ico(i)}</a>' for i,n,h,a in (('instagram','Instagram','https://www.instagram.com/duochiman','Il Duo Chiman su Instagram'),('youtube','YouTube','https://www.youtube.com/@duochiman','Il Duo Chiman su YouTube'),('facebook','Facebook','https://www.facebook.com/share/1D6CiiQRPR/','Il Duo Chiman su Facebook'),('envelope','duochiman@gmail.com','mailto:duochiman@gmail.com','Scrivi a duochiman@gmail.com')))
LUCE='<dialog id="luce"><div></div><button aria-label="Chiudi">×</button><button class="prec" aria-label="Foto precedente">‹</button><button class="succ" aria-label="Foto successiva">›</button></dialog>'

# ogni pagina italiana ne genera una inglese, nella cartella en: testi in inglese.json, indirizzi in SLUG
SLUG={'index':'','home':'home','app':'app','chi-siamo':'the-duo','progetti':'programmes','discografia':'discography','concerti':'concerts','media':'media','organizzatori':'presenters','contacts':'contact','privacy-policy':'privacy'}
ING=json.loads((Q/'inglese.json').read_text(encoding='utf-8')); DIZ=ING['traduzioni']; UGUALI=set(ING['uguali']); MANCA={}
MESI=dict(zip('gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre'.split(),'January February March April May June July August September October November December'.split()))
def tr(x,dove='',avvisa=True):
    k=re.sub(r'\s+',' ',x).strip()
    if not re.search('[A-Za-zÀ-ú]',k): return x
    d=re.fullmatch(r'(\d+) ([a-z]+)( \d{4})?',k)
    q=re.fullmatch(r'JPG, (\d+),(\d) MB',k); o=re.fullmatch(r'ore (\d+)(?:\.(\d\d))?',k)
    if q: v=f'JPG, {q[1]}.{q[2]} MB'
    elif o: v=f'{(int(o[1])-1)%12+1}{":"+o[2] if o[2] else ""} {"am" if int(o[1])<12 else "pm"}'
    elif d and d[2] in MESI: v=f'{d[1]} {MESI[d[2]]}{d[3] or ""}'
    elif k in DIZ: v=DIZ[k]
    elif k+'.' in DIZ: v=DIZ[k+'.'].rstrip('.')
    elif k in UGUALI or not avvisa: v=k
    else: MANCA.setdefault(k,dove); v=k
    return x[:len(x)-len(x.lstrip())]+v+x[len(x.rstrip()):]
def tr_dati(v):
    if isinstance(v,dict): return {k:(w if k in ('@id','@type','@context','url','image','logo','sameAs','email','d','b','startDate','endDate','availability','price','priceCurrency','datePublished') else tr_dati(w)) for k,w in v.items()}
    return [tr_dati(w) for w in v] if isinstance(v,list) else tr(v,avvisa=False) if isinstance(v,str) else v
def su(t):   # gli indirizzi dei file, visti da una cartella più in basso
    t=re.sub(r'((?:src|srcset|poster|href)=")(img/|font/|video/|film/|stile\.css|sito\.js|apertura\.js|nuvola\.js|corde\.js|filmato\.js|nastro/)',r'\1../\2',t); return re.sub(r'(srcset="[^"]*?, )(img/)',r'\1../\2',t)
def inglese(t,nome):
    def tag(m):
        g=m[0]
        def at(a): return f'{a[1]}="{html.escape(tr(html.unescape(a[2]),nome),True)}"'
        if g.startswith('<meta'):
            if re.search('name="description"|og:title|og:description',g): g=re.sub(r'(content)="([^"]*)"',at,g)
        else: g=re.sub(r'(?<=\s)(alt|aria-label|title|data-fatto|data-ferma)="([^"]+)"',at,g)
        return g
    fuori=[]
    for q in re.split(r'(<script.*?</script>|<style.*?</style>|<[^>]+>)',t,flags=re.S):
        if q.startswith('<script'):
            j=re.fullmatch(r'(<script type="application/(?:ld\+)?json"[^>]*>)(.*)(</script>)',q,re.S); fuori.append(j[1]+json.dumps(tr_dati(json.loads(j[2])),ensure_ascii=False)+j[3] if j else q)
        elif q.startswith('<'): fuori.append(re.sub(r'<.*>',tag,q,flags=re.S))
        else: fuori.append(html.escape(tr(html.unescape(q),nome),False))
    t=''.join(fuori); v=SLUG[nome]
    t=t.replace('<html lang="it">','<html lang="en" data-radice="../">').replace('content="it_IT"','content="en_GB"')
    t=su(t)
    via='' if nome=='index' else nome; t=t.replace(f'<link rel="canonical" href="{SITO}/{via}">',f'<link rel="canonical" href="{SITO}/en/{v}">').replace(f'<meta property="og:url" content="{SITO}/{via}">',f'<meta property="og:url" content="{SITO}/en/{v}">')
    t=re.sub(r'<a class="lingua"[^>]*>EN</a>',f'<a class="lingua" href="../{via}" lang="it" hreflang="it" aria-label="IT, versione italiana">IT</a>',t)
    return re.sub(r'href="('+'|'.join(k for k in SLUG if k!='index')+r')(#[\w-]+)?"',lambda m:f'href="{SLUG[m[1]]}{m[2] or ""}"',t)
def pagina(nome,titolo,descr,corpo,dati=None,script='',foto=None,og='anteprima',nuda=False,testa=''):   # og: l'immagine che si vede quando il collegamento viene condiviso; nuda: senza menu e senza piede
    via='' if nome=='index' else nome
    nav=''.join(f'<a href="{h}"'+(' aria-current="page"' if h==nome else '')+f'>{t}</a>' for h,t in VOCI)+(lingua:=f'<a class="lingua" href="en/{SLUG[nome]}" lang="en" hreflang="en" aria-label="EN, English version">EN</a>')
    ld=''.join(f'<script type="application/ld+json">{json.dumps(d,ensure_ascii=False)}</script>\n' for d in (dati or []))
    pre=''.join(f'<link rel="preload" as="image" href="img/{f}.webp" media="{m}" fetchpriority="high">\n' for f,m in (zip(foto,('(min-width:861px)','(max-width:860px)')) if foto else []))
    e=html.escape
    interno=corpo.strip().replace('{LINGUA}',lingua)+script if nuda else f'''<nav id="nav"><div class="largo"><a href="home" aria-label="Duo Chiman, pagina iniziale"><img src="img/logo_o.webp" alt="Duo Chiman, saxofono e pianoforte" width="900" height="224"></a>
<button id="apri" aria-label="Apri il menu" aria-expanded="false"><svg width="26" height="26" viewBox="0 0 26 26" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3 8h20M3 18h20"/></svg></button>
<div>{nav}</div></div></nav>
{corpo.strip() if '<main' in corpo else '<main>'+chr(10)+corpo.strip()+chr(10)+'</main>'}
<footer><div class="largo"><p>© <span id="anno">2026</span> Duo Chiman. All rights reserved.</p><div class="social">{SOCIAL}</div><span class="piede"><a href="organizzatori">Per chi organizza</a><a href="privacy-policy">Privacy</a></span></div></footer>
<script src="sito.js?v={V["sito.js"]}" defer></script>{script}'''
    t=f'''<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titolo,False)}</title>
<meta name="description" content="{e(descr)}">
{NO}<link rel="canonical" href="{SITO}/{via}">
<link rel="alternate" hreflang="it" href="{SITO}/{via}"><link rel="alternate" hreflang="en" href="{SITO}/en/{SLUG[nome]}"><link rel="alternate" hreflang="x-default" href="{SITO}/{via}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Duo Chiman"><meta property="og:locale" content="it_IT">
<meta property="og:title" content="{e(titolo)}"><meta property="og:description" content="{e(descr)}">
<meta property="og:url" content="{SITO}/{via}"><meta property="og:image" content="{SITO}/{ic(og+".jpg")}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#090807">
{ICONE}
<script>document.documentElement.classList.add('js')</script>
<link rel="preload" as="font" type="font/woff2" href="font/fraunces.woff2" crossorigin><link rel="preload" as="font" type="font/woff2" href="font/inter.woff2" crossorigin>
{pre}<link rel="stylesheet" href="stile.css?v={V["stile.css"]}">
{testa}{ld}</head>
<body>
{interno}
{CARTELLINO}</body>
</html>
'''
    if HTML: t=re.sub(r'href="('+'|'.join(k for k in SLUG if k!='index')+r')(#[\w-]+)?"',lambda m:f'href="{m[1]}.html{m[2] or ""}"',t)
    t=re.sub(r'(?<=[Oo]p\.) (?=94)','\u00a0',t)   # il numero d'opera non va a capo da solo
    (D/f'{nome}.html').write_text(t,encoding='utf-8')
    (D/'en').mkdir(exist_ok=True); (D/f'en/{SLUG[nome] or "index"}.html').write_text(re.sub(r'(?<=[Oo]p\.) (?=94)','\u00a0',inglese(t,nome)),encoding='utf-8')

MIS={}
def mis(n):
    if n not in MIS:
        from PIL import Image
        MIS[n]=Image.open(D/f'img/{n}.webp').size
    return 'width="%d" height="%d"'%MIS[n]
SCRITTA=(Q/'metamorfosi.svg.txt').read_text(encoding='utf-8')
MET=f'<span class="fuori">Metamorfosi Sonore</span>{SCRITTA}'
def quadro(img,tel,alt,extra=''): return f'<picture><source media="(max-width:860px)" srcset="img/{tel}.webp" {mis(tel)}><img src="img/{img}.webp" alt="{alt}" {mis(img)} {extra}></picture>'
def testata(titolo,testo,img,tel,alt,f='50% 40%',m='50% 30%',larga='74%',classe=''):
    return f'<header class="testata{" "+classe if classe else ""}" style="--l:{larga}">'+quadro(img,tel,alt,f'fetchpriority="high" style="--f:{f};--m:{m}"')+f'<div class="largo"><h1>{titolo}</h1>{testo if testo.startswith("<") or not testo else "<p>"+testo+"</p>"}</div></header>'

# scene calcolate prima: una cartella di fotogrammi numerati, in film/
def film(n,alt,posa,mano=False,giro='',cop='.5,.5',vede='',prima=False,cala=False,fondo=False,video=False):   # fondo: c'è anche la profondità di ogni fotogramma, e corde.js disegna le posizioni intermedie; video: c'è un filmato a 60 immagini al secondo (filmato.mp4, filmato-v.mp4), e lo guida filmato.js
    from PIL import Image
    c=f'film/{n}'; b=(Q if (Q/c).is_dir() else D)/c; N=len(list(b.glob('[0-9]*.webp'))); posa=posa if posa>=0 else N-1; w,h=Image.open(b/f'{posa:03d}.webp').size; v=b.parent/(b.name+'-v'); tel=f' data-tel="{c}-v" data-ntel="{len(list(v.glob("[0-9]*.webp")))}"' if v.is_dir() and not mano else ''
    ver=hashlib.md5(b''.join((b/f).read_bytes() for f in ('filmato.mp4','filmato-v.mp4'))).hexdigest()[:6] if video else ''   # se il filmato cambia, cambia l'indirizzo: nessuno vede quello vecchio
    return f'<section class="film{" mano" if mano else ""}"{f' style="--giro:{giro}"' if giro else ""}><div class="tenuto"><img class="posa" src="{c}/{posa:03d}.webp" alt="{alt}" width="{w}" height="{h}" {'fetchpriority="high"' if prima else 'loading="lazy"'}><canvas data-film="{c}" data-n="{N}"{tel}{' data-guida="mano"' if mano else ""} data-cop="{cop}"{f' data-vede="{vede}"' if vede else ""}{' data-cala="1"' if cala else ""}{' data-fondo' if fondo else ""}{f' data-video="{c}/filmato" data-ver="{ver}"' if video else ""} aria-hidden="true"></canvas></div></section>\n'

# ---------------------------------------------------------------- concerti
CONC=[(2027,[('2027-02-13','13 febbraio','Teatro Tenda, Melograni Martino, Monteroni di Lecce','IX stagione concertistica «Opera Prima», organizzata dall’omonima associazione musicale di Arnesano'),
('2027-02-20','20 febbraio','Auditorium Carlo Azeglio Ciampi, Università della Tuscia, Viterbo','Stagione concertistica dell’Università degli Studi della Tuscia'),
('2027-08-05','5 agosto','Barletta Piano Festival','Organizzato dagli Amici della Musica «Mauro Giuliani» di Barletta'),
('2027-09-11','11 settembre','Museo Castromediano, Lecce','Stagione concertistica «Musica al Museo», organizzata dall’Associazione Mozart Italia di Lecce'),
('2027-10-28','28 ottobre','Oratorio del Gonfalone, Roma','Stagione musicale dell’Oratorio del Gonfalone')]),
(2026,[('2026-10-03','3 ottobre','Museo Castromediano, Lecce','Stagione concertistica «Musica al Museo», organizzata dall’Associazione Mozart Italia di Lecce'),
('2026-08-01','1 agosto','Festival del Capo di Leuca','Rassegna cameristica internazionale, organizzata dall’associazione Eleusi APS'),
('2026-05-17','17 maggio','Palazzo Baronale, Torchiara (SA)','Festival «Primavera Musicale a Palazzo Baronale», organizzato dalla Società Italiana della Musica da Camera di Casal Velino (SA)')]),
(2025,[('2025-12-09','9 dicembre','Auditorium Nino Rota, Bari','Conservatorio «Niccolò Piccinni» di Bari'),
('2025-12-03','3 dicembre','Auditorium Santa Chiara, Foggia','Rassegna «Musica Civica Young», organizzata dall’associazione Musica Civica con la Camerata Musicale Barese'),
('2025-11-23','23 novembre','Palazzo Vives-Frisari, Bisceglie','Organizzato dall’Associazione Artevives'),
('2025-11-09','9 novembre','Il Palco in una Stanza, Manfredonia','Rassegna «Concerti d’autunno»'),
('2025-11-08','8 novembre','Museo Castromediano, Lecce','Stagione concertistica «Musica al Museo», organizzata dall’Associazione Mozart Italia di Lecce'),
('2025-06-21','21 giugno','Sala Giardino, Lecce','55ª stagione concertistica «Classica d’Estate», organizzata dalla Camerata Musicale Salentina di Lecce')])]
# l'ora, quando si sa: 13/2 alle 19 (comunicati di ottobre, confermato da Marco l'1/1/2027), 20/2 dal programma dell'Università della Tuscia. Le altre si aggiungono qui, come '20' o '20.30'
ORE={'2027-02-13':'19','2027-02-20':'17'}
# dove si comprano i biglietti: fa comparire il pulsante nel riquadro del prossimo concerto, il collegamento nell'elenco e «offers» nei dati per Google. 13/2: link mandato da Marco il 31/12/2026
BIGLIETTI={'2027-02-13':'https://www.vivaticket.com/it/ticket/stagione-concertistica-26-27-presentazione-del-festival-di-pasqua/329230'}
# concerti a ingresso libero (11/9: Marco, 1/1/2027): la scritta prende il posto del pulsante, e per Google il prezzo e' 0
LIBERI={'2027-09-11'}
ora=lambda d:f'ore {ORE[d]}' if d in ORE else ''
def lista(v,extra=''): return f'<ul class="lista"{extra}>'+''.join(f'<li data-d="{d}"><time datetime="{d}">{g}{f" <small>{ora(d)}</small>" if ora(d) else ""}</time><div><b>{l}</b><span>{t}</span>{f'<a class="biglietti" href="{BIGLIETTI[d]}">Biglietti</a>' if d in BIGLIETTI else '<em class="libero">Ingresso libero</em>' if d in LIBERI else ''}</div></li>' for d,g,l,t in v)+'</ul>'
# dati per i motori di ricerca: luogo, città, provincia
SEDE={'2027-02-13':('Teatro Tenda, Melograni Martino','Monteroni di Lecce','LE'),'2027-02-20':('Auditorium Carlo Azeglio Ciampi, Università degli Studi della Tuscia','Viterbo','VT'),'2027-08-05':('Barletta','Barletta','BT'),'2027-09-11':('Museo Castromediano','Lecce','LE'),'2027-10-28':('Oratorio del Gonfalone','Roma','RM')}
# chi organizza, e il suo sito se lo conosciamo: lo chiede Google (avviso di Search Console del 31/12/2026: endDate, organizer, offers). Solo nomi che si leggono anche nella pagina.
# «offers» (biglietti) si aggiunge quando c'e' il link di vendita di quel concerto o si sa che l'ingresso e' libero: niente prezzi inventati
ORG={'2027-02-13':('Associazione Musicale «Opera Prima»','http://www.stagioneconcertisticaoperaprima.com/'),'2027-02-20':('Università degli Studi della Tuscia','https://www.unitus.it/'),'2027-08-05':('Amici della Musica «Mauro Giuliani»',''),'2027-09-11':('Associazione Mozart Italia di Lecce',''),'2027-10-28':('Oratorio del Gonfalone','https://www.oratoriogonfalone.eu/')}
FUTURI=CONC[0][1]
DATE=[{'d':d,'g':f'{g} {d[:4]}','h':ora(d),'l':l,'t':t,'b':BIGLIETTI.get(d,''),'f':'Ingresso libero' if d in LIBERI else ''} for d,g,l,t in FUTURI]
PROSSIMI=f'<script type="application/json" id="prossimi">{json.dumps(DATE,ensure_ascii=False)}</script>'
PROSSIMO=f'<div class="grande sale" data-p><b><span data-v="g">{DATE[0]["g"]}</span> <small data-v="h">{DATE[0]["h"]}</small></b><p><strong data-v="l">{DATE[0]["l"]}</strong><span data-v="t">{DATE[0]["t"]}</span></p><a class="tasto scuro" data-b href="{DATE[0]["b"] or "concerti"}"{"" if DATE[0]["b"] else " hidden"}>Biglietti</a><em class="libero" data-v="f">{DATE[0]["f"]}</em></div>'
# l'anno su un pentagramma: l'anno come indicazione di tempo, ogni concerto una nota; la doppia stanghetta chiude gli anni finiti
SEGNI=json.loads((Q/'segni.json').read_text())
NOTE={2027:(1,3,5,4,7),2026:(2,5,3),2025:(0,2,3,5,6,4)}   # altezze, dal concerto più vecchio al più recente: 0 è il rigo in basso
def rigo(anno,conc,finito):
    import datetime as D
    W=430; v=sorted(conc); x0,x1,passo=86,(398 if finito else 404),19
    X=[x0+((D.date.fromisoformat(d)-D.date(anno,1,1)).days/365)*(x1-x0) for d,*_ in v]
    for i in range(1,len(X)): X[i]=max(X[i],X[i-1]+passo)
    X[-1]=min(X[-1],x1)
    for i in range(len(X)-2,-1,-1): X[i]=min(X[i],X[i+1]-passo)
    g=lambda n,x,y,c='':f'<path{c} transform="translate({x:.1f} {y:.1f})" d="{SEGNI[n]["d"]}"/>'
    a=str(anno); larg=lambda s:sum(SEGNI[c]['w'] for c in s); lt=max(larg(a[:2]),larg(a[2:]))
    def cifre(s,y):
        x=34+(lt-larg(s))/2; f=''
        for c in s: f+=g(c,x,y); x+=SEGNI[c]['w']
        return f
    fuori=f'<svg class="rigo sale{" finito" if finito else ""}" viewBox="0 -34 {W} 112" aria-hidden="true"><defs><linearGradient id="r{anno}"><stop offset=".72" stop-color="#dec799" stop-opacity="{".5" if finito else ".62"}"/><stop offset="1" stop-color="#dec799" stop-opacity="{".5" if finito else "0"}"/></linearGradient></defs>'
    fuori+=f'<g class="linee" fill="url(#r{anno})">'+''.join(f'<rect x="0" y="{y-.45}" width="{W-.6 if finito else W}" height=".9"/>' for y in range(0,50,10))+'</g>'
    fuori+=g('chiave',2,30,' class="segno"')+f'<g class="anno-c">{cifre(a[:2],10)}{cifre(a[2:],30)}</g>'
    if finito: fuori+=f'<g class="fine"><rect x="{W-9}" y="-.45" width="1.5" height="40.9"/><rect x="{W-5}" y="-.45" width="5" height="40.9"/></g>'
    # le note dello stesso mese hanno la stanghetta in comune
    gr=[]
    for i,(d,*_) in enumerate(v):
        if gr and v[gr[-1][-1]][0][:7]==d[:7]: gr[-1].append(i)
        else: gr.append([i])
    P=NOTE[anno]; T=SEGNI['testa']['w']; n=0
    for q in gr:
        su=sum(P[i] for i in q)/len(q)<4; Y=[40-5*P[i] for i in q]; sx=[X[i]+(T-.7 if su else .7) for i in q]
        cima=[y-34 for y in Y] if su else [y+34 for y in Y]
        if len(q)>1:
            m=(cima[-1]-cima[0])/(sx[-1]-sx[0])*.5; b=min(c-m*(s-sx[0]) for c,s in zip(cima,sx)) if su else max(c-m*(s-sx[0]) for c,s in zip(cima,sx)); cima=[b+m*(s-sx[0]) for s in sx]
        for k,i in enumerate(q):
            y0,y1=(cima[k],Y[k]-1.6) if su else (Y[k]+1.6,cima[k]); trave=''
            if k+1<len(q):
                a1,a2=sx[k]-.7,sx[k+1]+.7; h=4.6 if su else -4.6; trave=f'<path d="M{a1:.1f} {cima[k]:.1f}L{a2:.1f} {cima[k+1]:.1f}V{cima[k+1]+h:.1f}L{a1:.1f} {cima[k]+h:.1f}Z"/>'
            fuori+=f'<g class="nt" data-d="{v[i][0]}" style="--i:{n}"><rect x="{sx[k]-.7:.1f}" y="{min(y0,y1):.1f}" width="1.4" height="{abs(y1-y0):.1f}"/>{g("testa",X[i],Y[k])}{trave}</g>'; n+=1
    return fuori+'</svg>'
GRUPPO={"@context":"https://schema.org","@type":"MusicGroup","@id":SITO+"/#duo","name":"Duo Chiman","alternateName":"duo CHIMAN","url":SITO+"/","email":"duochiman@gmail.com","image":SITO+"/img/anteprima.jpg","logo":SITO+"/img/icona-512.png","description":"Duo di saxofono e pianoforte formato da Marco Mancini e Camilla Chiga.","genre":["Musica classica","Musica da camera"],"award":["Primo Premio Assoluto, Concorso Internazionale di Musica da Camera di Magliano Sabina, 2026","Primo Premio Assoluto, Concorso Musicale Internazionale «Don Vincenzo Vitti» di Castellana Grotte, 2026"],"member":[{"@type":"Person","name":"Marco Mancini","description":"Saxofono"},{"@type":"Person","name":"Camilla Chiga","description":"Pianoforte"}],"sameAs":["https://www.instagram.com/duochiman","https://www.youtube.com/@duochiman","https://www.facebook.com/share/1D6CiiQRPR/"]}
EVENTI=[{"@context":"https://schema.org","@type":"MusicEvent","name":"Duo Chiman, saxofono e pianoforte","startDate":d,"endDate":d,"eventStatus":"https://schema.org/EventScheduled","eventAttendanceMode":"https://schema.org/OfflineEventAttendanceMode","location":{"@type":"Place","name":SEDE[d][0],"address":{"@type":"PostalAddress","addressLocality":SEDE[d][1],"addressRegion":SEDE[d][2],"addressCountry":"IT"}},"performer":{"@type":"MusicGroup","name":"Duo Chiman","url":SITO+"/"},"organizer":{"@type":"Organization","name":ORG[d][0],**({"url":ORG[d][1]} if ORG[d][1] else {})},**({"offers":{"@type":"Offer","url":BIGLIETTI[d],"availability":"https://schema.org/InStock"}} if d in BIGLIETTI else {"offers":{"@type":"Offer","price":"0","priceCurrency":"EUR","availability":"https://schema.org/InStock"}} if d in LIBERI else {}),"description":t.rstrip('.'),"image":SITO+"/img/anteprima.jpg"} for d,g,l,t in FUTURI]

# ---------------------------------------------------------------- elenchi
LUOGHI=[('In duo',[('Camerata Musicale Barese','Bari'),('Camerata Musicale Salentina','Lecce'),('Museo Castromediano','Lecce, Associazione Mozart Italia'),('Festival del Capo di Leuca','Associazione Eleusi'),('Primavera Musicale a Palazzo Baronale','Torchiara (SA)'),('Associazione Artevives','Bisceglie, Palazzo Vives-Frisari'),('Musica Civica','Foggia, Auditorium Santa Chiara'),('Auditorium Nino Rota','Bari'),('Concerti d’autunno','Manfredonia, Il Palco in una Stanza'),('Associazione Musicale «Opera Prima»','Monteroni di Lecce, 2027'),('Università della Tuscia','Viterbo, 2027'),('Barletta Piano Festival','Barletta, 2027'),('Oratorio del Gonfalone','Roma, 2027')]),
('Singolarmente',[('Teatro Petruzzelli','Bari'),('Accademia Filarmonica','Roma'),('Società Umanitaria','Milano'),('Istituto Francese','Napoli'),('Teatro Van Westerhout','Mola di Bari'),('Istituto Pontificio di Musica Sacra','Roma'),('Accademia Musicale Pescarese','Pescara'),('Amici della Musica','Foggia, Lucera e Caserta'),('Il Tempietto','Roma'),('Festival San Giacomo','Bologna'),('Scriabin Concert Series','Grosseto'),('FuoriPiano Festival','Potenza'),('Monferrato Classic Festival','Quargnento')])]
PREMI=[('In duo',[('Concorso Internazionale di Musica da Camera','Magliano Sabina, Primo Premio Assoluto 2026'),('Concorso Musicale Internazionale «Don Vincenzo Vitti»','Castellana Grotte, Primo Premio Assoluto 2026')]),
('Singolarmente',[('Osimo Piano Hours Festival','Osimo (AN)'),('Città di Spoleto','Spoleto'),('Concorso Orchestra Ferruccio Busoni','Fucecchio (FI)'),('Premio Nazionale delle Arti','XIII edizione'),('G. Rospigliosi','Lamporecchio (PT)'),('Luigi Nono','Venaria Reale (TO)'),('Curci','Barletta'),('Premio Niccolò Piccinni','Bari'),('A. Zinetti','Sanguinetto (VR)'),('A.M.A. Calabria','Lamezia Terme (CZ)'),('Rovere d’Oro','San Bartolomeo al Mare (IM)')])]
def gruppi(v): return ''.join(f'<h3 class="gruppo sale">{g}</h3>{elenco(w)}' for g,w in v)
def elenco(v): return '<ul class="elenco sale">'+''.join(f'<li>{a}<span>{b}</span></li>' for a,b in v)+'</ul>'
def scorri(v): return '<div>'+''.join(f'<span{" aria-hidden=true" if i>=len(v) else ""}>{x}</span>' for i,x in enumerate(v+v))+'</div>'

# ---------------------------------------------------------------- la soglia: la foto con la cassaforte che si apre, il logo e due ingressi, il sito e l'app
CASSAFORTE='<img class="ferma" id="ferma" src="img/disco.webp" srcset="img/disco.webp 1300w, img/disco-g.webp 2100w" sizes="(max-aspect-ratio:95/100) 152vw, 85vw" alt="Marco apre una piccola cassaforte con dentro un violino e un flauto in miniatura, Camilla lo guarda con il sax soprano in mano" width="3024" height="2012" fetchpriority="high" decoding="sync">'
corpo=f'''
<main class="soglia" id="inizio">
  {CASSAFORTE}
  <canvas id="scena" aria-hidden="true"></canvas>
  <div class="insieme">
    <h1 class="marchio" data-luce><span class="alone"></span><img src="img/logo_v.webp" srcset="img/logo_v.webp 620w, img/logo_soglia.webp 1000w" sizes="(max-aspect-ratio:12/10) 62vw, 28vw" alt="Duo Chiman, saxofono e pianoforte" width="1000" height="849" fetchpriority="high"><i aria-hidden="true"><b></b><s></s></i></h1>
    <div class="ingressi"><a class="entra" href="home" data-luce><b></b><span>Entra</span></a><a class="verso-app" href="app" data-luce><b></b><span>Vai all’App</span></a></div>
  </div>
  {{LINGUA}}
  <script>
  {(Q/'soglia.js.txt').read_text(encoding='utf-8')}
  </script>
</main>
'''
SUBITO='<script type="speculationrules">{"prerender":[{"urls":["home","app"],"eagerness":"moderate"}]}</script>'   # chi si ferma su un pulsante trova la pagina già pronta (Chrome); gli altri la caricano al tocco
pagina('index','Duo Chiman, saxofono e pianoforte','Duo Chiman: Marco Mancini al saxofono e Camilla Chiga al pianoforte. Opere «riflesse» dalla vibrazione dell’oro e del legno: progetti, concerti e video.',corpo,
  [GRUPPO,{"@context":"https://schema.org","@type":"WebSite","name":"Duo Chiman","alternateName":"duo CHIMAN","url":SITO+"/"}],f'\n<script src="apertura.js?v={V["apertura.js"]}" defer></script>{SUBITO}',nuda=True,testa=PASSA)

# ---------------------------------------------------------------- pagina iniziale
corpo=f'''
<header class="eroe" id="inizio">
  {CASSAFORTE}
  <script>
  {(Q/'posto.js.txt').read_text(encoding='utf-8')}
  </script>
  <div class="largo">
    <h1><span>Duo</span> <span>Chiman</span></h1>
    <p class="nomi">Marco Mancini, saxofono<br>Camilla Chiga, pianoforte</p>
    <div class="riga"><a class="tasto pieno" href="media">Guarda e ascolta</a><a class="tasto" href="concerti">Tutti i concerti</a></div>
  </div>
</header>
<section class="duo" id="duo"><div class="largo">
  <div class="piani tre sale"><img src="img/blu.webp" alt="Camilla con il sax soprano e Marco con il contralto" {mis('blu')} loading="lazy"></div>
  <div class="sale"><h2>Opere <em>riflesse</em> dalla vibrazione dell’oro e del legno</h2>
  <p>Il duo nasce per proporre opere originali riadattate per saxofono e pianoforte. Da un lato rompe gli schemi abituali della tradizione, dall’altro rispecchia l’essenza della formazione.</p>
  <p>Due artisti che fanno dell’intensità e della profondità i propri alberi maestri, in cerca di una vibrante intesa con il pubblico. Hanno inciso per Da Vinci Classics, Digressione Music e Moto Armonico Records.</p>
  <a class="tasto altro" href="chi-siamo">Conosci il duo</a></div>
</div></section>
{film('pianoforte','Dentro un pianoforte a coda: il nome Duo Chiman in oro lucido sul telaio, fra le corde e il feltro rosso',-1,giro='175vh',cop='.28,.5',vede='.88',fondo=True)}<section class="scorre" aria-label="Dove hanno suonato e concorsi vinti">{scorri(['Camerata Musicale Barese','Camerata Musicale Salentina','Museo Castromediano di Lecce','Festival del Capo di Leuca','Palazzo Baronale di Torchiara','Teatro Petruzzelli di Bari','Accademia Filarmonica di Roma','Società Umanitaria di Milano','Istituto Francese di Napoli','Teatro Van Westerhout','Istituto Pontificio di Musica Sacra','Festival San Giacomo di Bologna','Accademia Musicale Pescarese'])}{scorri(['Musica da Camera di Magliano Sabina','Don Vincenzo Vitti di Castellana Grotte','Osimo Piano Hours Festival','Città di Spoleto','Ferruccio Busoni di Fucecchio','Premio Nazionale delle Arti','G. Rospigliosi di Lamporecchio','Luigi Nono di Venaria Reale','Curci di Barletta','Premio Niccolò Piccinni di Bari','A. Zinetti di Sanguinetto','A.M.A. Calabria','Rovere d’Oro'])}</section>
<section class="progetti" id="progetti"><div class="largo">
  <h2 class="sale">Programmi da concerto</h2>
  <div class="carte">
    <article class="carta tre sale"><img src="img/prog-oro.webp" alt="Un violino e un flauto in miniatura, illuminati d’oro dentro la cassaforte" {mis('prog-oro')} loading="lazy"><div><h3><a href="progetti#metamorfosi-sonore">{MET}</a></h3><p>Due celebri sonate trascritte dal duo: quella in La maggiore di César Franck, per sax contralto, e quella in Re maggiore op. 94 di Sergej Prokofiev, per sax soprano.</p></div></article>
    <article class="carta tre sale"><img src="img/prog-fogli.webp" alt="Camilla e Marco lanciano verso chi guarda i fogli di una partitura" {mis('prog-fogli')} loading="lazy"><div><h3><a href="progetti#reflects-francais">Reflects Français<br><em>dal Sogno alla Danza</em></a></h3><p>Il programma più virtuoso: «Nuée ardente» di Vincent David, la «Sonata à la manière de Francis Poulenc» di Wijnand van Klaveren e una trascrizione ardita, «Le Bœuf sur le toit» di Darius Milhaud.</p></div></article>
  </div>
</div></section>
<section class="concerti" id="concerti"><div class="largo">
  <figure class="sale"><img src="img/alto.webp" alt="Il duo in concerto al Museo Castromediano di Lecce, visto dall’alto: Camilla al pianoforte, la cordiera dorata, Marco al sax soprano" {mis('alto')} loading="lazy"></figure>
  <div>
    <h2 class="sale">Concerti</h2>
    {PROSSIMO}
    <h3 class="anno">Nel 2027</h3>{lista(FUTURI[1:],' data-futuri')}
    <a class="tasto altro" href="concerti">Tutti i concerti</a>
  </div>
</div></section>
<section class="contatti" id="contatti"><div class="largo sale"><img src="img/logo_v.webp" alt="Duo Chiman" width="620" height="526" loading="lazy"><h2>Per proposte e collaborazioni, scriveteci</h2><a class="tasto pieno" href="mailto:duochiman@gmail.com">duochiman@gmail.com</a></div></section>{PROSSIMI}
'''
pagina('home','Home | Duo Chiman, saxofono e pianoforte','Il Duo Chiman, Marco Mancini al saxofono e Camilla Chiga al pianoforte: i programmi da concerto, le prossime date e i premi.',corpo,[GRUPPO,*EVENTI],testa=PASSA+f'<script src="corde.js?v={V["corde.js"]}" defer></script>\n')

# ---------------------------------------------------------------- l'app: una pagina tutta sua
corpo=f'''
<section class="ascolta"><canvas id="spartito" data-v="{V["nastro/partitura.js"]}{V["nastro/nastro.js"]}" aria-hidden="true"></canvas><div class="largo">
  <div class="sale"><h1>La partitura prende vita mentre si suona</h1>
  <p>«Run, bird» dalla Fuzzy Bird Sonata di Takashi Yoshimatsu, fatto con la nostra app. L’azzurro è il saxofono, l’oro è il pianoforte: chi non legge la musica la può seguire lo stesso.</p>
  <div class="reti"><button class="tasto pieno" id="suona" data-ferma="Ferma l’audio">Ascolta</button><a class="tasto" href="https://www.instagram.com/reel/DhTD3UbIlE-/">Guarda il Reel</a></div></div>
  <div class="telefono tre sale"><video id="reel" src="video/run-bird.mp4" poster="img/run-bird.webp" muted loop playsinline preload="metadata" aria-label="Il duo suona Run, bird con la partitura illuminata"></video></div>
</div></section>
<section class="app" id="come-funziona"><div class="largo">
  <div class="testa sale"><h2>Video professionali, con estrema facilità</h2><p>Un’app per creare contenuti social eleganti: carichi una ripresa e la partitura, l’app le mette insieme, accende le note e prepara il video da pubblicare.</p></div>
  <div class="schermo sale" id="schermo">{quadro('app','app-tel','La schermata Pubblica dell’app, con l’anteprima del video e le scelte della regia','loading="lazy"')}</div>
  <div class="tappe">
    <div class="sale"><h3>Carica</h3><p>Il video del telefono e il PDF della partitura.</p></div>
    <div class="sale"><h3>Ascolta</h3><p>L’app trova il punto e segue la musica nota per nota. Tu correggi solo quello che non ti convince.</p></div>
    <div class="sale"><h3>Esporta</h3><p>Video, copertina e testo, pronti per Instagram.</p></div>
  </div>
  <div class="prova sale"><div><h3>In arrivo</h3><p style="margin-top:12px;color:#eadfd2">La stiamo provando sui nostri video. Quando sarà pronta, la troverai qui.</p></div>
  <div><a class="tasto pieno" href="https://www.instagram.com/duochiman">Guarda i nostri Reel</a></div></div>
</div></section>
'''
pagina('app','L’App | Duo Chiman','L’app del Duo Chiman unisce un video e la sua partitura: le note si accendono mentre si suona e il video è pronto da pubblicare.',corpo,testa=PASSA)

# ---------------------------------------------------------------- chi siamo
corpo=testata('Il Duo','','nero','nero-v','Camilla e Marco schiena contro schiena, in nero, con il sax contralto in primo piano','50% 22%','50% 12%','82%')+f'''
<section class="fascia"><div class="largo due">
  <p class="grandi sale">Formazione nata dal <em>riflesso</em> di opere originali riadattate per saxofono e pianoforte.</p>
  <div class="testo sale"><p>Il Duo Chiman, formato dalla pianista Camilla Chiga (2001) e dal sassofonista Marco Mancini (1998), nasce dal sodalizio artistico e professionale maturato all’interno del Conservatorio di Musica «Niccolò Piccinni» di Bari, istituzione presso la quale entrambi ricoprono incarichi di ruolo e accademici: dal 2025 Camilla Chiga presta servizio di ruolo in qualità di Maestro Collaboratore e dal 2026 Marco Mancini è docente titolare della cattedra di Saxofono principale.</p></div>
</div></section>
<section class="ritratti"><div class="largo">
  <figure class="sale"><img src="img/marco.webp" alt="Marco Mancini al sax contralto" {mis('marco')} loading="lazy"><figcaption><b>Marco Mancini</b>saxofono</figcaption></figure>
  <figure class="sale"><img src="img/camilla.webp" alt="Camilla Chiga sorride al pianoforte" {mis('camilla')} loading="lazy"><figcaption><b>Camilla Chiga</b>pianoforte</figcaption></figure>
</div></section>
{film('campana','La campana di un sax dorato, con il monogramma del duo inciso fra i fiori',12,mano=True,cop='.62,.82')}<section class="fascia curriculum"><div class="largo">
  <div class="voce sale"><h2>La ricerca</h2><div><p>L’attività artistica del Duo Chiman si fonda su un progetto di ricerca interpretativa e trascrittiva unico nel panorama cameristico italiano, volto alla riscoperta e alla valorizzazione dei grandi capolavori della letteratura classica originariamente concepiti per altri strumenti solisti, quali violino, flauto, clarinetto e ulteriori strumenti affini, adattati ed eseguiti attraverso le diverse taglie della famiglia dei Saxofoni.</p><p>Tale lavoro mira a restituire nuova veste timbrica e fedeltà strutturale a pagine cardine del repertorio cameristico, coniugando la profondità armonica e sinfonica del pianoforte con la duttilità espressiva e la cantabilità del saxofono, affiancando a questo percorso anche il repertorio originale dedicato alla formazione.</p></div></div>
  <div class="voce sale"><h2>Il disco</h2><div><p>A testimonianza di questa ricerca artistica, il 27 gennaio 2027 esce per l’etichetta discografica internazionale Da Vinci Classics il progetto matrice del duo, dedicato alla Sonata in La maggiore di César Franck (originariamente per violino e pianoforte) e alla Sonata in Re maggiore op. 94 di Sergej Prokofiev (originariamente per flauto e pianoforte), entrambe realizzate nella versione per saxofono e pianoforte.</p><p><a href="discografia">Stolen Voices, il disco</a></p></div></div>
  <div class="voce sale"><h2>I premi</h2><div><p>Nel corso del 2026 il Duo Chiman si è affermato in ambito concorsuale aggiudicandosi due Primi Premi Assoluti nella categoria musica da camera: il Primo Premio Assoluto al Concorso Internazionale di Musica da Camera di Magliano Sabina e il Primo Premio Assoluto al Concorso Musicale Internazionale «Don Vincenzo Vitti» di Castellana Grotte.</p></div></div>
  <div class="voce sale"><h2>I concerti</h2><div><p>L’attività concertistica vede il duo regolarmente ospite di prestigiose stagioni musicali, festival e istituzioni culturali su tutto il territorio nazionale.</p><p>Tra gli impegni più rilevanti si segnalano i concerti per la Camerata Musicale Barese a Bari, la Camerata Musicale Salentina a Lecce, il Festival da Camera del Capo di Leuca, l’Associazione Mozart Italia presso il Museo Sigismondo Castromediano di Lecce, la Stagione Concertistica dell’Università degli Studi della Tuscia a Viterbo, l’Associazione Musicale «Opera Prima» di Arnesano, la rassegna Primavera Musicale presso il Palazzo Baronale di Torchiara, l’Associazione Artevives di Bisceglie e il Barletta Piano Festival.</p></div></div>
</div></section>
<section class="fascia vino"><div class="largo"><h2 class="sale">Dove hanno suonato</h2>{gruppi(LUOGHI)}</div></section>
<section class="fascia"><div class="largo"><h2 class="sale">Concorsi vinti</h2>{gruppi(PREMI)}
  <div class="reti"><a class="tasto pieno" href="progetti">I loro progetti</a><a class="tasto" href="concerti">I concerti</a></div></div></section>
{INVITO}
'''
BIO=''.join(re.findall(r'<div class="testo sale">(.*?)</div>',corpo,re.S)[:1]+[re.sub(r'<p><a [^>]*>.*?</a></p>','',x) for x in re.findall(r'<div class="voce sale"><h2>[^<]*</h2><div>(.*?)</div></div>',corpo,re.S)])
pagina('chi-siamo','Il Duo: Marco Mancini e Camilla Chiga | Duo Chiman','Il curriculum del Duo Chiman: Camilla Chiga, pianoforte, e Marco Mancini, saxofono. Il disco per Da Vinci Classics, i premi del 2026, i concerti.',corpo,[GRUPPO],foto=('nero','nero-v'))

# ---------------------------------------------------------------- progetti
VIDEO_NUEE='ORq0XneJZQA'   # il codice del video di YouTube: quello dopo youtu.be/ . Se è vuoto la scena dice che il video sta arrivando
LOOP_NUEE='nuee'            # il tratto muto dietro la nube: video/nuee.mp4 (schermi larghi) e video/nuee-v.mp4 (telefono), fatti da nuee/monta.py. Se è vuoto c'è la foto
def lett(id_,img,et,piccolo=True): return f'<button class="lettore{" piccolo" if piccolo else ""}" data-yt="{id_}" aria-label="{et}"><i><img src="img/{img}.webp" alt="" width="508" height="904" loading="lazy"></i></button>'
NUEE=f'''<section class="scena nuvola" id="nuee-ardente" data-nube="film/nube/fumo"{f' data-clip="video/{LOOP_NUEE}"' if LOOP_NUEE else ''}><div class="palco">
  <div class="telo">{quadro('nube','nube-tel','Marco suona il sax contralto e Camilla al pianoforte alza un braccio, durante la registrazione','loading="lazy"')}{'<video muted loop playsinline preload="none" tabindex="-1" aria-hidden="true"></video>' if LOOP_NUEE else ''}</div>
  <canvas aria-hidden="true"></canvas>
  <div class="insegna"><p>Vincent David</p><h2><span>Nuée</span> <span>ardente</span></h2>{'' if VIDEO_NUEE else '<p class="presto">Il video arriva nei prossimi giorni</p>'}</div>
  {f'<button class="avvia" data-yt="{VIDEO_NUEE}" aria-label="Guarda il video: Vincent David, Nuée ardente"><span>Guarda il video</span></button>' if VIDEO_NUEE else ''}
</div></section>
'''
def porta(id_,img,tel,alt,titolo,frase,chi,classe=''): return f'''<a class="porta{classe}" href="#{id_}">{quadro(img,tel,alt,'fetchpriority="high"')}<div class="dentro"><h2>{titolo}</h2><p>{frase}</p><p class="chi">{chi}</p></div><svg class="giu" width="22" height="22" viewBox="0 0 22 22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 3v15M5 12.5l6 6 6-6"/></svg></a>'''
corpo=f'''<header class="dittico"><div class="largo"><h1>Progetti</h1></div>
<div class="porte">
{porta('metamorfosi-sonore','porta-oro','porta-oro','Un violino in miniatura e un piccolo strumento a fiato dorato, dentro la cassaforte',MET,'Due sonate celebri, nate per il violino e per il flauto, nelle trascrizioni del duo','César Franck, Sergej Prokofiev')}
{porta('reflects-francais','fogli-q','fogli-q','Camilla e Marco lanciano verso chi guarda i fogli di una partitura','Reflects Français <em>dal Sogno alla Danza</em>','Il programma più virtuoso: musica originale per saxofono e pianoforte, più una trascrizione ardita','Vincent David, Wijnand van Klaveren, Darius Milhaud',' vino')}
</div></header>
<div class="capitoli" role="navigation" aria-label="I due progetti"><div class="largo"><a href="#metamorfosi-sonore">Metamorfosi Sonore</a><a href="#reflects-francais">Reflects Français</a></div></div>
<div class="capitolo" id="metamorfosi-sonore">
<header class="testata programma-foto" style="--l:min(70%,1229px)">{quadro('fronte','fronte-q','Marco apre una piccola cassaforte con dentro strumenti in miniatura, Camilla lo guarda con il sax soprano in mano','loading="lazy" style="--f:0% 40%;--m:50% 0"')}<div class="largo"><h2 class="met">{MET}</h2><p>Il progetto di punta del duo, che lo accompagna sin dalle origini: due celebri sonate del repertorio violinistico e flautistico riproposte per saxofono e pianoforte</p></div></header>
{film('metamorfosi','Un violino diventa d’oro, l’oro si stacca in foglie e lascia la campana di un sax contralto',-1,giro='175vh',video=True)}<section class="fascia sonate"><div class="largo">
  <h3 class="sale">Le due sonate</h3>
  <ul class="opere affiancate">
    <li class="sale">{lett('kdwel25pLCs','video-franck','Guarda il video: Sonata di César Franck, estratto del III movimento')}<div><span class="chi">César Franck</span><span class="cosa">Sonata in La maggiore per violino e pianoforte<span>Versione per saxofono contralto e pianoforte, trascritta dal duo. Nel video, un estratto del III movimento.</span></span></div></li>
    <li class="sale">{lett('X6i5SNoBMAY','video-prokofiev','Guarda il video: Sonata op. 94 di Sergej Prokofiev, estratto del IV movimento')}<div><span class="chi">Sergej Prokofiev</span><span class="cosa">Sonata in Re maggiore op. 94 per flauto e pianoforte<span>Versione per saxofono soprano e pianoforte, trascritta dal duo. Nel video, un estratto del IV movimento.</span></span></div></li>
  </ul>
</div></section>
</div>
<div class="capitolo vino" id="reflects-francais">
<header class="testata programma-foto riflessi" style="--l:min(74%,1320px)">{quadro('fogli','fogli-q','Camilla e Marco lanciano verso chi guarda i fogli di una partitura','loading="lazy" style="--f:70% 20%;--m:50% 0"')}<div class="largo"><h2>Reflects Français <em>dal Sogno alla Danza</em></h2><p>Il progetto decisamente più virtuoso del duo: unisce il repertorio originale per saxofono e pianoforte a una delle trascrizioni più ardite e provocatorie del repertorio classico</p></div></header>
<section class="fascia brani-tre"><div class="largo">
  <h3 class="sale">I tre brani</h3>
  <ul class="opere">
    <li class="sale"><span class="chi">Vincent David</span><span class="cosa">Nuée ardente<span>Per saxofono contralto e pianoforte</span></span></li>
    <li class="sale"><span class="chi">Wijnand van Klaveren</span><span class="cosa">Sonata à la manière de Francis Poulenc<span>Per saxofono contralto e pianoforte</span></span></li>
    <li class="sale"><span class="chi">Darius Milhaud</span><span class="cosa">Le Bœuf sur le toit<span>Trascrizione per saxofono e pianoforte</span></span></li>
  </ul>
</div></section>
{NUEE}</div>
{INVITO}{LUCE}
'''
pagina('progetti','Progetti: Metamorfosi Sonore e Reflects Français | Duo Chiman','I programmi da concerto del Duo Chiman: Metamorfosi Sonore, con le sonate di Franck e Prokofiev trascritte per sax e pianoforte, e Reflects Français.',corpo,[],f'\n<script src="nuvola.js?v={V["nuvola.js"]}" defer></script>',foto=('porta-oro','porta-oro'),testa=f'<script src="filmato.js?v={V["filmato.js"]}" defer></script>\n')


# ---------------------------------------------------------------- il disco (durate, crediti e strumenti dal booklet, C01279)
TRACCE=[('César Franck','Sonata in La maggiore per violino e pianoforte','Trascrizione del duo per sax contralto e pianoforte',[('Allegretto ben moderato','6:42'),('Allegro','8:17'),('Recitativo-Fantasia. Ben moderato','7:16'),('Allegretto poco mosso','6:45')]),
('Sergej Prokofiev','Sonata in Re maggiore op. 94 per flauto e pianoforte','Trascrizione del duo per sax soprano e pianoforte',[('Moderato','8:16'),('Scherzo. Presto','4:59'),('Andante','3:52'),('Allegro con brio','7:13')])]
sec=lambda m:int(m.split(':')[0])*60+int(m.split(':')[1]); mm=lambda s_:f'{s_//60}:{s_%60:02d}'
def brani():
    n=0; f=''
    for chi,op,tr_,v in TRACCE:
        righe=''
        for m,d in v: n+=1; righe+=f'<li><i>{n}</i><span>{m}</span><time datetime="PT{d.split(":")[0]}M{int(d.split(":")[1])}S">{d}</time></li>'
        f+=f'<div class="brano sale"><h3><span class="chi">{chi}</span><span>{op}</span></h3><p>{tr_}</p><ol>{righe}</ol><p class="somma">{mm(sum(sec(d) for _,d in v))}</p></div>'
    return f
CREDITI=[('Registrazione','Farina Pianoforti, Ostuni (BR), 5 e 6 dicembre'),('Ripresa del suono, mix e mastering','Giovanni Chiapparino'),('Pianoforte','Steinway & Sons, modello D'),('Sax contralto','Yamaha YAS-875 Custom EX'),('Sax soprano','Selmer Mark VI'),('Fotografie','Vincenzo Tasco'),('Etichetta','Da Vinci Classics, C01279')]
ALBUM={"@context":"https://schema.org","@type":"MusicAlbum","name":"Stolen Voices","datePublished":"2027-01-27","url":SITO+"/discografia","image":SITO+"/img/stolen-voices-copertina.jpg","byArtist":{"@type":"MusicGroup","name":"Duo Chiman","url":SITO+"/"},"numTracks":8,"recordLabel":"Da Vinci Classics","genre":"Musica da camera","track":[{"@type":"MusicRecording","position":i+1,"name":f"{chi}, {op}: {m}","duration":f"PT{d.split(':')[0]}M{int(d.split(':')[1])}S"} for i,(chi,op,m,d) in enumerate((c,o,m,d) for c,o,_,v in TRACCE for m,d in v)]}
corpo=f'''
<header class="disco-testa"><div class="largo">
  <img src="img/stolen-voices-copertina.webp" alt="La copertina di «Stolen Voices»: Marco apre una piccola cassaforte, Camilla lo guarda con il sax soprano in mano" {mis('stolen-voices-copertina')} fetchpriority="high">
  <div><h1>Discografia</h1><h2>Stolen Voices</h2><p>Il disco del Duo Chiman per Da Vinci Classics disponibile su tutte le piattaforme e gli store digitali dal 27 gennaio 2027</p></div>
</div></header>
<section class="fascia"><div class="largo due">
  <p class="grandi sale">Due voci <em>rubate</em> al violino e al flauto restituite dal saxofono</p>
  <div class="testo sale"><p>La Sonata in La maggiore di César Franck, nata per il violino, passa al sax contralto. La Sonata in Re maggiore op. 94 di Sergej Prokofiev, nata per il flauto, passa al sax soprano. Le trascrizioni sono a cura del Duo Chiman.</p></div>
</div></section>
<section class="fascia vino brani"><div class="largo"><h2 class="sale">I brani</h2><div class="lati">{brani()}</div><p class="nota sale">Durata totale: {mm(sum(sec(d) for *_,v in TRACCE for _,d in v))}</p></div></section>
<section class="fascia credits"><div class="largo">
  <h2 class="sale">Credits</h2><dl class="crediti sale">{''.join(f'<div><dt>{a}</dt><dd>{html.escape(b,False)}</dd></div>' for a,b in CREDITI)}</dl>
  <div class="reti"><a class="tasto pieno" href="progetti#metamorfosi-sonore">Il programma dal vivo</a><a class="tasto" href="media">Guarda e ascolta</a></div>
</div></section>
{INVITO}
'''
pagina('discografia','Discografia: Stolen Voices | Duo Chiman','Stolen Voices: le sonate di Franck e Prokofiev nella versione del Duo Chiman per saxofono e pianoforte. Dal 27 gennaio 2027 per Da Vinci Classics.',corpo,[ALBUM],og='anteprima-disco')

# ---------------------------------------------------------------- per chi organizza
BREVE_BIO='Il Duo Chiman è formato dal saxofonista Marco Mancini e dalla pianista Camilla Chiga. Nato al Conservatorio «Niccolò Piccinni» di Bari, porta sul saxofono grandi pagine scritte per altri strumenti e le affianca al repertorio originale. Nel 2026 ha vinto due Primi Premi Assoluti di musica da camera, a Magliano Sabina e a Castellana Grotte. Ha suonato per la Camerata Musicale Barese, la Camerata Musicale Salentina e l’Associazione Mozart Italia di Lecce. «Stolen Voices», il suo disco con le sonate di Franck e Prokofiev, esce il 27 gennaio 2027 per Da Vinci Classics.'
corpo=f'''
<section class="fascia arnesi"><div class="largo">
  <div class="capo sale"><h1>Per chi organizza</h1><p>Biografie e programmi del duo, pronti da copiare.</p></div>
  <div class="voce sale"><h2>Biografia breve</h2><div id="bio-breve"><p>{BREVE_BIO}</p><button class="tasto copia" data-copia="bio-breve" data-fatto="Copiata">Copia il testo</button></div></div>
  <div class="voce sale"><h2>Biografia completa</h2><div><details><summary>Apri il testo</summary><div id="bio-lunga">{BIO}</div><button class="tasto copia" data-copia="bio-lunga" data-fatto="Copiata">Copia il testo</button></details></div></div>
  <div class="voce sale"><h2>Programmi</h2><div class="programmi">
    <div><h3>Metamorfosi Sonore</h3><ul><li><b>César Franck</b><span>Sonata in La maggiore, versione per sax contralto e pianoforte</span><i>29 minuti</i></li><li><b>Sergej Prokofiev</b><span>Sonata in Re maggiore op. 94, versione per sax soprano e pianoforte</span><i>24 minuti</i></li></ul></div>
    <div><h3>Reflects Français, dal Sogno alla Danza</h3><ul><li><b>Vincent David</b><span>Nuée ardente, per sax contralto e pianoforte</span></li><li><b>Wijnand van Klaveren</b><span>Sonata à la manière de Francis Poulenc, per sax contralto e pianoforte</span></li><li><b>Darius Milhaud</b><span>Le Bœuf sur le toit, trascrizione per saxofono e pianoforte</span></li></ul></div>
  </div></div>
</div></section>
{INVITO}
'''
pagina('organizzatori','Per chi organizza concerti | Duo Chiman','Materiali del Duo Chiman per stagioni e festival: biografia breve, biografia completa e programmi, pronti da copiare.',corpo)

# ---------------------------------------------------------------- media
from immagini import GALLERIA
SOLE=("g-lecce-4",)   # verticale senza compagna: sul telefono prende tutta la larghezza
def muro(file):
    fuori=''
    for f in file: fuori+='<div class="fila">'+''.join(f'<a href="img/{n}-g.webp" class="{"v" if MISG(n)[0]<MISG(n)[1] else "o"}{" sola" if n in SOLE else ""}" style="--r:{MISG(n)[0]/MISG(n)[1]:.4f}"><img src="img/{n}.webp" alt="{html.escape(a)}" {mis(n)} loading="lazy"></a>' for n,_,a in f)+'</div>'
    return fuori
def MISG(n): mis(n); return MIS[n]
def largo(yt,img,et,tit,frase): return f'<div class="sale larga"><button class="lettore disteso" data-yt="{yt}" aria-label="Guarda il video: {et}"><i><img src="img/{img}.webp" alt="" {mis(img)} loading="lazy"></i></button><h3>{tit}</h3><p>{frase}</p></div>'
corpo=testata('Media','','tesa','tesa-v','Camilla tende la campana dorata del sax verso chi guarda, Marco le sta accanto','50% 0','50% 0','100%','rivista')+f'''
<section class="fascia"><div class="largo"><h2 class="sale">Video</h2>
  <div class="video">
    {largo('ef6lK4NBQ4M','video-fuzzy','Takashi Yoshimatsu, Fuzzy Bird Sonata','Fuzzy Bird Sonata','Takashi Yoshimatsu, per sax contralto e pianoforte')}
    {largo(VIDEO_NUEE,'video-nuee','Vincent David, Nuée ardente','Nuée ardente','Vincent David, per sax contralto e pianoforte') if VIDEO_NUEE else ''}
    <div class="sale">{lett('kdwel25pLCs','video-franck','Guarda il video: Sonata di César Franck, estratto del III movimento',False)}<h3>César Franck</h3><p>Sonata in La maggiore, estratto del III movimento, trascritta per sax contralto e pianoforte</p></div>
    <div class="sale">{lett('X6i5SNoBMAY','video-prokofiev','Guarda il video: Sonata op. 94 di Sergej Prokofiev, estratto del IV movimento',False)}<h3>Sergej Prokofiev</h3><p>Sonata in Re maggiore op. 94, estratto del IV movimento, trascritta per sax soprano e pianoforte</p></div>
  </div>
  <div class="reti"><a class="tasto pieno" href="https://www.youtube.com/@duochiman">Il nostro canale YouTube</a><a class="tasto" href="https://www.instagram.com/duochiman">I Reel su Instagram</a></div>
</div></section>
<section class="fascia carbone"><div class="largo"><h2 class="sale">Foto</h2>
  {''.join(f'<h3 class="gruppo">{g}</h3><div class="muro">{muro(v)}</div>' for g,v in GALLERIA)}
</div></section>
{INVITO}{LUCE}
'''
pagina('media','Video e foto | Duo Chiman, saxofono e pianoforte','Video e foto del Duo Chiman: la Fuzzy Bird Sonata di Takashi Yoshimatsu, Nuée ardente di Vincent David, le sonate di Franck e Prokofiev per sax e pianoforte, le immagini dai concerti.',corpo,[],foto=('tesa','tesa-v'))

# ---------------------------------------------------------------- concerti
corpo=testata('Concerti','','sopra','sopra-v','Il duo suona al Museo Castromediano di Lecce, visto dall’alto, con il pubblico intorno','50% 8%','50% 30%','100%')+f'''
<section class="fascia"><div class="largo">
  <div class="due accanto" data-p><h2 class="sale">Il prossimo</h2>{PROSSIMO}</div>
  <div class="due"><div class="anni destra"><h3 class="fuori">I concerti del 2027</h3>{rigo(2027,FUTURI,False)}{lista(FUTURI[1:],' data-futuri')}</div></div>
</div></section>
<section class="fascia carbone"><div class="largo due">
  <figure class="fianco sale"><img src="img/applausi.webp" alt="Camilla e Marco ridono fra gli applausi, al Museo Castromediano di Lecce" {mis('applausi')} loading="lazy"></figure>
  <div class="anni"><h2 class="fuori">I concerti già suonati</h2>{''.join(f'<h3 class="fuori">{a}</h3>{rigo(a,v,True)}{lista(v)}' for a,v in CONC[1:])}</div>
</div></section>
{INVITO}{PROSSIMI}
'''
pagina('concerti','Concerti | Duo Chiman, saxofono e pianoforte','I concerti del Duo Chiman nel 2027: Monteroni di Lecce, Viterbo, Barletta, Lecce e Roma. E le date del 2026 e del 2025.',corpo,EVENTI,foto=('sopra','sopra-v'))

# ---------------------------------------------------------------- contatti
corpo=testata('Contatti','Per concerti, proposte e collaborazioni','sorriso','sorriso-v','Camilla sorride con il sax soprano in mano, Marco si volta verso di lei','50% 0','50% 20%','min(46%,640px);--s:14%;--d:max(0px,calc(50vw - 690px))')+f'''
<section class="fascia"><div class="largo">
  <h2 class="sale">Scriveteci</h2>
  <a class="indirizzo sale" href="mailto:duochiman@gmail.com">duochiman@gmail.com</a>
  <div class="reti">{RETI}</div>
</div></section>
'''
pagina('contacts','Contatti | Duo Chiman, saxofono e pianoforte','Scrivi al Duo Chiman per concerti, proposte e collaborazioni: duochiman@gmail.com. I profili su Instagram, YouTube e Facebook.',corpo,[],foto=('sorriso','sorriso-v'))

# ---------------------------------------------------------------- privacy, vecchi indirizzi, pagina che non c'è
corpo='''
<main class="fascia legale" style="padding-top:150px"><div class="largo">
  <h1 style="font-size:clamp(40px,6vw,84px)">Privacy</h1>
  <p style="font-size:20px;color:var(--avorio);margin-top:26px">Questo sito non usa cookie, non conta le visite e non ha moduli: il Duo Chiman non raccoglie dati su chi lo visita.</p>
  <h2>Chi ospita il sito</h2><p>Il sito sta su GitHub Pages. GitHub registra l’indirizzo IP di chi lo visita, per motivi di sicurezza: vale la <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">sua informativa</a>.</p>
  <h2>I video</h2><p>I video di YouTube si caricano solo quando li apri. Da quel momento YouTube riceve i dati della tua connessione e può usare cookie, secondo l’<a href="https://policies.google.com/privacy">informativa di Google</a>.</p>
  <h2>Le email</h2><p>Se ci scrivi, usiamo il tuo indirizzo e quello che ci dici solo per risponderti. In ogni momento puoi chiederci di vederli, correggerli o cancellarli, e puoi rivolgerti al <a href="https://www.garanteprivacy.it">Garante per la protezione dei dati personali</a>.</p>
  <h2>A chi rivolgersi</h2><p>Duo Chiman, Marco Mancini e Camilla Chiga: <a href="mailto:duochiman@gmail.com">duochiman@gmail.com</a>.</p>
  <p class="nota">Aggiornata il 25 dicembre 2026.</p>
</div></main>
'''
pagina('privacy-policy','Privacy | Duo Chiman','Informativa sulla privacy del sito del Duo Chiman: nessun cookie, nessuna statistica sulle visite, nessun modulo.',corpo)
def rimanda(nome,dove,sotto=''): (D/f'{nome}.html').write_text(f'<!DOCTYPE html>\n<html lang="it"><head><meta charset="utf-8"><title>Duo Chiman</title>\n{NO}<meta http-equiv="refresh" content="0;url={dove}"><link rel="canonical" href="{SITO}/{sotto}{"" if dove=="./" else dove}">\n</head><body><a href="{dove}">Vai alla pagina</a></body></html>\n',encoding='utf-8')
rimanda('cookie-policy','privacy-policy'); rimanda('disco','discografia'); rimanda('en/stolen-voices','discography','en/')
(D/'404.html').write_text('''<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Pagina non trovata | Duo Chiman</title><link rel="icon" href="/favicon.ico" sizes="48x48">
<style>:root{color-scheme:dark}body{margin:0;min-height:100vh;display:grid;place-content:center;justify-items:start;gap:26px;padding:8vw;background:#090807;color:#f5efe4;font:18px/1.6 system-ui,sans-serif}h1{font:400 clamp(40px,7vw,96px)/1 Georgia,serif;margin:0}a{color:#dcb871}</style></head>
<body><h1>Questa pagina non c’è</h1><p>Forse ha cambiato indirizzo. <a href="https://duochiman.com/">Vai al sito del Duo Chiman</a></p></body></html>
''',encoding='utf-8')
(D/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{SITO}/{p}</loc><lastmod>2026-12-30</lastmod></url>\n' for p in ('','home','chi-siamo','progetti','discografia','concerti','media','app','organizzatori','contacts',*('en/'+SLUG[k] for k in SLUG if k!='privacy-policy')))+'</urlset>\n',encoding='utf-8')
if ONLINE: (D/'CNAME').write_text('duochiman.com\n')   # dice a GitHub qual è l'indirizzo vero del sito: se manca, duochiman.com smette di funzionare
GOOGLE='google4cef9e40c0cb769a.html'   # la prova per Google Search Console che il sito è del Duo (account duochiman@gmail.com): se il file sparisce, la verifica decade
if not PROVA: shutil.copy(D/'img/icona.ico',D/'favicon.ico')   # chi non legge la pagina la cerca qui
if ONLINE: (D/GOOGLE).write_text(f'google-site-verification: {GOOGLE}')
(D/'robots.txt').write_text(f'User-agent: *\nAllow: /\nDisallow: /sorgente/\n\nSitemap: {SITO}/sitemap.xml\n',encoding='utf-8')
for f in ('stile.css','sito.js','apertura.js','nuvola.js','corde.js','filmato.js'): shutil.copy(Q/f,D/f)
if (Q/'film').is_dir(): shutil.rmtree(D/'film',ignore_errors=True); shutil.copytree(Q/'film',D/'film')   # nell'archivio i fotogrammi stanno già in film/
(D/'nastro').mkdir(exist_ok=True)
for f in (Q/'nastro').iterdir(): shutil.copy(f,D/'nastro'/f.name)
if PROVA:
    for f in ('sitemap.xml','robots.txt','404.html','CNAME',GOOGLE): (D/f).unlink(missing_ok=True)   # questi file valgono solo nella radice del sito vero
if MANCA: print('DA TRADURRE:',*[f'{d}: {k}' for k,d in MANCA.items()],sep='\n  ')
print('pagine:',sorted(p.name for p in D.glob('*.html')))
