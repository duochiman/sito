#!/bin/bash
# Pubblicare il sito. Si lancia dalla cartella principale dell'archivio:
#   bash sorgente/pubblica.sh anteprima "che cosa cambia"   mostra le modifiche su duochiman.com/anteprima/, senza toccare il sito vero
#   bash sorgente/pubblica.sh approva "che cosa cambia"     dopo il si' di Marco: l'anteprima diventa il sito vero e la cartella sparisce
#   bash sorgente/pubblica.sh scarta                        toglie l'anteprima e lascia il sito vero com'e'
#   bash sorgente/pubblica.sh diretto "che cosa cambia"     solo per file tecnici che chi visita non vede: rigenera il sito vero da sorgente/
# Come si lavora: la prima volta «anteprima» copia tutto il sito in anteprima/ e si ferma. Poi si modificano anteprima/sorgente/ (e, se servono, anteprima/img, film, video, font) e si rilancia «anteprima».
# L'anteprima e' nascosta ai motori di ricerca, ma non e' segreta: chi ha l'indirizzo la vede.
main(){
set -e; cd "$(git rev-parse --show-toplevel)"; local MODO=$1 MSG=$2 A=anteprima PARTI="sorgente img film video font" d T i r
manda(){ git add -A; if git diff --cached --quiet; then echo "niente di nuovo da pubblicare"; return 0; fi
  git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -qm "$1"; T=$(date -u -d '-3 seconds' +%Y-%m-%dT%H:%M:%SZ); git push -q origin HEAD:main; git rev-parse --short=7 HEAD
  if [ "$ASPETTA" = no ] || ! command -v gh >/dev/null; then echo "inviato: in linea fra un minuto circa"; return 0; fi
  for i in $(seq 1 60); do r=$(gh api repos/duochiman/sito/actions/runs --jq ".workflow_runs[0]|select(.created_at>=\"$T\")|\"\(.status) \(.conclusion)\"" 2>/dev/null || true); [ "$r" = "completed success" ] && { echo "in linea alle $(date +%H:%M)"; return 0; }; [ "$r" = "completed failure" ] && { echo "GitHub non ha pubblicato: guardare Actions"; return 1; }; sleep 5; done; echo "inviato, ma GitHub non ha ancora confermato"; }
genera(){ local o; o=$(python3 "$@") || { echo "$o"; echo "le pagine non sono state generate"; return 1; }; echo "$o" | grep -v '^pagine:' || true; if echo "$o" | grep -q 'DA TRADURRE'; then echo "mancano le traduzioni in inglese.json"; return 2; fi; }
git fetch -q origin main; if ! git merge-base --is-ancestor origin/main HEAD; then echo "L'archivio in linea e' piu' avanti di questa copia: prima «git pull»."; return 1; fi
case "$MODO" in
 anteprima) [ -n "$MSG" ] || { echo "manca la descrizione"; return 1; }
  if [ ! -d $A/sorgente ]; then rm -rf $A; mkdir $A; cp -r $PARTI $A/; git rev-parse HEAD > $A/nata-da.txt; echo "creata $A/: fai le modifiche in $A/sorgente/ e rilancia questo comando"; return 0; fi
  genera $A/sorgente/genera.py $A --anteprima || [ $? = 2 ]; manda "Anteprima: $MSG"; echo "https://duochiman.com/anteprima/";;
 approva) [ -n "$MSG" ] || { echo "manca la descrizione"; return 1; }; [ -d $A/sorgente ] || { echo "non c'e' nessuna anteprima da approvare"; return 1; }
  if ! git diff --quiet "$(cat $A/nata-da.txt)" HEAD -- $PARTI; then echo "Il sito vero e' cambiato dopo l'inizio dell'anteprima: prima vanno riportate anche li' queste modifiche:"; git diff --stat "$(cat $A/nata-da.txt)" HEAD -- $PARTI | tail -8; return 1; fi
  genera $A/sorgente/genera.py $A --anteprima || return 1   # una frase non tradotta ferma l'approvazione
  for d in $PARTI; do rm -rf "$d"; mv "$A/$d" "$d"; done; rm -rf $A; genera sorgente/genera.py . --online; manda "$MSG"; echo "https://duochiman.com/";;
 scarta) rm -rf $A; manda "Tolta l'anteprima";;
 diretto) [ -n "$MSG" ] || { echo "manca la descrizione"; return 1; }; genera sorgente/genera.py . --online || return 1; manda "$MSG"; echo "https://duochiman.com/";;
 *) sed -n 2,8p sorgente/pubblica.sh; return 1;;
esac; }
main "$@"; exit $?
