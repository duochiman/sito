# copertina di prova: foto del disco, scritta «Metamorfosi Sonore» del vecchio sito, nome del duo
import re,base64,io,pathlib
from playwright.sync_api import sync_playwright
from PIL import Image
a=Image.open('/home/claude/sito/grandi/D_FRONTE_DEFINITIVA.jpg').convert('RGB'); w,h=a.size; a=a.crop((round(.125*w),0,round(.815*w),h)); b=io.BytesIO(); a.save(b,'JPEG',quality=94); d='data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
t=pathlib.Path('/home/claude/sito-github/progetti.html').read_text(encoding='utf-8'); svg=re.search(r'<svg class="scritta".*?</svg>',t,re.S)[0]
H=f'''<!doctype html><meta charset=utf-8><style>@font-face{{font-family:F;src:url(data:font/ttf;base64,{base64.b64encode(open('/home/claude/cinema/sottile.ttf','rb').read()).decode()})}}*{{margin:0}}body{{width:1500px;height:1370px;background:#0b0806;position:relative;overflow:hidden}}img{{position:absolute;left:70px;bottom:-40px;width:1360px;filter:brightness(1.32) contrast(.98);-webkit-mask:linear-gradient(transparent,#000 16%),linear-gradient(90deg,transparent,#000 9%,#000 91%,transparent);-webkit-mask-composite:source-in}}svg{{position:absolute;left:84px;top:70px;width:830px;height:auto}}p{{position:absolute;color:#dcb871;font:66px F;right:88px;top:104px;letter-spacing:.02em}}</style><img src="{d}">{svg}<p>Duo Chiman</p>'''
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); g=b.new_page(viewport={'width':1500,'height':1370}); g.set_content(H); g.wait_for_timeout(400); g.screenshot(path='/home/claude/cinema/copertina.png'); b.close()
