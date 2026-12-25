{
const $=i=>document.getElementById(i),fermo=matchMedia('(prefers-reduced-motion:reduce)').matches;
// la foto in rilievo, la luce che segue il puntatore, il pentagramma che esce dalla campana
const c=$('scena'),prova=/[?&]3d\b/.test(location.search),scena=()=>{const g=c.getContext('webgl',{antialias:false,alpha:false,powerPreference:'high-performance',failIfMajorPerformanceCaveat:!prova});
if(!g){c.remove();return}
const nome=(e=>e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):'')(g.getExtension('WEBGL_debug_renderer_info'))||g.getParameter(g.RENDERER)||'';
if(!prova&&/swiftshader|llvmpipe|softpipe|software|basic render/i.test(nome)){c.remove();return}
const rinuncia=()=>{pronto=false;$('ferma').style.visibility='visible';c.remove()};
const F=`precision highp float;
uniform vec2 R,M,L;uniform vec4 P;uniform float T,K;uniform sampler2D A,B;
const vec2 C=vec2(.2682,.4715);const float RG=.1543;
float h(float n){return fract(sin(n*127.1)*43758.5453);}
vec3 rilievo(vec2 u){return texture2D(B,clamp(u,.001,.999)).rgb;}
float asse(float x,vec2 c0,float r,out float s,out float g){s=(c0.x-x)/(c0.x+r*.5);float q=clamp(s,0.,1.);g=r*mix(.035,.205,pow(q,.75));
 return c0.y-r*.55*q-r*1.05*q*q+sin(q*7.5-T*1.15)*r*.13*q;}
float onda(float s,float i,float r){return sin(s*11.-T*2.1+i*.45)*r*.022*(1.+K*1.8)*s;}
void main(){
 vec2 p=vec2(gl_FragCoord.x,R.y-gl_FragCoord.y);
 vec2 u0=(p-P.xy)/P.zw,u=u0,d=M*vec2(-.021,-.015);
 for(int i=0;i<6;i++)u=u0+d*(rilievo(u).b-.36);
 vec3 q=rilievo(u);
 float bordo=smoothstep(0.,.09,u0.x)*smoothstep(0.,.10,1.-u0.x)*smoothstep(-.02,.05,u0.y)*smoothstep(0.,.22,1.-u0.y);
 vec3 f=pow(texture2D(A,clamp(u,.001,.999)).rgb,vec3(2.2));
 vec3 n=vec3(q.rg*2.-1.,0.);n.z=sqrt(max(.02,1.-dot(n.xy,n.xy)));n=normalize(n);
 vec2 l2=(L-p)/R.y;vec3 l=normalize(vec3(l2,.36));float at=1./(1.+4.2*dot(l2,l2));
 float dif=max(dot(n,l),0.),oro=smoothstep(.03,.22,f.r-f.b)*smoothstep(.30,.75,q.b);
 vec3 hv=normalize(l+vec3(0.,0.,1.));float sp=pow(max(dot(n,hv),0.),mix(22.,42.,oro))*(.03+oro*.95);
 vec3 o=f*(.42+1.75*dif*at*vec3(1.,.90,.74))+sp*at*vec3(1.,.80,.46)*.6;
 o+=pow(1.-n.z,2.)*max(dot(n.xy,l.xy),0.)*at*vec3(1.,.72,.38)*.16*(1.-oro);
 vec3 fondo=vec3(.0042,.0046,.0062)+vec3(.015,.011,.007)*at*at;
 o=mix(fondo,o,bordo);
 // pentagramma
 vec2 c0=P.xy+C*P.zw+M*vec2(.021,.015)*P.zw*.22;float r=RG*P.z,s,g,s2,g2;
 float y=asse(p.x,c0,r,s,g),y2=asse(p.x+1.,c0,r,s2,g2);
 if(s>0.){float nasce=smoothstep(.0,.10,s)*(1.-.35*smoothstep(.6,1.,s)),k=R.y/900.;
  for(int i=-2;i<=2;i++){float a=float(i),yi=y+a*g+onda(s,a,r),yj=y2+a*g2+onda(s2,a,r),dd=abs(p.y-yi)/sqrt(1.+(yj-yi)*(yj-yi));
   float w=(.45+1.05*s)*k;o+=vec3(1.,.80,.47)*nasce*(smoothstep(w+1.1,w-.2,dd)*(.55+.35*sin(s*5.-T*1.4+a))+exp(-dd/(7.*k))*.045);}
  for(int i=0;i<9;i++){float a=float(i),ph=fract(T*.045+a/9.+h(a)*.05),x=c0.x-ph*(c0.x+r*.5),ss,gg,yy=asse(x,c0,r,ss,gg),pos=floor(h(a*3.7)*9.)-4.;
   vec2 e=vec2(p.x-x,p.y-(yy+pos*.5*gg+onda(ss,pos*.5,r)));float vita=smoothstep(.04,.16,ph)*smoothstep(1.02,.90,ph);
   vec3 tinta=h(a*9.1)>.42?vec3(1.,.74,.32):vec3(.30,.60,1.);
   vec2 e2=mat2(.94,.34,-.34,.94)*e;float m=length(e2/vec2(gg*.62,gg*.44));
   float gambo=step(abs(e.x-gg*.55*sign(pos+.1)),max(.7,gg*.05))*step(0.,-e.y*sign(pos+.1))*step(abs(e.y),gg*3.4);
   float lampo=.55+1.6*exp(-pow((ph-.55)*9.,2.));
   o+=tinta*vita*lampo*(smoothstep(1.12,.88,m)*.95+exp(-length(e)/(gg*1.5))*.20*smoothstep(0.,.3,s))+tinta*vita*gambo*.55;}}
 // pulviscolo
 for(int i=0;i<12;i++){float a=float(i)+20.;vec2 z=vec2(fract(h(a)+T*.004*(1.+h(a*2.))),fract(h(a*1.7)-T*.007*(1.+h(a*3.))))*R;float dd=length(p-z-M*30.*h(a*5.)),w=(1.+3.5*h(a*4.))*R.y/900.;
  o+=vec3(1.,.82,.52)*exp(-dd*dd/(w*w*2.))*.16*(.5+.5*sin(T*(.5+h(a))+a))*(1./(1.+3.*dot((L-z)/R.y,(L-z)/R.y)));}
 o=pow(1.-exp(-o*1.45),vec3(1./2.2));o+=(h(dot(p,vec2(.0171,.0933))+T)-.5)/160.;
 gl_FragColor=vec4(o,1.);}`;
const comp=(t,s)=>{const x=g.createShader(t);g.shaderSource(x,s);g.compileShader(x);if(!g.getShaderParameter(x,g.COMPILE_STATUS))console.error(g.getShaderInfoLog(x));return x};
const pr=g.createProgram();g.attachShader(pr,comp(g.VERTEX_SHADER,'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}'));g.attachShader(pr,comp(g.FRAGMENT_SHADER,F));g.linkProgram(pr);g.useProgram(pr);
g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.bindAttribLocation(pr,0,'a');g.vertexAttribPointer(g.getAttribLocation(pr,'a'),2,g.FLOAT,false,0,0);
const U=n=>g.getUniformLocation(pr,n),un={R:U('R'),M:U('M'),L:U('L'),P:U('P'),T:U('T'),K:U('K')};g.uniform1i(U('A'),0);g.uniform1i(U('B'),1);
const tela=(n,src)=>new Promise((ok,no)=>{const i=new Image();i.onerror=no;i.onload=()=>{try{g.activeTexture(g.TEXTURE0+n);g.bindTexture(g.TEXTURE_2D,g.createTexture());g.texImage2D(g.TEXTURE_2D,0,g.RGB,g.RGB,g.UNSIGNED_BYTE,i);for(const[k,v]of[[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE],[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR]])g.texParameteri(g.TEXTURE_2D,k,v);ok()}catch(e){no(e)}};i.src=src});
let W=0,H=0,s=1,F0=[0,0,1,1],mx=0,my=0,lx=0,ly=0,tx=null,ty=null,energia=0,vista=true,pronto=false,passo=1,lenti=0,visti=0,prima=0,controlli=0,t0=performance.now();
const misura=()=>{const r=c.getBoundingClientRect();W=r.width;H=r.height;s=Math.min(devicePixelRatio||1,1.5,Math.sqrt(2.3e6/(W*H)))*passo;c.width=W*s;c.height=H*s;g.viewport(0,0,c.width,c.height);
 const[x,y,w,h]=posto(W,H);F0=[x*s,y*s,w*s,h*s]};
addEventListener('resize',()=>{misura();if(fermo&&pronto)requestAnimationFrame(giro)});misura();
addEventListener('pointermove',e=>{const r=c.getBoundingClientRect();if(e.clientY>r.bottom)return;tx=e.clientX-r.left;ty=e.clientY-r.top;energia=Math.min(1,energia+.05)},{passive:true});
new IntersectionObserver(v=>{vista=v[0].isIntersecting;if(vista)requestAnimationFrame(giro)}).observe(c);

const disegna=n=>{const t=(n-t0)/1000;
 const px=tx??W*(.42+.26*Math.sin(t*.42)),py=ty??H*(.34+.15*Math.sin(t*.61+1)),e=fermo?1:.07;lx+=(px-lx)*e;ly+=(py-ly)*e;mx+=((px/W*2-1)-mx)*e*.8;my+=((py/H*2-1)-my)*e*.8;energia*=.985;
 g.uniform2f(un.R,c.width,c.height);g.uniform2f(un.M,mx,my);g.uniform2f(un.L,lx*s,ly*s);g.uniform4f(un.P,...F0);g.uniform1f(un.T,fermo?6:t);g.uniform1f(un.K,energia);g.drawArrays(g.TRIANGLES,0,3);};
const giro=n=>{if(!vista||!pronto)return;
 if(prima&&n-prima<400){visti++;if(n-prima>27)lenti++;if(visti===45){if(lenti>22&&controlli++<4){const ms=costo();if(ms>17&&passo>.5){passo=Math.max(.5,passo*Math.sqrt(15/ms));misura()}}visti=lenti=0}}prima=n;
 disegna(n);if(!fermo)requestAnimationFrame(giro)};
lx=innerWidth*.45;ly=innerHeight*.3;
const costo=()=>{const px=new Uint8Array(4);let m=1e9;for(let i=0;i<4;i++){const a=performance.now();disegna(a);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px);if(i)m=Math.min(m,performance.now()-a)}return m};
Promise.all([tela(0,$('ferma').currentSrc||'img/campana.webp'),tela(1,'img/rilievo.webp')]).then(()=>{if(!g.getProgramParameter(pr,g.LINK_STATUS))throw 0;const ms=costo();if(!prova&&ms>70){rinuncia();return}if(ms>17){passo=Math.max(.5,Math.sqrt(15/ms));misura()}
pronto=true;requestAnimationFrame(n=>{giro(n);c.classList.add('viva');setTimeout(()=>$('ferma').style.visibility='hidden',1200)})}).catch(()=>c.remove());
c.addEventListener('webglcontextlost',e=>{e.preventDefault();pronto=false;c.remove();$('ferma').style.visibility='visible'});
};
const via=()=>(window.requestIdleCallback||(f=>setTimeout(f,200)))(scena,{timeout:1500});document.readyState==='complete'?via():addEventListener('load',via);
}
