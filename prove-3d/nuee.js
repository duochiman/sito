// Nuée ardente: nube di cenere incandescente calcolata dal vivo, raggio per raggio, dentro una texture di rumore 3D fatta all'avvio. WebGL 2, nessuna libreria.
(()=>{
'use strict';
function rumore(n){ // tre scale di rumore a cellule, ripetibile: le nubi «a cavolfiore»
  const d=new Uint8Array(n*n*n*4);let s=9;const c=()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296};
  [4,8,16].forEach((k,ch)=>{const P=new Float32Array(k*k*k*3);for(let i=0;i<P.length;i++)P[i]=c();const w=n/k;
    for(let z=0,o=0;z<n;z++)for(let y=0;y<n;y++)for(let x=0;x<n;x++,o+=4){const X=(x+.5)/w,Y=(y+.5)/w,Z=(z+.5)/w,ix=X|0,iy=Y|0,iz=Z|0;let m=9;
      for(let a=-1;a<2;a++)for(let b=-1;b<2;b++)for(let e=-1;e<2;e++){const cx=(ix+a+k)%k,cy=(iy+b+k)%k,cz=(iz+e+k)%k,j=(cz*k*k+cy*k+cx)*3,dx=ix+a+P[j]-X,dy=iy+b+P[j+1]-Y,dz=iz+e+P[j+2]-Z,q=dx*dx+dy*dy+dz*dz;if(q<m)m=q}
      d[o+ch]=Math.max(0,1-Math.sqrt(m))*255}});return d}
if(typeof document==='undefined'){onmessage=e=>{const d=rumore(e.data);postMessage(d,[d.buffer])};return}
const DOVE=document.currentScript&&document.currentScript.src;
const V=`#version 300 es
in vec2 q; out vec2 p; void main(){p=q;gl_Position=vec4(q,0.,1.);}`;
const F=`#version 300 es
precision highp float; precision highp sampler3D; in vec2 p; out vec4 o; uniform sampler3D N; uniform float t,asp,apre,forza,scossa; uniform int passi;
float fumo(vec3 a){vec3 n=texture(N,a*.23+vec3(t*.004,-t*.013,t*.006)).rgb; vec3 m=texture(N,a*.61+vec3(-t*.006,-t*.030,t*.010)+n.r*.10).rgb; return n.r*.40+n.g*.22+m.r*.17+m.g*.13+m.b*.08;}
float dens(vec3 a,out float b){b=fumo(a); vec2 c=vec2(a.x*.62,(a.y+.18)*1.02); float r=length(c), f=.74-r*.60-.34*max(0.,a.y)-.10*a.z*a.z;
  float buco=apre*exp(-dot(a.xy*vec2(.60,1.0),a.xy*vec2(.60,1.0))*1.35)*2.5; f-=buco; return clamp((f+(b-.575)*3.9)*2.6,0.,1.);}
vec3 brace(float h){h=min(h,1.18);return vec3(1.,.27,.040)*h+vec3(1.,.60,.19)*h*h*.85+vec3(1.,.90,.66)*h*h*h*h*.50;}
void main(){
  vec2 u=p*vec2(asp,1.)*(asp<1.?1.55:1.); u.y+=asp<1.?-.28:-.05; vec3 O=vec3(0.,.02,3.3), D=normalize(vec3(u*.60,-1.62)); float j=fract(52.9829189*fract(dot(gl_FragCoord.xy+mod(floor(t*37.),64.)*5.588238,vec2(.06711056,.00583715))));
  float a=1.55, z=5.0, st=(z-a)/float(passi), l=a+st*j, T=1.; vec3 C=vec3(0.);
  for(int i=0;i<passi;i++){ if(T<.02)break; vec3 q=O+D*l; float b,d=dens(q,b);
    if(d>.01){ float x,bb; vec3 fu=vec3(0.,-.95,-.10); vec3 L=normalize(fu-q); float o1=dens(q+L*.09,bb)*.7+dens(q+L*.24,bb)+dens(q+L*.55,bb)*1.1; vec3 S=normalize(vec3(-.55,.85,.35)); float o2=dens(q+S*.10,bb)*.6+dens(q+S*.28,bb);
      float lon=length(fu-q), cu=exp(-lon*.80)*(1.+scossa*.9), cre=smoothstep(.54,.30,b)*exp(-lon*.42);
      vec3 luce=brace(cu*exp(-o1*.80)*1.85*forza)*1.05+brace(cre*2.3*forza)*1.15;
      luce+=vec3(.50,.40,.34)*exp(-o2*2.0)*.13+vec3(.016,.011,.010);
      float al=1.-exp(-d*st*24.); C+=T*al*luce; T*=1.-al; }
    l+=st; }
  vec2 w=(u-vec2(0.,-.30))*vec2(.60,1.05); C+=T*brace(exp(-dot(w,w)*1.5)*.80*forza*(1.-.55*apre)*(1.+scossa*.5)); C*=1.15; C=C/(1.+C*.42); C=pow(C,vec3(.92)); vec3 fondo=vec3(.0353,.0314,.0275); float bd=smoothstep(1.02,.55,abs(p.y))*smoothstep(1.02,.70,abs(p.x)); C=mix(fondo,max(C,fondo),bd); o=vec4(C+(j-.5)/170.,1.);
}`;
window.nuee=function(cv,op={}){
  const gl=cv.getContext('webgl2',{alpha:false,antialias:false,powerPreference:'high-performance'}); if(!gl)return null;
  const p=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,V],[gl.FRAGMENT_SHADER,F]]){const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS))throw gl.getShaderInfoLog(x);gl.attachShader(p,x)}gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw gl.getProgramInfoLog(p);gl.useProgram(p);
  const n=64,T=gl.createTexture();gl.bindTexture(gl.TEXTURE_3D,T);gl.texImage3D(gl.TEXTURE_3D,0,gl.RGBA8,n,n,n,0,gl.RGBA,gl.UNSIGNED_BYTE,null);let pronta=false;const metti=d=>{gl.bindTexture(gl.TEXTURE_3D,T);gl.texSubImage3D(gl.TEXTURE_3D,0,0,0,0,n,n,n,gl.RGBA,gl.UNSIGNED_BYTE,d);pronta=true};try{const w=new Worker(DOVE);w.onmessage=e=>{metti(e.data);w.terminate()};w.onerror=()=>{w.terminate();metti(rumore(n))};w.postMessage(n)}catch(e){setTimeout(()=>metti(rumore(n)))}for(const k of[gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T,gl.TEXTURE_WRAP_R])gl.texParameteri(gl.TEXTURE_3D,k,gl.REPEAT);gl.texParameteri(gl.TEXTURE_3D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_3D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);const l=gl.getAttribLocation(p,'q');gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,2,gl.FLOAT,false,0,0);
  const U={};['t','asp','apre','forza','scossa','passi'].forEach(k=>U[k]=gl.getUniformLocation(p,k));
  const st={t:0,apre:0,forza:1,scossa:0,scala:op.scala||.5,passi:op.passi||44};
  st.pronta=()=>pronta;st.disegna=()=>{if(!pronta)return;const w=Math.round(cv.clientWidth*st.scala),h=Math.round(cv.clientHeight*st.scala);if(!w||!h)return;if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h}gl.viewport(0,0,w,h);gl.uniform1f(U.t,st.t);gl.uniform1f(U.asp,w/h);gl.uniform1f(U.apre,st.apre);gl.uniform1f(U.forza,st.forza);gl.uniform1f(U.scossa,st.scossa);gl.uniform1i(U.passi,st.passi);gl.drawArrays(gl.TRIANGLES,0,3)};
  return st};
})();
