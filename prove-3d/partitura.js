// La partitura nello spazio: il nastro del Reel del 23/12 (stesse note, stessi istanti) scorre in 3D; ogni nota si accende quando suona. WebGL 2, nessuna libreria.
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
  float viva=smoothstep(.10,-.06,s); vec3 avorio=vec3(.96,.93,.87); vec3 k=avorio*(c.g*.17+c.r*mix(.40,.80,viva)); o=vec4(k*f,0.);}`;
const VN=`#version 300 es
precision highp float; in vec2 q; in vec4 b; in vec3 n; out vec2 uv,w; out float d; out vec3 c; uniform float Q;${PATH}
void main(){ float M=52., dt=t<n.x?0.:1., a=smoothstep(n.x-.03,n.x+.03,Q)*(Q<n.y?1.:exp(-(Q-n.y)*4.2))*(.72+.28*exp(-(Q-n.x)*3.));
  vec2 p=b.xy+b.zw*.5+q*(b.zw*.5+M); float s=(p.x-X)/H, v=.5-p.y/H; uv=vec2(p.x/W,p.y/H); w=q; vec3 r=nastro(s,v); vec4 e=V*vec4(r,1.); e.z+=.004; d=-e.z; gl_Position=a<.004?vec4(9.,9.,9.,1.):P*e; c=mix(vec3(1.,.70,.26),vec3(.36,.72,1.),n.z)*a;}`;
const FN=`#version 300 es
precision highp float; in vec2 uv,w; in float d; in vec3 c; uniform sampler2D T; uniform float fuoco,A; out vec4 o;
void main(){ float b=clamp(abs(d-fuoco)*2.3-.25,-.6,4.); float n=texture(T,uv,b).r, h1=textureLod(T,uv,3.4).r, h2=textureLod(T,uv,4.8).r; float r=dot(w,w), f=smoothstep(1.,.05,r); vec3 k=c*(n*1.05*smoothstep(1.,.35,r)+(h1*1.5+h2*1.7)*f+.10*f*f)+vec3(1.)*n*dot(c,vec3(.33))*.55*smoothstep(1.,.3,r); o=vec4(k*A,0.);}`;
const VS=`#version 300 es
precision highp float; in vec4 b; in vec3 n; in vec4 r; out vec4 c; uniform float Q,dpr,fuoco,Hc;${PATH}
void main(){ float u=Q-n.x-r.w*.12, vita=1.1+1.5*r.y; if(u<0.||u>vita){gl_Position=vec4(9.,9.,9.,1.);gl_PointSize=1.;c=vec4(0.);return;}
  float v=.5-(b.y+b.w*.5)/H; vec3 p=nastro((b.x+b.z*.5-X)/H*step(0.,-1.)+0.,v); float f=(1.-exp(-1.7*u))/1.7; vec3 g=vec3(r.x-.62,.55+r.y*1.05,(r.z-.35)*1.25);
  p+=g*f*(.40+.55*r.w)+vec3(sin(u*3.1+r.x*9.)*.030,0.,cos(u*2.6+r.z*9.)*.030)*u; vec4 e=V*vec4(p,1.); float d=abs(-e.z-fuoco), sf=1.+d*7.; float px=(1.1+1.3*r.y)*dpr*Hc/620.;
  gl_Position=P*e; gl_PointSize=clamp(px*sf*2.6/max(.5,-e.z),1.,40.*dpr); float a=smoothstep(0.,.05,u)*pow(1.-u/vita,1.6)/(sf*sf)*(1.4+sf*.8); c=vec4(mix(vec3(1.,.74,.34),vec3(.50,.80,1.),n.z)*a,1.);}`;
const FS=`#version 300 es
precision mediump float; in vec4 c; uniform float A; out vec4 o; void main(){vec2 q=gl_PointCoord*2.-1.;float d=dot(q,q);if(d>1.)discard;o=vec4(c.rgb*smoothstep(1.,.3,d)*A,0.);}`;
window.partitura=function(cv,N,img){
  const gl=cv.getContext('webgl2',{alpha:false,antialias:true,powerPreference:'high-performance'}); if(!gl)return null;
  const prog=(v,f)=>{const p=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS))throw gl.getShaderInfoLog(x);gl.attachShader(p,x)}gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw gl.getProgramInfoLog(p);const c={p};for(const k of['t','X','W','H','V','P','T','fuoco','A','Q','dpr','Hc'])c[k]=gl.getUniformLocation(p,k);return c};
  const R=prog(VR,FR),L=prog(VN,FN),K=prog(VS,FS);
  const vao=(p,dati)=>{const v=gl.createVertexArray();gl.bindVertexArray(v);for(const[nome,arr,s,div,st,of]of dati){const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,arr,gl.STATIC_DRAW);const l=gl.getAttribLocation(p.p,nome);if(l<0)continue;gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,s,gl.FLOAT,false,(st||0)*4,(of||0)*4);if(div)gl.vertexAttribDivisor(l,div)}return v};
  const G=[],nx=260,ny=6;for(let j=0;j<ny;j++)for(let i=0;i<=nx;i++){if(i===0&&j)G.push(0,j/ny-.5);G.push(i/nx,j/ny-.5,i/nx,(j+1)/ny-.5);if(i===nx&&j<ny-1)G.push(1,(j+1)/ny-.5)}
  const nR=G.length/2,vR=vao(R,[['q',new Float32Array(G),2]]);
  const nt=N.note,nN=nt.length,bb=new Float32Array(nt.flatMap(n=>[n[2],n[3],n[4],n[5]])),nn=new Float32Array(nt.flatMap(n=>[n[0],n[1],n[6]]));
  const vL=vao(L,[['q',new Float32Array([-1,-1,1,-1,-1,1,1,1]),2],['b',bb,4,1],['n',nn,3,1]]);
  const M=22;let se=5;const cs=()=>{se=(se*1664525+1013904223)>>>0;return se/4294967296};const B2=[],N2=[],R2=[];for(const n of nt)for(let i=0;i<M;i++){B2.push(n[2],n[3],n[4],n[5]);N2.push(n[0],n[1],n[6]);R2.push(cs(),cs(),cs(),cs())}
  const vK=vao(K,[['b',new Float32Array(B2),4],['n',new Float32Array(N2),3],['r',new Float32Array(R2),4]]),nK=B2.length/4;
  const mx=gl.getParameter(gl.MAX_TEXTURE_SIZE);if(img.width>mx){const c=document.createElement('canvas');c.width=mx;c.height=Math.round(img.height*mx/img.width);c.getContext('2d').drawImage(img,0,0,c.width,c.height);img=c}
  const T=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,T);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
  const an=gl.getExtension('EXT_texture_filter_anisotropic');if(an)gl.texParameterf(gl.TEXTURE_2D,an.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(8,gl.getParameter(an.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
  gl.disable(gl.DEPTH_TEST);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.clearColor(.0353,.0314,.0275,1);
  const xs=q=>{const i=Math.max(0,Math.min(N.x.length-1.001,(q-N.t[0])/N.t[1])),k=i|0;return N.x[k]+(N.x[k+1]-N.x[k])*(i-k)};
  const st={gx:0,gy:0,t:0};
  st.disegna=q=>{ // q: istante della musica in secondi
    const dpr=Math.min(2,window.devicePixelRatio||1),w=Math.round(cv.clientWidth*dpr),h=Math.round(cv.clientHeight*dpr);if(!w||!h)return;if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h}
    gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT);const asp=w/h,f=1/Math.tan(.36),n=.05,F=30,D=asp<1?2.95:1.98,A=Math.min(1,q/.7)*Math.min(1,Math.max(0,(N.dur-q)/.8));
    const Pm=[f/asp,0,0,0,0,f,0,0,0,0,(F+n)/(n-F),-1,0,0,2*F*n/(n-F),0];
    const ay=-.10+.16*st.gx+.035*Math.sin(st.t*.21),ax=.06+.10*st.gy+.02*Math.sin(st.t*.17),cy=Math.cos(ay),sy=Math.sin(ay),cx=Math.cos(ax),sx=Math.sin(ax),ox=asp<1?.06:.48,oy=asp<1?-.24:-.05;
    // ruota intorno alla nota che suona, poi sposta
    const Vm=[cy,sx*sy,-cx*sy,0,0,cx,sx,0,sy,-sx*cy,cx*cy,0,-ox,-oy,-D,1];
    for(const p of[R,L,K]){gl.useProgram(p.p);gl.uniformMatrix4fv(p.P,false,Pm);gl.uniformMatrix4fv(p.V,false,Vm);gl.uniform1f(p.t,st.t);gl.uniform1f(p.X,xs(q));gl.uniform1f(p.W,N.w);gl.uniform1f(p.H,N.h);if(p.fuoco)gl.uniform1f(p.fuoco,D);gl.uniform1f(p.A,A);if(p.Q)gl.uniform1f(p.Q,q);if(p.dpr)gl.uniform1f(p.dpr,dpr);if(p.Hc)gl.uniform1f(p.Hc,cv.clientHeight)}
    gl.useProgram(R.p);gl.bindVertexArray(vR);gl.drawArrays(gl.TRIANGLE_STRIP,0,nR);
    gl.useProgram(L.p);gl.bindVertexArray(vL);gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,nN);
    gl.useProgram(K.p);gl.bindVertexArray(vK);gl.drawArrays(gl.POINTS,0,nK)};
  return st};
})();
