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
// il Reel parte quando si vede e si ferma quando esce
const reel=$('reel');if(reel)new IntersectionObserver(v=>v.forEach(e=>{if(e.isIntersecting&&!fermo)reel.play().catch(()=>{});else reel.pause()})).observe(reel);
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
tutti('.muro').forEach(m=>{const resto=[...m.querySelectorAll('.fila')].slice(2).reduce((s,f)=>s+f.children.length,0);if(!resto)return;const b=document.createElement('button');b.className='tasto piu';b.textContent=`Altre ${resto} foto`;b.onclick=()=>m.classList.add('tutto');m.append(b)});
}
