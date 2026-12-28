// Nuée ardente: due filmati calcolati prima (il ciclo della nube chiusa e l'apertura, con la trasparenza nella meta' bassa) uniti in WebGL.
(()=>{
'use strict';
const V='attribute vec2 q;varying vec2 p;void main(){p=q*.5+.5;gl_Position=vec4(q,0.,1.);}';
const F=`precision highp float;varying vec2 p;uniform sampler2D A,B;uniform vec2 k;uniform float m,l;
void main(){vec2 u=(p-.5)*k+.5;u.y=1.-u.y;vec3 a=texture2D(A,u).rgb;vec2 c=vec2(u.x,u.y*.5);c.y=clamp(c.y,.0012,.4988);vec3 b=texture2D(B,c).rgb;float t=texture2D(B,c+vec2(0.,.5)).g;t=clamp((t-.03)*1.07,0.,1.);gl_FragColor=mix(vec4(a,1.),vec4(b*step(.002,t),t),m)*l;}`;
window.nube=function(cv,d){
  const gl=cv.getContext('webgl',{alpha:true,premultipliedAlpha:true,antialias:false});if(!gl)return null;
  const P=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,V],[gl.FRAGMENT_SHADER,F]]){const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS))throw gl.getShaderInfoLog(x);gl.attachShader(P,x)}gl.linkProgram(P);gl.useProgram(P);
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);const q=gl.getAttribLocation(P,'q');gl.enableVertexAttribArray(q);gl.vertexAttribPointer(q,2,gl.FLOAT,false,0,0);
  const U={};for(const n of['A','B','k','m','l'])U[n]=gl.getUniformLocation(P,n);gl.uniform1i(U.A,0);gl.uniform1i(U.B,1);
  const tex=i=>{const t=gl.createTexture();gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([9,8,7,255]));for(const[a,b]of[[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,a,b);return t};
  const T=[tex(0),tex(1)],film=(src,ciclo)=>{const v=document.createElement('video');v.muted=true;v.defaultMuted=true;v.playsInline=true;v.setAttribute('playsinline','');v.loop=ciclo;v.preload='auto';v.src=src;return v};
  const A=film(d.ciclo,true),B=film(d.apre,false);let m=0,stato='chiusa',luce=0;const carica=(i,v)=>{if(v.readyState<2)return;gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,T[i]);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,v)};
  const o={A,B,parti(){if(A.paused)A.play().catch(()=>{})},ferma(){A.pause();if(stato==='apre')return;B.pause()},
    apri(){if(stato!=='chiusa'||B.readyState<2)return;stato='apre';B.currentTime=0;B.play().catch(()=>{})},
    chiudi(){if(stato==='chiusa')return;stato='chiusa';A.play().catch(()=>{})},
    get quanto(){return stato==='chiusa'?0:Math.min(1,B.currentTime/((B.duration||4)-.05))},
    disegna(dt){const D=Math.min(d.dpr||1.25,window.devicePixelRatio||1),w=Math.round(cv.clientWidth*D),h=Math.round(cv.clientHeight*D);if(!w||!h)return;if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h}
      const vuole=stato==='chiusa'?0:1;m+=Math.sign(vuole-m)*Math.min(Math.abs(vuole-m),dt/(vuole?.45:.9));if(A.readyState>1)luce=Math.min(1,luce+dt*1.4);
      if(m<1)carica(0,A);if(m>0)carica(1,B);if(m>=1&&!A.paused)A.pause();
      const a=(w/h)/(16/9);gl.viewport(0,0,w,h);gl.uniform2f(U.k,a<1?a:1,a<1?1:1/a);gl.uniform1f(U.m,m*m*(3-2*m));gl.uniform1f(U.l,luce);gl.drawArrays(gl.TRIANGLES,0,3)}};
  return o};
})();
