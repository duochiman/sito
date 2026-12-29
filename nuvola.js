// Nuée ardente: una nube di fumo calcolata con una simulazione di fluido. Due filmati, il ciclo della nube e la dissolvenza uniti in WebGL. La dissolvenza porta con sé la trasparenza, nella metà bassa del filmato o, nelle versioni «-v» per lo schermo in verticale, nella metà destra.
(()=>{
'use strict';
const s=document.getElementById('nuee-ardente');if(!s)return;
const palco=s.querySelector('.palco'),cv=s.querySelector('canvas'),telo=s.querySelector('.telo'),radice=document.documentElement.dataset.radice||'',D=radice+s.dataset.nube+'/',alto=innerWidth<innerHeight*.8,coda=alto?'-v':'',forma=alto?608/1080:16/9,clip=telo.querySelector('video'),largo=innerWidth>860||innerWidth>innerHeight*1.3,piccolo=innerWidth<861||matchMedia('(pointer:coarse)').matches;
const V='attribute vec2 q;varying vec2 p;void main(){p=q*.5+.5;gl_Position=vec4(q,0.,1.);}';
const F=`precision highp float;varying vec2 p;uniform sampler2D A,B;uniform vec2 k;uniform float m,l,v;
void main(){vec2 u=(p-.5)*k+.5;u.y=1.-u.y;vec3 a=texture2D(A,u).rgb;vec2 z=${alto?'vec2(.5,0.)':'vec2(0.,.5)'},c=u*(1.-z);c=clamp(c,vec2(.0012),1.-.0012-z);vec3 b=texture2D(B,c).rgb;float t=texture2D(B,c+z).g;t=clamp((t-.008)*1.02,0.,1.);b*=smoothstep(0.,.045,t);gl_FragColor=mix(vec4(a,1.),vec4(b,t+(1.-t)*v),m)*l*smoothstep(0.,.15,p.y);}`;
const gl=matchMedia('(prefers-reduced-motion:reduce)').matches?null:cv.getContext('webgl',{alpha:true,premultipliedAlpha:true,antialias:false});
if(!gl){s.classList.add('senza');return}
const P=gl.createProgram();for(const[t,x]of[[gl.VERTEX_SHADER,V],[gl.FRAGMENT_SHADER,F]]){const o=gl.createShader(t);gl.shaderSource(o,x);gl.compileShader(o);gl.attachShader(P,o)}gl.linkProgram(P);if(!gl.getProgramParameter(P,gl.LINK_STATUS)){s.classList.add('senza');return}gl.useProgram(P);
gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);const q=gl.getAttribLocation(P,'q');gl.enableVertexAttribArray(q);gl.vertexAttribPointer(q,2,gl.FLOAT,false,0,0);
const U={};for(const n of['A','B','k','m','l','v'])U[n]=gl.getUniformLocation(P,n);gl.uniform1i(U.A,0);gl.uniform1i(U.B,1);
const T=[0,1].map(i=>{const t=gl.createTexture();gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([9,8,7,255]));for(const[a,b]of[[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,a,b);return t});
const film=(src,ciclo)=>{const v=document.createElement('video');v.muted=v.defaultMuted=true;v.playsInline=true;v.setAttribute('playsinline','');v.loop=ciclo;v.preload='auto';v.src=D+src;return v};
const carica=(i,v)=>{if(v.readyState<2)return;gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,T[i]);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,v)};
let A=null,B=null,aperta=false,m=0,luce=0,attesa=0,foto=false,vista=false,gira=0,prima=0;
const liscio=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)};
const passo=t=>{gira=0;const dt=Math.min(.05,(t-prima)/1000||.016);prima=t;
  // se il telefono non fa partire i filmati (risparmio energetico, rete lenta) resta la foto
  if(!luce&&!foto&&(attesa+=dt)>6){foto=true;s.classList.add('foto');telo.style.visibility='visible';s.style.setProperty('--a','1');A.pause();B.pause()}
  if(!foto&&!palco.classList.contains('aperto')){
    const r=s.getBoundingClientRect(),g=r.height-innerHeight,v=g>4?Math.max(0,Math.min(1,-r.top/g)):0;
    if(v>.40&&!aperta&&B.readyState>1){aperta=true;B.currentTime=0;B.play().catch(()=>{});if(clip){prendi();clip.currentTime=0;clip.play().catch(()=>{})}}else if(v<.26&&aperta){aperta=false;A.play().catch(()=>{});if(clip)clip.pause()}
    const k=aperta?Math.min(1,B.currentTime/((B.duration||4.7)-.05)):0,d=Math.min(piccolo?1.5:1.25,devicePixelRatio||1),w=Math.round(cv.clientWidth*d),h=Math.round(cv.clientHeight*d);
    m+=Math.sign(+aperta-m)*Math.min(Math.abs(+aperta-m),dt/(aperta?.45:.9));if(A.readyState>1)luce=Math.min(1,luce+dt*1.4);
    telo.style.visibility=m>0?'visible':'hidden';s.style.setProperty('--a',liscio(.10,.70,k).toFixed(3));
    if(w&&h){if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h}if(m<1)carica(0,A);if(m>0)carica(1,B);if(m>=1&&!A.paused)A.pause();const a=(w/h)/forma;gl.viewport(0,0,w,h);gl.uniform2f(U.k,a<1?a:1,a<1?1:1/a);gl.uniform1f(U.m,m*m*(3-2*m));gl.uniform1f(U.l,luce);gl.uniform1f(U.v,1-liscio(.02,.34,k));gl.drawArrays(gl.TRIANGLES,0,3)}
  }
  if(vista&&!foto)gira=requestAnimationFrame(passo)};
telo.style.visibility='hidden';s.style.setProperty('--a','0');
// il tratto muto si scarica appena la nube si muove, così quando il fumo si apre è pronto; finché non parte c'è la foto
const prendi=()=>{if(!clip||clip.src||!s.dataset.clip)return;clip.addEventListener('playing',()=>telo.classList.add('va'),{once:true});clip.preload='auto';clip.src=radice+s.dataset.clip+(largo?'':'-v')+'.mp4'};
const b=s.querySelector('.avvia');if(b)b.addEventListener('click',()=>{for(const v of[A,B,clip])if(v)v.pause()});
const muovi=()=>{if(!A||foto||palco.classList.contains('aperto'))return;if(vista){if(!aperta)A.play().catch(()=>{});else if(clip)clip.play().catch(()=>{});if(!gira)gira=requestAnimationFrame(passo)}else{A.pause();if(!aperta)B.pause();if(clip)clip.pause()}};
new IntersectionObserver(e=>{if(e[0].isIntersecting&&!A){A=film('ciclo'+coda+'.mp4',true);B=film('apre'+coda+'.mp4',false);A.addEventListener('playing',prendi,{once:true});muovi()}},{rootMargin:'120% 0px'}).observe(s);
new IntersectionObserver(e=>{vista=e[0].isIntersecting;muovi()}).observe(s);
})();
