// Metamorfosi: violino -> sax contralto, in polvere d'oro. Le due forme sono descritte da tubi, dischi e lastre in centimetri
// e campionate all'avvio: nessun modello da scaricare. WebGL 2, nessuna libreria.
(()=>{
'use strict';
const S=Math.sin,C=Math.cos,PI=Math.PI,hyp=Math.hypot;
let seme=7; const caso=()=>{seme=(seme*1664525+1013904223)>>>0; return seme/4294967296};
const lerp=(a,b,t)=>a+(b-a)*t, sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]], add=(a,b,k=1)=>[a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k];
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]], norm=a=>{const l=hyp(...a)||1;return [a[0]/l,a[1]/l,a[2]/l]};
// curva morbida per punti dati (Catmull-Rom), con il raggio come quarta coordinata
function curva(P,n=14){const o=[];for(let i=0;i<P.length-1;i++){const a=P[Math.max(0,i-1)],b=P[i],c=P[i+1],d=P[Math.min(P.length-1,i+2)];
  for(let k=0;k<n;k++){const t=k/n,t2=t*t,t3=t2*t;o.push(b.map((_,j)=>.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t2+(3*b[j]-a[j]-3*c[j]+d[j])*t3)))}}o.push(P[P.length-1]);return o}
// ogni pezzo: area in cm2 e una funzione che da' un punto a caso con la sua normale; m = materiale
const M={oro:[1.0,.66,.27],oro2:[1.0,.74,.38],perla:[.98,.95,.88],legno:[.86,.34,.09],bordo:[.42,.13,.04],ebano:[.20,.16,.14],corda:[.95,.90,.80],scuro:[.16,.14,.13],crine:[.92,.86,.74]};
function tubo(P,m,k=1){const L=[0];let A=0;const seg=[];for(let i=1;i<P.length;i++){const d=hyp(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1],P[i][2]-P[i-1][2]),a=d*PI*(P[i][3]+P[i-1][3]);A+=a;seg.push(A)}
  // base che gira poco lungo la curva
  const F=[];let u=[0,0,1];for(let i=0;i<P.length;i++){const a=P[Math.max(0,i-1)],b=P[Math.min(P.length-1,i+1)],t=norm(sub(b,a));let v=norm(cross(u,t));u=norm(cross(t,v));F.push([u,v,t])}
  return {A:A*k,m,f:()=>{const q=caso()*A;let i=0,h=seg.length-1;while(i<h){const c=(i+h)>>1;seg[c]<q?i=c+1:h=c}const t=caso(),a=caso()*2*PI,p=P[i],r=P[i+1],R=lerp(p[3],r[3],t),[u,v,w]=F[i],n=[0,1,2].map(j=>u[j]*C(a)+v[j]*S(a)),dl=hyp(r[0]-p[0],r[1]-p[1],r[2]-p[2])||1,sl=(p[3]-r[3])/dl;return [[0,1,2].map(j=>lerp(p[j],r[j],t)+n[j]*R),norm(add(n,w,sl))]}}}
function disco(c,n,r,m,k=1,spess=.3){n=norm(n);const a=Math.abs(n[1])<.9?[0,1,0]:[1,0,0],u=norm(cross(a,n)),v=cross(n,u);return {A:(PI*r*r+2*PI*r*spess*1.6)*k*.8,m,f:()=>{const q=caso()*2*PI;if(caso()<.42){const d=[0,1,2].map(j=>u[j]*C(q)+v[j]*S(q)),h=caso()*spess;return [[0,1,2].map(j=>c[j]+d[j]*r-n[j]*h),norm(add(d,n,.35))]}const R=r*Math.sqrt(caso()),d=[0,1,2].map(j=>u[j]*C(q)+v[j]*S(q));return [[0,1,2].map(j=>c[j]+d[j]*R),norm(add(n,d,.25*(R/r)))]}}}
function anello(c,n,r,g,m,k=1,a0=0,a1=2*PI){n=norm(n);const a=Math.abs(n[1])<.9?[0,1,0]:[1,0,0],u=norm(cross(a,n)),v=cross(n,u),P=[];for(let i=0;i<=48;i++){const q=lerp(a0,a1,i/48);P.push([...[0,1,2].map(j=>c[j]+(u[j]*C(q)+v[j]*S(q))*r),g])}return tubo(P,m,k)}
function lastra(a,b,c,m,k=1){const u=sub(b,a),v=sub(c,a),n=norm(cross(u,v)),A=hyp(...cross(u,v));return {A:A*k,m,f:()=>{const s=caso(),t=caso();return [[0,1,2].map(j=>a[j]+u[j]*s+v[j]*t),n]}}}
/* ---------- violino: cassa di 35,5 cm, tutto lo strumento circa 59 ---------- */
function violino(){
  const mezzo=[[[0,0],[3,.22],[6,1.5],[8.6,3.9],[10.1,6.7],[10.4,8.6],[10.1,10.9],[9.4,12.9],[8.9,13.9],[9.35,14.75]],[[9.35,14.75],[8.3,15.3],[7,16.5],[5.95,18.4],[5.55,20.4],[5.75,22.2],[6.4,23.6],[7.25,24.45],[7.95,24.8]],[[7.95,24.8],[7.5,25.35],[7.8,26.4],[8.25,27.6],[8.4,29],[8.15,30.8],[7.2,32.8],[5.5,34.4],[3.2,35.2],[1.5,35.45],[0,35.5]]];
  const B=[];for(const s of mezzo)B.push(...curva(s,16));
  const LG=new Float32Array(720),largo=y=>LG[Math.max(0,Math.min(719,y*20|0))],largo0=y=>{let m=0;for(let i=1;i<B.length;i++){const a=B[i-1],b=B[i];if((a[1]-y)*(b[1]-y)<=0&&a[1]!==b[1])m=Math.max(m,lerp(a[0],b[0],(y-a[1])/(b[1]-a[1])))}return m};for(let i=0;i<720;i++)LG[i]=largo0(i/20+.025);
  const griglia=(P,x1,y0,y1,q)=>{const nx=Math.ceil(x1/q)+2,ny=Math.ceil((y1-y0)/q)+2,G=new Float32Array(nx*ny);for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const x=i*q,y=y0+j*q;let d=1e9;for(const p of P){const a=p[0]-x,b=p[1]-y,e=a*a+b*b;if(e<d)d=e}G[j*nx+i]=Math.sqrt(d)}
    return (x,y)=>{x=Math.min(Math.abs(x)/q,nx-1.001);y=Math.max(0,Math.min((y-y0)/q,ny-1.001));const i=x|0,j=y|0,u=x-i,v=y-j,k=j*nx+i;return (G[k]*(1-u)+G[k+1]*u)*(1-v)+(G[k+nx]*(1-u)+G[k+nx+1]*u)*v}};
  const dist=griglia(B,10.9,-.3,35.8,.14);
  const alza=d=>1.62-.16*Math.exp(-((d-.75)**2)/.35)+1.45*(1-Math.exp(-((d/3.4)**1.7)));
  // buchi a f: due S
  const effe=curva([[4.9,23.1],[4.35,22.55],[4.0,21.4],[4.45,19.8],[5.0,18.2],[4.75,17.1],[4.15,16.6]],10),fd=griglia(effe,6.4,14.6,24.6,.07);
  const faccia=(segno)=>({A:segno>0?860:560,m:'legno',f:()=>{for(;;){const y=caso()*35.5,x=(caso()*2-1)*10.4;if(Math.abs(x)>largo(y))continue;if(segno>0){const q=fd(x,y);if(q<.34)continue;if(q<.62&&caso()<.8)continue}
    const d=dist(x,y),e=.12,z=alza(d),gx=(alza(dist(x+e,y))-z)/e,gy=(alza(dist(x,y+e))-z)/e,p=[x,y,z*segno],n=norm([-gx,-gy,segno]);return [p,n,d<.5?'bordo':d<.95&&d>.72?'ebano':'legno']}}});
  let per=0;const LB=[0];for(let i=1;i<B.length;i++){per+=hyp(B[i][0]-B[i-1][0],B[i][1]-B[i-1][1]);LB.push(per)}
  const fasce={A:per*2*3.1*.8,m:'legno',f:()=>{const q=caso()*per;let i=1;while(LB[i]<q&&i<B.length-1)i++;const a=B[i-1],b=B[i],t=caso(),s=caso()<.5?-1:1,n=norm([(b[1]-a[1]),-(b[0]-a[0]),0]);return [[s*(lerp(a[0],b[0],t)-.28*n[0]),lerp(a[1],b[1],t)-.28*n[1],(caso()*2-1)*1.5],[s*n[0],n[1],0],'bordo']}};
  const orlo=[];for(const s of[1,-1])for(const z of[1.6,-1.6])orlo.push(tubo(B.map(p=>[s*p[0],p[1],z,.17]),'legno',2.2));
  const L=[faccia(1),faccia(-1),fasce,...orlo];
  for(const s of[1,-1])L.push(tubo(effe.map(p=>[s*p[0],p[1],3.0,.05]),'bordo',10),disco([s*4.72,23.1,3.0],[0,0,1],.42,'ebano',1.5,.1),disco([s*4.3,16.55,3.0],[0,0,1],.52,'ebano',1.5,.1));
  // manico, tastiera, cavigliere, riccio
  L.push(tubo([[0,34.2,.2,1.9],[0,36,.55,1.45],[0,42,.95,1.18],[0,48.6,1.25,1.05]],'legno',1.1));
  L.push({A:27*3.6*2,m:'ebano',f:()=>{const t=caso(),y=lerp(21.6,48.6,t),w=lerp(2.1,1.18,t),x=(caso()*2-1)*w,z=lerp(4.15,2.25,t)-.10*x*x;return [[x,y,z],norm([.35*x,0,1])]}});
  L.push(lastra([-1.15,48.5,.9],[1.15,48.5,.9],[-1.0,54.2,-.7],'legno',1.6),lastra([-1.15,48.5,2.1],[-1.15,48.5,.2],[-.9,54.4,.9],'legno',1.6),lastra([1.15,48.5,2.1],[1.15,48.5,.2],[.9,54.4,.9],'legno',1.6));
  const ri=[];for(let i=0;i<=90;i++){const a=-1.0+i/90*2*PI*1.72,r=1.95*Math.exp(-.155*(a+1));ri.push([0,56.1+r*S(a+.6),-.35+r*C(a+.6),.34+.30*(i/90)])}L.push(tubo(ri.map(p=>[-.55,p[1],p[2],p[3]*.8]),'legno',1.5),tubo(ri.map(p=>[.55,p[1],p[2],p[3]*.8]),'legno',1.5),tubo(ri,'legno',1.2));
  [[50.2,1],[51.3,-1],[52.4,1],[53.4,-1]].forEach(([y,s])=>L.push(tubo([[-1.3*s,y,.6,.30],[2.0*s,y,.6,.36],[2.6*s,y,.6,.26],[3.1*s,y,.6,.72],[4.1*s,y,.6,.78],[4.5*s,y,.6,.35]],'ebano',1.5)));
  // ponticello, cordiera, mentoniera, corde
  L.push({A:46,m:'crine',f:()=>{for(;;){const x=(caso()*2-1)*2.1,t=caso(),h=3.35-.16*x*x;const z=3.0+t*h;if(t<.5&&Math.abs(x)<.75+.3*S(t*6))continue;if(t>.35&&t<.62&&Math.abs(Math.abs(x)-1.35)<.3)continue;return [[x*(1-.12*t),19.7,z],[0,caso()<.5?1:-1,.15]]}}});
  L.push({A:70,m:'ebano',f:()=>{const t=caso(),y=lerp(1.2,12.4,t),w=lerp(1.0,2.2,t),x=(caso()*2-1)*w;return [[x,y,lerp(2.9,4.5,t)-.10*x*x],norm([.4*x,-.15,1])]}});
  L.push({A:62,m:'ebano',f:()=>{const a=caso()*2*PI,r=Math.sqrt(caso()),x=-4.4+3.5*r*C(a),y=3.6+2.8*r*S(a);return [[x,y,4.0-.35*(1-r*r)+.25*r],norm([.25*r*C(a),.25*r*S(a),1])]}});
  [-1.05,-.35,.35,1.05].forEach((x,i)=>L.push(tubo([[x*1.25,12.3,4.5,.05],[x*1.5,19.7,6.25-.16*x*x,.05]],'corda',9),tubo([[x*1.5,19.7,6.25-.16*x*x,.05],[x*.78,48.6,2.45,.05]],'corda',7)));
  // archetto, dietro in diagonale
  const ar=(t,b=0)=>[lerp(17.5,8.2,t)+b,lerp(-6,62,t),-3.4-.5*S(PI*t)];
  L.push(tubo([...Array(24)].map((_,i)=>[...ar(i/23),lerp(.42,.27,i/23)]),'legno',2.2),{A:60,m:'crine',f:()=>{const t=caso(),p=ar(t),w=(caso()-.5)*.9;return [[p[0]-1.5+w*.2+.5*S(PI*t),p[1],p[2]+w],[-.6,0,.8]]}},lastra(add(ar(.03),[.2,0,.4]),add(ar(.10),[.2,0,.4]),add(ar(.03),[-1.9,0,.4]),'ebano',3),lastra(add(ar(.985),[.2,0,.2]),add(ar(1),[.2,0,.2]),add(ar(.985),[-1.6,.6,.2]),'crine',3));
  return {L,c:[2.2,28,1],k:1/31};
}
/* ---------- sax contralto: corpo, collo, imboccatura, culatta, campana ---------- */
function sax(){
  const L=[],raggio=y=>lerp(2.95,1.24,Math.max(0,Math.min(1,y/44)));
  const corpo=[];for(let y=0;y<=44;y+=2)corpo.push([0,y,0,raggio(y)]);L.push(tubo(corpo,'oro',1.7));
  const cul=[];for(let i=0;i<=26;i++){const a=PI*i/26;cul.push([5.3-5.3*C(a),-5.3*S(a)*1.02,0,lerp(2.95,3.55,i/26)])}L.push(tubo(cul,'oro',1.5));
  const camp=[];for(let i=0;i<=40;i++){const t=i/40,y=27*t;camp.push([10.6+.055*y+.0022*y*y,y,0,3.55+.028*y+2.35*Math.exp((y-27)/3.7)])}const orl=camp[camp.length-1];
  L.push(tubo(camp,'oro',1.6),tubo(camp.filter(p=>p[1]>9).map(p=>[p[0],p[1],p[2],p[3]-.12]),'oro2',.55),anello([orl[0],orl[1]+.1,0],[.17,1,0],orl[3]+.02,.24,'oro2',2.6));
  for(const[x,y,r]of[[0,.2,3.05],[10.62,.2,3.68],[0,43.6,1.5],[0,41.9,1.42]])L.push(anello([x,y,0],[0,1,0],r,.22,'oro2',1.8));
  // collo e imboccatura
  const collo=curva([[0,44,0,1.22],[0,46,0,1.20],[-.45,48.1,0,1.17],[-1.7,50,0,1.12],[-3.6,51.2,0,1.05],[-6,51.7,0,.97],[-9,51.3,0,.86],[-12,50.3,0,.74],[-14.6,49.2,0,.66]],8);L.push(tubo(collo,'oro',1.35));
  L.push(tubo([[-13.0,49.95,0,.78],[-13.7,49.6,0,1.05],[-15.5,48.85,0,1.12],[-18.5,47.6,0,1.02],[-20.6,46.75,0,.72],[-22.3,46.15,0,.22]],'scuro',2.3),anello([-15.6,48.8,0],[-.92,-.4,0],1.2,.15,'oro2',3),anello([-17.0,48.2,0],[-.92,-.4,0],1.17,.15,'oro2',3),lastra([-15.4,47.5,-.5],[-15.4,47.5,.5],[-21.9,45.6,-.4],'crine',3));
  L.push(tubo([[-1.2,51.6,.0,.16],[-3.4,53.0,0,.16],[-6.4,53.4,0,.16],[-8.0,52.6,0,.16]],'oro2',4),disco([-8.1,52.7,0],[.1,1,0],.75,'oro2',3));
  // chiavi: coppa, braccio e madreperla. y sul corpo, angolo intorno al corpo (0 = davanti), raggio, madreperla
  const K=[[40.6,.15,.62,0],[38.2,.0,1.02,1],[36.1,-.25,.55,1],[34.0,.0,1.12,1],[30.7,.05,1.22,1],[27.8,.55,1.10,0],[24.4,.1,1.42,0],[20.8,.0,1.62,1],[16.7,.05,1.76,1],[12.4,.1,1.90,1],[7.9,.25,2.02,0],[3.4,.35,2.12,0]];
  for(const[y,a,r,p]of K){const R=raggio(y)+.75,n=[S(a),0,C(a)],c=[n[0]*R,y,n[2]*R];L.push(disco(c,n,r,'oro2',1.9,.42),anello(c,n,r,.10,'oro2',3));if(p)L.push(disco(add(c,n,.28),n,Math.min(.82,r*.62),'perla',4,.2));L.push(tubo([[...add(c,[r*.5,0,-.05]),.17],[S(1.05)*(R+.35),y+.3,C(1.05)*(R+.35),.17]],'oro2',3))}
  // aste e colonnine lungo il corpo
  const asta=(a,y0,y1,d=.95,g=.17,m='oro2')=>{const p=y=>[S(a)*(raggio(y)+d),y,C(a)*(raggio(y)+d),g];L.push(tubo([p(y0),p((y0+y1)/2),p(y1)],m,2.6));const n=Math.max(2,Math.round((y1-y0)/6));for(let i=0;i<=n;i++){const y=lerp(y0,y1,i/n),q=p(y);L.push(disco(q,[S(a),0,C(a)],.34,'oro2',3,.9))}};
  asta(1.05,1,41);asta(1.35,-1,30);asta(-.95,4,24);asta(-.85,28,42.5);asta(-1.35,10,41);asta(2.2,-2,36);asta(2.7,6,39);
  // chiavi del palmo e laterali
  [[41.8,-1.5],[40.3,-1.9],[38.4,-1.35]].forEach(([y,a])=>L.push(disco([S(a)*2.9,y,C(a)*2.9],[S(a),.2,C(a)],.95,'oro2',2.4)));[[19.6],[17.6],[15.4]].forEach(([y])=>L.push(lastra([S(1.75)*4.2,y,C(1.75)*4.2-.4],[S(1.75)*4.2,y+1.6,C(1.75)*4.2-.4],[S(1.75)*4.2+.1,y,C(1.75)*4.2+.6],'oro2',5)));
  // do grave e mi bemolle sulla culatta, si e si bemolle gravi sulla campana, con le protezioni
  const gr=(c,n,r)=>{L.push(disco(c,n,r,'oro2',1.4,.5),anello(c,n,r,.12,'oro2',2.5),anello(add(c,n,.95),n,r*.82,.13,'oro2',3),anello(add(c,n,.95),n,r*.30,.13,'oro2',3));const N=norm(n),u=norm(cross([0,1,.01],N)),v=cross(N,u);for(let i=0;i<3;i++){const q=i*2*PI/3+.4,d=[0,1,2].map(j=>u[j]*C(q)+v[j]*S(q));L.push(tubo([[...add(add(c,d,r*.30),N,.95),.11],[...add(add(c,d,r*1.12),N,.80),.11],[...add(add(c,d,r*1.18),N,-.5),.11]],'oro2',3))}};
  gr([5.2,-9.4,0],[.05,-1,.18],2.35);gr([-2.9,-1.2,1.7],[-.8,-.25,.55],2.05);gr([15.2,7.4,-.6],[1,0,-.12],2.5);gr([15.9,14.6,-.6],[1,-.03,-.12],2.6);
  // staffa fra corpo e campana, anello per la tracolla
  L.push(tubo([[2.4,17.2,0,.24],[5.0,17.6,0,.24],[8.2,17.4,0,.24]],'oro2',3),anello([5.2,17.6,0],[0,0,1],1.35,.2,'oro2',3.4),anello([-3.1,24.6,-.6],[0,1,0],.75,.14,'oro2',5));
  return {L,c:[1.6,21.3,0],k:1/33.5};
}
/* ---------- campioni ---------- */
function campiona(mod,n){
  let A=0;const T=[];for(const p of mod.L){A+=p.A;T.push(A)}const o=[];
  for(let i=0;i<n;i++){const q=(i+caso())/n*A;let a=0,b=T.length-1;while(a<b){const c=(a+b)>>1;T[c]<q?a=c+1:b=c}const p=mod.L[a],r=p.f(),m=r[2]||p.m;o.push({p:r[0].map((v,j)=>(v-mod.c[j])*mod.k),n:r[1],m})}
  // ordine per altezza, con un po' di disordine: chi parte in basso arriva in basso
  for(const e of o)e.o=e.p[1]+(caso()-.5)*.16;o.sort((a,b)=>a.o-b.o);return o}
const W=22;
function dati(n){const a=campiona(violino(),n),b=campiona(sax(),n),B=new Float32Array(n*W);for(let i=0;i<n;i++){const x=a[i],y=b[i];B.set([...x.p,...x.n,...M[x.m],...y.p,...y.n,...M[y.m],caso(),caso(),caso(),caso()],i*W)}return B}
if(typeof document==='undefined'){onmessage=e=>{const B=dati(e.data);postMessage(B,[B.buffer])};return}
const DOVE=document.currentScript&&document.currentScript.src;
const VS=`#version 300 es
precision highp float;
in vec3 pa,na,ca,pb,nb,cb; in vec4 r; uniform mat4 V,P; uniform vec3 L,L2; uniform float m,t,dpr,H,fuoco,polvere; out vec4 col;
vec3 rumore(vec3 p){return vec3(sin(p.y*2.3+p.z*1.7+t*.31)+sin(p.z*4.1-t*.23)*.5,sin(p.z*2.1+p.x*1.9+t*.27)+sin(p.x*3.7+t*.21)*.5,sin(p.x*2.2+p.y*1.8-t*.29)+sin(p.y*4.3-t*.19)*.5);}
void main(){
  float d=.10+.52*(pa.y*.5+.5)+.16*r.x, k=smoothstep(d-.02,d+.30,m*1.12), arco=sin(3.14159*k);
  vec3 p=mix(pa,pb,k*k*(3.-2.*k)), n=normalize(mix(na,nb,k)+1e-4);
  float g=arco*(2.1+1.6*r.y); float s=sin(g),c=cos(g); vec3 q=vec3(p.x*c-p.z*s,p.y,p.x*s+p.z*c);
  q.xz*=1.+arco*(.35+.75*r.z); q.y+=arco*(.18*r.w-.05); q+=rumore(p*1.4+r.xyz)*arco*.13;
  q+=rumore(p*3.+r.xyz*4.)*.0035;                                   // respiro
  float vola=step(.985,r.w)*polvere; q+=vola*(rumore(p*.8+r.xyz*6.+t*.05)*.55+vec3(0.,.12*sin(t*.2+r.x*6.),0.));
  vec4 e=V*vec4(q,1.); vec3 N=normalize(mat3(V)*n), O=normalize(-e.xyz);
  float nl=max(dot(N,L),0.), nl2=max(dot(N,L2),0.); vec3 h=normalize(L+O),h2=normalize(L2+O); float sp=pow(max(dot(N,h),0.),34.)+.75*pow(max(dot(N,h2),0.),22.), riv=smoothstep(-.12,.28,dot(N,O)), bordo=pow(1.-abs(dot(N,O)),3.);
  vec3 base=mix(ca,cb,k); float oro=mix(.55,1.,k);
  vec3 luce=base*(.10+.52*nl+.26*nl2)+mix(vec3(1.),base,.55)*sp*(1.0+.8*oro)+base*bordo*.34;
  luce=mix(luce,vec3(1.,.72,.36)*(.55+.9*r.x),arco*.62);
  float disc=length(e.xyz)-fuoco, sf=abs(disc)*2.1; float px=(1.05+.75*r.y)*dpr*H/820.; float R=px*(1.+sf*2.6)+vola*(2.+6.*r.x)*dpr;
  gl_Position=P*e; gl_PointSize=clamp(R*(2.6/max(.6,-e.z)),1.,34.*dpr);
  float a=(px*px)/(R*R); a=mix(a,min(1.,a*2.2),.35); col=vec4(luce*mix(mix(.10,1.,riv),1.,arco)*(1.+vola*.5),clamp(a*(1.-vola*.55),0.,1.));
}`;
const FS=`#version 300 es
precision mediump float; in vec4 col; out vec4 o; void main(){vec2 q=gl_PointCoord*2.-1.; float d=dot(q,q); if(d>1.)discard; float b=smoothstep(1.,.55,d); o=vec4(col.rgb*col.a*b,0.);}`;
window.metamorfosi=function(cv,op={}){
  const gl=cv.getContext('webgl2',{alpha:false,antialias:false,powerPreference:'high-performance'}); if(!gl)return null;
  const sh=(t,s)=>{const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS))throw gl.getShaderInfoLog(x);return x},p=gl.createProgram();
  gl.attachShader(p,sh(gl.VERTEX_SHADER,VS));gl.attachShader(p,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw gl.getProgramInfoLog(p);gl.useProgram(p);
  const n=op.punti||120000;let pronti=0;
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,n*W*4,gl.STATIC_DRAW);
  const metti=B=>{gl.bufferSubData(gl.ARRAY_BUFFER,0,B);pronti=n;st.nasce=0};
  try{const w=new Worker(DOVE);w.onmessage=e=>{metti(e.data);w.terminate()};w.onerror=()=>{w.terminate();metti(dati(n))};w.postMessage(n)}catch(e){setTimeout(()=>metti(dati(n)))}
  [['pa',3,0],['na',3,3],['ca',3,6],['pb',3,9],['nb',3,12],['cb',3,15],['r',4,18]].forEach(([k,s,o])=>{const l=gl.getAttribLocation(p,k);if(l>=0){gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,s,gl.FLOAT,false,W*4,o*4)}});
  const U={};['V','P','L','L2','m','t','dpr','H','fuoco','polvere'].forEach(k=>U[k]=gl.getUniformLocation(p,k));
  gl.disable(gl.DEPTH_TEST);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.clearColor(.0353,.0314,.0275,1);
  const st={m:0,gira:0,inclina:.06,t:0};
  st.disegna=()=>{const dpr=Math.min(op.dpr||2,window.devicePixelRatio||1),w=Math.round(cv.clientWidth*dpr),h=Math.round(cv.clientHeight*dpr);if(!w||!h)return;if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h}
    gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT);const asp=w/h,f=1/Math.tan(.30),D=asp<.8?4.75:4.05,su=asp<.8?.20:.17,N=.1,F=20;
    gl.uniformMatrix4fv(U.P,false,[f/asp,0,0,0,0,f,0,0,0,0,(F+N)/(N-F),-1,0,0,2*F*N/(N-F),0]);
    const A=st.gira,E=st.inclina,ca=C(A),sa=S(A),ce=C(E),se=S(E);gl.uniformMatrix4fv(U.V,false,[ca,se*sa,-ce*sa,0,0,ce,se,0,sa,-se*ca,ce*ca,0,0,su,-D,1]);
    const la=st.luce===undefined?-.55+.5*S(st.t*.33):st.luce,L=norm([S(la)*1.1,.55,.85]),L2=norm([-S(la)*.9-.35,-.25,.7]);
    gl.uniform3fv(U.L,L);gl.uniform3fv(U.L2,L2);gl.uniform1f(U.m,st.m);gl.uniform1f(U.t,st.t);gl.uniform1f(U.dpr,dpr);gl.uniform1f(U.H,cv.clientHeight);gl.uniform1f(U.fuoco,D-.12);gl.uniform1f(U.polvere,1);if(pronti)gl.drawArrays(gl.POINTS,0,pronti)};
  st.pronto=()=>pronti>0;
  return st};
})();
