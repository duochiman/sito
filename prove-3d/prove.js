// Pagina delle prove: ogni scena lavora solo quando si vede.
{
const $=i=>document.getElementById(i),fermo=matchMedia('(prefers-reduced-motion:reduce)').matches,piccolo=innerWidth<800||matchMedia('(pointer:coarse)').matches;
const liscio=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)};
const quanto=s=>{const r=s.getBoundingClientRect(),d=r.height-innerHeight;return d>4?Math.max(0,Math.min(1,-r.top/d)):0}; // quanto si e' scorso dentro una scena
const scene=[];
const scena=(id,avvia)=>{const s=$(id);if(!s)return;const o={s,vista:false,pronta:null};scene.push(o);
  new IntersectionObserver(e=>{if(e[0].isIntersecting&&!o.pronta){try{o.pronta=avvia(s,o)||(()=>{})}catch(x){o.pronta=()=>{};s.dataset.errore=String(x);console.error(id,x)}}},{rootMargin:'90% 0px'}).observe(s);
  new IntersectionObserver(e=>{o.vista=e[0].isIntersecting;if(o.cambia)o.cambia(o.vista);sveglia()}).observe(s)};
let gira=0,prima=0;const tempi={};
const passo=q=>{gira=0;const dt=Math.min(.05,(q-prima)/1000||.016);prima=q;let vive=false;for(const o of scene)if(o.vista){vive=true;if(o.pronta){const a=performance.now();o.pronta(dt,q/1000);const k=o.s.id;tempi[k]=(tempi[k]||0)*.9+(performance.now()-a)*.1}}if(vive)gira=requestAnimationFrame(passo)};
const sveglia=()=>{if(!gira)gira=requestAnimationFrame(passo)};
window.prove={tempi,scene};
// fotogrammi calcolati prima, disegnati su un canvas; fra due vicini si sfuma
const filmato=(cv,nomi,cop=[.5,.5],vede=0)=>{ // vede: quota della larghezza che non si taglia mai, anche nelle finestre alte
  const c=cv.getContext('2d',{alpha:false}),im=nomi.map(()=>null);let n=0,ult=-9;
  const ordine=nomi.map((_,i)=>i).sort((a,b)=>(a%8?a%4?a%2?3:2:1:0)-(b%8?b%4?b%2?3:2:1:0)||a-b),carica=()=>{if(!ordine.length)return;const i=ordine.shift(),m=new Image;m.decoding='async';m.onload=()=>{const ok=()=>{im[i]=m;n++;ult=-9;carica()};m.decode?m.decode().then(ok,ok):ok()};m.onerror=carica;m.src=nomi[i]};for(let k=0;k<5;k++)carica();
  const vicino=i=>{for(let k=0;k<nomi.length;k++){if(im[i-k])return i-k;if(im[i+k])return i+k}return -1};
  const metti=(m,a)=>{const w=cv.width,h=cv.height,s=Math.min(Math.max(w/m.naturalWidth,h/m.naturalHeight),vede?w/(vede*m.naturalWidth):9),W=m.naturalWidth*s,H=m.naturalHeight*s;c.globalAlpha=a;c.drawImage(m,(w-W)*cop[0],H<h?0:(h-H)*cop[1],W,H);if(H<h){const g=c.createLinearGradient(0,H*.86,0,H);g.addColorStop(0,'rgba(9,8,7,0)');g.addColorStop(1,'#090807');c.fillStyle=g;c.fillRect(0,H*.86,w,H*.14+1);c.fillStyle='#090807';c.fillRect(0,H,w,h-H)}c.globalAlpha=1};
  return x=>{const d=Math.min(1.5,devicePixelRatio||1),w=Math.round(cv.clientWidth*d),h=Math.round(cv.clientHeight*d);if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h;ult=-9}
    const f=x*(nomi.length-1);if(Math.abs(f-ult)<.004||!n)return;ult=f;const i=Math.floor(f),a=vicino(i),b=im[i+1]?i+1:-1;if(a<0)return;metti(im[a],1);if(b>=0&&a===i&&f-i>.01)metti(im[b],f-i)}};
const nomi=(d,n)=>Array.from({length:n},(_,i)=>`${d}/${String(i).padStart(3,'0')}.webp`);
// un film che segue lo scorrimento
const film=(id,cv,cartella,cop,vede)=>scena(id,s=>{const c=$(cv),tel=innerWidth<761&&innerHeight>innerWidth&&+c.dataset.nv,n=tel||+c.dataset.n;if(tel)c.classList.add('pieno');const f=filmato(c,nomi(tel?cartella+'-v':cartella,n),cop,innerWidth<761?0:vede);let x=0;return dt=>{const v=quanto(s),k=tel?1:+(c.dataset.salto||1),w=Math.abs(v-x)<.56*k/Math.max(1,n-1)?Math.min(1,Math.round(v*(n-1)/k)*k/Math.max(1,n-1)):v;x+=(w-x)*(1-Math.exp(-dt*9));f(fermo?v:x)}});

film('s1','c1','piano',[.28,.5],.88);
film('s3','c3','metamorfosi',[.5,.5],0);
film('s6','c6','disco',[.5,.5],.84);

scena('s2',s=>{const cv=$('c2'),f=filmato(cv,nomi('campana',+cv.dataset.n),[.62,.5]);let x=.2,v=.2,mano=0;cv.style.touchAction='pan-y';
  s.addEventListener('pointermove',e=>{const r=s.getBoundingClientRect();v=Math.max(0,Math.min(1,(e.clientX-r.left)/r.width));mano=performance.now()});
  return(dt,t)=>{if(!fermo&&performance.now()-mano>2600)v=.5-.5*Math.cos(t*.42);x+=(v-x)*(1-Math.exp(-dt*6));f(x)}});

scena('s4',s=>{const cv=$('c4');let p=null,q=.8,gx=0,gy=0,ux=0,uy=0;const im=new Image;im.onload=()=>{try{p=partitura(cv,NASTRO,im)}catch(e){console.error('s4',e)}};im.src='nastro.webp';
  const a=new Audio('run.mp3');a.preload='none';a.loop=true;const b=$('ascolta');b.onclick=async()=>{if(a.paused){q=0;a.currentTime=0;try{await a.play();b.textContent='Ferma l’audio'}catch(e){b.textContent='L’audio non parte: riprova'}}else{a.pause();b.textContent='Ascolta'}};
  s.addEventListener('pointermove',e=>{const r=s.getBoundingClientRect();ux=(e.clientX-r.left)/r.width-.5;uy=(e.clientY-r.top)/r.height-.5});
  new IntersectionObserver(e=>{if(!e[0].isIntersecting&&!a.paused){a.pause();b.textContent='Ascolta'}}).observe(s);
  return(dt,t)=>{if(!p)return;if(!fermo||!a.paused)q+=dt;if(!a.paused){const d=a.currentTime-q;if(Math.abs(d)>.25)q=a.currentTime;else q+=d*.12}if(q>=NASTRO.dur)q-=NASTRO.dur;gx+=(ux-gx)*(1-Math.exp(-dt*4));gy+=(uy-gy)*(1-Math.exp(-dt*4));p.gx=gx;p.gy=gy;p.t=t;p.disegna(q)}});

// la nube ribolle da sola; a meta' dello scorrimento si apre, tornando indietro si richiude
scena('s5',(s,o)=>{const n=nube($('c5'),{ciclo:'nube/ciclo.mp4',apre:'nube/apre.mp4',dpr:piccolo?1.5:1.25});if(!n){s.classList.add('senza');return}
  o.cambia=v=>v?n.parti():n.ferma();if(o.vista)n.parti();
  let attesa=0;return dt=>{if(s.classList.contains('senza'))return;if(n.A.readyState<2&&(attesa+=dt)>7){s.classList.add('senza');$('c5').style.display='none';return}const v=quanto(s);if(v>.34)n.apri();else if(v<.22)n.chiudi();s.style.setProperty('--a',liscio(.10,.62,n.quanto).toFixed(3));s.querySelector('.quadro').classList.toggle('su',n.quanto>0);n.disegna(dt)}});
}
