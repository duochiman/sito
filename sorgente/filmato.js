// La metamorfosi del violino (pagina Progetti): un filmato di sei secondi a 60 immagini al secondo, al posto dei singoli fotogrammi. Così il movimento è continuo, e lo fa scorrere il lettore video del telefono o del computer.
// Parte da solo appena la scena arriva; scorrendo si affretta, tornando su si riavvolge. Se il telefono non fa partire i filmati (risparmio energetico) ci pensa sito.js (film), con i fotogrammi.
{
const cv=document.querySelector('canvas[data-video]');
if(cv&&!matchMedia('(prefers-reduced-motion:reduce)').matches){window.filmato=true;
 const d=cv.dataset,box=cv.closest('section'),tel=innerWidth<innerHeight*.8,radice=document.documentElement.dataset.radice||'',nome=radice+d.video+(tel?'-v':''),cl=v=>v<0?0:v>1?1:v,v=document.createElement('video');
 v.muted=v.defaultMuted=true;v.playsInline=true;for(const a of['muted','playsinline','disablepictureinpicture','disableremoteplayback'])v.setAttribute(a,'');v.setAttribute('aria-hidden','true');v.tabIndex=-1;v.preload='auto';
 let DUR=6.2,x=0,vel=0,su=false,giu=0,alto=0,prima=0,gira=0,vista=false,nata=false,resa=false,chiesto=-1e9,fermo=0,dove=-1;
 // niente filmato: si torna ai fotogrammi, che seguono lo scorrimento
 const ripiega=()=>{if(resa)return;resa=true;vista=false;v.pause();v.remove();cv.hidden=false;window.film(cv)};
 const parti=q=>{if(q-chiesto<400)return;chiesto=q;const p=v.play();if(p)p.catch(e=>{if(e.name==='NotAllowedError'||e.name==='NotSupportedError')ripiega()})};
 const nasce=()=>{if(nata)return;nata=true;v.poster=nome+'.webp';v.src=nome+'.mp4?'+(d.ver||'');v.addEventListener('error',ripiega);v.addEventListener('loadedmetadata',()=>{if(v.duration>1)DUR=v.duration});cv.hidden=true;cv.after(v);const i=new Image;i.onload=i.onerror=()=>v.classList.add('su');i.src=v.poster;v.load()};
 const passo=q=>{gira=0;if(resa)return;const dt=Math.min(.05,(q-prima)/1000||.016);prima=q;const r=box.getBoundingClientRect(),A=innerHeight,z=r.height-A,s=z>4?cl(-r.top/z):0,y=scrollY;
  // si riavvolge solo se si torna su davvero, non per un dito che trema
  if(su){alto=Math.min(alto,y);if(y>alto+12){su=false;giu=y}}else{giu=Math.max(giu,y);if(y<giu-60){su=true;alto=y}}
  const qui=r.top<A*.4,indietro=su&&s<x-.004;if(!indietro&&v.readyState&&!v.seeking)x=cl(v.currentTime/DUR);
  // velocità in film al secondo: quella naturale, o di più se si è già scorso oltre
  const m=indietro?Math.max(-.9,(s-x)*5):!qui||su&&x>=s?0:Math.max(1/DUR,Math.min(3.6/DUR,(Math.min(1,s*1.08)-x)*4));vel=m>0?Math.max(1/DUR,vel+(m-vel)*(1-Math.exp(-dt*6))):vel+(m-vel)*(1-Math.exp(-dt*6));
  if(m>0){// tre sole velocità, con un margine prima di cambiare: ogni cambio può costare un'esitazione al lettore
   const k=vel*DUR,ora=v.playbackRate,ve=ora>3?k>2.2?3.5:k>1.25?2:1:k>3?3.5:k>(ora>1.5?1.25:1.6)?2:1;if(ve!==ora)try{v.playbackRate=ve}catch(e){}
   if(nata&&v.paused&&!v.ended&&x<1)parti(q);
   // un filmato che risulta in moto ma non avanza da quasi due secondi si fa ripartire
   if(v.paused||v.readyState<3||v.currentTime!==dove){dove=v.currentTime;fermo=q}else if(q-fermo>1800){fermo=q;v.pause();chiesto=-1e9}}
  else{if(!v.paused)v.pause();if(indietro){x=cl(x+vel*dt);if(!v.seeking&&v.readyState)v.currentTime=x*DUR}}
  if(vista)gira=requestAnimationFrame(passo)};
 if(/[?&]3d\b/.test(location.search))window.statoFilmato=()=>[+x.toFixed(3),+v.playbackRate.toFixed(2),su,+v.currentTime.toFixed(3),v.paused,v.readyState,resa];
 // prima si carica la pagina, poi il filmato
 new IntersectionObserver(e=>{if(e[0].isIntersecting){if(document.readyState==='complete')nasce();else addEventListener('load',nasce,{once:true})}},{rootMargin:'140% 0px'}).observe(box);
 new IntersectionObserver(e=>{if(resa)return;vista=e[0].isIntersecting;if(!vista){v.pause();if(box.getBoundingClientRect().top>0){x=vel=0;su=false;giu=scrollY;if(v.readyState&&v.currentTime)v.currentTime=0}}if(vista&&!gira)gira=requestAnimationFrame(passo)}).observe(box)}
}
