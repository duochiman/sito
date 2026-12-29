// La partitura nello spazio: il nastro del Reel del 23/12 (stesse note, stessi istanti) scorre in 3D; ogni nota si accende quando suona, con i colori, l'alone e i tempi del programma (chiman/luce.py e render_v5.py: attacco .04 s, si posa al 65% in .6 s, si spegne con costante .35 s). WebGL 2, nessuna libreria.
(()=>{
'use strict';
const PATH=`
uniform float t,X,W,H; uniform mat4 V,P;
// s: distanza dalla nota che suona adesso, in altezze di nastro; v: posizione in verticale (-.5 .. .5)
vec3 nastro(float s,float v){
  float k=s>0.?.40:.24, a=k*s; float x=sin(a)/k, z=s>0.?-(1.-cos(a))/k:(1.-cos(a))/k*1.25;
  float r=.10+.13*sin(s*.75+t*.28)+.075*s, y=.10*sin(s*.95-t*.36)+.050*s;
  vec3 lato=vec3(sin(a)*(s>0.?1.:-1.2),0.,cos(a)); return vec3(x,y,z)+v*(vec3(0.,1.,0.)*cos(r)-lato*sin(r));
}`;
const VR=`#version 300 es
precision highp float; in vec2 q; out vec2 uv; out float s,d;${PATH}
void main(){s=mix(-4.2,6.6,q.x); uv=vec2((X+s*H)/W,.5-q.y); vec4 e=V*vec4(nastro(s,q.y),1.); d=-e.z; gl_Position=P*e;}`;
const FR=`#version 300 es
precision highp float; in vec2 uv; in float s,d; uniform sampler2D T; uniform float fuoco,A; out vec4 o;
void main(){ if(uv.x<0.||uv.x>1.)discard; float b=clamp(abs(d-fuoco)*2.3-.25,-.6,4.6); vec2 c=texture(T,uv,b).rg; float f=smoothstep(4.6,1.5,s)*smoothstep(-3.6,-1.1,s)*A;
  float viva=smoothstep(.10,-.06,s), l=c.g*mix(.20,.34,viva), n=c.r*mix(.36,.90,viva), h=texture(T,uv,b+1.8).r*mix(.05,.16,viva); vec3 k=max(vec3(.863,.886,.918)*l,vec3(.910,.929,.953)*n)+vec3(.788,.827,.878)*h; o=vec4(k*f,0.);}`;
// una nota accesa: prima la testa cambia colore (l'inchiostro d'argento diventa oro o azzurro), poi un alone stretto che si somma come luce su schermo
const VN=`#version 300 es
precision highp float; in vec2 q; in vec4 b; in vec4 n; out vec2 uv,w; out float d,a,f; flat out float ruolo; flat out vec2 centro; uniform float Q,M;${PATH}
float dolce(float x){x=clamp(x,0.,1.);return x*x*(3.-2.*x);}
float posa(float x){return 1.-.35*dolce(x/.6);}
void main(){ float t0=n.x,t1=n.y;
  a=n.w>.5?(Q<t0?0.:Q<=t1?.65*dolce((Q-t0)/.15):.65*exp(-(Q-t1)/.35)):(Q<t0?dolce((Q-t0+.04)/.04):Q<=t1?posa(Q-t0):posa(t1-t0)*exp(-(Q-t1)/.35));
  vec2 m=b.zw*.5+M, c=b.xy+b.zw*.5, p=c+q*m; float s=(p.x-X)/H; f=smoothstep(4.6,1.5,s)*smoothstep(-3.6,-1.1,s); uv=vec2(p.x/W,p.y/H); centro=vec2(c.x/W,c.y/H); w=q*m; ruolo=n.z;
  vec4 e=V*vec4(nastro(s,.5-p.y/H),1.); e.z+=.004; d=-e.z; gl_Position=a<.006?vec4(9.,9.,9.,1.):P*e;}`;
const FN=`#version 300 es
precision highp float; in vec2 uv,w; in float d,a,f; flat in float ruolo; flat in vec2 centro; uniform sampler2D T; uniform float fuoco,A,alone; out vec4 o;
void main(){ float l=a*f*A;
  if(alone<.5){ float n=texture(T,uv,clamp(abs(d-fuoco)*2.3-.25,-.6,4.)).r*smoothstep(11.5,8.8,length(w)); o=vec4(mix(vec3(1.,.851,.541),vec3(.612,.796,1.),ruolo)*n*l,n*a); }
  else { float piena=clamp(textureLod(T,centro,4.).r*1.9,.35,1.), g=min(1.,.36*piena*mix(2.,4.4,ruolo)*exp(-dot(w,w)/180.6))*l; o=vec4(mix(vec3(.878,.710,.314),vec3(.353,.659,1.),ruolo)*g,0.); } }`;
window.partitura=function(cv,N,img){
  const gl=cv.getContext('webgl2',{alpha:false,antialias:true,powerPreference:'high-performance'}); if(!gl)return null;
  const prog=(v,f)=>{const p=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS))throw gl.getShaderInfoLog(x);gl.attachShader(p,x)}gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw gl.getProgramInfoLog(p);const c={p};for(const k of['t','X','W','H','V','P','T','fuoco','A','Q','M','alone'])c[k]=gl.getUniformLocation(p,k);return c};
  const R=prog(VR,FR),L=prog(VN,FN);
  const vao=(p,dati)=>{const v=gl.createVertexArray();gl.bindVertexArray(v);for(const[nome,arr,s,div,st,of]of dati){const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,arr,gl.STATIC_DRAW);const l=gl.getAttribLocation(p.p,nome);if(l<0)continue;gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,s,gl.FLOAT,false,(st||0)*4,(of||0)*4);if(div)gl.vertexAttribDivisor(l,div)}return v};
  const G=[],nx=260,ny=6;for(let j=0;j<ny;j++)for(let i=0;i<=nx;i++){if(i===0&&j)G.push(0,j/ny-.5);G.push(i/nx,j/ny-.5,i/nx,(j+1)/ny-.5);if(i===nx&&j<ny-1)G.push(1,(j+1)/ny-.5)}
  const nR=G.length/2,vR=vao(R,[['q',new Float32Array(G),2]]);
  const nt=N.note,nN=nt.length,bb=new Float32Array(nt.flatMap(n=>[n[2],n[3],n[4],n[5]])),nn=new Float32Array(nt.flatMap(n=>[n[0],n[1],n[6],n[7]||0]));
  const vL=vao(L,[['q',new Float32Array([-1,-1,1,-1,-1,1,1,1]),2],['b',bb,4,1],['n',nn,4,1]]);
  const mx=gl.getParameter(gl.MAX_TEXTURE_SIZE);if(img.width>mx){const c=document.createElement('canvas');c.width=mx;c.height=Math.round(img.height*mx/img.width);c.getContext('2d').drawImage(img,0,0,c.width,c.height);img=c}
  const T=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,T);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
  const an=gl.getExtension('EXT_texture_filter_anisotropic');if(an)gl.texParameterf(gl.TEXTURE_2D,an.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(8,gl.getParameter(an.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
  gl.disable(gl.DEPTH_TEST);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.clearColor(.0353,.0314,.0275,1);
  const xs=q=>{const i=Math.max(0,Math.min(N.x.length-1.001,(q-N.t[0])/N.t[1])),k=i|0;return N.x[k]+(N.x[k+1]-N.x[k])*(i-k)};
  // senza scheda grafica ogni fotogramma costa troppo: resta un'immagine ferma
  const chi=gl.getExtension('WEBGL_debug_renderer_info'),nome=chi&&gl.getParameter(chi.UNMASKED_RENDERER_WEBGL)||gl.getParameter(gl.RENDERER)||'';
  const st={gx:0,gy:0,t:0,scala:1,ferma:!/[?&]3d\b/.test(location.search)&&/swiftshader|llvmpipe|softpipe|software|basic render/i.test(nome)};
  st.disegna=q=>{ // q: istante della musica in secondi
    const dpr=Math.min(2,window.devicePixelRatio||1)*st.scala,w=Math.round(cv.clientWidth*dpr),h=Math.round(cv.clientHeight*dpr);if(!w||!h)return;if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h}
    gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT);const asp=w/h,f=1/Math.tan(.36),n=.05,F=30,[ox,oy,D]=st.posto?st.posto(asp):asp<1?[.06,-.24,2.95]:[.48,-.05,1.98],A=Math.min(1,q/.7)*Math.min(1,Math.max(0,(N.dur-q)/.8));
    const Pm=[f/asp,0,0,0,0,f,0,0,0,0,(F+n)/(n-F),-1,0,0,2*F*n/(n-F),0];
    const ay=-.10+.16*st.gx+.035*Math.sin(st.t*.21),ax=.06+.10*st.gy+.02*Math.sin(st.t*.17),cy=Math.cos(ay),sy=Math.sin(ay),cx=Math.cos(ax),sx=Math.sin(ax);
    // ruota intorno alla nota che suona, poi sposta
    const Vm=[cy,sx*sy,-cx*sy,0,0,cx,sx,0,sy,-sx*cy,cx*cy,0,-ox,-oy,-D,1];
    for(const p of[R,L]){gl.useProgram(p.p);gl.uniformMatrix4fv(p.P,false,Pm);gl.uniformMatrix4fv(p.V,false,Vm);gl.uniform1f(p.t,st.t);gl.uniform1f(p.X,xs(q));gl.uniform1f(p.W,N.w);gl.uniform1f(p.H,N.h);if(p.fuoco)gl.uniform1f(p.fuoco,D);gl.uniform1f(p.A,A);if(p.Q)gl.uniform1f(p.Q,q);}
    gl.useProgram(R.p);gl.blendFunc(gl.ONE,gl.ONE);gl.bindVertexArray(vR);gl.drawArrays(gl.TRIANGLE_STRIP,0,nR);
    gl.useProgram(L.p);gl.bindVertexArray(vL);for(const alone of[0,1]){gl.uniform1f(L.alone,alone);gl.uniform1f(L.M,alone?34:3);gl.blendFunc(gl.ONE,alone?gl.ONE_MINUS_SRC_COLOR:gl.ONE_MINUS_SRC_ALPHA);gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,nN)}};
  return st};
})();
