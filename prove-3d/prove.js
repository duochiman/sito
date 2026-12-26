// Pagina delle prove: ogni scena lavora solo quando si vede.
{
const $=i=>document.getElementById(i),fermo=matchMedia('(prefers-reduced-motion:reduce)').matches,piccolo=innerWidth<800||matchMedia('(pointer:coarse)').matches;
const liscio=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)};
const quanto=s=>{const r=s.getBoundingClientRect(),d=r.height-innerHeight;return d>4?Math.max(0,Math.min(1,-r.top/d)):0}; // quanto si e' scorso dentro una scena
const scene=[];
const scena=(id,avvia)=>{const s=$(id),o={s,vista:false,pronta:null};scene.push(o);
  new IntersectionObserver(e=>{if(e[0].isIntersecting&&!o.pronta){try{o.pronta=avvia(s)||(()=>{})}catch(x){o.pronta=()=>{};s.dataset.errore=String(x);console.error(id,x)}}},{rootMargin:'90% 0px'}).observe(s);
  new IntersectionObserver(e=>{o.vista=e[0].isIntersecting;sveglia()}).observe(s)};
let gira=0,prima=0;const tempi={};
const passo=q=>{gira=0;const dt=Math.min(.05,(q-prima)/1000||.016);prima=q;let vive=false;for(const o of scene)if(o.vista){vive=true;if(o.pronta){const a=performance.now();o.pronta(dt,q/1000);const k=o.s.id;tempi[k]=(tempi[k]||0)*.9+(performance.now()-a)*.1}}if(vive)gira=requestAnimationFrame(passo)};
const sveglia=()=>{if(!gira)gira=requestAnimationFrame(passo)};
window.prove={tempi,scene};
// fotogrammi calcolati prima, disegnati su un canvas; fra due vicini si sfuma
const filmato=(cv,nomi,cop=[.5,.5],vede=0)=>{ // vede: quota della larghezza che non si taglia mai, anche nelle finestre alte
  const c=cv.getContext('2d',{alpha:false}),im=nomi.map(()=>null);let n=0,ult=-9;
  const ordine=nomi.map((_,i)=>i).sort((a,b)=>(a%8?a%4?a%2?3:2:1:0)-(b%8?b%4?b%2?3:2:1:0)||a-b),carica=()=>{if(!ordine.length)return;const i=ordine.shift(),m=new Image;m.decoding='async';m.onload=()=>{im[i]=m;n++;ult=-9;carica()};m.onerror=carica;m.src=nomi[i]};for(let k=0;k<5;k++)carica();
  const vicino=i=>{for(let k=0;k<nomi.length;k++){if(im[i-k])return i-k;if(im[i+k])return i+k}return -1};
  const metti=(m,a)=>{const w=cv.width,h=cv.height,s=Math.min(Math.max(w/m.naturalWidth,h/m.naturalHeight),vede?w/(vede*m.naturalWidth):9),W=m.naturalWidth*s,H=m.naturalHeight*s;c.globalAlpha=a;c.drawImage(m,(w-W)*cop[0],H<h?0:(h-H)*cop[1],W,H);if(H<h){const g=c.createLinearGradient(0,H*.86,0,H);g.addColorStop(0,'rgba(9,8,7,0)');g.addColorStop(1,'#090807');c.fillStyle=g;c.fillRect(0,H*.86,w,H*.14+1);c.fillStyle='#090807';c.fillRect(0,H,w,h-H)}c.globalAlpha=1};
  return x=>{const d=Math.min(1.5,devicePixelRatio||1),w=Math.round(cv.clientWidth*d),h=Math.round(cv.clientHeight*d);if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h;ult=-9}
    const f=x*(nomi.length-1);if(Math.abs(f-ult)<.004||!n)return;ult=f;const i=Math.floor(f),a=vicino(i),b=im[i+1]?i+1:-1;if(a<0)return;metti(im[a],1);if(b>=0&&a===i&&f-i>.01)metti(im[b],f-i)}};
const nomi=(d,n)=>Array.from({length:n},(_,i)=>`${d}/${String(i).padStart(3,'0')}.webp`);

scena('s1',s=>{const f=filmato($('c1'),nomi('piano',60),[.5,.5],innerWidth<761?0:.87);let x=0;return dt=>{const v=quanto(s);x+=(v-x)*(1-Math.exp(-dt*9));f(fermo?v:x)}});

scena('s2',s=>{const cv=$('c2'),f=filmato(cv,nomi('campana',24),[.62,.5]);let x=.2,v=.2,mano=0;cv.style.touchAction='pan-y';
  s.addEventListener('pointermove',e=>{const r=s.getBoundingClientRect();v=Math.max(0,Math.min(1,(e.clientX-r.left)/r.width));mano=performance.now()});
  return(dt,t)=>{if(!fermo&&performance.now()-mano>2600)v=.5-.5*Math.cos(t*.42);x+=(v-x)*(1-Math.exp(-dt*6));f(x)}});

scena('s3',s=>{const cv=$('c3'),m=metamorfosi(cv,{punti:piccolo?85000:150000,dpr:piccolo?1.75:1.5});if(!m)return;let x=0,g=.25,vg=0,gi=.06,px=0,py=0,giu=false,tocco=0;const z=$('trascina');
  z.addEventListener('pointerdown',e=>{giu=true;px=e.clientX;py=e.clientY});addEventListener('pointerup',()=>giu=false);addEventListener('pointercancel',()=>giu=false);
  z.addEventListener('pointermove',e=>{if(!giu)return;vg=(e.clientX-px)*.0065;g+=vg;gi=Math.max(-.5,Math.min(.6,gi+(e.clientY-py)*.003));px=e.clientX;py=e.clientY;tocco=performance.now()});
  return(dt,t)=>{const v=quanto(s);x+=(v-x)*(1-Math.exp(-dt*7));m.m=liscio(.14,.86,fermo?v:x);if(!giu){vg*=Math.exp(-dt*2.2);g+=vg+(fermo||performance.now()-tocco<1800?0:dt*.10*Math.cos(t*.23))}m.gira=g;m.inclina=gi;m.t=fermo?3:t;m.disegna()}});

scena('s4',s=>{const cv=$('c4');let p=null,q=.8,gx=0,gy=0,ux=0,uy=0;const im=new Image;im.onload=()=>{try{p=partitura(cv,NASTRO,im)}catch(e){console.error('s4',e)}};im.src='nastro.webp';
  const a=new Audio('run.mp3');a.preload='none';a.loop=true;const b=$('ascolta');b.onclick=async()=>{if(a.paused){q=0;a.currentTime=0;try{await a.play();b.textContent='Ferma l’audio'}catch(e){b.textContent='L’audio non parte: riprova'}}else{a.pause();b.textContent='Ascolta'}};
  s.addEventListener('pointermove',e=>{const r=s.getBoundingClientRect();ux=(e.clientX-r.left)/r.width-.5;uy=(e.clientY-r.top)/r.height-.5});
  new IntersectionObserver(e=>{if(!e[0].isIntersecting&&!a.paused){a.pause();b.textContent='Ascolta'}}).observe(s);
  return(dt,t)=>{if(!p)return;if(!fermo||!a.paused)q+=dt;if(!a.paused){const d=a.currentTime-q;if(Math.abs(d)>.25)q=a.currentTime;else q+=d*.12}if(q>=NASTRO.dur)q-=NASTRO.dur;gx+=(ux-gx)*(1-Math.exp(-dt*4));gy+=(uy-gy)*(1-Math.exp(-dt*4));p.gx=gx;p.gy=gy;p.t=t;p.disegna(q)}});

scena('s5',s=>{const n=nuee($('c5'),{scala:piccolo?.8:.6,passi:piccolo?44:72});if(!n)return;let x=0,lento=0,misure=0;const inizio=performance.now();
  return(dt,t)=>{const v=quanto(s);x+=(v-x)*(1-Math.exp(-dt*6));const a=fermo?v:x;n.apre=liscio(.10,.80,a);s.style.setProperty('--a',liscio(.12,.82,a).toFixed(3));n.t=40+(fermo?3:t)*1.6;n.scossa=Math.max(0,Math.sin(t*2.1)*Math.sin(t*3.7)*Math.sin(t*.9));
    if(n.pronta()&&performance.now()-inizio>2500&&misure<90){misure++;lento+=dt;if(misure===90){const m=lento/90;if(m>.030)n.scala*=.62;else if(m>.021)n.scala*=.8}}n.disegna()}});
}
