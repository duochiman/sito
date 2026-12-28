{
const $=i=>document.getElementById(i),tutti=s=>document.querySelectorAll(s),fermo=matchMedia('(prefers-reduced-motion:reduce)').matches;
// menu
const nav=$('nav'),apri=$('apri'),sceso=()=>nav.classList.toggle('sceso',scrollY>40);
addEventListener('scroll',sceso,{passive:true});sceso();
apri.onclick=()=>apri.setAttribute('aria-expanded',nav.classList.toggle('aperto'));
tutti('nav a').forEach(a=>a.addEventListener('click',()=>{nav.classList.remove('aperto');apri.setAttribute('aria-expanded',false)}));
// comparse e inclinazioni
const vede=new IntersectionObserver(v=>v.forEach(e=>{if(e.isIntersecting){e.target.classList.add('su');vede.unobserve(e.target)}}),{rootMargin:'0px 0px 10% 0px'});
tutti('.sale').forEach(e=>vede.observe(e));
if(!fermo)tutti('.tre').forEach(e=>{e.addEventListener('pointermove',v=>{const r=e.getBoundingClientRect();e.style.setProperty('--rx',((v.clientX-r.left)/r.width*2-1).toFixed(3));e.style.setProperty('--ry',((v.clientY-r.top)/r.height*2-1).toFixed(3))});e.addEventListener('pointerleave',()=>{e.style.setProperty('--rx',0);e.style.setProperty('--ry',0)})});
// una data passata sotto il dito o sotto il puntatore accende la sua nota sul pentagramma, e viceversa
tutti('.lista li[data-d],.nt').forEach(e=>{const d=e.dataset.d;for(const [v,s] of [['pointerenter',1],['pointerleave',0]])e.addEventListener(v,()=>tutti(`.lista li[data-d="${d}"],.nt[data-d="${d}"]`).forEach(x=>x.classList.toggle('accesa',!!s)))});
// il prossimo concerto si aggiorna da solo: passata una data, compare la successiva
$('anno').textContent=Math.max(2026,new Date().getFullYear());
const pr=$('prossimi');if(pr){const o=new Date(),oggi=new Date(o-o.getTimezoneOffset()*6e4).toISOString().slice(0,10),v=JSON.parse(pr.textContent),c=v.find(x=>x.d>=oggi);
 tutti('.nt').forEach(n=>n.classList.toggle('fatta',!n.closest('.finito')&&n.dataset.d<oggi));
 if(c!==v[0]){tutti('[data-p]').forEach(e=>{e.hidden=!c;if(c)e.querySelectorAll('[data-v]').forEach(q=>q.textContent=c[q.dataset.v])});tutti('[data-futuri] li').forEach(l=>{if(!c||l.dataset.d<=c.d)l.remove()})}}
// il Reel parte quando si vede e si ferma quando esce
const reel=$('reel');if(reel)new IntersectionObserver(v=>v.forEach(e=>{if(e.isIntersecting&&!fermo)reel.play().catch(()=>{});else reel.pause()})).observe(reel);
// la partitura nello spazio segue lo stesso istante del video nel telefono; con «Ascolta» comanda l'audio
const sp=$('spartito');if(sp&&window.WebGL2RenderingContext){const base=(document.documentElement.dataset.radice||'')+'nastro/',b=$('suona'),testo=b.textContent,a=new Audio;a.preload='none';a.loop=true;a.src=base+'run-bird.mp3';let p=null,vista=false,chiesto=false,gira=0,prima=0,q=0,gx=0,gy=0,ux=0,uy=0;
 const script=n=>new Promise((o,x)=>{const s=document.createElement('script');s.src=base+n+'?v='+sp.dataset.v;s.onload=o;s.onerror=x;document.head.append(s)}),figura=()=>new Promise((o,x)=>{const i=new Image;i.onload=()=>o(i);i.onerror=x;i.src=base+'nastro.webp'});
 const passo=n=>{gira=0;const dt=Math.min(.05,(n-prima)/1000||.016);prima=n;const suona=!a.paused,m=suona?a.currentTime:reel&&!reel.paused?reel.currentTime:null;q+=dt;if(m!==null){const d=m-q;q=Math.abs(d)>.25?m:q+d*.12}if(q>=NASTRO.dur)q-=NASTRO.dur;
  if(suona&&reel){const d=reel.currentTime-a.currentTime;if(reel.paused&&!fermo)reel.play().catch(()=>{});if(Math.abs(d)>.2&&Math.abs(d)<13.6)reel.currentTime=a.currentTime}
  gx+=(ux-gx)*(1-Math.exp(-dt*4));gy+=(uy-gy)*(1-Math.exp(-dt*4));p.gx=gx;p.gy=gy;p.t=n/1000;p.disegna(q);if(vista)gira=requestAnimationFrame(passo)};
 const fissa=()=>{p.t=2;p.disegna(6)},sveglia=()=>{if(!p)return;if(fermo&&a.paused)fissa();else if(vista&&!gira)gira=requestAnimationFrame(passo)};
 new IntersectionObserver(v=>{if(!v[0].isIntersecting||chiesto)return;chiesto=true;Promise.all([figura(),script('partitura.js'),script('nastro.js')]).then(([i])=>{p=partitura(sp,NASTRO,i);if(!p)return;p.posto=r=>r<1.02?[.02,-.10,2.95]:[.56,-.36-.10*Math.max(0,Math.min(1,(900-innerHeight)/250)),2.18];sp.classList.add('su');sveglia()}).catch(()=>{})},{rootMargin:'80% 0px'}).observe(sp);
 new IntersectionObserver(v=>{vista=v[0].isIntersecting;if(!vista&&!a.paused){a.pause();b.textContent=testo}sveglia()}).observe(sp);addEventListener('resize',()=>fermo&&p&&fissa());
 sp.parentElement.addEventListener('pointermove',e=>{const r=sp.getBoundingClientRect();ux=(e.clientX-r.left)/r.width-.5;uy=(e.clientY-r.top)/r.height-.5});
 b.onclick=async()=>{if(a.paused){a.currentTime=reel&&!reel.paused?reel.currentTime%14:0;try{await a.play();b.textContent=b.dataset.ferma;sveglia()}catch(e){location.href='https://www.instagram.com/reel/DhTD3UbIlE-/'}}else{a.pause();b.textContent=testo}}}
// scene calcolate prima: i fotogrammi si disegnano su un canvas, fra due vicini si sfuma; seguono lo scorrimento oppure la mano
if(!fermo)tutti('canvas[data-film]').forEach(cv=>{const d=cv.dataset,tel=d.tel&&innerWidth<innerHeight*.8,dir=(document.documentElement.dataset.radice||'')+(tel?d.tel:d.film),T=+(tel?d.ntel:d.n),salta=!tel&&T>30&&(innerWidth<861||(navigator.connection||{}).saveData)?2:1,N=Math.ceil((T-1)/salta)+1,cop=(tel?'.5,.5':d.cop||'.5,.5').split(',').map(Number),vede=tel?0:+(d.vede||0),Q=tel||salta>1?1:+(d.salto||1),cala=d.cala&&!tel?($('nav')||{}).offsetHeight||0:0,box=cv.closest('section'),mano=d.guida==='mano',c=cv.getContext('2d',{alpha:false}),im=Array(N).fill(null);let n=0,ult=-9,vista=false,gira=0,prima=0,x=mano?.2:0,v=x,tocco=-9e9;
 const ordine=im.map((_,i)=>i).sort((a,b)=>(a%8?a%4?a%2?3:2:1:0)-(b%8?b%4?b%2?3:2:1:0)||a-b),carica=()=>{if(!ordine.length)return;const i=ordine.shift(),m=new Image;m.decoding='async';m.onload=()=>{const ok=()=>{im[i]=m;n++;ult=-9;carica()};m.decode?m.decode().then(ok,ok):ok()};m.onerror=carica;m.src=`${dir}/${String(Math.min(T-1,i*salta)).padStart(3,'0')}.webp`};
 const vicino=i=>{for(let k=0;k<N;k++){if(im[i-k])return i-k;if(im[i+k])return i+k}return -1},metti=(m,a,x)=>{const w=cv.width,h=cv.height,giu=cala?Math.round(cala*x*x*(3-2*x)*w/cv.clientWidth):0,s=Math.min(Math.max(w/m.naturalWidth,h/m.naturalHeight),vede?w/(vede*m.naturalWidth):9),W=m.naturalWidth*s,H=m.naturalHeight*s;c.globalAlpha=a;c.drawImage(m,(w-W)*cop[0],(h-H)*cop[1]+giu,W,H);c.globalAlpha=1;if(giu){c.fillStyle='#090807';c.fillRect(0,0,w,giu)}if(H<h-1){const y=(h-H)*cop[1],g=(a,b)=>{const q=c.createLinearGradient(0,a,0,b);q.addColorStop(0,'#090807');q.addColorStop(1,'rgba(9,8,7,0)');return q};c.fillStyle='#090807';c.fillRect(0,0,w,y);c.fillRect(0,y+H,w,h-y-H);c.fillStyle=g(y,y+H*.12);c.fillRect(0,y,w,H*.12);c.fillStyle=g(y+H,y+H*.88);c.fillRect(0,y+H*.88,w,H*.12+1)}};
 const disegna=x=>{const p=Math.min(1.5,devicePixelRatio||1),w=Math.round(cv.clientWidth*p),h=Math.round(cv.clientHeight*p);if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h;ult=-9}const f=x*(N-1);if(!n||Math.abs(f-ult)<.004)return;ult=f;const i=Math.floor(f),a=vicino(i);if(a<0)return;metti(im[a],1,x);if(im[i+1]&&a===i&&f-i>.01)metti(im[i+1],f-i,x);cv.classList.add('su')};
 const passo=q=>{gira=0;const dt=Math.min(.05,(q-prima)/1000||.016);prima=q;if(mano){if(q-tocco>2600)v=.5-.5*Math.cos(q*.00042)}else{const r=box.getBoundingClientRect(),g=r.height-innerHeight;v=g>4?Math.max(0,Math.min(1,-r.top/g)):0}const w=!mano&&Math.abs(v-x)<.56*Q/(N-1)?Math.min(1,Math.round(v*(N-1)/Q)*Q/(N-1)):v;x+=(w-x)*(1-Math.exp(-dt*(mano?6:9)));disegna(x);if(vista)gira=requestAnimationFrame(passo)};
 if(mano)box.addEventListener('pointermove',e=>{const r=box.getBoundingClientRect();v=Math.max(0,Math.min(1,(e.clientX-r.left)/r.width));tocco=performance.now()});
 let partito=false;new IntersectionObserver(e=>{if(e[0].isIntersecting&&!partito){partito=true;for(let k=0;k<5;k++)carica()}},{rootMargin:'140% 0px'}).observe(box);new IntersectionObserver(e=>{vista=e[0].isIntersecting;if(vista&&!gira)gira=requestAnimationFrame(passo)}).observe(box)});
// la schermata dell'app si alza scorrendo
const schermo=$('schermo');if(schermo){const alza=()=>{const r=schermo.getBoundingClientRect();schermo.style.setProperty('--giu',Math.max(0,Math.min(1,(innerHeight-r.top)/(innerHeight*.75))).toFixed(3))};addEventListener('scroll',alza,{passive:true});alza()}
// i video di YouTube si caricano solo quando si aprono
tutti('.lettore').forEach(b=>b.addEventListener('click',()=>{if(b.classList.contains('aperto'))return;
 if(b.classList.contains('piccolo')){const d=$('luce');d.setAttribute('data-solo','');d.firstElementChild.innerHTML=`<iframe style="width:min(92vw,calc(88vh*9/16));aspect-ratio:9/16;border:0;border-radius:12px;display:block" src="https://www.youtube-nocookie.com/embed/${b.dataset.yt}?autoplay=1&rel=0" title="${b.getAttribute('aria-label')}" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe>`;d.showModal();return}
 b.classList.add('aperto');b.querySelector('i').innerHTML=`<iframe src="https://www.youtube-nocookie.com/embed/${b.dataset.yt}?autoplay=1&rel=0" title="${b.getAttribute('aria-label')}" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe>`}));
// foto grandi: si scorrono con le frecce, con la tastiera o con il dito
const luce=$('luce');if(luce){const foto=[...tutti('.muro a')],posto=luce.firstElementChild;let n=0,x0=null;
 const mostra=k=>{n=(k+foto.length)%foto.length;const a=foto[n];posto.innerHTML='';const i=new Image();i.src=a.getAttribute('href');i.alt=a.querySelector('img').alt;posto.append(i);new Image().src=foto[(n+1)%foto.length].getAttribute('href')};
 foto.forEach((a,k)=>a.addEventListener('click',e=>{e.preventDefault();luce.removeAttribute('data-solo');mostra(k);luce.showModal()}));
 luce.addEventListener('click',e=>{const b=e.target.closest('button');if(b&&b.classList.contains('prec'))mostra(n-1);else if(b&&b.classList.contains('succ'))mostra(n+1);else if(e.target===luce||b)luce.close()});
 luce.addEventListener('keydown',e=>{if(luce.hasAttribute('data-solo'))return;if(e.key==='ArrowLeft')mostra(n-1);if(e.key==='ArrowRight')mostra(n+1)});
 luce.addEventListener('touchstart',e=>{x0=e.touches.length===1?e.touches[0].clientX:null},{passive:true});
 luce.addEventListener('touchend',e=>{if(x0===null||luce.hasAttribute('data-solo'))return;const d=e.changedTouches[0].clientX-x0;if(Math.abs(d)>45)mostra(n+(d<0?1:-1))});
 luce.addEventListener('close',()=>posto.innerHTML='')}
// sul telefono ogni gruppo di foto si apre per intero con un tocco
tutti('.muro').forEach(m=>{const resto=[...m.querySelectorAll('.fila')].slice(2).reduce((s,f)=>s+f.children.length,0);if(!resto)return;const b=document.createElement('button');b.className='tasto piu';b.textContent=document.documentElement.lang==='en'?`${resto} more photos`:`Altre ${resto} foto`;b.onclick=()=>m.classList.add('tutto');m.append(b)});
// i testi per chi organizza si copiano con un tocco
tutti('.copia').forEach(b=>b.addEventListener('click',async()=>{const t=[...$(b.dataset.copia).querySelectorAll('p')].map(p=>p.textContent.trim()).join('\n\n'),prima=b.textContent;try{await navigator.clipboard.writeText(t)}catch(e){const a=document.createElement('textarea');a.value=t;document.body.append(a);a.select();document.execCommand('copy');a.remove()}b.textContent=b.dataset.fatto;setTimeout(()=>b.textContent=prima,1800)}));
// Nuée ardente: il riquadro si apre con lo scorrimento; dentro salgono braci, solo mentre si vede
const nuee=$('nuee-ardente');if(nuee){const palco=nuee.firstElementChild,b=nuee.querySelector('.avvia');
 if(b)b.onclick=()=>{palco.classList.add('aperto');palco.insertAdjacentHTML('beforeend',`<iframe src="https://www.youtube-nocookie.com/embed/${b.dataset.yt}?autoplay=1&rel=0" title="${b.getAttribute('aria-label')}" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe>`)};
 if(!fermo&&!nuee.dataset.nube){const apri=()=>{const r=nuee.getBoundingClientRect(),H=innerHeight,g=innerWidth>860;let a=g?(H*.8-r.top)/(H*1.28):(H*.98-r.top)/(H*.62);a=Math.max(0,Math.min(1,a));nuee.style.setProperty('--a',(a*a*(3-2*a)).toFixed(4))};addEventListener('scroll',apri,{passive:true});addEventListener('resize',apri);apri();
  const c=nuee.querySelector('canvas'),x=c.getContext('2d'),f=document.createElement('canvas');f.width=f.height=32;const y=f.getContext('2d'),q=y.createRadialGradient(16,16,0,16,16,16);q.addColorStop(0,'rgba(255,236,190,1)');q.addColorStop(.18,'rgba(255,170,70,.85)');q.addColorStop(.5,'rgba(255,92,24,.22)');q.addColorStop(1,'rgba(255,70,10,0)');y.fillStyle=q;y.fillRect(0,0,32,32);
  let W=0,H=0,s=1,vede=false,t0=0;const caso=Math.random,B=Array.from({length:74},()=>({x:caso(),y:caso(),z:caso(),v:.035+caso()*.075,f:caso()*7})),misura=()=>{s=Math.min(devicePixelRatio||1,1.5);W=c.clientWidth;H=c.clientHeight;c.width=W*s;c.height=H*s};
  const giro=n=>{if(!vede)return;requestAnimationFrame(giro);const d=Math.min(.05,(n-t0)/1000);t0=n;x.setTransform(s,0,0,s,0,0);x.clearRect(0,0,W,H);x.globalCompositeOperation='lighter';
   for(const p of B){p.y-=p.v*d*(1+p.z);p.f+=d*(1+p.z);if(p.y<-.04){p.y=1.04;p.x=caso()}const r=(1.6+p.z*p.z*9)*W/1300+1.2,X=(p.x+Math.sin(p.f*.9)*.018+Math.sin(p.f*.37)*.03)*W,Y=p.y*H;x.globalAlpha=Math.max(0,Math.min(1,p.y*1.25))*(.45+.5*Math.sin(p.f*3+p.x*9)**2);x.drawImage(f,X-r*2,Y-r*2,r*4,r*4)}x.globalAlpha=1};
  addEventListener('resize',()=>vede&&misura());new IntersectionObserver(v=>{const e=v[0].isIntersecting;if(e&&!vede){vede=true;misura();t0=performance.now();requestAnimationFrame(giro)}else vede=e}).observe(c)}}
}
