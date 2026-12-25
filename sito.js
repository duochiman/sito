{
const $=i=>document.getElementById(i),tutti=s=>document.querySelectorAll(s),fermo=matchMedia('(prefers-reduced-motion:reduce)').matches;
// menu
const nav=$('nav'),apri=$('apri'),sceso=()=>nav.classList.toggle('sceso',scrollY>40);
addEventListener('scroll',sceso,{passive:true});sceso();
apri.onclick=()=>apri.setAttribute('aria-expanded',nav.classList.toggle('aperto'));
tutti('nav a').forEach(a=>a.addEventListener('click',()=>{nav.classList.remove('aperto');apri.setAttribute('aria-expanded',false)}));
// comparse e inclinazioni
const vede=new IntersectionObserver(v=>v.forEach(e=>{if(e.isIntersecting){e.target.classList.add('su');vede.unobserve(e.target)}}),{rootMargin:'0px 0px -8% 0px'});
tutti('.sale').forEach(e=>vede.observe(e));
if(!fermo)tutti('.tre').forEach(e=>{e.addEventListener('pointermove',v=>{const r=e.getBoundingClientRect();e.style.setProperty('--rx',((v.clientX-r.left)/r.width*2-1).toFixed(3));e.style.setProperty('--ry',((v.clientY-r.top)/r.height*2-1).toFixed(3))});e.addEventListener('pointerleave',()=>{e.style.setProperty('--rx',0);e.style.setProperty('--ry',0)})});
// il Reel parte quando si vede e si ferma quando esce
const reel=$('reel');if(reel)new IntersectionObserver(v=>v.forEach(e=>{if(e.isIntersecting&&!fermo)reel.play().catch(()=>{});else reel.pause()})).observe(reel);
// la schermata dell'app si alza scorrendo
const schermo=$('schermo');if(schermo){const alza=()=>{const r=schermo.getBoundingClientRect();schermo.style.setProperty('--giu',Math.max(0,Math.min(1,(innerHeight-r.top)/(innerHeight*.75))).toFixed(3))};addEventListener('scroll',alza,{passive:true});alza()}
// i video di YouTube si caricano solo quando si aprono
tutti('.lettore').forEach(b=>b.addEventListener('click',()=>{if(b.classList.contains('aperto'))return;
 if(b.classList.contains('piccolo')){const d=$('luce');d.firstElementChild.innerHTML=`<iframe style="width:min(92vw,calc(88vh*9/16));aspect-ratio:9/16;border:0;border-radius:12px;display:block" src="https://www.youtube-nocookie.com/embed/${b.dataset.yt}?autoplay=1&rel=0" title="${b.getAttribute('aria-label')}" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe>`;d.showModal();return}
 b.classList.add('aperto');b.querySelector('i').innerHTML=`<iframe src="https://www.youtube-nocookie.com/embed/${b.dataset.yt}?autoplay=1&rel=0" title="${b.getAttribute('aria-label')}" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe>`}));
// foto grandi
const luce=$('luce');if(luce){tutti('.foto a').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();const i=a.querySelector('img');luce.firstElementChild.innerHTML=`<img src="${a.getAttribute('href')}" alt="${i.alt}">`;luce.showModal()}));
 luce.addEventListener('click',e=>{if(e.target===luce||e.target.closest('button'))luce.close()});luce.addEventListener('close',()=>luce.firstElementChild.innerHTML='')}
}
