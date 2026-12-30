// Dentro il pianoforte (pagina iniziale): 39 fotogrammi calcolati con la loro profondità (fondo.webp). Da lì la scheda grafica disegna qualunque posizione della macchina da presa, anche fra un fotogramma e l'altro: il movimento è continuo.
// La scena va avanti da sola appena arriva; scorrendo si affretta, tornando su si riavvolge. Se la scheda grafica non c'è ci pensa sito.js (film), che sfuma da un fotogramma all'altro.
{
const cv=document.querySelector('canvas[data-fondo]'),prova=/[?&]3d\b/.test(location.search);
const corde=()=>{
 const g=document.createElement('canvas').getContext('webgl',{antialias:false,alpha:false,depth:false,powerPreference:'high-performance',failIfMajorPerformanceCaveat:!prova});if(!g)return;
 const nome=(e=>e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):'')(g.getExtension('WEBGL_debug_renderer_info'))||g.getParameter(g.RENDERER)||'';if(!prova&&/swiftshader|llvmpipe|softpipe|software|basic render/i.test(nome))return;
 // per ogni pixel si cerca da quale punto dei due fotogrammi vicini arriva, seguendo la profondità; poi si passa dall'uno all'altro
 const F=`precision highp float;uniform sampler2D A,B,D;uniform vec2 S,T,U,N,q;uniform vec4 R;uniform mat3 Ma,Mb;uniform vec3 ba,bb;uniform float f,barre;const vec3 nero=vec3(.0353,.0314,.0275);
 float w(vec2 p,vec2 t){float z=texture2D(D,(t+clamp(p,q,1.-q))/N).r*3.2+.6;return z*z;}
 vec2 cerca(mat3 M,vec3 b,vec2 t,vec2 u){vec2 p=u;for(int i=0;i<6;i++){vec3 k=M*vec3(p,1.)+b*w(p,t);p+=u-k.xy/k.z;}return p;}
 float dentro(vec2 p){vec2 d=min(p,1.-p);return smoothstep(-.004,.03,min(d.x,d.y));}
 void main(){vec2 u=(vec2(gl_FragCoord.x,S.y-gl_FragCoord.y)-R.xy)/R.zw;vec3 o=nero;
  if(u.y>=0.&&u.y<=1.){vec2 a=cerca(Ma,ba,T,u),b=cerca(Mb,bb,U,u);float x=(1.-f)*(dentro(a)+.002),y=f*(dentro(b)+.002);o=(texture2D(A,a).rgb*x+texture2D(B,b).rgb*y)/(x+y);o=mix(nero,o,mix(1.,clamp(min(u.y,1.-u.y)/.12,0.,1.),barre));}
  gl_FragColor=vec4(o,1.);}`;
 const p=g.createProgram();for(const[t,s]of[[g.VERTEX_SHADER,'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}'],[g.FRAGMENT_SHADER,F]]){const x=g.createShader(t);g.shaderSource(x,s);g.compileShader(x);if(!g.getShaderParameter(x,g.COMPILE_STATUS)&&!g.isContextLost())console.error(g.getShaderInfoLog(x));g.attachShader(p,x)}
 g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))return;g.useProgram(p);g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);const l=g.getAttribLocation(p,'a');g.enableVertexAttribArray(l);g.vertexAttribPointer(l,2,g.FLOAT,false,0,0);
 const u=n=>g.getUniformLocation(p,n),L={};for(const n of'A B D S T U N q R Ma Mb ba bb f barre'.split(' '))L[n]=u(n);g.uniform1i(L.B,1);g.uniform1i(L.D,2);

 const d=cv.dataset,box=cv.closest('section'),tel=innerWidth<innerHeight*.8,dir=(document.documentElement.dataset.radice||'')+(tel?d.tel:d.film),n=+(tel?d.ntel:d.n),[l0,a0]=tel?[540,960]:[1120,630],[C,Q]=tel?[13,3]:[7,6],vede=tel?0:+d.vede,cop=(tel?'.5,.5':d.cop).split(',').map(Number),tempo=i=>Math.min(2*i,75)/75;
 g.canvas.className=cv.className;g.canvas.setAttribute('aria-hidden','true');cv.replaceWith(g.canvas);const c=g.canvas;
 // la macchina da presa: gli stessi conti di film_piano2.py, in centimetri
 const cl=v=>v<0?0:v>1?1:v,q3=v=>(v=cl(v))*v*(3-2*v),q5=v=>(v=cl(v))*v*v*(v*(v*6-15)+10),mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t),pr=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],cr=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],uno=a=>{const k=Math.hypot(...a);return a.map(v=>v/k)};
 const K=tel?[[-29,-18,6],[-6,-34,33],[-3.4,-36,36],[-10,-13.6,1.2],[0,-1.5,.2],[0,-1.2,.2]]:[[-22.5,-21.3,5.2],[-12.4,-21.6,13],[-7.2,-22.6,16.4],[-10.6,-12.2,1.4],[-1.2,2.2,.3],[-.1,1.7,.2]];
 const camera=x=>{const e=q5(x/.8),h=q5((x-.55)/.45),P=mix(mix(K[0],K[1],e),K[2],h),m=mix(mix(K[3],K[4],q3((x-.04)/.66)),K[5],h),fo=(tel?56-17.5*e:50-9.5*e-1.5*h)/18,r=tel?.03*e:-.03+.02*e+.012*h,z=uno(P.map((v,i)=>v-m[i])),o=uno(cr([0,0,1],z)),s=cr(z,o),co=Math.cos(r),si=Math.sin(r);
  return{P,E:[o.map((v,i)=>v*co+s[i]*si),s.map((v,i)=>v*co-o[i]*si),z],a:tel?fo*a0/l0:fo,b:tel?fo:fo*l0/a0}};
 // dal pixel di un fotogramma (k) al pixel della vista nuova (v): una matrice, più uno spostamento che dipende dalla profondità
 const verso=(k,v)=>{const R=v.E.map(r=>k.E.map(s=>pr(r,s))),t=v.E.map(r=>pr(r,k.P.map((q,i)=>(q-v.P[i])*.01))),A=[[.5*v.a,0,-.5],[0,-.5*v.b,-.5],[0,0,-1]],B=[[2/k.a,0,-1/k.a],[0,-2/k.b,1/k.b],[0,0,-1]],per=(X,Y)=>X.map(r=>[0,1,2].map(j=>r[0]*Y[0][j]+r[1]*Y[1][j]+r[2]*Y[2][j])),M=per(per(A,R),B);return[[0,1,2].flatMap(j=>M.map(r=>r[j])),A.map(r=>pr(r,t))]};
 const chiavi=Array.from({length:n},(_,i)=>camera(tempo(i))),im=Array(n).fill(null);let fondo=null,pronti=0,scala=1,lente=0,ult=-1,x=0,vel=0,prima=0,gira=0,vista=false,su=false,giu=0,alto=0;
 const tela=(i,m)=>{const t=g.createTexture();g.activeTexture(g.TEXTURE0+i);g.bindTexture(g.TEXTURE_2D,t);const f=i===2?g.LUMINANCE:g.RGB;g.texImage2D(g.TEXTURE_2D,0,f,f,g.UNSIGNED_BYTE,m);for(const[k,v]of[[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE],[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR]])g.texParameteri(g.TEXTURE_2D,k,v);return t};
 const carica=(src,ok)=>{const m=new Image;m.decoding='async';m.onload=()=>(m.decode?m.decode():Promise.resolve()).then(()=>ok(m),()=>ok(m));m.onerror=()=>ok(null);m.src=src};
 // si caricano in ordine, e la scena non corre mai più avanti di quello che è già arrivato
 let prossimo=0,pieni=0;const fatto=[],avanti=()=>{if(prossimo>=n)return;const i=prossimo++;carica(`${dir}/${String(i).padStart(3,'0')}.webp`,m=>{if(m){im[i]=tela(3,m);pronti++;ult=-1}fatto[i]=1;while(fatto[pieni])pieni++;avanti()})};
 const disegna=x=>{const s=Math.min(1.5,devicePixelRatio||1)*scala,w=Math.round(c.clientWidth*s),h=Math.round(c.clientHeight*s);if(c.width!==w||c.height!==h){c.width=w;c.height=h;ult=-1}if(!fondo||!pronti||!w||Math.abs(x-ult)<2e-5)return;ult=x;
  let i=Math.min(n-2,Math.floor(x*37.5)),a=i,b=i+1;while(a>=0&&!im[a])a--;while(b<n&&!im[b])b++;if(a<0)a=b;if(b>=n)b=a;const ta=tempo(a),tb=tempo(b),v=camera(x),[Ma,ba]=verso(chiavi[a],v),[Mb,bb]=verso(chiavi[b],v),z=Math.min(Math.max(w/l0,h/a0),vede?w/(vede*l0):9),W=l0*z,H=a0*z;
  g.viewport(0,0,w,h);g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,im[a]);g.activeTexture(g.TEXTURE1);g.bindTexture(g.TEXTURE_2D,im[b]);g.activeTexture(g.TEXTURE2);g.bindTexture(g.TEXTURE_2D,fondo);
  g.uniform2f(L.S,w,h);g.uniform4f(L.R,(w-W)*cop[0],(h-H)*cop[1],W,H);g.uniform2f(L.T,a%C,Math.floor(a/C));g.uniform2f(L.U,b%C,Math.floor(b/C));g.uniform2f(L.N,C,Q);g.uniform2f(L.q,1/l0,1/a0);g.uniformMatrix3fv(L.Ma,false,Ma);g.uniformMatrix3fv(L.Mb,false,Mb);g.uniform3fv(L.ba,ba);g.uniform3fv(L.bb,bb);g.uniform1f(L.f,tb>ta?cl((x-ta)/(tb-ta)):0);g.uniform1f(L.barre,H<h-1?1:0);g.drawArrays(g.TRIANGLES,0,3);c.classList.add('su')};
 const DUR=5.2;
 const passo=q=>{gira=0;const dt=Math.min(.05,(q-prima)/1000||.016);prima=q;const r=box.getBoundingClientRect(),A=innerHeight,z=r.height-A,s=z>4?cl(-r.top/z):0,y=scrollY;
  // si riavvolge solo se si torna su davvero, non per un dito che trema
  if(su){alto=Math.min(alto,y);if(y>alto+12){su=false;giu=y}}else{giu=Math.max(giu,y);if(y<giu-60){su=true;alto=y}}
  let m=su?Math.min(0,(s-x)*5):r.top<A*.4?Math.max(1/DUR,(Math.min(1,s*1.08)-x)*5):0;const fin=fondo&&pieni?tempo(pieni-1):0;m=Math.max(-.9,Math.min(m,1.5,(fin-x)*7+(fin<1?0:.02)));vel+=(m-vel)*(1-Math.exp(-dt*6));x+=vel*dt;if(x>=fin||x<=0){x=Math.max(0,Math.min(fin,x));vel=0}
  if((lente=Math.max(0,lente+(dt>.042?1:-1)))>14&&scala>.5){scala*=.75;lente=0;ult=-1}
  disegna(x);if(vista)gira=requestAnimationFrame(passo)};
 if(prova)window.statoCorde=()=>[+x.toFixed(3),+vel.toFixed(2),su];
 let partito=false;const parti=()=>{if(partito)return;partito=true;carica(dir+'/fondo.webp',m=>{if(m)fondo=tela(2,m);ult=-1});for(let k=0;k<5;k++)avanti()};
 if(prova&&/[?&]x=/.test(location.search)){const X=+/[?&]x=([\d.]+)/.exec(location.search)[1];parti();const f=()=>{disegna(X);window.fermoCorde=pronti===n&&!!fondo;if(!window.fermoCorde)setTimeout(f,60)};f();window.disegnaCorde=disegna;return true}
 new IntersectionObserver(e=>{if(e[0].isIntersecting)parti()},{rootMargin:'140% 0px'}).observe(box);
 new IntersectionObserver(e=>{vista=e[0].isIntersecting;if(!vista&&box.getBoundingClientRect().top>0){x=vel=0;su=false;giu=scrollY}if(vista&&!gira)gira=requestAnimationFrame(passo)}).observe(box);
 // se la scheda grafica si ritira resta l'ultima immagine, ferma
 c.addEventListener('webglcontextlost',()=>{vista=false;c.remove();box.querySelector('.posa').style.opacity=1});
 return true};
// si prepara quando la pagina ha finito di caricarsi, o appena la scena si avvicina
if(cv&&window.WebGLRenderingContext&&!matchMedia('(prefers-reduced-motion:reduce)').matches){window.corde=true;let fatto=false;const via=()=>{if(fatto)return;fatto=true;if(!corde())window.film(cv)};
 addEventListener('load',()=>window.requestIdleCallback?requestIdleCallback(via,{timeout:3000}):setTimeout(via,600));new IntersectionObserver(e=>{if(e[0].isIntersecting)via()},{rootMargin:'140% 0px'}).observe(cv.closest('section'))}
}
