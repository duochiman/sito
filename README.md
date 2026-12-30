# Sito del Duo Chiman

I file di questo archivio sono il sito: ogni modifica del ramo principale va online da sola in pochi minuti.

- `index.html` è la soglia: la foto con la cassaforte che si apre, il logo e due ingressi, il sito (`home.html`) e l'app (`app.html`).
- Le altre pagine (`chi-siamo.html`, `progetti.html`, `concerti.html`, `media.html`, `contacts.html`, `privacy-policy.html`) hanno gli stessi indirizzi del sito precedente, senza `.html`. In più ci sono `discografia.html`, `organizzatori.html` e la versione inglese nella cartella `en`.
- `img`, `video`, `film`, `font`: immagini, filmato della pagina iniziale, fotogrammi e filmati delle scene 3D, caratteri.
- `sorgente`: da qui si modifica il sito. I testi e le pagine stanno in `genera.py`, l'aspetto in `stile.css`, menu, video e foto grandi in `sito.js`, la soglia in `soglia.js.txt` (posizioni e luce) e `apertura.js` (la cassaforte in 3D), la nube in `nuvola.js`, il pianoforte della home in `corde.js`, la metamorfosi del violino in `filmato.js` (ricette in `pianoforte/leggimi.txt` e `metamorfosi/leggimi.txt`), la partitura in `nastro/`, i testi inglesi in `inglese.json`. In `prove-3d` ci sono i programmi che hanno calcolato le scene. `metamorfosi.svg.txt` è il disegno della scritta «Metamorfosi Sonore»; `immagini.py` dice da quale foto e con quale taglio nasce ogni immagine.

## Come si pubblica una modifica

Il sito vero (duochiman.com) cambia solo dopo il sì di Marco. Prima la modifica si guarda in anteprima. Dalla cartella principale:

1. `bash sorgente/pubblica.sh anteprima "che cosa cambia"` crea `anteprima/`, una copia del sito su duochiman.com/anteprima/: nascosta ai motori di ricerca, con un cartellino «Anteprima» (non è segreta: chi ha l'indirizzo la vede). Le modifiche si fanno in `anteprima/sorgente/`; poi si rilancia lo stesso comando.
2. Dopo il sì, `bash sorgente/pubblica.sh approva "che cosa cambia"`: l'anteprima diventa il sito vero e la cartella sparisce. Se invece non piace, `bash sorgente/pubblica.sh scarta`.
3. `bash sorgente/pubblica.sh diretto "che cosa cambia"` rigenera il sito vero da `sorgente/`: solo per file tecnici che chi visita non vede.

Lo script si ferma se manca una traduzione, se l'archivio in linea è più avanti della copia o se il sito vero è cambiato mentre c'era un'anteprima.

Da non togliere mai: `CNAME` (l'indirizzo vero del sito) e `google4cef9e40c0cb769a.html` (la verifica di Google Search Console).

L'archivio è pubblico: niente password, chiavi o dati personali qui dentro. Foto, testi e loghi sono del Duo Chiman, tutti i diritti riservati. I caratteri Fraunces e Inter hanno la licenza OFL (cartella `font`); anche Roboto, da cui viene il disegno della scritta.
