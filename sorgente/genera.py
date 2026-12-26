# Genera le pagine del sito. Uso: python3 genera.py <cartella> [--online] [--html]
#   --online toglie il divieto ai motori di ricerca; --html mette .html nei collegamenti (per l'anteprima fuori da GitHub)
import sys,re,json,shutil,pathlib,html
D=pathlib.Path(sys.argv[1]); ONLINE='--online' in sys.argv; HTML='--html' in sys.argv; Q=pathlib.Path(__file__).parent
SITO='https://duochiman.com'
NO='' if ONLINE else '<!-- da togliere il giorno in cui il sito va su duochiman.com -->\n<meta name="robots" content="noindex">\n'
VOCI=[('chi-siamo','Il Duo'),('progetti','Progetti'),('concerti','Concerti'),('media','Media'),('./#app','L’app'),('contacts','Contatti')]
RETI='<a class="tasto" href="https://www.instagram.com/duochiman">Instagram</a><a class="tasto" href="https://www.youtube.com/@duochiman">YouTube</a><a class="tasto" href="https://www.facebook.com/share/1D6CiiQRPR/">Facebook</a>'
INVITO='<section class="invito"><div class="largo sale"><h2>Per proposte e collaborazioni, scriveteci</h2><a class="tasto pieno" href="mailto:duochiman@gmail.com">duochiman@gmail.com</a></div></section>'
# GitHub tiene i file in memoria dieci minuti: il numero dopo ?v= cambia quando cambia il file, così nessuno vede pezzi vecchi e nuovi insieme
import hashlib
V={f:hashlib.md5((Q/f).read_bytes()).hexdigest()[:8] for f in ('stile.css','sito.js','apertura.js')}
LUCE='<dialog id="luce"><div></div><button aria-label="Chiudi">×</button><button class="prec" aria-label="Foto precedente">‹</button><button class="succ" aria-label="Foto successiva">›</button></dialog>'

def pagina(nome,titolo,descr,corpo,dati=None,script='',foto=None):
    via='' if nome=='index' else nome
    nav=''.join(f'<a href="{h}"'+(' aria-current="page"' if h==nome else '')+f'>{t}</a>' for h,t in VOCI)
    ld=''.join(f'<script type="application/ld+json">{json.dumps(d,ensure_ascii=False)}</script>\n' for d in (dati or []))
    pre=''.join(f'<link rel="preload" as="image" href="img/{f}.webp" media="{m}" fetchpriority="high">\n' for f,m in (zip(foto,('(min-width:861px)','(max-width:860px)')) if foto else []))
    e=html.escape
    t=f'''<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titolo,False)}</title>
<meta name="description" content="{e(descr)}">
{NO}<link rel="canonical" href="{SITO}/{via}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Duo Chiman"><meta property="og:locale" content="it_IT">
<meta property="og:title" content="{e(titolo)}"><meta property="og:description" content="{e(descr)}">
<meta property="og:url" content="{SITO}/{via}"><meta property="og:image" content="{SITO}/img/anteprima.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#090807">
<link rel="icon" href="img/icona-48.png" type="image/png"><link rel="apple-touch-icon" href="img/icona-180.png">
<script>document.documentElement.classList.add('js')</script>
<link rel="preload" as="font" type="font/woff2" href="font/fraunces.woff2" crossorigin><link rel="preload" as="font" type="font/woff2" href="font/inter.woff2" crossorigin>
{pre}<link rel="stylesheet" href="stile.css?v={V["stile.css"]}">
{ld}</head>
<body>
<nav id="nav"><div class="largo"><a href="./" aria-label="Duo Chiman, pagina iniziale"><img src="img/logo_o.webp" alt="Duo Chiman, saxofono e pianoforte" width="900" height="224"></a>
<button id="apri" aria-label="Apri il menu" aria-expanded="false"><svg width="26" height="26" viewBox="0 0 26 26" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3 8h20M3 18h20"/></svg></button>
<div>{nav}</div></div></nav>
{corpo.strip() if '<main' in corpo else '<main>'+chr(10)+corpo.strip()+chr(10)+'</main>'}
<footer><div class="largo"><span>Duo Chiman, saxofono e pianoforte</span><span><a href="https://www.instagram.com/duochiman">Instagram</a> · <a href="https://www.youtube.com/@duochiman">YouTube</a> · <a href="https://www.facebook.com/share/1D6CiiQRPR/">Facebook</a> · <a href="mailto:duochiman@gmail.com">duochiman@gmail.com</a> · <a href="privacy-policy">Privacy</a></span></div></footer>
<script src="sito.js?v={V["sito.js"]}" defer></script>{script}
</body>
</html>
'''
    if HTML: t=re.sub(r'href="(chi-siamo|progetti|concerti|media|contacts|privacy-policy)(#[\w-]+)?"',lambda m:f'href="{m[1]}.html{m[2] or ""}"',t).replace('href="./#app"','href="index.html#app"').replace('href="./"','href="index.html"')
    (D/f'{nome}.html').write_text(t,encoding='utf-8')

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
    return f'<header class="testata{" "+classe if classe else ""}" style="--l:{larga}">'+quadro(img,tel,alt,f'fetchpriority="high" style="--f:{f};--m:{m}"')+f'<div class="largo"><h1>{titolo}</h1>{testo if testo.startswith("<") else "<p>"+testo+"</p>"}</div></header>'

# ---------------------------------------------------------------- concerti
CONC=[(2027,[('2027-02-13','13 febbraio','Teatro Tenda, Melograni Martino, Monteroni di Lecce','IX stagione concertistica «Opera Prima», organizzata dall’omonima associazione musicale di Arnesano.')]),
(2026,[('2026-10-03','3 ottobre','Museo Castromediano, Lecce','Stagione concertistica «Musica al Museo», organizzata dall’Associazione Mozart Italia di Lecce.'),
('2026-08-01','1 agosto','Festival del Capo di Leuca','Rassegna cameristica internazionale, organizzata dall’associazione Eleusi APS.'),
('2026-05-17','17 maggio','Palazzo Baronale, Torchiara (SA)','Festival «Primavera Musicale a Palazzo Baronale», organizzato dalla Società Italiana della Musica da Camera di Casal Velino (SA).')]),
(2025,[('2025-12-09','9 dicembre','Auditorium Nino Rota, Bari','Conservatorio «Niccolò Piccinni» di Bari.'),
('2025-12-03','3 dicembre','Auditorium Santa Chiara, Foggia','Rassegna «Musica Civica Young», organizzata dall’associazione Musica Civica.'),
('2025-11-23','23 novembre','Palazzo Vives-Frisari, Bisceglie','Organizzato dall’Associazione Artevives.'),
('2025-11-09','9 novembre','Il Palco in una Stanza, Manfredonia','Rassegna «Concerti d’autunno».'),
('2025-11-08','8 novembre','Museo Castromediano, Lecce','Stagione concertistica «Musica al Museo», organizzata dall’Associazione Mozart Italia di Lecce.'),
('2025-06-21','21 giugno','Sala Giardino, Lecce','55ª stagione concertistica «Classica d’Estate», organizzata dalla Camerata Musicale Salentina di Lecce.')])]
def lista(v): return '<ul class="lista">'+''.join(f'<li><time datetime="{d}">{g}</time><div><b>{l}</b><span>{t}</span></div></li>' for d,g,l,t in v)+'</ul>'
PROSSIMO='<div class="grande sale"><b>13 febbraio 2027</b><p>Teatro Tenda, Melograni Martino, Monteroni di Lecce. IX stagione concertistica «Opera Prima».</p></div>'
GRUPPO={"@context":"https://schema.org","@type":"MusicGroup","@id":SITO+"/#duo","name":"Duo Chiman","alternateName":"duo CHIMAN","url":SITO+"/","email":"duochiman@gmail.com","image":SITO+"/img/anteprima.jpg","logo":SITO+"/img/icona-512.png","description":"Duo di saxofono e pianoforte formato da Marco Mancini e Camilla Chiga.","genre":["Musica classica","Musica da camera"],"award":["Primo Premio Assoluto, Concorso Internazionale di Musica da Camera di Magliano Sabina, 2026","Primo Premio Assoluto, Concorso Musicale Internazionale «Don Vincenzo Vitti» di Castellana Grotte, 2026"],"member":[{"@type":"Person","name":"Marco Mancini","description":"Saxofono"},{"@type":"Person","name":"Camilla Chiga","description":"Pianoforte"}],"sameAs":["https://www.instagram.com/duochiman","https://www.youtube.com/@duochiman","https://www.facebook.com/share/1D6CiiQRPR/"]}
EVENTO={"@context":"https://schema.org","@type":"MusicEvent","name":"Duo Chiman, saxofono e pianoforte","startDate":"2027-02-13","eventStatus":"https://schema.org/EventScheduled","eventAttendanceMode":"https://schema.org/OfflineEventAttendanceMode","location":{"@type":"Place","name":"Teatro Tenda, Melograni Martino","address":{"@type":"PostalAddress","addressLocality":"Monteroni di Lecce","addressRegion":"LE","addressCountry":"IT"}},"performer":{"@type":"MusicGroup","name":"Duo Chiman","url":SITO+"/"},"description":"IX stagione concertistica «Opera Prima»","image":SITO+"/img/anteprima.jpg"}

# ---------------------------------------------------------------- elenchi
LUOGHI=[('Teatro Petruzzelli','Bari'),('Accademia Filarmonica','Roma'),('Società Umanitaria','Milano'),('Istituto Francese','Napoli'),('Teatro Van Westerhout','Mola di Bari'),('Istituto Pontificio di Musica Sacra','Roma'),('Camerata Musicale Barese','Bari'),('Accademia Musicale Pescarese','Pescara'),('Camerata Musicale Salentina','Lecce'),('Amici della Musica','Foggia, Lucera e Caserta'),('Il Tempietto','Roma'),('Festival San Giacomo','Bologna'),('Scriabin Concert Series','Grosseto'),('FuoriPiano Festival','Potenza'),('Monferrato Classic Festival','Quargnento'),('Barletta Piano Festival','Barletta')]
PREMI=[('Concorso Internazionale di Musica da Camera','Magliano Sabina, Primo Premio Assoluto 2026'),('Concorso Musicale Internazionale «Don Vincenzo Vitti»','Castellana Grotte, Primo Premio Assoluto 2026'),('Osimo Piano Hours Festival','Osimo (AN)'),('Città di Spoleto','Spoleto'),('Concorso Orchestra Ferruccio Busoni','Fucecchio (FI)'),('Premio Nazionale delle Arti','XIII edizione'),('G. Rospigliosi','Lamporecchio (PT)'),('Luigi Nono','Venaria Reale (TO)'),('Curci','Barletta'),('Premio Niccolò Piccinni','Bari'),('A. Zinetti','Sanguinetto (VR)'),('A.M.A. Calabria','Lamezia Terme (CZ)'),('Rovere d’Oro','San Bartolomeo al Mare (IM)')]
def elenco(v): return '<ul class="elenco sale">'+''.join(f'<li>{a}<span>{b}</span></li>' for a,b in v)+'</ul>'
def scorri(v): return '<div>'+''.join(f'<span{" aria-hidden=true" if i>=len(v) else ""}>{x}</span>' for i,x in enumerate(v+v))+'</div>'

# ---------------------------------------------------------------- pagina iniziale
POSTO=(Q/'posto.js.txt').read_text(encoding='utf-8')
corpo=f'''
<header class="eroe" id="inizio">
  <img class="ferma" id="ferma" src="img/campana.webp" srcset="img/campana.webp 1400w, img/campana-g.webp 2000w" sizes="(max-width:860px) 134vw, 92vw" alt="Camilla Chiga tende la campana del sax verso chi guarda, accanto a Marco Mancini" fetchpriority="high">
  <script>
  {POSTO}
  </script>
  <canvas id="scena" aria-hidden="true"></canvas>
  <div class="largo">
    <h1>Opere <em>riflesse</em> dalla vibrazione dell’oro e del legno</h1>
    <p class="nomi">Duo Chiman: Marco Mancini, saxofono. Camilla Chiga, pianoforte.</p>
    <div class="riga"><a class="tasto pieno" href="media">Guarda e ascolta</a><a class="tasto" href="concerti">Tutti i concerti</a></div>
    <div class="prossimo"><span>Prossimo concerto</span><b>13 febbraio 2027</b><span>Teatro Tenda, Monteroni di Lecce. Stagione «Opera Prima».</span></div>
  </div>
</header>
<section class="duo" id="duo"><div class="largo">
  <div class="piani tre sale"><img src="img/blu.webp" alt="Camilla con il sax soprano e Marco con il contralto" {mis('blu')} loading="lazy"></div>
  <div class="sale"><h2>Il riflesso di opere originali</h2>
  <p>Il duo nasce per proporre opere originali riadattate per saxofono e pianoforte. Da un lato rompe gli schemi abituali della tradizione, dall’altro rispecchia l’essenza della formazione.</p>
  <p>Due artisti che fanno dell’intensità e della profondità i propri alberi maestri, in cerca di una vibrante intesa con il pubblico. Hanno inciso per Da Vinci Classics, Digressione Music e Moto Armonico Records.</p>
  <a class="tasto altro" href="chi-siamo">Conosci il duo</a></div>
</div></section>
<section class="scorre" aria-label="Dove hanno suonato e concorsi vinti">{scorri(['Teatro Petruzzelli di Bari','Accademia Filarmonica di Roma','Società Umanitaria di Milano','Istituto Francese di Napoli','Camerata Musicale Barese','Teatro Van Westerhout','Istituto Pontificio di Musica Sacra','Camerata Musicale Salentina','Festival San Giacomo di Bologna','Accademia Musicale Pescarese'])}{scorri(['Musica da Camera di Magliano Sabina','Don Vincenzo Vitti di Castellana Grotte','Osimo Piano Hours Festival','Città di Spoleto','Ferruccio Busoni di Fucecchio','Premio Nazionale delle Arti','G. Rospigliosi di Lamporecchio','Luigi Nono di Venaria Reale','Curci di Barletta','Premio Niccolò Piccinni di Bari','A. Zinetti di Sanguinetto','A.M.A. Calabria','Rovere d’Oro'])}</section>
<section class="progetti" id="progetti"><div class="largo">
  <h2 class="sale">Due programmi da concerto</h2>
  <div class="carte">
    <article class="carta tre sale"><img src="img/fronte-q.webp" alt="Marco apre una piccola cassaforte con dentro strumenti in miniatura, Camilla lo guarda con il sax soprano in mano" {mis('fronte-q')} loading="lazy"><div><h3><a href="progetti">{MET}</a></h3><p>Due celebri sonate trascritte dal duo: quella in La maggiore di César Franck, per sax contralto, e la n. 2 di Sergej Prokofiev, per sax soprano.</p></div></article>
    <article class="carta tre sale"><img src="img/fogli-q.webp" alt="Camilla e Marco lanciano verso chi guarda i fogli di una partitura" {mis('fogli-q')} loading="lazy"><div><h3><a href="progetti#reflects-francais">Reflects Français<br><em>dal Sogno alla Danza</em></a></h3><p>Il programma più virtuoso: «Mirages» di Vincent David, la «Sonata à la manière de Francis Poulenc» di Wijnand van Klaveren e una trascrizione ardita, «Le Bœuf sur le toit» di Darius Milhaud.</p></div></article>
  </div>
</div></section>
<section class="concerti" id="concerti"><div class="largo">
  <figure class="sale"><img src="img/sorrisi.webp" alt="Camilla e Marco sorridono al pubblico, davanti ai polittici del Museo Castromediano di Lecce" {mis('sorrisi')} loading="lazy"></figure>
  <div>
    <h2 class="sale">Concerti</h2>
    {PROSSIMO}
    <h3 class="anno">Gli ultimi</h3>{lista([(d,g+' '+d[:4],l,t) for d,g,l,t in CONC[1][1]])}
    <a class="tasto altro" href="concerti">Tutti i concerti</a>
  </div>
</div></section>
<section class="ascolta" id="ascolta"><div class="largo">
  <div class="sale"><h2>La partitura si accende mentre suonano</h2>
  <p>«Run, bird» dalla Fuzzy Bird Sonata di Takashi Yoshimatsu. L’azzurro è il saxofono, l’oro è il pianoforte: chi non legge la musica la può seguire lo stesso.</p>
  <div class="reti"><a class="tasto pieno" href="https://www.instagram.com/reel/DhTD3UbIlE-/">Guardalo con l’audio</a><a class="tasto" href="media">Tutti i video</a></div></div>
  <div class="telefono tre sale"><video id="reel" src="video/run-bird.mp4" poster="img/run-bird.webp" muted loop playsinline preload="metadata" aria-label="Il duo suona Run, bird con la partitura illuminata"></video></div>
</div></section>
<section class="app" id="app"><div class="largo">
  <div class="testa sale"><h2>Un’app per i musicisti che vogliono farsi seguire</h2><p>L’abbiamo costruita per i nostri video. Carichi una ripresa e la partitura: l’app le mette insieme, accende le note e prepara il Reel.</p></div>
  <div class="schermo sale" id="schermo">{quadro('app','app-tel','La schermata Pubblica dell’app, con l’anteprima del video e le scelte della regia','loading="lazy"')}</div>
  <div class="tappe">
    <div class="sale"><h3>Carica</h3><p>Il video del telefono e il PDF della partitura.</p></div>
    <div class="sale"><h3>Ascolta</h3><p>L’app trova il punto e segue la musica nota per nota. Tu correggi solo quello che non ti convince.</p></div>
    <div class="sale"><h3>Esporta</h3><p>Video, copertina e testo, pronti per Instagram.</p></div>
  </div>
  <div class="prova sale"><div><h3>In arrivo</h3><p style="margin-top:12px;color:#eadfd2">La stiamo provando sui nostri video. Quando sarà pronta, la troverai qui.</p></div>
  <div><a class="tasto pieno" href="https://www.instagram.com/duochiman">Guarda i nostri Reel</a></div></div>
</div></section>
<section class="contatti" id="contatti"><div class="largo sale"><img src="img/logo_v.webp" alt="Duo Chiman" width="620" height="526" loading="lazy"><h2>Per proposte e collaborazioni, scriveteci</h2><a class="tasto pieno" href="mailto:duochiman@gmail.com">duochiman@gmail.com</a></div></section>
'''
pagina('index','Duo Chiman, saxofono e pianoforte','Duo Chiman: Marco Mancini al saxofono e Camilla Chiga al pianoforte. Opere «riflesse» dalla vibrazione dell’oro e del legno: progetti, concerti e video.',corpo,
  [GRUPPO,{"@context":"https://schema.org","@type":"WebSite","name":"Duo Chiman","alternateName":"duo CHIMAN","url":SITO+"/"},EVENTO],f'\n<script src="apertura.js?v={V["apertura.js"]}" defer></script>')

# ---------------------------------------------------------------- chi siamo
corpo=testata('Il Duo','Marco Mancini al saxofono, Camilla Chiga al pianoforte.','nero','nero-v','Camilla e Marco schiena contro schiena, in nero, con il sax contralto in primo piano','50% 22%','50% 12%','82%')+f'''
<section class="fascia"><div class="largo due">
  <p class="grandi sale">Formazione nata per proporre al panorama internazionale il <em>riflesso</em> di opere originali riadattate per saxofono e pianoforte.</p>
  <div class="testo sale"><p>Il Duo Chiman, formato dalla pianista Camilla Chiga (2001) e dal sassofonista Marco Mancini (1998), nasce dal sodalizio artistico e professionale maturato all’interno del Conservatorio di Musica «Niccolò Piccinni» di Bari, istituzione presso la quale entrambi ricoprono incarichi di ruolo e accademici: dal 2025 Camilla Chiga presta servizio di ruolo in qualità di Maestro Collaboratore e dal 2026 Marco Mancini è docente titolare della cattedra di Saxofono principale.</p></div>
</div></section>
<section class="ritratti"><div class="largo">
  <figure class="sale"><img src="img/marco.webp" alt="Marco Mancini al sax contralto" {mis('marco')} loading="lazy"><figcaption><b>Marco Mancini</b>saxofono</figcaption></figure>
  <figure class="sale"><img src="img/camilla.webp" alt="Camilla Chiga sorride al pianoforte" {mis('camilla')} loading="lazy"><figcaption><b>Camilla Chiga</b>pianoforte</figcaption></figure>
</div></section>
<section class="fascia curriculum"><div class="largo">
  <div class="voce sale"><h2>La ricerca</h2><div><p>L’attività artistica del Duo Chiman si fonda su un progetto di ricerca interpretativa e trascrittiva unico nel panorama cameristico italiano, volto alla riscoperta e alla valorizzazione dei grandi capolavori della letteratura classica originariamente concepiti per altri strumenti solisti, quali violino, flauto, clarinetto e ulteriori strumenti affini, adattati ed eseguiti attraverso le diverse taglie della famiglia dei Saxofoni.</p><p>Tale lavoro mira a restituire nuova veste timbrica e fedeltà strutturale a pagine cardine del repertorio cameristico, coniugando la profondità armonica e sinfonica del pianoforte con la duttilità espressiva e la cantabilità del saxofono, affiancando a questo percorso anche il repertorio originale dedicato alla formazione.</p></div></div>
  <div class="voce sale"><h2>Il disco</h2><div><p>A testimonianza di questa ricerca artistica, nel gennaio 2027 esce per l’etichetta discografica internazionale Da Vinci Classics il progetto matrice del duo, dedicato alla Sonata in La maggiore di César Franck (originariamente per violino e pianoforte) e alla Sonata in Re maggiore op. 94 di Sergej Prokofiev (originariamente per flauto e pianoforte), entrambe realizzate nella versione per saxofono e pianoforte.</p><p><a href="progetti">Il programma, Metamorfosi Sonore</a></p></div></div>
  <div class="voce sale"><h2>I premi</h2><div><p>Nel corso del 2026 il Duo Chiman si è affermato in ambito concorsuale aggiudicandosi due Primi Premi Assoluti nella categoria musica da camera: il Primo Premio Assoluto al Concorso Internazionale di Musica da Camera di Magliano Sabina e il Primo Premio Assoluto al Concorso Musicale Internazionale «Don Vincenzo Vitti» di Castellana Grotte.</p></div></div>
  <div class="voce sale"><h2>I concerti</h2><div><p>L’attività concertistica vede il duo regolarmente ospite di prestigiose stagioni musicali, festival e istituzioni culturali su tutto il territorio nazionale.</p><p>Tra gli impegni più rilevanti si segnalano i concerti per la Camerata Musicale Barese a Bari, la Camerata Musicale Salentina a Lecce, il Festival da Camera del Capo di Leuca, l’Associazione Mozart Italia presso il Museo Sigismondo Castromediano di Lecce, la Stagione Concertistica dell’Università degli Studi della Tuscia a Viterbo, l’Associazione Musicale «Opera Prima» di Arnesano, la rassegna Primavera Musicale presso il Palazzo Baronale di Torchiara e l’Associazione Artevives di Bisceglie.</p></div></div>
</div></section>
<section class="fascia vino"><div class="largo"><h2 class="sale">Dove hanno suonato</h2>{elenco(LUOGHI)}</div></section>
<section class="fascia"><div class="largo"><h2 class="sale">Concorsi vinti</h2>{elenco(PREMI)}
  <div class="reti"><a class="tasto pieno" href="progetti">I loro progetti</a><a class="tasto" href="concerti">I concerti</a></div></div></section>
{INVITO}
'''
pagina('chi-siamo','Il Duo: Marco Mancini e Camilla Chiga | Duo Chiman','Il curriculum del Duo Chiman: Camilla Chiga, pianoforte, e Marco Mancini, saxofono. Il disco per Da Vinci Classics, i premi del 2026, i concerti.',corpo,[GRUPPO],foto=('nero','nero-v'))

# ---------------------------------------------------------------- progetti
def lett(id_,img,et,piccolo=True): return f'<button class="lettore{" piccolo" if piccolo else ""}" data-yt="{id_}" aria-label="{et}"><i><img src="img/{img}.webp" alt="" width="508" height="904" loading="lazy"></i></button>'
corpo=testata('Progetti',f'<h2 class="met" id="metamorfosi-sonore">{MET}</h2><p>Il progetto di punta del duo, che lo accompagna sin dalle origini: due celebri sonate del repertorio violinistico e flautistico, riproposte per saxofono e pianoforte.</p>','fronte','fronte-q','Marco apre una piccola cassaforte con dentro strumenti in miniatura, Camilla lo guarda con il sax soprano in mano','0% 40%','50% 0','min(70%,1229px)','programma-foto')+f'''
<section class="fascia sonate"><div class="largo coppia">
  <figure class="sale"><img src="img/cassaforte.webp" alt="Un violino in miniatura e un piccolo strumento a fiato dorato, dentro la cassaforte" {mis('cassaforte')} loading="lazy"></figure>
  <ul class="opere">
    <li class="sale"><span class="chi">César Franck</span><span class="cosa">Sonata in La maggiore per violino e pianoforte<span>Versione per saxofono contralto e pianoforte, trascritta dal duo. Nel video, un estratto del III movimento.</span></span>{lett('kdwel25pLCs','video-franck','Guarda il video: Sonata di César Franck, estratto del III movimento')}</li>
    <li class="sale"><span class="chi">Sergej Prokofiev</span><span class="cosa">Sonata n. 2 in Re maggiore op. 94 per flauto e pianoforte<span>Versione per saxofono soprano e pianoforte, trascritta dal duo. Nel video, un estratto del IV movimento.</span></span>{lett('X6i5SNoBMAY','video-prokofiev','Guarda il video: Sonata n. 2 di Sergej Prokofiev, estratto del IV movimento')}</li>
  </ul>
</div></section>
<section class="fascia vino programma" id="reflects-francais"><div class="largo">
  <figure class="ampia sale">{quadro('fogli','fogli-q','Camilla e Marco lanciano verso chi guarda i fogli di una partitura','loading="lazy"')}</figure>
  <div class="capo sale"><h2>Reflects Français <em>dal Sogno alla Danza</em></h2><p>Il progetto decisamente più virtuoso del duo: unisce il repertorio originale per saxofono e pianoforte a una delle trascrizioni più ardite e provocatorie del repertorio classico.</p></div>
  <ul class="opere">
    <li class="sale"><span class="chi">Vincent David</span><span class="cosa">Mirages<span>Per saxofono soprano e pianoforte.</span></span></li>
    <li class="sale"><span class="chi">Wijnand van Klaveren</span><span class="cosa">Sonata à la manière de Francis Poulenc<span>Per saxofono contralto e pianoforte.</span></span></li>
    <li class="sale"><span class="chi">Darius Milhaud</span><span class="cosa">Le Bœuf sur le toit<span>Trascrizione per saxofono e pianoforte.</span></span></li>
  </ul>
</div></section>
{INVITO}{LUCE}
'''
pagina('progetti','Progetti: Metamorfosi Sonore e Reflects Français | Duo Chiman','I programmi da concerto del Duo Chiman: Metamorfosi Sonore, con le sonate di Franck e Prokofiev trascritte per sax e pianoforte, e Reflects Français.',corpo,[],foto=('fronte','fronte-q'))

# ---------------------------------------------------------------- media
from immagini import GALLERIA
def muro(file):
    fuori=''
    for f in file: fuori+='<div class="fila">'+''.join(f'<a href="img/{n}-g.webp" class="{"v" if MISG(n)[0]<MISG(n)[1] else "o"}" style="--r:{MISG(n)[0]/MISG(n)[1]:.4f}"><img src="img/{n}.webp" alt="{html.escape(a)}" {mis(n)} loading="lazy"></a>' for n,_,a in f)+'</div>'
    return fuori
def MISG(n): mis(n); return MIS[n]
corpo=testata('Media','Video e foto del duo, dal palco e dallo studio.','studio','studio-v','Marco al sax contralto e Camilla al pianoforte durante una registrazione, quasi al buio','50% 30%','50% 20%','100%')+f'''
<section class="fascia"><div class="largo"><h2 class="sale">Video</h2>
  <div class="video">
    <div class="sale"><span class="fermo"><video id="reel" src="video/run-bird.mp4" poster="img/run-bird.webp" muted loop playsinline preload="metadata" aria-label="Il duo suona Run, bird con la partitura illuminata"></video></span><h3>Run, bird</h3><p>Takashi Yoshimatsu, Fuzzy Bird Sonata. La partitura si accende mentre suonano. <a href="https://www.instagram.com/reel/DhTD3UbIlE-/">Guardalo con l’audio su Instagram</a>.</p></div>
    <div class="sale">{lett('kdwel25pLCs','video-franck','Guarda il video: Sonata di César Franck, estratto del III movimento',False)}<h3>César Franck</h3><p>Sonata in La maggiore, estratto del III movimento, trascritta per sax contralto e pianoforte.</p></div>
    <div class="sale">{lett('X6i5SNoBMAY','video-prokofiev','Guarda il video: Sonata n. 2 di Sergej Prokofiev, estratto del IV movimento',False)}<h3>Sergej Prokofiev</h3><p>Sonata n. 2 in Re maggiore, estratto del IV movimento, trascritta per sax soprano e pianoforte.</p></div>
  </div>
  <p class="nota">I video di Franck e Prokofiev si caricano da YouTube solo quando li apri.</p>
  <div class="reti"><a class="tasto pieno" href="https://www.youtube.com/playlist?list=PLYCH4t-sV5zEctWYsq6etTxvzkjgp8E6t">La playlist su YouTube</a><a class="tasto" href="https://www.instagram.com/duochiman">I Reel su Instagram</a></div>
</div></section>
<section class="fascia carbone"><div class="largo"><h2 class="sale">Foto</h2>
  {''.join(f'<h3 class="gruppo">{g}</h3><div class="muro">{muro(v)}</div>' for g,v in GALLERIA)}
</div></section>
{INVITO}{LUCE}
'''
pagina('media','Video e foto | Duo Chiman, saxofono e pianoforte','Video e foto del Duo Chiman: Run, bird dalla Fuzzy Bird Sonata con la partitura che si accende, le sonate di Franck e Prokofiev, le immagini dai concerti.',corpo,[],foto=('studio','studio-v'))

# ---------------------------------------------------------------- concerti
corpo=testata('Concerti','Dove ascoltare il duo, e dove ha suonato.','sopra','sopra-v','Il duo suona al Museo Castromediano di Lecce, visto dall’alto, con il pubblico intorno','50% 8%','50% 30%','100%')+f'''
<section class="fascia"><div class="largo due">
  <div><h2 class="sale">Il prossimo</h2></div>
  <div>{PROSSIMO.replace('margin-top','margin-top')}<p class="nota">Il concerto è organizzato dall’Associazione Musicale «Opera Prima» di Arnesano.</p></div>
</div></section>
<section class="fascia carbone"><div class="largo due">
  <div><h2 class="sale">Già suonati</h2><p class="nota">Per portare il duo nella vostra stagione, scrivete a <a href="mailto:duochiman@gmail.com">duochiman@gmail.com</a>.</p><figure class="fianco sale"><img src="img/polittico.webp" alt="Marco al sax soprano davanti a un polittico dorato, al Museo Castromediano di Lecce" {mis('polittico')} loading="lazy"></figure></div>
  <div>{''.join(f'<h3 class="anno">{a}</h3>'+lista(v) for a,v in CONC[1:])}</div>
</div></section>
{INVITO}
'''
pagina('concerti','Concerti | Duo Chiman, saxofono e pianoforte','I concerti del Duo Chiman: il prossimo è il 13 febbraio 2027 al Teatro Tenda di Monteroni di Lecce. Le date del 2026 e del 2025, da Lecce a Bari e Foggia.',corpo,[EVENTO],foto=('sopra','sopra-v'))

# ---------------------------------------------------------------- contatti
corpo=testata('Contatti','Per concerti, proposte e collaborazioni.','sorriso','sorriso-v','Camilla sorride con il sax soprano in mano, Marco si volta verso di lei','50% 0','50% 20%','min(46%,640px);--s:14%;--d:max(0px,calc(50vw - 690px))')+f'''
<section class="fascia"><div class="largo">
  <h2 class="sale">Scriveteci</h2>
  <a class="indirizzo sale" href="mailto:duochiman@gmail.com">duochiman@gmail.com</a>
  <p class="nota" style="font-size:18px;max-width:34em">Per invitare il duo in una stagione o in un festival bastano la data, il luogo e il programma che vi interessa: Metamorfosi Sonore o Reflects Français.</p>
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
def rimanda(nome,dove): (D/f'{nome}.html').write_text(f'<!DOCTYPE html>\n<html lang="it"><head><meta charset="utf-8"><title>Duo Chiman</title>\n<meta http-equiv="refresh" content="0;url={dove}"><link rel="canonical" href="{SITO}/{"" if dove=="./" else dove}">\n</head><body><a href="{dove}">Vai alla pagina</a></body></html>\n',encoding='utf-8')
rimanda('home','./'); rimanda('cookie-policy','privacy-policy')
(D/'404.html').write_text('''<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Pagina non trovata | Duo Chiman</title>
<style>:root{color-scheme:dark}body{margin:0;min-height:100vh;display:grid;place-content:center;justify-items:start;gap:26px;padding:8vw;background:#090807;color:#f5efe4;font:18px/1.6 system-ui,sans-serif}h1{font:400 clamp(40px,7vw,96px)/1 Georgia,serif;margin:0}a{color:#dcb871}</style></head>
<body><h1>Questa pagina non c’è</h1><p>Forse ha cambiato indirizzo. <a href="https://duochiman.com/">Vai al sito del Duo Chiman</a></p></body></html>
''',encoding='utf-8')
(D/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{SITO}/{p}</loc><lastmod>2026-12-25</lastmod></url>\n' for p in ('','chi-siamo','progetti','concerti','media','contacts'))+'</urlset>\n',encoding='utf-8')
(D/'robots.txt').write_text(f'User-agent: *\nAllow: /\nDisallow: /sorgente/\n\nSitemap: {SITO}/sitemap.xml\n',encoding='utf-8')
for f in ('stile.css','sito.js','apertura.js'): shutil.copy(Q/f,D/f)
print('pagine:',sorted(p.name for p in D.glob('*.html')))
