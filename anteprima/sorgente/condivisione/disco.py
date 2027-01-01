# L'immagine che si vede quando si condivide la pagina del disco (1200x630): python3 disco.py uscita.jpg ["prima riga" "seconda riga"]
# Serve Playwright con Chrome. Se cambia la data o si aggiunge «ascoltalo su...», basta cambiare le righe.
import sys,pathlib,io
from PIL import Image
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).resolve().parents[2]; U=sys.argv[1]; r1,r2=(sys.argv[2:4] if len(sys.argv)>3 else ('Dal 27 gennaio 2027','per Da Vinci Classics'))
H=f'''<!DOCTYPE html><meta charset="utf-8"><style>@font-face{{font-family:Fr;src:url(file://{R}/font/fraunces.woff2);font-weight:100 900}}@font-face{{font-family:In;src:url(file://{R}/font/inter.woff2);font-weight:100 900}}
*{{margin:0;box-sizing:border-box}}body{{width:1200px;height:630px;background:#090806;position:relative;overflow:hidden}}.c{{position:absolute;left:59px;top:46px;width:517px;height:538px;border:1px solid rgba(245,239,228,.2)}}
h1{{position:absolute;left:636px;top:104px;font:400 96px/89px Fr;letter-spacing:-.028em;color:#f5efe4;font-optical-sizing:auto}}p{{position:absolute;left:636px;top:309px;font:400 27px/39px In;color:#d6d1c7;white-space:nowrap}}.l{{position:absolute;left:636px;top:443px;width:330px}}</style>
<img class="c" src="file://{R}/img/stolen-voices-copertina.jpg"><h1>Stolen<br>Voices</h1><p>{r1}<br>{r2}</p><img class="l" src="file://{R}/img/logo_o.webp">'''
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files']); g=b.new_page(viewport={'width':1200,'height':630}); f=pathlib.Path(U).with_suffix('.html'); f.write_text(H,encoding='utf-8'); g.goto(f'file://{f.resolve()}'); g.evaluate('document.fonts.ready'); g.wait_for_timeout(400); im=Image.open(io.BytesIO(g.screenshot())).convert('RGB'); im.save(U,quality=88,subsampling=0,optimize=True); f.unlink(); b.close()
