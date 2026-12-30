// Nuée ardente: una nube di fumo calcolata con una simulazione di fluido. Un solo filmato, in ciclo, porta il colore e due mappe: lo spessore ottico del fumo e la sua trama, cioè quanto resiste ogni filo.
// Il fumo si assottiglia lungo i suoi fili mentre continua a muoversi allo stesso modo, e scopre il video. Sul computer lo apre lo scorrimento; sul telefono si apre da solo appena la scena arriva, e scorrendo va più in fretta. Tornando su si richiude. Nelle versioni «-v», per lo schermo in verticale, le mappe stanno a destra invece che sotto.
(()=>{
'use strict';
const s=document.getElementById('nuee-ardente');if(!s)return;
const palco=s.querySelector('.palco'),cv=s.querySelector('canvas'),telo=s.querySelector('.telo'),clip=telo.querySelector('video'),radice=document.documentElement.dataset.radice||'',alto=innerWidth<innerHeight*.8,forma=alto?608/1080:16/9,largo=innerWidth>860||innerWidth>innerHeight*1.3,piccolo=innerWidth<861||matchMedia('(pointer:coarse)').matches;
const V='attribute vec2 q;varying vec2 p;void main(){p=q*.5+.5;gl_Position=vec4(q,0.,1.);}';
const F=`precision highp float;varying vec2 p;uniform sampler2D A;uniform vec2 k;uniform float T,l,t;
void main(){vec2 P=vec2(p.x,p.y-.11),u=(P-.5)*k+.5;u.y=1.-u.y;u=clamp(u,.002,.998);
 vec2 m=clamp(u,.004,.996),a=${alto?'vec2(2.+m.x,m.y*1.5)/3.,b=a+vec2(0.,.5),c=vec2(u.x*2./3.,u.y)':'vec2(m.x*1.5,2.+m.y)/3.,b=a+vec2(.5,0.),c=vec2(u.x,u.y*2./3.)'};
 vec3 o=texture2D(A,c).rgb;float e=max(0.,texture2D(A,a).g-.012)*1.012,tau=e*e*6.,E=texture2D(A,b).g*6.-3.5;
 // l'alto si apre prima, il fondo per ultimo, con un margine che cambia lentamente
 float n=.5+.24*sin(u.x*4.3+u.y*2.6+t*.17)+.20*sin(u.x*7.9-u.y*4.7-t*.23+2.1),r=.75*pow(u.y,1.3)+.25*n,q=clamp(T*1.7-.7*r,0.,1.);q=mix(q,q*q*(3.-2.*q),.4);
 float d=max(0.,tau*exp(q*E)*pow(1.-q,1.6)-.12*q*(1.-q)),x=1.-exp(-d),g=min(x/max(1.-exp(-tau),.02),1.6)*(1.+.2*q),v=1.-smoothstep(.02,.42,T);
 gl_FragColor=vec4(o*mix(1.,g,smoothstep(0.,.04,T)),x+(1.-x)*v)*l*smoothstep(0.,.15,P.y);}`;
const gl=matchMedia('(prefers-reduced-motion:reduce)').matches?null:cv.getContext('webgl',{alpha:true,premultipliedAlpha:true,antialias:false});
if(!gl){s.classList.add('senza');return}
const P=gl.createProgram();for(const[t,x]of[[gl.VERTEX_SHADER,V],[gl.FRAGMENT_SHADER,F]]){const o=gl.createShader(t);gl.shaderSource(o,x);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))console.error(gl.getShaderInfoLog(o));gl.attachShader(P,o)}gl.linkProgram(P);if(!gl.getProgramParameter(P,gl.LINK_STATUS)){s.classList.add('senza');return}gl.useProgram(P);
gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);const q=gl.getAttribLocation(P,'q');gl.enableVertexAttribArray(q);gl.vertexAttribPointer(q,2,gl.FLOAT,false,0,0);
const U={};for(const n of['k','T','l','t'])U[n]=gl.getUniformLocation(P,n);
gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());for(const[a,b]of[[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,a,b);
let A=null,aperta=false,riserva=0,ultimo=0,T=0,luce=0,attesa=0,foto=false,vista=false,gira=0,prima=0,nuovo=true,visto=-1e9,caricato=-1e9,chiestoA=-1e9,chiestoC=-1e9;
const liscio=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)};
// se il telefono non fa partire i filmati (risparmio energetico, rete lenta) resta la foto, con il suo pulsante
const resta=()=>{if(foto||luce)return;foto=true;s.classList.add('foto');telo.style.visibility='visible';s.style.setProperty('--a','1');if(A)A.pause()};
// certi telefoni scaricano un filmato solo quando gli si chiede di partire: lo si chiede, e lo si richiede finché non parte
const parti=(v,t)=>{const p=v.play();if(p)p.catch(e=>{if(v===A&&e.name==='NotAllowedError')resta()})};
// un filmato che risulta in moto ma non avanza da quasi due secondi (WebKit, dopo il giro) si fa ripartire dall'inizio
const veglia=(v,t)=>{if(v.paused||v.readyState<2||v.currentTime!==v._t){v._t=v.currentTime;v._q=t}else if(t-v._q>1800){v._q=t;v.currentTime=0;parti(v)}};
const passo=t=>{gira=0;const dt=Math.min(.05,(t-prima)/1000||.016);prima=t;
  if(!luce&&(attesa+=dt)>7)resta();
  if(!foto&&!palco.classList.contains('aperto')){
    const r=s.getBoundingClientRect(),g=r.height-innerHeight,v=g>4?Math.max(0,Math.min(1,-r.top/g)):0,pronta=A.readyState>1;
    const su=r.top/innerHeight;
    if((piccolo?su<.28:v>.38)&&!aperta&&luce===1){aperta=true;telo.style.visibility='visible';if(clip&&T<.05&&clip.currentTime)clip.currentTime=0}else if((piccolo?su>.62:v<.24)&&aperta)aperta=false;
    // quello che si scorre a scena aperta si aggiunge un po' alla volta: niente scatti
    if(piccolo&&aperta)riserva+=Math.abs(r.top-ultimo)/innerHeight*.55;ultimo=r.top;const q=riserva*Math.min(1,dt*5);riserva=aperta&&T<1?riserva-q:0;
    T=Math.max(0,Math.min(1,T+dt*(aperta?1/(piccolo?3.4:4.4):-1/2.8)+(aperta?q:0)));if(pronta)luce=Math.min(1,luce+dt*1.4);
    if(T<1){if(A.paused&&t-chiestoA>500){chiestoA=t;parti(A)}else veglia(A,t)}else if(!A.paused)A.pause();
    // il video aspetta sul primo fotogramma finché il fumo è fitto: così la prima inquadratura si vede tutta
    if(clip){if(aperta||T>0)prendi();if(T>(aperta?.2:0)){if(clip.paused&&t-chiestoC>500){chiestoC=t;parti(clip)}else veglia(clip,t)}else if(!clip.paused&&clip.dataset.pronto)clip.pause()}
    telo.style.visibility=T>0||aperta?'visible':'hidden';s.style.setProperty('--a',liscio(.10,.70,T).toFixed(3));
    const d=Math.min(piccolo?1.5:1.25,devicePixelRatio||1),w=Math.round(cv.clientWidth*d),h=Math.round(cv.clientHeight*d);
    if(w&&h&&pronta){if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h}
      if(T<1&&(nuovo||t-caricato>(t-visto<300?90:38))){nuovo=false;caricato=t;gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,A)}
      const a=(w/h)/forma;gl.viewport(0,0,w,h);gl.uniform2f(U.k,a<1?a:1,a<1?1:1/a);gl.uniform1f(U.T,T);gl.uniform1f(U.l,luce);gl.uniform1f(U.t,t/1000%600);gl.drawArrays(gl.TRIANGLES,0,3)}
  }
  if(vista&&!foto)gira=requestAnimationFrame(passo)};
telo.style.visibility='hidden';s.style.setProperty('--a','0');
// il tratto muto si prepara appena la nube si muove: parte un istante e si ferma, così quando il fumo si apre è già lì
const prendi=()=>{if(!clip||clip.src||!s.dataset.clip)return;clip.muted=true;clip.addEventListener('playing',()=>{telo.classList.add('va');clip.dataset.pronto=1},{once:true});clip.preload='auto';clip.src=radice+s.dataset.clip+(largo?'':'-v')+'.mp4';parti(clip)};
const b=s.querySelector('.avvia');if(b)b.addEventListener('click',()=>{for(const v of[A,clip])if(v)v.pause()});
const muovi=()=>{if(!A||foto||palco.classList.contains('aperto'))return;if(vista){if(T<1)parti(A);if(!gira)gira=requestAnimationFrame(passo)}else{A.pause();if(clip)clip.pause()}};
const nasce=()=>{A=document.createElement('video');A.muted=A.defaultMuted=true;A.loop=true;A.playsInline=true;for(const a of['muted','playsinline','loop'])A.setAttribute(a,'');A.setAttribute('aria-hidden','true');A.tabIndex=-1;A.preload='auto';A.className='fumo';A.src=radice+s.dataset.nube+(alto?'-v':'')+'.mp4';palco.append(A);
  if('requestVideoFrameCallback'in A){const f=t=>{nuovo=true;visto=t;A.requestVideoFrameCallback(f)};A.requestVideoFrameCallback(f)}
  A.addEventListener('playing',prendi,{once:true});muovi()};
new IntersectionObserver(e=>{if(e[0].isIntersecting&&!A)nasce()},{rootMargin:'120% 0px'}).observe(s);
new IntersectionObserver(e=>{vista=e[0].isIntersecting;muovi()},{rootMargin:'50% 0px'}).observe(s);   // un po' prima di entrare: quando arriva è già accesa
})();
