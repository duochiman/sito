// La soglia del sito: la cassaforte della foto del disco si apre, l'inquadratura si allarga fino alla foto intera e dalla cassaforte escono il logo e i due ingressi (esci, in soglia.js.txt). La porta è un modello 3D nella stessa prospettiva della foto
// (posizione della macchina fotografica ricavata dagli spigoli della cassaforte); tutto il resto è la foto, illuminata dalla luce che esce.
{
const $=i=>document.getElementById(i),c=$('scena'),foto=$('ferma'),eroe=$('inizio'),prova=/[?&]3d\b/.test(location.search);
const rinuncia=()=>{clearTimeout(window.scade);if(eroe.classList.contains('attesa')){eroe.classList.remove('attesa')}senza3d();foto.style.visibility='';c.remove()};
const scena=()=>{
if(!eroe.classList.contains('attesa')){c.remove();return}
const g=c.getContext('webgl',{antialias:true,alpha:false,powerPreference:'high-performance',failIfMajorPerformanceCaveat:!prova});
if(!g){rinuncia();return}
const nome=(e=>e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):'')(g.getExtension('WEBGL_debug_renderer_info'))||g.getParameter(g.RENDERER)||'';
if(!prova&&/swiftshader|llvmpipe|softpipe|software|basic render/i.test(nome)){rinuncia();return}

// ---- 1. la foto e la luce
const FOTO=`precision highp float;
uniform vec2 R,M;uniform vec4 P;uniform float T,fase,amb,ape,rag,calma,pul,inte,bag,varco,fondo,dir,getto;uniform sampler2D A,B,D,E;
const vec4 U=vec4(.3545,.60934,.57275,.95726);const vec2 C=vec2(.4567,.775);const float AS=1.503;
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
float grana(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))))-.5;}
void main(){
 vec2 p=vec2(gl_FragCoord.x,R.y-gl_FragCoord.y),u=(p-P.xy)/P.zw,v=(u-C)*vec2(AS,1.);float r=length(v),a=atan(-v.y,-v.x);
 // il ventaglio di luce segue la porta: prima a sinistra, poi in alto, per ultimo a destra
 float f=a>0.?a/3.1416:pow(-a/3.1416,1.5),vent=smoothstep(f-.16,f+.20,ape);
 if(fase>.5){vec2 z=v-vec2(varco,0.);float d=length(z),b=atan(-z.y,-z.x),k=.5+.28*sin(b*5.+T*.30+.6)+.16*sin(b*11.-T*.23)+.10*sin(b*23.+T*.4);
  vec3 o=vec3(1.,.55,.18)*bag*(fase<1.5?exp(-d*d*46.)*.50+exp(-d*4.2)*.17*vent+k*k*k*exp(-d*2.9)*smoothstep(.02,.18,d)*.62*vent:exp(-d*d*26.)*.07+k*k*exp(-d*3.4)*.08*vent);
  // un raggio più largo accompagna il logo e i pulsanti mentre escono
  if(getto>0.&&fase<1.5){float q=mod(b-dir+3.14159,6.28319)-3.14159;o+=vec3(1.,.62,.25)*getto*exp(-q*q*7.)*exp(-d*1.7)*smoothstep(.02,.30,d)*(.75+.5*k);}
  gl_FragColor=vec4(o+grana(p)/160.,1.);return;}
 float fuori=smoothstep(0.,.10,u.x)*smoothstep(0.,.14,1.-u.x)*smoothstep(-.01,.03,u.y)*mix(.42+.58*smoothstep(0.,.15,1.-u.y),pow(smoothstep(.005,.235,1.-u.y),1.25),fondo);
 vec2 s=u;s+=M*(texture2D(B,u).b-.42)*vec2(-.0075,-.0055)*calma;s=clamp(s,.001,.999);
 vec3 q=texture2D(B,s).rgb,o=texture2D(A,s).rgb;
 vec2 w=(s-U.xy)/(U.zw-U.xy);float e=smoothstep(0.,.04,w.x)*smoothstep(0.,.04,1.-w.x)*smoothstep(0.,.04,w.y)*smoothstep(0.,.04,1.-w.y);
 vec3 m=vec3(0.);if(e>0.){o=mix(o,texture2D(D,w).rgb,e*pul);m=texture2D(E,w).rgb*e;}
 o=pow(o,vec3(2.2));
 vec3 n=vec3(q.rg*2.-1.,0.);n.z=sqrt(max(.02,1.-dot(n.xy,n.xy)));
 vec3 l=normalize(vec3(-v,.42));float nl=clamp((dot(n,l)+.42)/1.42,0.,1.),lit=vent*smoothstep(rag,rag-.34,r);
 // dorata mentre si apre, poi la luce vera della foto
 vec3 oro=vec3(1.20,.70,.37)*nl*2.5/(1.+r*r*3.4);
 // il telaio della cassaforte, quasi nero nella foto, si vede anche al buio
 vec2 z=abs(u-vec2(.457,.7335))-vec2(.088,.119);float tel=1.-smoothstep(-.006,.004,max(z.x,z.y));
 float punto=exp(-r*r*26.)*(.42+.58*smoothstep(.12,-.16,v.x+v.y*.5));
 // all'inizio si vedono solo la cassaforte e il tavolo: sopra resta buio
 float su=smoothstep(.375,.392,u.x)*smoothstep(.556,.540,u.x);punto*=mix(smoothstep(.60,.76,u.y),smoothstep(.6165,.6215,u.y),su);
 vec3 luce=mix(oro*lit,vec3(1.),calma)+vec3(1.,.90,.78)*amb*punto*(.34*(1.-m.g*.95)+tel*2.6*(1.-m.g));
 float porta=m.b*step(w.x,.7917)*(1.-pul),orlo=exp(-pow((w.y-.487)/.055,2.))*(1.-m.r);
 luce*=1.+m.g*(1.-porta)*inte*mix(2.2,1.2+9.*orlo,calma)*vec3(1.,.86,.66);
 o*=luce;
 // il fondo della cassaforte brilla
 vec2 k=(w-vec2(.46,.50))/mix(vec2(.36,.24),vec2(.25,.155),calma);float gr=mix(.40,.03,calma)+mix(.75,1.15,calma)*exp(-dot(k,k)),sc=h(floor(w*vec2(230.,244.)));
 o+=m.r*(1.-porta)*inte*mix(vec3(1.,.47,.11),vec3(1.,.40,.075),calma)*gr*(.80+.55*pow(sc,9.)*(.6+.4*sin(T*(1.+sc*3.)+sc*40.)));
 o=mix(vec3(.00064,.00049,.00037),o,fuori);
 o=o/(1.+max(max(o.r,max(o.g,o.b))-1.,0.));
 gl_FragColor=vec4(pow(o,vec3(1./2.2))+grana(p)/255.,1.);}`;

// ---- 2. la porta
const PV=`attribute vec3 p,N;attribute float m;uniform float th,chi;uniform vec4 P;uniform vec2 R;varying vec3 X,V,L;varying float K,O;
const mat3 M3=mat3(.99967,.00846,-.02410,.00357,-.98072,-.19533,-.02533,.19518,-.98044);
void main(){vec3 q=p,k=N;if(m>4.5){float a=cos(chi),b=sin(chi);q.xy=vec2(16.04,1.22)+mat2(a,b,-b,a)*(p.xy-vec2(16.04,1.22));k.xy=mat2(a,b,-b,a)*N.xy;}
 float c=cos(th),s=sin(th);vec3 w=vec3(9.3028-q.x*c-q.z*s,q.y,q.x*s-q.z*c),t=M3*w+vec3(-5.8532,23.6793,132.0728);
 X=w;L=q;K=m;V=vec3(-k.x*c-k.z*s,k.y,k.x*s-k.z*c);O=k.z;
 vec2 u=(5866.097*t.xy/t.z+vec2(3024.,2012.))/vec2(6048.,4024.),e=P.xy+u*P.zw;
 gl_Position=vec4((e.x/R.x*2.-1.)*t.z,(1.-e.y/R.y*2.)*t.z,((t.z-70.)/110.*2.-1.)*t.z,t.z);}`;
const PF=`precision highp float;varying vec3 X,V,L;varying float K,O;uniform vec2 R;uniform vec4 P;uniform sampler2D F,G,E;uniform float th,luc,inte,viva,riga;
const vec3 cam=vec3(8.83,49.04,124.72);
float largo(vec3 r,vec3 d,float e){return pow(max(dot(r,normalize(d)),0.),e);}
vec3 studio(vec3 r,float ru){float e=mix(150.,7.,sqrt(ru)),s=mix(1.,.30,ru);
 return luc*(vec3(1.,.87,.70)*largo(r,vec3(-.62,.66,.44),e*.35)*2.6*s+vec3(1.,.93,.86)*largo(r,vec3(.9,.25,.35),e*.5)*.40*s+vec3(1.,.84,.62)*smoothstep(.1,-.8,r.y)*.10*step(.15,ru)+.006);}
void main(){if(K>4.5){vec2 u=(vec2(gl_FragCoord.x,R.y-gl_FragCoord.y)-P.xy)/P.zw,w=(u-vec2(.3545,.60934))/vec2(.21825,.34792);if(w.x>.7917&&w.x<1.&&w.y<1.&&texture2D(E,w).b>.5)discard;}
 vec3 n=normalize(V),v=normalize(cam-X);float c=cos(th),s=sin(th);vec3 base=vec3(.0058,.0051,.0045),f0=vec3(.05);float ru=.46,occ=1.;
 if(K<.5){vec3 t=vec3(c,0.,-s);
  vec2 q=vec2(L.x+L.z,L.y);vec3 g=texture2D(G,q).rgb*2.-1.,g2=texture2D(G,q*2.3+.3).rgb*2.-1.;vec2 b=(g.xy+g2.xy*.5)*.26;
  if(O<-.6){vec2 w=vec2(1.-L.x/18.4412,(6.4215-L.y)/12.3211);vec3 a=texture2D(F,w).rgb;vec2 d=(a.gb-.5)*2.;float o=smoothstep(.08,.85,a.r);
   n=normalize(n+t*(d.x*1.15+b.x*(1.-o))+vec3(0.,d.y*1.15+b.y*(1.-o),0.));base=mix(base,vec3(.09,.055,.02),o);f0=mix(f0,vec3(1.,.73,.40),o);ru=mix(ru,.30,o);}
  else n=normalize(n+vec3(b.x,b.y,b.x)*.5);}
 else if(K<1.5){base=vec3(.50,.004,.018);f0=vec3(.05);ru=.40;occ=.35+.65*smoothstep(.25,1.3,L.z);}
 else if(K<2.5){base=vec3(.01);f0=vec3(.62,.61,.60);ru=.10;occ=.5+.5*smoothstep(16.8,17.5,L.x);}
 else if(K<3.5){base=vec3(.10,.06,.02);f0=vec3(1.,.74,.42);ru=.22;}
 else if(K<4.5){base=vec3(.05);f0=vec3(.95,.93,.90);ru=.18;}
 else{base=vec3(.05,.045,.04);f0=vec3(.74,.69,.60);ru=.20;}
 vec3 r=reflect(-v,n);float fr=pow(1.-max(dot(n,v),0.),5.);vec3 F1=f0+(1.-f0)*fr*(1.-ru)*.7;
 vec3 d1=normalize(vec3(-.45,.85,.17));float dif=max(dot(n,d1),0.);
 vec3 o=(base*(dif*1.35+.10)*luc*vec3(1.,.92,.82)+studio(r,ru)*F1)*occ;
 // una luce morbida che scorre davanti: la porta è scura, ne prende il riflesso
 vec3 lv=normalize(vec3(riga,-9.5,38.)-X);float nh=max(dot(n,normalize(lv+v)),0.);
 o+=luc*vec3(1.,.90,.76)*F1*(pow(nh,mix(900.,80.,ru))*mix(5.,1.7,ru)+pow(nh,mix(60.,14.,ru))*mix(.75,.30,ru))*occ*(K>1.5&&K<2.5?.06:1.);
 // la luce dorata che esce dall'apertura
 vec3 li=vec3(-1.,-.5,-5.)-X;float dl=length(li);li/=dl;float gd=max(dot(n,li),0.),at=inte*9./(1.+dl*dl*.05);
 vec3 hv=normalize(li+v);o+=vec3(1.,.58,.22)*at*(base*gd*2.+f0*pow(max(dot(n,hv),0.),mix(60.,10.,ru))*gd*.8);
 if(K<.5&&O<.6)o+=vec3(1.,.56,.20)*inte*exp(-(18.44-L.x)*mix(5.,1.3,smoothstep(0.,1.2,th)))*(.05+.55*fr+.10*step(O,.5))*smoothstep(1.55,.9,th);
 o=o/(1.+max(max(o.r,max(o.g,o.b))-1.,0.)*.8);
 gl_FragColor=vec4(pow(max(o,0.),vec3(1./2.2)),1.)*vec4(vec3(1.),viva);}`;

// ---- 3. polvere d'oro e note che escono
const NV=`attribute vec4 s;uniform float T,forza,dal;uniform vec4 P;uniform vec2 R,M;varying float a,q,g;varying vec3 col;
void main(){float v=mix(.045,.105,s.y),x=T*v+s.x,k=fract(x),nato=(T-dal)-k/v;q=s.w;
 vec2 o=vec2(.4567,.765)+(vec2(s.z,fract(s.x*7.3))-.5)*vec2(.115,.055);float d=s.z-.5+sin(s.w*40.)*.45;
 vec2 u=o+vec2(d*(.10+.55*k)*k+sin(k*7.+s.w*30.)*.018*k,-k*(.16+.62*s.y)-.03*k*k)+M*(s.y-.5)*.012;
 float nota=step(.90,s.w);a=smoothstep(0.,.12,k)*smoothstep(1.,.55,k)*step(0.,nato)*forza*mix(.75,.9,nota)*(.55+.45*sin(T*(1.+s.y*2.)+s.x*50.)*(1.-nota)-.18*nota);
 col=nota>.5&&fract(s.w*91.)>.68?vec3(.56,.74,.98):vec3(1.,.78,.42);g=(s.z-.5)*.9+sin(T*.6+s.x*20.)*.22;
 vec2 e=P.xy+u*P.zw;gl_Position=vec4(e.x/R.x*2.-1.,1.-e.y/R.y*2.,0.,1.);
 float z=P.z/1100.;gl_PointSize=nota>.5?mix(15.,30.,s.y)*z:(1.6+7.5*s.y*s.y*s.z)*z*1.5;}`;
const NF=`precision mediump float;uniform sampler2D S;varying float a,q,g;varying vec3 col;
void main(){vec2 p=gl_PointCoord-.5;float o;if(q>.90){float c=cos(g),s=sin(g);p=mat2(c,s,-s,c)*p*1.2+.5;o=(p.x<0.||p.x>1.||p.y<0.||p.y>1.)?0.:texture2D(S,vec2((p.x+floor(fract(q*37.)*3.))/3.,p.y)).r;}
 else o=exp(-dot(p,p)*22.)*.9;gl_FragColor=vec4(col*o*a,1.);}`;

const comp=(t,s)=>{const x=g.createShader(t);g.shaderSource(x,s);g.compileShader(x);return x};
const prog=(v,f,nomi)=>{const p=g.createProgram(),a=comp(g.VERTEX_SHADER,v),b=comp(g.FRAGMENT_SHADER,f);g.attachShader(p,a);g.attachShader(p,b);nomi.forEach((n,i)=>g.bindAttribLocation(p,i,n));g.linkProgram(p);return{p,a,b,u:{}}};
const Q=[prog('attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}',FOTO,['a']),prog(PV,PF,['p','N','m']),prog(NV,NF,['s'])];
const usa=q=>{g.useProgram(q.p)},un=(q,n)=>q.u[n]??(q.u[n]=g.getUniformLocation(q.p,n)),f1=(q,o)=>{for(const n in o)g.uniform1f(un(q,n),o[n])},i1=(q,o)=>{for(const n in o)g.uniform1i(un(q,n),o[n])};
const dati=(t,v)=>{const b=g.createBuffer();g.bindBuffer(t,b);g.bufferData(t,v,g.STATIC_DRAW);return b};

// ---- la porta, pezzo per pezzo. Misure in centimetri: x dal cardine al bordo libero, y in alto, z verso l'interno
const V=[],I=[],G=(p,n,m)=>{V.push(...p,...n,m)};
const scatola=(l,h,r,m)=>{const s=[0,1,2].map(k=>[l[k],l[k]+r*.3,l[k]+r,h[k]-r,h[k]-r*.3,h[k]]);
 for(let d=0;d<3;d++)for(const f of[l,h]){const e=(d+1)%3,k=(d+2)%3,b=V.length/7;for(const i of s[e])for(const j of s[k]){const q=[];q[d]=f[d];q[e]=i;q[k]=j;const c=q.map((v,z)=>Math.min(Math.max(v,l[z]+r),h[z]-r)),w=q.map((v,z)=>v-c[z]),n=Math.hypot(...w);G(c.map((v,z)=>v+w[z]/n*r),w.map(v=>v/n),m)}
 for(let i=0;i<5;i++)for(let j=0;j<5;j++){const z=b+i*6+j;I.push(z,z+1,z+6,z+1,z+7,z+6)}}};
const tornio=(o,verso,prof,seg,m)=>{const b=V.length/7,n=prof.length;prof.forEach(([r,h],i)=>{const a=prof[Math.max(0,i-1)],z=prof[Math.min(n-1,i+1)];let nr=z[1]-a[1],nh=a[0]-z[0];const q=Math.hypot(nr,nh)||1;nr/=q;nh/=q;
 for(let k=0;k<=seg;k++){const t=k/seg*6.28318,c=Math.cos(t),s=Math.sin(t);verso(o,c,s,r,h,nr,nh,m)}});for(let i=0;i<n-1;i++)for(let k=0;k<seg;k++){const z=b+i*(seg+1)+k;I.push(z,z+1,z+seg+1,z+1,z+seg+2,z+seg+1)}};
const versoX=(o,c,s,r,h,nr,nh,m)=>G([o[0]+h,o[1]+r*c,o[2]+r*s],[nh,nr*c,nr*s],m),dentro=(o,c,s,r,h,nr,nh,m)=>G([o[0]+r*c,o[1]+r*s,o[2]+h],[nr*c,nr*s,nh],m),davanti=(o,c,s,r,h,nr,nh,m)=>G([o[0]+r*c,o[1]+r*s,o[2]-h],[nr*c,nr*s,-nh],m);
scatola([0,-5.8996,0],[18.4412,6.4215,.25],.07,0);scatola([4.57,-4.2,.2],[16.9,4.45,2.85],.16,1);
for(const y of[1.73,-.17,-2.02])tornio([16.8,y,1.70],versoX,[[.70,0],[.70,.55],[.70,.74],[.665,.86],[.59,.93],[.50,.955],[.25,.96],[0,.96]],28,2);
for(const[a,y]of[[6.02,3.73],[11.67,2.2],[15.3,3.3],[15.4,-3.31]])tornio([a,y,2.8],dentro,[[.37,0],[.37,.40],[.31,.48],[.28,.60],[.20,.72],[.10,.78],[0,.79]],12,4);
tornio([16.04,1.22,.02],davanti,[[.86,0],[.86,.10],[.80,.17],[.60,.19],[.42,.13],[.30,.12],[0,.12]],36,3);
tornio([16.04,1.22,0],davanti,[[.19,0],[.19,2.7],[.30,2.75],[.30,3.0],[.19,3.05],[.19,3.3],[0,3.3]],14,5);
{const b=V.length/7,n=36,k=10;for(let i=0;i<=n;i++)for(let j=0;j<=k;j++){const a=i/n*6.28318,t=j/k*6.28318,ca=Math.cos(a),sa=Math.sin(a),ct=Math.cos(t),st=Math.sin(t);G([16.04+.13*st,1.22+(.86+.17*ct)*ca,-4.15+(.86+.17*ct)*sa],[st,ct*ca,ct*sa],5)}
 for(let i=0;i<n;i++)for(let j=0;j<k;j++){const z=b+i*(k+1)+j;I.push(z,z+1,z+k+1,z+1,z+k+2,z+k+1)}}
const bT=dati(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3])),bP=dati(g.ARRAY_BUFFER,new Float32Array(V)),bI=dati(g.ELEMENT_ARRAY_BUFFER,new Uint16Array(I));
let sm=7;const caso=()=>(sm=sm*16807%2147483647)/2147483647,NP=78,bN=dati(g.ARRAY_BUFFER,new Float32Array(Array.from({length:NP*4},caso)));

// ---- immagini
const fine=g.getExtension('EXT_texture_filter_anisotropic'),tela=(n,i,rip,f=g.RGB)=>{g.activeTexture(g.TEXTURE0+n);g.bindTexture(g.TEXTURE_2D,g.createTexture());g.texImage2D(g.TEXTURE_2D,0,f,f,g.UNSIGNED_BYTE,i);if(rip){g.generateMipmap(g.TEXTURE_2D);if(fine)g.texParameteri(g.TEXTURE_2D,fine.TEXTURE_MAX_ANISOTROPY_EXT,4)}
 for(const[k,v]of[[g.TEXTURE_WRAP_S,rip?g.REPEAT:g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,rip?g.REPEAT:g.CLAMP_TO_EDGE],[g.TEXTURE_MIN_FILTER,rip?g.LINEAR_MIPMAP_LINEAR:g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR]])g.texParameteri(g.TEXTURE_2D,k,v)};
const carica=src=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=no;i.src=src});
// la vernice a buccia d'arancia della cassaforte vera
const vernice=()=>{const n=128;let z=Float32Array.from({length:n*n},()=>caso()-.5);for(let k=0;k<3;k++)for(const[a,b]of[[1,n],[n,1]]){const q=new Float32Array(n*n);for(let i=0;i<n;i++)for(let j=0;j<n;j++){let s=0;for(let d=-2;d<3;d++)s+=z[((i+d+n)%n)*a+j*b];q[i*a+j*b]=s/5}z=q}
 const c=document.createElement('canvas');c.width=c.height=n;const x=c.getContext('2d'),d=x.createImageData(n,n);for(let i=0;i<n*n;i++){const X=i%n,Y=i/n|0,dx=z[Y*n+(X+1)%n]-z[Y*n+(X+n-1)%n],dy=z[((Y+1)%n)*n+X]-z[((Y+n-1)%n)*n+X];d.data.set([127-dx*900,127+dy*900,255,255],i*4)}x.putImageData(d,0,0);return c};
const note=()=>{const c=document.createElement('canvas');c.width=192;c.height=64;const x=c.getContext('2d');x.fillStyle='#000';x.fillRect(0,0,192,64);x.fillStyle=x.strokeStyle='#fff';x.lineWidth=2.6;const t=(a,b)=>{x.save();x.translate(a,b);x.rotate(-.38);x.beginPath();x.ellipse(0,0,8.4,5.9,0,0,7);x.fill();x.restore();x.beginPath();x.moveTo(a+7,b-2);x.lineTo(a+7,b-34);x.stroke()};
 t(28,48);t(90,48);x.beginPath();x.moveTo(97,14);x.bezierCurveTo(99,24,112,27,107,41);x.bezierCurveTo(108,31,101,28,97,27);x.fill();t(146,50);t(170,45);x.beginPath();x.moveTo(151.8,15);x.lineTo(178.3,10);x.lineTo(178.3,17);x.lineTo(151.8,22);x.fill();return c};

// ---- tempi, in secondi
const RIP=(/[?&]rip=([\d.,]+)/.exec(location.search)||[0,'.84,.54'])[1].split(',').map(Number),FINE=6.2,ESCE=3.55,VEL=2.4,TH=1.4942,cl=v=>v<0?0:v>1?1:v,S=(a,b,t)=>{t=cl((t-a)/(b-a));return t*t*(3-2*t)},M5=(a,b,t)=>{t=cl((t-a)/(b-a));return t*t*t*(t*(t*6-15)+10)};
let avvio=0,su=0,meta=0,ora=0,W=0,H=0,s=1,B0=[0,0,1,1],mx=0,my=0,tx=0,ty=0,vista=true,pronto=false,passo=1,t0=0,pari=0,prima=0,fretta=0,torna=0,salto=0,dir=0;
const misura=()=>{const r=eroe.getBoundingClientRect();W=r.width;H=r.height;s=Math.min(devicePixelRatio||1,2.2,Math.sqrt(2.6e6/(W*H)))*passo;c.width=W*s;c.height=H*s;g.viewport(0,0,c.width,c.height);B0=posto(W,H);const q=eroe.querySelector('.insieme').getBoundingClientRect(),[x,y,w,h]=B0;dir=Math.atan2(r.top+y+h*.7335-(q.top+q.bottom)/2,r.left+x+w*.457-(q.left+q.right)/2)};
const disegna=t=>{
 const a=M5(1.45,3.25,t),th=TH*a,k=1-M5(1.5,3.75,t),fine=S(3.12,3.5,t),calma=S(3.55,5.2,t),onda=S(3.35,4,t)*(1-S(4.3,5.9,t)),[x0,y0,w0,h0,alto]=B0;
 // si parte vicini alla cassaforte, poi si indietreggia fino alla foto intera
 const Z=1+(Math.max(1,(alto?W*.80:Math.min(W*.42,H*.86))/(w0*.171))-1)*k,cx=x0+w0*.457,cy=y0+h0*.7335,fx=cx+(W*.5-cx)*k,fy=cy+((alto?y0+h0*.52:H*.52)-cy)*k,P=[(fx-w0*.457*Z)*s,(fy-h0*.7335*Z)*s,w0*Z*s,h0*Z*s];
 const inte=su*.42*calma+S(1.15,1.5,t)*.30+S(1.5,2.7,t)*1.05-S(3.6,5.4,t)*RIP[0]+onda*.40+(.018*Math.sin(t*1.7)+.012*Math.sin(t*2.9))*calma,bag=su*.34*calma+S(1.3,2.5,t)*1.05-S(3.5,5.3,t)*RIP[1]+onda*.42,buio=S(.05,.95,t);
 mx+=(tx-mx)*.06;my+=(ty-my)*.06;{const q=performance.now(),d=Math.min(.1,(q-ora)/1000);ora=q;su+=(meta-su)*(1-Math.exp(-d*(meta>1?7:4)))}
 const com=q=>{g.uniform2f(un(q,'R'),c.width,c.height);g.uniform4f(un(q,'P'),...P);g.uniform2f(un(q,'M'),mx,my)};
 g.disable(g.DEPTH_TEST);g.disable(g.BLEND);
 const piano=f=>{const q=Q[0];usa(q);com(q);g.bindBuffer(g.ARRAY_BUFFER,bT);for(let i=1;i<3;i++)g.disableVertexAttribArray(i);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);f1(q,{T:t+salto,fase:f,amb:.95*buio*(1-S(2.2,3.6,t)),ape:-.14+1.36*Math.pow(a,.9),rag:.16+1.45*S(1.6,3.5,t),calma,pul:1-fine,inte,bag,varco:-.082*1.503*(1-a),fondo:alto?1:0,dir,getto:.42*S(ESCE-.1,ESCE+.6,t)*(1-S(ESCE+.75,ESCE+2.2,t))});g.drawArrays(g.TRIANGLES,0,3)};
 piano(0);
 const luce=f=>{if(bag>.004){g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_COLOR);piano(f);g.disable(g.BLEND)}};luce(1);
 if(fine<1){const q=Q[1];usa(q);com(q);g.enable(g.DEPTH_TEST);g.clear(g.DEPTH_BUFFER_BIT);g.bindBuffer(g.ARRAY_BUFFER,bP);g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,bI);[[3,0],[3,12],[1,24]].forEach(([n,o],i)=>{g.enableVertexAttribArray(i);g.vertexAttribPointer(i,n,g.FLOAT,false,28,o)});
  f1(q,{th,chi:M5(.75,1.25,t)*1.5708,luc:buio*(1-.45*S(1.5,2.6,t)+.45*calma),inte:Math.max(0,inte),viva:1-fine,riga:-34+30*S(.1,1.7,t)});
  if(fine>0){g.colorMask(false,false,false,false);g.drawElements(g.TRIANGLES,I.length,g.UNSIGNED_SHORT,0);g.colorMask(true,true,true,true);g.depthFunc(g.EQUAL);g.enable(g.BLEND);g.blendFunc(g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA)}
  g.drawElements(g.TRIANGLES,I.length,g.UNSIGNED_SHORT,0);g.depthFunc(g.LESS);g.disable(g.DEPTH_TEST)}
 luce(2);g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_COLOR);
 if(t>1.5){const q=Q[2];usa(q);com(q);g.bindBuffer(g.ARRAY_BUFFER,bN);for(let i=1;i<3;i++)g.disableVertexAttribArray(i);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,4,g.FLOAT,false,0,0);f1(q,{T:t+40+salto,dal:41.7,forza:S(1.7,2.6,t)*(1-.25*calma)});g.drawArrays(g.POINTS,0,NP)}
};
// quanto costa un fotogramma: prima due a vuoto, perché il primo disegno prepara anche i programmi della scheda
const costo=()=>{const px=new Uint8Array(4),fine=()=>g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px);disegna(2);fine();disegna(3.3);fine();const a=performance.now();for(let i=0;i<4;i++)disegna(2+i*.4);fine();return(performance.now()-a)/4};
const giro=n=>{if(!vista||!pronto)return;requestAnimationFrame(giro);if(!t0)t0=n-avvio;const d=Math.min(60,n-(prima||n));prima=n;
 // un tocco durante l'apertura la affretta; un tocco sulla cassaforte riavvolge tutto fino alla porta chiusa, e si ricomincia
 if(torna)t0+=d*(1+VEL);else if(fretta&&n-t0<ESCE*1000)t0-=d*2.2;const t=Math.max(0,(n-t0)/1000);
 if(torna){if(t<ESCE)eroe.classList.add('buio');if(t<1.3)torna=0}else if(t>=ESCE)esci();
 if(t>FINE+.4&&meta<2&&(pari^=1))return;disegna(t)};
Promise.all([foto.complete&&foto.naturalWidth?foto:new Promise((o,n)=>{foto.addEventListener('load',()=>o(foto));foto.addEventListener('error',n)}),...['rilievo-disco','cassa','cassa-luce','porta'].map(n=>carica(`${document.documentElement.dataset.radice||''}img/${n}.webp`))]).then(([a,b,d,e,f])=>{
 for(const q of Q)if(!g.getProgramParameter(q.p,g.LINK_STATUS)){console.error(g.getShaderInfoLog(q.a),g.getShaderInfoLog(q.b),g.getProgramInfoLog(q.p));throw 0}
 g.pixelStorei(g.UNPACK_ALIGNMENT,1);if(!eroe.classList.contains('attesa')){c.remove();return}
 [a,b,d,e,f].forEach((i,n)=>tela(n,i,n===4));tela(5,vernice(),true,g.RGBA);tela(6,note());
 usa(Q[0]);i1(Q[0],{A:0,B:1,D:2,E:3});usa(Q[1]);i1(Q[1],{F:4,G:5,E:3});usa(Q[2]);i1(Q[2],{S:6});misura();
 if(prova&&/[?&]t=/.test(location.search)){const t=+/[?&]t=([\d.]+)/.exec(location.search)[1];clearTimeout(window.scade);disegna(t);c.classList.add('viva');esci();volo.forEach(a=>{a.pause();a.currentTime=Math.max(0,t-ESCE)*1000});if(t<ESCE)eroe.classList.add('buio');window.fermo3d=disegna;return}
 const ms=costo();if(!prova&&ms>60){rinuncia();return}if(ms>13){passo=Math.max(.5,Math.sqrt(12/ms));misura()}
 // la prima volta si vede tutta l'apertura; poi, nella stessa visita, solo la luce che si alza
 let vistaPrima=false;try{vistaPrima=sessionStorage.getItem('cassaforte')==='1';sessionStorage.setItem('cassaforte','1')}catch(e){}
 pronto=true;avvio=vistaPrima?2550:0;c.classList.add('viva');requestAnimationFrame(giro);clearTimeout(window.scade);setTimeout(()=>{if(!eroe.classList.contains('va'))foto.style.visibility='hidden';eroe.classList.remove('attesa')},900);
 addEventListener('resize',misura);
 addEventListener('pointermove',e=>{tx=e.clientX/innerWidth*2-1;ty=e.clientY/innerHeight*2-1},{passive:true});
 new IntersectionObserver(v=>{const p=vista;vista=v[0].isIntersecting;if(vista&&!p)requestAnimationFrame(giro)}).observe(c);
 for(const a of eroe.querySelectorAll('.ingressi a'))for(const[e,v]of[['pointerenter',1],['focus',1],['pointerleave',0],['blur',0],['click',2.8]])a.addEventListener(e,()=>meta=v);
 addEventListener('pageshow',e=>{if(e.persisted)meta=0});
 // un tocco sulla cassaforte la fa riaprire
 const sopra=e=>{const r=eroe.getBoundingClientRect(),u=(e.clientX-r.left-B0[0])/B0[2],v=(e.clientY-r.top-B0[1])/B0[3];return u>.365&&u<.55&&v>.61&&v<.86&&!e.target.closest('a')};
 eroe.addEventListener('pointermove',e=>{eroe.style.cursor=sopra(e)?'pointer':''});eroe.addEventListener('click',e=>{const n=performance.now(),t=(n-t0)/1000,q=ESCE+2.15;if(sopra(e)&&t>FINE&&!torna){torna=1;fretta=0;salto+=t-q;t0=n-q*1000;prima=n;esci(0,VEL)}});
 for(const k of['pointerdown','keydown','wheel'])addEventListener(k,()=>fretta=1,{passive:true});
}).catch(rinuncia);
c.addEventListener('webglcontextlost',e=>{e.preventDefault();pronto=false;rinuncia()});
};
document.readyState==='loading'?addEventListener('DOMContentLoaded',scena):scena();
// i due ingressi: la luce segue il puntatore; scegliendone uno la luce cresce, logo e pulsanti si ritirano e resta la foto, da cui comincia la pagina iniziale
for(const a of eroe.querySelectorAll('.ingressi a')){
 a.addEventListener('pointermove',e=>{const r=a.getBoundingClientRect();a.style.setProperty('--px',e.clientX-r.left+'px');a.style.setProperty('--py',e.clientY-r.top+'px')});
 a.addEventListener('click',e=>{if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||matchMedia('(prefers-reduced-motion:reduce)').matches)return;e.preventDefault();if(eroe.classList.contains('va'))return;foto.style.visibility='';eroe.classList.remove('attesa');eroe.classList.add('va',a.matches('.verso-app')?'va-app':'va-sito');setTimeout(()=>location.href=a.href,540)})}
addEventListener('pageshow',e=>{eroe.classList.remove('va','va-app','va-sito');if(e.persisted&&c.isConnected)setTimeout(()=>{if(!eroe.classList.contains('va'))foto.style.visibility='hidden'},500)});
}
