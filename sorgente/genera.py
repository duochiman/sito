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
LUCE='<dialog id="luce"><div></div><button aria-label="Chiudi">×</button></dialog>'

def pagina(nome,titolo,descr,corpo,dati=None,script='',foto=None):
    via='' if nome=='index' else nome
    nav=''.join(f'<a href="{h}"'+(' aria-current="page"' if h==nome else '')+f'>{t}</a>' for h,t in VOCI)
    ld=''.join(f'<script type="application/ld+json">{json.dumps(d,ensure_ascii=False)}</script>\n' for d in (dati or []))
    pre=f'<link rel="preload" as="image" href="{foto}" fetchpriority="high">\n' if foto and nome!='chi-siamo' else ''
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

def testata(titolo,testo,img,alt,w,h,f='50% 40%',m=None,tel=None):
    q=f'<picture><source media="(max-width:860px)" srcset="img/{tel}.webp">' if tel else ''
    return f'<header class="testata">{q}<img src="img/{img}.webp" alt="{alt}" width="{w}" height="{h}" fetchpriority="high" style="--f:{f}{";--m:"+m if m else ""}">{"</picture>" if tel else ""}<div class="largo"><h1>{titolo}</h1><p>{testo}</p></div></header>'

# ---------------------------------------------------------------- concerti
CONC=[(2027,[('2027-02-13','13 febbraio','Teatro Tenda, Melograni Martino, Monteroni di Lecce','IX stagione concertistica «Opera Prima», organizzata dall’omonima associazione di Lecce.')]),
(2026,[('2026-10-03','3 ottobre','Museo Castromediano, Lecce','Stagione concertistica «Musica al Museo», organizzata dall’associazione «Mozart» di Lecce.'),
('2026-08-01','1 agosto','Festival del Capo di Leuca','Rassegna cameristica internazionale, organizzata dall’associazione Eleusi APS.'),
('2026-05-17','17 maggio','Palazzo Baronale, Torchiara (SA)','Festival «Primavera Musicale a Palazzo Baronale», organizzato dalla Società Italiana della Musica da Camera di Casal Velino (SA).')]),
(2025,[('2025-12-09','9 dicembre','Auditorium Nino Rota, Bari','Conservatorio «Niccolò Piccinni» di Bari.'),
('2025-12-03','3 dicembre','Auditorium Santa Chiara, Foggia','Rassegna «Musica Civica Young», organizzata dall’associazione Musica Civica.'),
('2025-11-23','23 novembre','Palazzo Vives-Frisari, Bisceglie','Organizzato dall’associazione ArteVives.'),
('2025-11-09','9 novembre','Il Palco in una Stanza, Manfredonia','Rassegna «Concerti d’autunno».'),
('2025-11-08','8 novembre','Museo Castromediano, Lecce','Stagione concertistica «Musica al Museo», organizzata dall’associazione «Mozart» di Lecce.'),
('2025-06-21','21 giugno','Sala Giardino, Lecce','55ª stagione concertistica «Classica d’Estate», organizzata dalla Camerata Musicale Salentina di Lecce.')])]
def lista(v): return '<ul class="lista">'+''.join(f'<li><time datetime="{d}">{g}</time><div><b>{l}</b><span>{t}</span></div></li>' for d,g,l,t in v)+'</ul>'
PROSSIMO='<div class="grande sale"><b>13 febbraio 2027</b><p>Teatro Tenda, Melograni Martino, Monteroni di Lecce. IX stagione concertistica «Opera Prima».</p></div>'
GRUPPO={"@context":"https://schema.org","@type":"MusicGroup","@id":SITO+"/#duo","name":"Duo Chiman","alternateName":"duo CHIMAN","url":SITO+"/","email":"duochiman@gmail.com","image":SITO+"/img/anteprima.jpg","logo":SITO+"/img/icona-512.png","description":"Duo di saxofono e pianoforte formato da Marco Mancini e Camilla Chiga.","genre":["Musica classica","Musica da camera"],"member":[{"@type":"Person","name":"Marco Mancini","description":"Saxofono"},{"@type":"Person","name":"Camilla Chiga","description":"Pianoforte"}],"sameAs":["https://www.instagram.com/duochiman","https://www.youtube.com/@duochiman","https://www.facebook.com/share/1D6CiiQRPR/"]}
EVENTO={"@context":"https://schema.org","@type":"MusicEvent","name":"Duo Chiman, saxofono e pianoforte","startDate":"2027-02-13","eventStatus":"https://schema.org/EventScheduled","eventAttendanceMode":"https://schema.org/OfflineEventAttendanceMode","location":{"@type":"Place","name":"Teatro Tenda, Melograni Martino","address":{"@type":"PostalAddress","addressLocality":"Monteroni di Lecce","addressRegion":"LE","addressCountry":"IT"}},"performer":{"@type":"MusicGroup","name":"Duo Chiman","url":SITO+"/"},"description":"IX stagione concertistica «Opera Prima»","image":SITO+"/img/anteprima.jpg"}

# ---------------------------------------------------------------- elenchi
LUOGHI=[('Teatro Petruzzelli','Bari'),('Accademia Filarmonica','Roma'),('Società Umanitaria','Milano'),('Istituto Francese','Napoli'),('Teatro Van Westerhout','Mola di Bari'),('Istituto Pontificio di Musica Sacra','Roma'),('Camerata Musicale Barese','Bari'),('Accademia Musicale Pescarese','Pescara'),('Camerata Musicale Salentina','Lecce'),('Amici della Musica','Foggia, Lucera e Caserta'),('Il Tempietto','Roma'),('Festival San Giacomo','Bologna'),('Scriabin Concert Series','Grosseto'),('FuoriPiano Festival','Potenza'),('Monferrato Classic Festival','Quargnento'),('Barletta Piano Festival','Barletta')]
PREMI=[('Osimo Piano Hours Festival','Osimo (AN)'),('Città di Spoleto','Spoleto'),('Concorso Orchestra Ferruccio Busoni','Fucecchio (FI)'),('Premio Nazionale delle Arti','XIII edizione'),('G. Rospigliosi','Lamporecchio (PT)'),('Luigi Nono','Venaria Reale (TO)'),('Curci','Barletta'),('Premio Niccolò Piccinni','Bari'),('A. Zinetti','Sanguinetto (VR)'),('A.M.A. Calabria','Lamezia Terme (CZ)'),('Rovere d’Oro','San Bartolomeo al Mare (IM)')]
def elenco(v): return '<ul class="elenco sale">'+''.join(f'<li>{a}<span>{b}</span></li>' for a,b in v)+'</ul>'
def scorri(v): return '<div>'+''.join(f'<span{" aria-hidden=true" if i>=len(v) else ""}>{x}</span>' for i,x in enumerate(v+v))+'</div>'

# ---------------------------------------------------------------- pagina iniziale
POSTO=(Q/'posto.js.txt').read_text(encoding='utf-8')
corpo=f'''
<header class="eroe" id="inizio">
  <img class="ferma" id="ferma" src="img/campana.webp" alt="Camilla Chiga tende la campana del sax verso chi guarda, accanto a Marco Mancini" fetchpriority="high">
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
  <div class="piani tre sale"><img src="img/insieme.webp" alt="Marco suona il sax soprano mentre Camilla lo guarda, con una partitura aperta in mano" width="1100" height="752" loading="lazy"></div>
  <div class="sale"><h2>Il riflesso di opere originali</h2>
  <p>Il duo nasce per proporre opere originali riadattate per saxofono e pianoforte. Da un lato rompe gli schemi abituali della tradizione, dall’altro rispecchia l’essenza della formazione.</p>
  <p>Due artisti che fanno dell’intensità e della profondità i propri alberi maestri, in cerca di una vibrante intesa con il pubblico. Hanno inciso per Da Vinci Classic, Digressione Music e Moto Armonico Records.</p>
  <a class="tasto altro" href="chi-siamo">Conosci il duo</a></div>
</div></section>
<section class="scorre" aria-label="Dove hanno suonato e concorsi vinti">{scorri(['Teatro Petruzzelli di Bari','Accademia Filarmonica di Roma','Società Umanitaria di Milano','Istituto Francese di Napoli','Camerata Musicale Barese','Teatro Van Westerhout','Istituto Pontificio di Musica Sacra','Camerata Musicale Salentina','Festival San Giacomo di Bologna','Accademia Musicale Pescarese'])}{scorri(['Osimo Piano Hours Festival','Città di Spoleto','Ferruccio Busoni di Fucecchio','Premio Nazionale delle Arti','G. Rospigliosi di Lamporecchio','Luigi Nono di Venaria Reale','Curci di Barletta','Premio Niccolò Piccinni di Bari','A. Zinetti di Sanguinetto','A.M.A. Calabria','Rovere d’Oro'])}</section>
<section class="progetti" id="progetti"><div class="largo">
  <h2 class="sale">Due programmi da concerto</h2>
  <div class="carte">
    <article class="carta tre sale"><img src="img/fogli.webp" alt="Camilla e Marco lanciano verso chi guarda i fogli di una partitura" loading="lazy" style="--m:74%;--d:74%"><div><h3><a href="progetti#metamorfosi-sonore">Metamorfosi Sonore</a></h3><p>Due celebri sonate trascritte dal duo: quella in La maggiore di César Franck, per sax contralto, e la n. 2 di Sergej Prokofiev, per sax soprano.</p></div></article>
    <article class="carta tre sale"><img src="img/soprano.webp" alt="Camilla e Marco con il sax soprano" loading="lazy" style="--m:44%"><div><h3><a href="progetti#reflects-francais">Reflects Français<br><em>dal Sogno alla Danza</em></a></h3><p>Il programma più virtuoso: «Mirages» di Vincent David, la «Sonata à la manière de Francis Poulenc» di Wijnand van Klaveren e una trascrizione ardita, «Le Bœuf sur le toit» di Darius Milhaud.</p></div></article>
  </div>
</div></section>
<section class="concerti" id="concerti"><div class="largo">
  <figure class="sale"><img src="img/applauso.webp" alt="Camilla e Marco ridono dopo un concerto, davanti ai polittici del Museo Castromediano" loading="lazy" width="1200" height="800"></figure>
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
  <div class="schermo sale" id="schermo"><img src="img/app.webp" alt="La schermata Pubblica dell’app, con l’anteprima del video e le scelte della regia" width="1440" height="900" loading="lazy"></div>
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
  [GRUPPO,{"@context":"https://schema.org","@type":"WebSite","name":"Duo Chiman","alternateName":"duo CHIMAN","url":SITO+"/"},EVENTO],f'\n<script src="apertura.js?v={V["apertura.js"]}" defer></script>',foto='img/campana.webp')

# ---------------------------------------------------------------- chi siamo
corpo=testata('Il Duo','Marco Mancini al saxofono, Camilla Chiga al pianoforte.','insieme','Marco suona il sax soprano mentre Camilla lo guarda, con una partitura aperta in mano',1100,752,'50% 30%','46% 30%',tel='soprano')+f'''
<section class="fascia"><div class="largo due">
  <p class="grandi sale">Formazione nata per proporre al panorama internazionale il <em>riflesso</em> di opere originali riadattate per saxofono e pianoforte.</p>
  <div class="testo sale"><p>Un progetto ambizioso che da un lato rompe tutti gli schemi abituali della tradizione e dall’altro rispecchia l’essenza della formazione.</p>
  <p>Due artisti internazionali che fanno dell’intensità e della profondità i propri alberi maestri, in grado di direzionare ogni performance verso una vibrante intesa con il pubblico.</p>
  <p>All’attivo hanno diverse incisioni per etichette internazionali quali Da Vinci Classic, Digressione Music e Moto Armonico Records.</p></div>
</div></section>
<section class="fascia vino"><div class="largo"><h2 class="sale">Dove hanno suonato</h2>{elenco(LUOGHI)}</div></section>
<section class="fascia"><div class="largo"><h2 class="sale">Concorsi vinti</h2>{elenco(PREMI)}
  <div class="reti"><a class="tasto pieno" href="progetti">I loro progetti</a><a class="tasto" href="concerti">I concerti</a></div></div></section>
{INVITO}
'''
pagina('chi-siamo','Il Duo: Marco Mancini e Camilla Chiga | Duo Chiman','Chi è il Duo Chiman: Marco Mancini, saxofono, e Camilla Chiga, pianoforte. I teatri e i festival in cui hanno suonato, i concorsi vinti, le incisioni.',corpo,[GRUPPO],foto='img/insieme.webp')

# ---------------------------------------------------------------- progetti
def lett(id_,img,et,piccolo=True): return f'<button class="lettore{" piccolo" if piccolo else ""}" data-yt="{id_}" aria-label="{et}"><i><img src="img/{img}.webp" alt="" width="508" height="904" loading="lazy"></i></button>'
corpo=testata('Progetti','Due programmi da concerto: le grandi sonate trascritte dal duo e la Francia, dal sogno alla danza.','fogli','Camilla e Marco lanciano verso chi guarda i fogli di una partitura',1100,733,'50% 30%','78% 30%')+f'''
<section class="fascia vino programma" id="metamorfosi-sonore"><div class="largo">
  <div class="capo sale"><h2>Metamorfosi Sonore</h2><p>Il progetto di punta del duo, che lo accompagna sin dalle origini: due celebri sonate del repertorio violinistico e flautistico, riproposte per saxofono e pianoforte.</p></div>
  <ul class="opere">
    <li class="sale"><span class="chi">César Franck</span><span class="cosa">Sonata in La maggiore per violino e pianoforte<span>Versione per saxofono contralto e pianoforte, trascritta dal duo. Nel video, un estratto del III movimento.</span></span>{lett('kdwel25pLCs','video-franck','Guarda il video: Sonata di César Franck, estratto del III movimento')}</li>
    <li class="sale"><span class="chi">Sergej Prokofiev</span><span class="cosa">Sonata n. 2 in Re maggiore op. 94 per flauto e pianoforte<span>Versione per saxofono soprano e pianoforte, trascritta dal duo. Nel video, un estratto del IV movimento.</span></span>{lett('X6i5SNoBMAY','video-prokofiev','Guarda il video: Sonata n. 2 di Sergej Prokofiev, estratto del IV movimento')}</li>
  </ul>
</div></section>
<section class="fascia programma" id="reflects-francais"><div class="largo">
  <div class="capo sale"><h2>Reflects Français <em>dal Sogno alla Danza</em></h2><p>Il progetto decisamente più virtuoso del duo: unisce il repertorio originale per saxofono e pianoforte a una delle trascrizioni più ardite e provocatorie del repertorio classico.</p></div>
  <ul class="opere">
    <li class="sale"><span class="chi">Vincent David</span><span class="cosa">Mirages<span>Per saxofono soprano e pianoforte.</span></span></li>
    <li class="sale"><span class="chi">Wijnand van Klaveren</span><span class="cosa">Sonata à la manière de Francis Poulenc<span>Per saxofono contralto e pianoforte.</span></span></li>
    <li class="sale"><span class="chi">Darius Milhaud</span><span class="cosa">Le Bœuf sur le toit<span>Trascrizione per saxofono e pianoforte.</span></span></li>
  </ul>
</div></section>
{INVITO}{LUCE}
'''
pagina('progetti','Progetti: Metamorfosi Sonore e Reflects Français | Duo Chiman','I programmi da concerto del Duo Chiman: Metamorfosi Sonore, con le sonate di Franck e Prokofiev trascritte per sax e pianoforte, e Reflects Français.',corpo,[],foto='img/fogli.webp')

# ---------------------------------------------------------------- media
FOTO=[('museo','l','Il duo suona al Museo Castromediano di Lecce, visto dall’alto, davanti al pubblico','50% 50%'),('manfredonia','v','Camilla e Marco sorridono dopo il concerto di Manfredonia','50% 30%'),('palco','','Il duo in concerto a Il Palco in una Stanza, a Manfredonia','50% 60%'),('soprano','','Camilla e Marco con il sax soprano','50% 30%'),('foggia','v','Il duo sul palco dell’Auditorium Santa Chiara di Foggia, visto dalla galleria','50% 88%'),('campana','l','Camilla tende la campana del sax verso chi guarda, accanto a Marco','50% 40%'),('sguardo','','Camilla in primo piano, Marco alle sue spalle con il sax','50% 30%'),('insieme','','Marco suona il sax soprano mentre Camilla lo guarda','50% 30%'),('applauso','w','Camilla e Marco ridono dopo un concerto al Museo Castromediano','50% 66%')]
corpo=testata('Media','Video e foto del duo, dal palco e dallo studio.','palco','Il duo in concerto a Il Palco in una Stanza, a Manfredonia',1280,853,'40% 60%','34% 60%')+f'''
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
  <div class="foto">{''.join(f'<a class="{c}" href="img/{n}.webp"><img src="img/{n}.webp" alt="{a}" loading="lazy" style="--p:{p}"></a>' for n,c,a,p in FOTO)}</div>
</div></section>
{INVITO}{LUCE}
'''
pagina('media','Video e foto | Duo Chiman, saxofono e pianoforte','Video e foto del Duo Chiman: Run, bird dalla Fuzzy Bird Sonata con la partitura che si accende, le sonate di Franck e Prokofiev, le immagini dai concerti.',corpo,[],foto='img/palco.webp')

# ---------------------------------------------------------------- concerti
corpo=testata('Concerti','Dove ascoltare il duo, e dove ha suonato.','museo','Il duo suona al Museo Castromediano di Lecce, visto dall’alto, davanti al pubblico',1280,853,'40% 40%','14% 30%')+f'''
<section class="fascia"><div class="largo due">
  <div><h2 class="sale">Il prossimo</h2></div>
  <div>{PROSSIMO.replace('margin-top','margin-top')}<p class="nota">Il concerto è organizzato dall’associazione «Opera Prima» di Lecce.</p></div>
</div></section>
<section class="fascia carbone"><div class="largo due">
  <div><h2 class="sale">Già suonati</h2><p class="nota">Per portare il duo nella vostra stagione, scrivete a <a href="mailto:duochiman@gmail.com">duochiman@gmail.com</a>.</p></div>
  <div>{''.join(f'<h3 class="anno">{a}</h3>'+lista(v) for a,v in CONC[1:])}</div>
</div></section>
{INVITO}
'''
pagina('concerti','Concerti | Duo Chiman, saxofono e pianoforte','I concerti del Duo Chiman: il prossimo è il 13 febbraio 2027 al Teatro Tenda di Monteroni di Lecce. Le date del 2026 e del 2025, da Lecce a Bari e Foggia.',corpo,[EVENTO],foto='img/museo.webp')

# ---------------------------------------------------------------- contatti
corpo=testata('Contatti','Per concerti, proposte e collaborazioni.','sguardo','Camilla in primo piano, Marco alle sue spalle con il sax',1000,702,'50% 30%','68% 30%')+f'''
<section class="fascia"><div class="largo">
  <h2 class="sale">Scriveteci</h2>
  <a class="indirizzo sale" href="mailto:duochiman@gmail.com">duochiman@gmail.com</a>
  <p class="nota" style="font-size:18px;max-width:34em">Per invitare il duo in una stagione o in un festival bastano la data, il luogo e il programma che vi interessa: Metamorfosi Sonore o Reflects Français.</p>
  <div class="reti">{RETI}</div>
</div></section>
'''
pagina('contacts','Contatti | Duo Chiman, saxofono e pianoforte','Scrivi al Duo Chiman per concerti, proposte e collaborazioni: duochiman@gmail.com. I profili su Instagram, YouTube e Facebook.',corpo,[],foto='img/sguardo.webp')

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
