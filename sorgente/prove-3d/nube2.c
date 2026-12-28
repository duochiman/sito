// Nuée ardente: simulazione di fumo caldo (griglia MAC, proiezione, vorticita') con trasporto ad alta risoluzione e resa volumetrica.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <omp.h>
typedef float f; typedef unsigned char u8;
#define MINI(a,b) ((a)<(b)?(a):(b))
#define MAXI(a,b) ((a)>(b)?(a):(b))
static inline f clampf(f x,f a,f b){return x<a?a:x>b?b:x;}
static inline f liscio(f a,f b,f x){f t=clampf((x-a)/(b-a),0,1);return t*t*(3-2*t);}
static int NX=192,NY=112,NZ=80,K=2; // bassa risoluzione e fattore dell'alta
static int HX,HY,HZ; static f h; // lato della cella bassa (altezza del dominio = 1)
static f *mal(size_t n){f*p=(f*)calloc(n,sizeof(f));if(!p){fprintf(stderr,"memoria\n");exit(1);}return p;}
// interpolazione trilineare con bordi bloccati; coordinate in indici di cella
static inline f tri(const f*a,int nx,int ny,int nz,f x,f y,f z){
  x=clampf(x,0,nx-1.001f);y=clampf(y,0,ny-1.001f);z=clampf(z,0,nz-1.001f);int i=(int)x,j=(int)y,k=(int)z;f u=x-i,v=y-j,w=z-k;
  const f*p=a+((size_t)k*ny+j)*nx+i;const f*q=p+(size_t)nx*ny;
  f a0=p[0]+u*(p[1]-p[0]),a1=p[nx]+u*(p[nx+1]-p[nx]),b0=q[0]+u*(q[1]-q[0]),b1=q[nx]+u*(q[nx+1]-q[nx]);a0+=v*(a1-a0);b0+=v*(b1-b0);return a0+w*(b0-a0);}
static inline void estremi(const f*a,int nx,int ny,int nz,f x,f y,f z,f*lo,f*hi){
  x=clampf(x,0,nx-1.001f);y=clampf(y,0,ny-1.001f);z=clampf(z,0,nz-1.001f);int i=(int)x,j=(int)y,k=(int)z;const f*p=a+((size_t)k*ny+j)*nx+i;const f*q=p+(size_t)nx*ny;
  f m=p[0],M=p[0];const f v[7]={p[1],p[nx],p[nx+1],q[0],q[1],q[nx],q[nx+1]};for(int s=0;s<7;s++){if(v[s]<m)m=v[s];if(v[s]>M)M=v[s];}*lo=m;*hi=M;}
// rumore: gradiente 3D ripetibile e derivato a ricciolo
#define R3 96
static f *G3,*C3; // scalare a piu' ottave e vettore a divergenza nulla
static unsigned hs(unsigned x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static f grad(int i,int j,int k,int per,unsigned s,f x,f y,f z){i=((i%per)+per)%per;j=((j%per)+per)%per;k=((k%per)+per)%per;unsigned q=hs(i+per*(j+per*(k))+s*7919u);
  f a=(q&1023)/1023.f*6.2831853f,c=((q>>10)&1023)/511.5f-1,r=sqrtf(MAXI(0,1-c*c));return x*r*cosf(a)+y*r*sinf(a)+z*c;}
static f perlin(f x,f y,f z,int per,unsigned s){int i=floorf(x),j=floorf(y),k=floorf(z);f u=x-i,v=y-j,w=z-k;f U=u*u*u*(u*(u*6-15)+10),V=v*v*v*(v*(v*6-15)+10),W=w*w*w*(w*(w*6-15)+10);
  #define GR(a,b,c) grad(i+a,j+b,k+c,per,s,u-a,v-b,w-c)
  f a0=GR(0,0,0)+U*(GR(1,0,0)-GR(0,0,0)),a1=GR(0,1,0)+U*(GR(1,1,0)-GR(0,1,0)),b0=GR(0,0,1)+U*(GR(1,0,1)-GR(0,0,1)),b1=GR(0,1,1)+U*(GR(1,1,1)-GR(0,1,1));a0+=V*(a1-a0);b0+=V*(b1-b0);return a0+W*(b0-a0);}
static f worley(f x,f y,f z,int per,unsigned s){int i=floorf(x),j=floorf(y),k=floorf(z);f m=9;for(int c=-1;c<2;c++)for(int b=-1;b<2;b++)for(int a=-1;a<2;a++){int I=((i+a)%per+per)%per,J=((j+b)%per+per)%per,Kk=((k+c)%per+per)%per;unsigned q=hs(I+per*(J+per*Kk)+s*104729u);
  f dx=i+a+(q&1023)/1023.f-x,dy=j+b+((q>>10)&1023)/1023.f-y,dz=k+c+((q>>20)&1023)/1023.f-z,d=dx*dx+dy*dy+dz*dz;if(d<m)m=d;}return sqrtf(m);}
static inline f per3(const f*a,f x,f y,f z){ // texture ripetuta, coordinate in giri
  x-=floorf(x);y-=floorf(y);z-=floorf(z);x*=R3;y*=R3;z*=R3;int i=(int)x,j=(int)y,k=(int)z;f u=x-i,v=y-j,w=z-k;i%=R3;j%=R3;k%=R3;int i1=(i+1)%R3,j1=(j+1)%R3,k1=(k+1)%R3;
  #define A3(a_,b_,c_) a[((size_t)(c_)*R3+(b_))*R3+(a_)]
  f a0=A3(i,j,k)+u*(A3(i1,j,k)-A3(i,j,k)),a1=A3(i,j1,k)+u*(A3(i1,j1,k)-A3(i,j1,k)),b0=A3(i,j,k1)+u*(A3(i1,j,k1)-A3(i,j,k1)),b1=A3(i,j1,k1)+u*(A3(i1,j1,k1)-A3(i,j1,k1));a0+=v*(a1-a0);b0+=v*(b1-b0);return a0+w*(b0-a0);}
static void rumori(){size_t n=(size_t)R3*R3*R3;G3=mal(n);C3=mal(3*n);f*P=mal(3*n);
  #pragma omp parallel for collapse(2)
  for(int k=0;k<R3;k++)for(int j=0;j<R3;j++)for(int i=0;i<R3;i++){size_t o=((size_t)k*R3+j)*R3+i;f x=(f)i/R3,y=(f)j/R3,z=(f)k/R3;
    // «cavolfiore»: cellule rovesciate a tre scale, piu' un po' di gradiente
    f d1=worley(x*6,y*6,z*6,6,3),d2=worley(x*13,y*13,z*13,13,5),d3=worley(x*27,y*27,z*27,27,9);
    #define CUP(d) sqrtf(MAXI(0.f,1.f-(d)*(d)*1.12f))
    G3[o]=clampf(.55f*CUP(d1)+.29f*CUP(d2)+.16f*CUP(d3)+.05f*perlin(x*8,y*8,z*8,8,4),0,1);
    for(int c=0;c<3;c++)P[c*n+o]=perlin(x*6,y*6,z*6,6,31+c)+.55f*perlin(x*12,y*12,z*12,12,41+c)+.28f*perlin(x*24,y*24,z*24,24,51+c);}
  #define PP(c,i,j,k) P[(size_t)(c)*n+((size_t)(((k)+R3)%R3)*R3+(((j)+R3)%R3))*R3+(((i)+R3)%R3)]
  double e=0;
  #pragma omp parallel for collapse(2) reduction(+:e)
  for(int k=0;k<R3;k++)for(int j=0;j<R3;j++)for(int i=0;i<R3;i++){size_t o=((size_t)k*R3+j)*R3+i;
    f a=PP(2,i,j+1,k)-PP(2,i,j-1,k)-PP(1,i,j,k+1)+PP(1,i,j,k-1),b=PP(0,i,j,k+1)-PP(0,i,j,k-1)-PP(2,i+1,j,k)+PP(2,i-1,j,k),c=PP(1,i+1,j,k)-PP(1,i-1,j,k)-PP(0,i,j+1,k)+PP(0,i,j-1,k);C3[o]=a;C3[n+o]=b;C3[2*n+o]=c;e+=a*a+b*b+c*c;}
  f s=1/sqrtf(e/n);for(size_t i=0;i<3*n;i++)C3[i]*=s;free(P);}
// ---- campi ----
static f *U,*V,*W,*U1,*V1,*W1,*U2,*V2,*W2,*Pp,*Dv,*Tl,*Dl; // bassa
static f *D,*T,*D1,*T1,*TMP; // alta
static f *CA[3],*CB[3],*CT; // coordinate trasportate per il dettaglio
static f dt=1/24.f,tempo=0;
#define IU(i,j,k) (((size_t)(k)*NY+(j))*(NX+1)+(i))
#define IV(i,j,k) (((size_t)(k)*(NY+1)+(j))*NX+(i))
#define IW(i,j,k) (((size_t)(k)*NY+(j))*NX+(i))
#define IC(i,j,k) (((size_t)(k)*NY+(j))*NX+(i))
static inline void vel(const f*u,const f*v,const f*w,f x,f y,f z,f*a,f*b,f*c){ // x,y,z in celle basse, centro cella = +.5
  *a=tri(u,NX+1,NY,NZ,x,y-.5f,z-.5f);*b=tri(v,NX,NY+1,NZ,x-.5f,y,z-.5f);*c=tri(w,NX,NY,NZ+1,x-.5f,y-.5f,z);}
static void avv(const f*src,f*dst,f*aux,int nx,int ny,int nz,f ox,f oy,f oz){ // MacCormack con limitatore
  f s=dt/h;
  #pragma omp parallel for schedule(static)
  for(int k=0;k<nz;k++)for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){f x=i+ox,y=j+oy,z=k+oz,a,b,c;vel(U,V,W,x,y,z,&a,&b,&c);f a2,b2,c2;vel(U,V,W,x-.5f*s*a,y-.5f*s*b,z-.5f*s*c,&a2,&b2,&c2);aux[((size_t)k*ny+j)*nx+i]=tri(src,nx,ny,nz,x-s*a2-ox,y-s*b2-oy,z-s*c2-oz);}
  #pragma omp parallel for schedule(static)
  for(int k=0;k<nz;k++)for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){size_t o=((size_t)k*ny+j)*nx+i;f x=i+ox,y=j+oy,z=k+oz,a,b,c;vel(U,V,W,x,y,z,&a,&b,&c);f a2,b2,c2;vel(U,V,W,x-.5f*s*a,y-.5f*s*b,z-.5f*s*c,&a2,&b2,&c2);
    vel(U,V,W,x+.5f*s*a,y+.5f*s*b,z+.5f*s*c,&a,&b,&c);f r=tri(aux,nx,ny,nz,x+s*a-ox,y+s*b-oy,z+s*c-oz),v=aux[o]+.5f*(src[o]-r),lo,hi;estremi(src,nx,ny,nz,x-s*a2-ox,y-s*b2-oy,z-s*c2-oz,&lo,&hi);dst[o]=clampf(v,lo,hi);}
}
static void alta(f*A,f*B,f cala,f amb,f turb){ // trasporto ad alta risoluzione con turbolenza aggiunta
  f s=dt/h,ik=1.f/K;size_t n3=(size_t)R3*R3*R3;f fr=5.5f,tt=tempo*.05f;
  #pragma omp parallel for schedule(static)
  for(int k=0;k<HZ;k++)for(int j=0;j<HY;j++)for(int i=0;i<HX;i++){size_t o=((size_t)k*HY+j)*HX+i;f x=(i+.5f)*ik,y=(j+.5f)*ik,z=(k+.5f)*ik,a,b,c;vel(U,V,W,x,y,z,&a,&b,&c);vel(U,V,W,x-.5f*s*a,y-.5f*s*b,z-.5f*s*c,&a,&b,&c);
    if(turb>0){f e=turb*sqrtf(a*a+b*b+c*c)*clampf(A[o]*(1.6f-A[o])*2.f,0,1);if(e>1e-4f){f X=x*h*fr,Y=y*h*fr-tt,Z=z*h*fr;a+=e*per3(C3,X,Y,Z);b+=e*per3(C3+n3,X,Y,Z);c+=e*per3(C3+2*n3,X,Y,Z);}}
    f X=(x-s*a)*K-.5f,Y=(y-s*b)*K-.5f,Z=(z-s*c)*K-.5f;B[o]=tri(A,HX,HY,HZ,X,Y,Z);}
  // correzione d'errore (MacCormack) senza turbolenza: tiene netti i bordi
  if(cala<1||amb>0){
    #pragma omp parallel for schedule(static)
    for(size_t o=0;o<(size_t)HX*HY*HZ;o++)B[o]=B[o]*cala;}
}
static void nitido(f*A,f*B,f q){ // riporta il contrasto perso con l'interpolazione (maschera di contrasto 3D, limitata ai vicini)
  size_t dx=1,dy=HX,dz=(size_t)HX*HY;
  #pragma omp parallel for schedule(static)
  for(int k=0;k<HZ;k++)for(int j=0;j<HY;j++)for(int i=0;i<HX;i++){size_t o=((size_t)k*HY+j)*HX+i;if(!i||!j||!k||i==HX-1||j==HY-1||k==HZ-1){B[o]=A[o];continue;}
    f a=A[o],v[6]={A[o-dx],A[o+dx],A[o-dy],A[o+dy],A[o-dz],A[o+dz]},m=a,M=a,S=0;for(int q_=0;q_<6;q_++){S+=v[q_];if(v[q_]<m)m=v[q_];if(v[q_]>M)M=v[q_];}B[o]=clampf(a+q*(a-S/6),m,M);}
}
static f SPZ=.02f,SPINTA=.022f,FORZA=.045f,ATTR=.85f,ZF=.40f,RIT=1.3f,SALE=1.25f;
static f parete(f x,f y,f z){f q=per3(G3,x*.42f+tempo*.006f*SALE,y*.42f-tempo*.024f*SALE,z*.2f-tempo*.020f*SALE)*.7f+per3(G3,x*1.1f,y*1.1f-tempo*.060f*SALE,z*.6f-tempo*.045f*SALE)*.3f;f s=ZF+.34f*(q-.62f);return 1.1f*liscio(s+.02f,s-.02f,z);}
static f caldo(f x,f y,f z){return liscio(.42f,.74f,per3(G3,x*.31f+.01f*tempo,y*.31f-.02f*tempo,z*.31f+.4f))*(1.15f-.55f*y);}
static f LUM=1.f;
static inline f raggio(f x,f y,f z){x-=NX*h*.5f;y-=.50f;f r=sqrtf(x*x/2.6f+y*y);f a=per3(G3,x*.75f+.13f,y*.75f+.37f,.21f+z*.12f+tempo*.010f),b=per3(G3,x*2.1f+.6f,y*2.1f-tempo*.03f,.7f+z*.5f);return r*(1.f+1.05f*(a-.60f)+.55f*(b-.60f));}
static f apri=0; // forza dell'apertura
static void passo(int f0){
  size_t n=(size_t)NX*NY*NZ;
  // medie in bassa di densita' e temperatura
  #pragma omp parallel for schedule(static)
  for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){f a=0,b=0;for(int c=0;c<K;c++)for(int q=0;q<K;q++){size_t o=((size_t)(k*K+c)*HY+j*K+q)*HX+i*K;for(int p=0;p<K;p++){a+=D[o+p];b+=T[o+p];}}f w=1.f/(K*K*K);Dl[IC(i,j,k)]=a*w;Tl[IC(i,j,k)]=b*w;}
  // trasporto della velocita'
  avv(U,U1,U2,NX+1,NY,NZ,0,.5f,.5f);avv(V,V1,V2,NX,NY+1,NZ,.5f,0,.5f);avv(W,W1,W2,NX,NY,NZ+1,.5f,.5f,0);
  {f*t;t=U;U=U1;U1=t;t=V;V=V1;V1=t;t=W;W=W1;W1=t;}
  // spinta: il gas caldo sale, la cenere pesa
  f cx=NX*.5f,cy=NY*.50f,asp=(f)NX/NY;
  #pragma omp parallel for schedule(static)
  for(int k=0;k<NZ;k++)for(int j=1;j<NY;j++)for(int i=0;i<NX;i++){f a=.5f*(Tl[IC(i,j,k)]+Tl[IC(i,j-1,k)]),b=.5f*(Dl[IC(i,j,k)]+Dl[IC(i,j-1,k)]);V[IV(i,j,k)]+=dt*(SPINTA*a-.06f*b);}
  {f fr=.62f,tt=tempo*.035f;size_t n3=(size_t)R3*R3*R3;f at=expf(-dt*ATTR);
  #pragma omp parallel for schedule(static)
  for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){f x=(i+.5f)*h,y=(j+.5f)*h,z=(k+.5f)*h,g=dt*FORZA*clampf(Dl[IC(i,j,k)]*1.5f,0.15f,1);
    U[IU(i,j,k)]=U[IU(i,j,k)]*at+g*per3(C3,x*fr,y*fr-tt,z*fr+tt);if(j)V[IV(i,j,k)]=V[IV(i,j,k)]*at+g*per3(C3+n3,x*fr,y*fr-tt,z*fr+tt);if(k)W[IW(i,j,k)]=W[IW(i,j,k)]*at+g*per3(C3+2*n3,x*fr,y*fr-tt,z*fr+tt);}}
  // vorticita' trattenuta
  static f*ox=0,*oy,*oz,*om;if(!ox){ox=mal(n);oy=mal(n);oz=mal(n);om=mal(n);}
  #define UC(i,j,k) (.5f*(U[IU(i,j,k)]+U[IU(i+1,j,k)]))
  #define VC(i,j,k) (.5f*(V[IV(i,j,k)]+V[IV(i,j+1,k)]))
  #define WC(i,j,k) (.5f*(W[IW(i,j,k)]+W[IW(i,j,k+1)]))
  #pragma omp parallel for schedule(static)
  for(int k=1;k<NZ-1;k++)for(int j=1;j<NY-1;j++)for(int i=1;i<NX-1;i++){size_t o=IC(i,j,k);f q=.5f/h;ox[o]=q*(WC(i,j+1,k)-WC(i,j-1,k)-VC(i,j,k+1)+VC(i,j,k-1));oy[o]=q*(UC(i,j,k+1)-UC(i,j,k-1)-WC(i+1,j,k)+WC(i-1,j,k));oz[o]=q*(VC(i+1,j,k)-VC(i-1,j,k)-UC(i,j+1,k)+UC(i,j-1,k));om[o]=sqrtf(ox[o]*ox[o]+oy[o]*oy[o]+oz[o]*oz[o]);}
  f eps=.30f*h;
  #pragma omp parallel for schedule(static)
  for(int k=2;k<NZ-2;k++)for(int j=2;j<NY-2;j++)for(int i=2;i<NX-2;i++){size_t o=IC(i,j,k);f gx=om[o+1]-om[o-1],gy=om[o+NX]-om[o-NX],gz=om[o+(size_t)NX*NY]-om[o-(size_t)NX*NY],l=1/(sqrtf(gx*gx+gy*gy+gz*gz)+1e-4f);gx*=l;gy*=l;gz*=l;f q=.5f*dt*eps*clampf(Dl[o]*3,0,1);
    f fx=q*(gy*oz[o]-gz*oy[o]),fy=q*(gz*ox[o]-gx*oz[o]),fz=q*(gx*oy[o]-gy*ox[o]);
    U[IU(i,j,k)]+=fx;V[IV(i,j,k)]+=fy;W[IW(i,j,k)]+=fz;} // scritto su facce proprie: nessun conflitto fra processi vicini
  // divergenza imposta: al centro l'aria spinge via la nube quando si apre
  #pragma omp parallel for schedule(static)
  for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){size_t o=IC(i,j,k);f src=0;if(apri>0){f r=raggio((i+.5f)*h,(j+.5f)*h,(k+.5f)*h);src=apri*expf(-r*r/(.13f*.13f));}Dv[o]=(U[IU(i+1,j,k)]-U[IU(i,j,k)]+V[IV(i,j+1,k)]-V[IV(i,j,k)]+W[IW(i,j,k+1)]-W[IW(i,j,k)])/h-src;}
  // pressione: Gauss-Seidel rosso-nero sovrarilassato; suolo e fondo chiusi, resto aperto
  f w=1.90f;for(int it=0;it<70;it++)for(int c=0;c<2;c++){
    #pragma omp parallel for schedule(static)
    for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=(j+k+c)&1;i<NX;i+=2){size_t o=IC(i,j,k);f s=0;int m=6;if(i)s+=Pp[o-1];if(i<NX-1)s+=Pp[o+1];if(j)s+=Pp[o-NX];else m--;if(j<NY-1)s+=Pp[o+NX];if(k)s+=Pp[o-(size_t)NX*NY];else m--;if(k<NZ-1)s+=Pp[o+(size_t)NX*NY];f p=(s-h*h*Dv[o]/dt)/m;Pp[o]+=w*(p-Pp[o]);}}
  #pragma omp parallel for schedule(static)
  for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<=NX;i++){f a=i<NX?Pp[IC(i,j,k)]:0,b=i?Pp[IC(i-1,j,k)]:0;U[IU(i,j,k)]-=dt*(a-b)/h;}
  #pragma omp parallel for schedule(static)
  for(int k=0;k<NZ;k++)for(int j=0;j<=NY;j++)for(int i=0;i<NX;i++){if(!j){V[IV(i,j,k)]=0;continue;}f a=j<NY?Pp[IC(i,j,k)]:0,b=Pp[IC(i,j-1,k)];V[IV(i,j,k)]-=dt*(a-b)/h;}
  #pragma omp parallel for schedule(static)
  for(int k=0;k<=NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){if(!k){W[IW(i,j,k)]=0;continue;}f a=k<NZ?Pp[IC(i,j,k)]:0,b=Pp[IC(i,j,k-1)];W[IW(i,j,k)]-=dt*(a-b)/h;}
  // alta risoluzione
  alta(D,TMP,1.f,0,.22f);if(apri>0)nitido(TMP,D,.16f);else{f*t=D;D=TMP;TMP=t;}alta(T,TMP,.9965f,0,.22f);{f*t=T;T=TMP;TMP=t;}
  // coordinate trasportate
  for(int c=0;c<3;c++){avv(CA[c],CT,U2,NX,NY,NZ,.5f,.5f,.5f);f*t=CA[c];CA[c]=CT;CT=t;avv(CB[c],CT,U2,NX,NY,NZ,.5f,.5f,.5f);t=CB[c];CB[c]=CT;CT=t;}
  tempo+=dt;
}
#define PERC 26
static int fase=0;
static void coordinate(int quale){f**C=quale?CB:CA;
  #pragma omp parallel for
  for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){size_t o=IC(i,j,k);C[0][o]=(i+.5f)*h+quale*.37f;C[1][o]=(j+.5f)*h+quale*.61f;C[2][o]=(k+.5f)*h+quale*.13f;}}
static f CALDOAP=0; static f APX=0; // raggio gia' aperto: li' la parete non si riforma
static void sorgente(f forza){ // la nube ribolle ma resta al suo posto: torna piano verso una parete che cambia lentamente forma
  f ik=1.f/K,cx=NX*h*.5f,cy=.50f;
  #pragma omp parallel for schedule(static)
  for(int k=0;k<HZ;k++)for(int j=0;j<HY;j++)for(int i=0;i<HX;i++){size_t o=((size_t)k*HY+j)*HX+i;f x=(i+.5f)*ik*h,y=(j+.5f)*ik*h,z=(k+.5f)*ik*h;
    f g=forza;if(APX>0){f r=raggio(x,y,z);g=liscio(APX*1.0f,APX*1.5f,r);D[o]*=1-MINI(1,dt*11.f*liscio(APX*1.02f,APX*.72f,r));f o1=liscio(APX*.75f,APX*1.05f,r)*liscio(APX*1.9f+.10f,APX*1.25f,r)*CALDOAP;if(o1>T[o])T[o]+=(o1*MINI(1,D[o])-T[o])*MINI(1,dt*7.f);}
    f p=parete(x,y,z),a=1-expf(-dt*g*(RIT+4.f*liscio(ZF*.55f,ZF*.15f,z)));D[o]+=(p-D[o])*a;T[o]+=(p*caldo(x,y,z)-T[o])*a;
    f v=liscio(ZF*1.45f,NZ*h*.97f,z);if(v>0)D[o]*=1-dt*3.2f*v;}
  #pragma omp parallel for schedule(static)
  for(int k=1;k<(int)(ZF*.9f/h);k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){f x=(i+.5f)*h,y=(j+.5f)*h;f q=per3(G3,x*.45f,y*.45f-tempo*.03f,.3f+tempo*.025f);W[IW(i,j,k)]+=forza*dt*SPZ*(q-.60f);}
}
static void inizio(){
  f ik=1.f/K;
  #pragma omp parallel for schedule(static)
  for(int k=0;k<HZ;k++)for(int j=0;j<HY;j++)for(int i=0;i<HX;i++){size_t o=((size_t)k*HY+j)*HX+i;f x=(i+.5f)*ik*h,y=(j+.5f)*ik*h,z=(k+.5f)*ik*h;D[o]=parete(x,y,z);T[o]=D[o]*caldo(x,y,z);}
}
// ---- luce e immagine ----
static int LX,LY,LZ,QX,QY,QZ,KQ=3;static f *Ld,*Lb,*Le,*S1,*S2,*S3,*S4,*Gl,*Gg,*Q;
static f CEN=1.f,SIG=50.f,EM=12.f,EMF=.8f,AMB=.09f,KEY=1.25f,RIM=.6f,RIL=1.15f,PB=.62f,PD=.30f,SOG=.30f,LAR=.10f,FD=.85f;
static void sfuma(f*a,int nx,int ny,int nz,int r){ // media mobile lungo i tre assi
  size_t N=(size_t)nx*ny*nz;for(int asse=0;asse<3;asse++){size_t st=asse==0?1:asse==1?nx:(size_t)nx*ny;int n=asse==0?nx:asse==1?ny:nz;
    #pragma omp parallel
    {f*q=(f*)malloc(sizeof(f)*n);
    #pragma omp for schedule(static)
    for(long l=0;l<(long)(N/n);l++){size_t o;if(asse==0)o=(size_t)l*nx;else if(asse==1)o=(size_t)(l/nx)*nx*ny+l%nx;else o=l;f s=0;for(int i=-r;i<=r;i++)s+=a[o+st*(size_t)clampf(i,0,n-1)];for(int i=0;i<n;i++){q[i]=s/(2*r+1);s+=a[o+st*(size_t)MINI(n-1,i+r+1)]-a[o+st*(size_t)MAXI(0,i-r)];}for(int i=0;i<n;i++)a[o+st*i]=q[i];}
    free(q);}}}
static void ombra(f*S,f lx,f ly,f lz,f sg){ // profondita' ottica verso una luce lontana, a fette lungo l'asse dominante
  f hl=1.f/LY;int su=fabsf(ly)>=fabsf(lz);int n=su?LY:LZ,nb=su?LZ:LY;f p=1/(su?fabsf(ly):fabsf(lz)),ax=lx*p,ab=(su?lz:ly)*p,ds=hl*p*sg*.5f;int verso=(su?ly:lz)>0;
  #define OS(b_,a_,c_) (su?((size_t)(b_)*LY+(c_))*LX+(a_):((size_t)(c_)*LY+(b_))*LX+(a_))
  for(int s=0;s<n;s++){int c=verso?n-1-s:s,cp=verso?c+1:c-1;
    #pragma omp parallel for schedule(static)
    for(int b=0;b<nb;b++)for(int i=0;i<LX;i++){size_t o=OS(b,i,c);f d=Ld[o]*ds;if(s){f X=clampf(i+ax,0,LX-1),Y=b+ab,v=0;if(Y>=0&&Y<=nb-1){int a=(int)X,e=(int)Y;f u=X-a,w=Y-e;int a1=MINI(a+1,LX-1),e1=MINI(e+1,nb-1);size_t p0=OS(e,a,cp),p1=OS(e,a1,cp),p2=OS(e1,a,cp),p3=OS(e1,a1,cp);
        v=((S[p0]+Ld[p0]*ds)*(1-u)+(S[p1]+Ld[p1]*ds)*u)*(1-w)+((S[p2]+Ld[p2]*ds)*(1-u)+(S[p3]+Ld[p3]*ds)*u)*w;}d+=v;}S[o]=d;}}}
static f LUCE1[3]={-.80f,.50f,.33f},LUCE2[3]={.86f,.42f,-.29f},LUCE3[3]={.25f,.93f,.27f},LUCE4[3]={.10f,.20f,.975f};
static f pesoA(){f u=(fase%PERC)/(f)PERC;return 1-fabsf(2*u-1);}
static inline f cop(f X,f Y,f Z){ // cupolette su cupolette: grandi, medie, piccole
  X*=FD;Y=(Y-.040f*tempo*SALE)*FD;Z=(Z-.075f*tempo*SALE)*FD;f a=per3(G3,X*.95f,Y*.95f,Z*.95f);f b=per3(G3,X*2.3f+a*.05f,Y*2.3f,Z*2.3f);f c=per3(G3,X*5.6f,Y*5.6f+b*.05f,Z*5.6f);return a*.50f+b*.32f+c*.18f;}
static void prepara(){
  int q=HX/NX; (void)q;f*B=Tl; // Dl e Tl: medie in bassa gia' calcolate dal passo; qui si rifanno sullo stato attuale
  #pragma omp parallel for schedule(static)
  for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){f a=0,b=0;for(int c=0;c<K;c++)for(int r=0;r<K;r++){size_t o=((size_t)(k*K+c)*HY+j*K+r)*HX+i*K;for(int p=0;p<K;p++){a+=D[o+p];b+=T[o+p];}}f w=1.f/(K*K*K);Dl[IC(i,j,k)]=a*w;B[IC(i,j,k)]=b*w;}
  memcpy(Lb,Dl,sizeof(f)*(size_t)NX*NY*NZ);sfuma(Lb,NX,NY,NZ,2);sfuma(Lb,NX,NY,NZ,2);
  f pA=pesoA(),ik=1.f/KQ,rap=(f)K/KQ;
  #pragma omp parallel for schedule(dynamic,2)
  for(int k=0;k<QZ;k++)for(int j=0;j<QY;j++)for(int i=0;i<QX;i++){size_t o=((size_t)k*QY+j)*QX+i;f x=(i+.5f)*ik-.5f,y=(j+.5f)*ik-.5f,z=(k+.5f)*ik-.5f;f b=tri(Lb,NX,NY,NZ,x,y,z);if(b<.015f){Q[o]=0;continue;}if(b>1.02f){Q[o]=1;continue;}
    f d=tri(D,HX,HY,HZ,(i+.5f)*rap-.5f,(j+.5f)*rap-.5f,(k+.5f)*rap-.5f);f n=0;
    if(pA>.001f)n+=pA*cop(tri(CA[0],NX,NY,NZ,x,y,z),tri(CA[1],NX,NY,NZ,x,y,z),tri(CA[2],NX,NY,NZ,x,y,z));
    if(pA<.999f)n+=(1-pA)*cop(tri(CB[0],NX,NY,NZ,x,y,z),tri(CB[1],NX,NY,NZ,x,y,z),tri(CB[2],NX,NY,NZ,x,y,z));
    f v=b*PB+d*PD+RIL*(n-.62f);Q[o]=liscio(SOG,SOG+LAR,v);}
  int e=QX/LX;
  #pragma omp parallel for schedule(static)
  for(int k=0;k<LZ;k++)for(int j=0;j<LY;j++)for(int i=0;i<LX;i++){f a=0;for(int c=0;c<e;c++)for(int r=0;r<e;r++){size_t o=((size_t)(k*e+c)*QY+j*e+r)*QX+i*e;for(int p=0;p<e;p++)a+=Q[o+p];}size_t o=((size_t)k*LY+j)*LX+i;Ld[o]=a/(e*e*e);f s=(f)NX/LX,x=(i+.5f)*s-.5f,y=(j+.5f)*s-.5f,z=(k+.5f)*s-.5f;f b=tri(Lb,NX,NY,NZ,x,y,z),t=tri(B,NX,NY,NZ,x,y,z);f g=t*liscio(.62f,1.0f,b);Le[o]=g*g*1.6f;}
  ombra(S1,LUCE1[0],LUCE1[1],LUCE1[2],SIG);ombra(S2,LUCE2[0],LUCE2[1],LUCE2[2],SIG);ombra(S3,LUCE3[0],LUCE3[1],LUCE3[2],SIG);ombra(S4,LUCE4[0],LUCE4[1],LUCE4[2],SIG);
  size_t nb=sizeof(f)*(size_t)LX*LY*LZ;memcpy(Gl,Le,nb);sfuma(Gl,LX,LY,LZ,2);sfuma(Gl,LX,LY,LZ,2);memcpy(Gg,Gl,nb);sfuma(Gg,LX,LY,LZ,7);sfuma(Gg,LX,LY,LZ,7);}
static void immagine(int w,int hh,const char*file,f cam){
  prepara();f*O=mal((size_t)w*hh*4);f DX=NX*h,DZ=NZ*h;f ex=DX*.5f,ey=.50f,ez=DZ+1.30f+cam;f fov=.268f;f asp=(f)w/hh;f il=(f)LY,iq=(f)QY;f hq=1.f/QY;
  #pragma omp parallel for schedule(dynamic,4)
  for(int py=0;py<hh;py++)for(int px=0;px<w;px++){
    f sx=((px+.5f)/w*2-1)*asp*fov,sy=(1-(py+.5f)/hh*2)*fov,sz=-1,l=1/sqrtf(sx*sx+sy*sy+1);sx*=l;sy*=l;sz*=l;
    f t0=(DZ-ez)/sz,t1=(0-ez)/sz;unsigned q=hs(px*1973u+py*9277u+fase*26699u);f ds0=hq*.9f;f t=t0+ds0*(q&1023)/1023.f;f Tr=1,R=0,G=0,B=0;
    while(t<t1&&Tr>.006f){f x=ex+sx*t,y=ey+sy*t,z=ez+sz*t;
      f d=tri(Q,QX,QY,QZ,x*iq-.5f,y*iq-.5f,z*iq-.5f);if(d<=.004f){t+=ds0*1.9f;continue;}
      f a=1-expf(-d*SIG*ds0*5.5f);
      f o1=0,o2=0,o3=0;for(int s=0;s<6;s++){f g=hq*(1.2f+s*1.55f);o1+=tri(Q,QX,QY,QZ,(x+LUCE1[0]*g)*iq-.5f,(y+LUCE1[1]*g)*iq-.5f,(z+LUCE1[2]*g)*iq-.5f);}for(int s=0;s<4;s++){f g=hq*(1.2f+s*2.f);o2+=tri(Q,QX,QY,QZ,(x+LUCE2[0]*g)*iq-.5f,(y+LUCE2[1]*g)*iq-.5f,(z+LUCE2[2]*g)*iq-.5f);o3+=tri(Q,QX,QY,QZ,(x+LUCE4[0]*g)*iq-.5f,(y+LUCE4[1]*g)*iq-.5f,(z+LUCE4[2]*g)*iq-.5f);}
      o1*=hq*1.55f*SIG*1.7f;o2*=hq*2.f*SIG*1.7f;o3*=hq*2.f*SIG*1.7f;
      f X=x*il-.5f,Y=y*il-.5f,Z=z*il-.5f,lo=9.f*hq*il,lo2=8.f*hq*il;
      f t_1=o1+tri(S1,LX,LY,LZ,X+LUCE1[0]*lo,Y+LUCE1[1]*lo,Z+LUCE1[2]*lo),t_2=o2+tri(S2,LX,LY,LZ,X+LUCE2[0]*lo2,Y+LUCE2[1]*lo2,Z+LUCE2[2]*lo2),t_3=tri(S3,LX,LY,LZ,X+LUCE3[0],Y+LUCE3[1],Z+LUCE3[2]),t_4=o3+tri(S4,LX,LY,LZ,X+LUCE4[0]*lo2,Y+LUCE4[1]*lo2,Z+LUCE4[2]*lo2);
      f k1=.80f*expf(-t_1*.9f)+.15f*expf(-t_1*.28f)+.05f*expf(-t_1*.07f),k2=.74f*expf(-t_2)+.20f*expf(-t_2*.25f)+.06f*expf(-t_2*.06f),k3=expf(-t_3*.55f),k4=expf(-t_4*.9f);
      f lu=KEY*LUM*(.20f+1.05f*expf(-((x-ex+.42f)*(x-ex+.42f)*1.5f+(y-.80f)*(y-.80f)*2.1f)/.55f));
      f r=lu*k1*1.08f+LUM*RIM*k2*.62f+LUM*AMB*(k3*.085f+k4*.050f+.006f),g=lu*k1*1.0f+LUM*RIM*k2*.66f+LUM*AMB*(k3*.086f+k4*.047f+.005f),b=lu*k1*.90f+LUM*RIM*k2*.76f+LUM*AMB*(k3*.095f+k4*.046f+.005f);
      r*=.300f*CEN;g*=.278f*CEN;b*=.268f*CEN;
      f g1=tri(Gl,LX,LY,LZ,X,Y,Z),g2=tri(Gg,LX,LY,LZ,X,Y,Z),e0=tri(Le,LX,LY,LZ,X,Y,Z);
      f fu=EMF*(g1*g1*3.2f+g2*g2*2.6f);r+=fu;g+=fu*.17f+fu*fu*.05f;b+=fu*.022f+fu*fu*.005f;
      f cal=EM*e0*e0*e0*7.f;r+=cal;g+=cal*(.17f+.26f*MINI(1.4f,e0));b+=cal*(.018f+.09f*e0*e0);
      R+=Tr*a*r;G+=Tr*a*g;B+=Tr*a*b;Tr*=1-a;t+=ds0;}
    size_t o=((size_t)py*w+px)*4;O[o]=R;O[o+1]=G;O[o+2]=B;O[o+3]=1-Tr;}
  FILE*z=fopen(file,"wb");fwrite(O,sizeof(f),(size_t)w*hh*4,z);fclose(z);free(O);}
static f par(int c,char**v,const char*n,f d){for(int i=1;i<c-1;i++)if(!strcmp(v[i],n))return atof(v[i+1]);return d;}
static const char*stra(int c,char**v,const char*n,const char*d){for(int i=1;i<c-1;i++)if(!strcmp(v[i],n))return v[i+1];return d;}
int main(int c,char**v){
  NX=par(c,v,"-nx",NX);NY=par(c,v,"-ny",NY);NZ=par(c,v,"-nz",NZ);K=par(c,v,"-k",K);int passi=par(c,v,"-n",120),w=par(c,v,"-w",640),hh=par(c,v,"-h",360),da=par(c,v,"-da",0),ogni=par(c,v,"-ogni",1),apre=par(c,v,"-apre",99999),salva=par(c,v,"-salva",-1),dura=par(c,v,"-dura",40);const char*dir=stra(c,v,"-dir","out"),*leggi=stra(c,v,"-leggi",0);
  RIL=par(c,v,"-ril",RIL);CEN=par(c,v,"-cen",CEN);SALE=par(c,v,"-sale",SALE);RIT=par(c,v,"-rit",RIT);EMF=par(c,v,"-emf",EMF);PB=par(c,v,"-pb",PB);PD=par(c,v,"-pd",PD);SOG=par(c,v,"-sog",SOG);LAR=par(c,v,"-lar",LAR);FD=par(c,v,"-fd",FD);ZF=par(c,v,"-zf",ZF);SPZ=par(c,v,"-spz",SPZ);SPINTA=par(c,v,"-spinta",SPINTA);FORZA=par(c,v,"-forza",FORZA);ATTR=par(c,v,"-attr",ATTR);KQ=par(c,v,"-kq",KQ);EM=par(c,v,"-em",EM);SIG=par(c,v,"-sig",SIG);AMB=par(c,v,"-amb",AMB);KEY=par(c,v,"-key",KEY);RIM=par(c,v,"-rim",RIM);f forzap=par(c,v,"-fapre",9.f);
  HX=NX*K;HY=NY*K;HZ=NZ*K;h=1.f/NY;QX=NX*KQ;QY=NY*KQ;QZ=NZ*KQ;{int e=KQ%2?KQ:KQ/2;LX=NX*KQ/e;LY=NY*KQ/e;LZ=NZ*KQ/e;if(KQ==4){LX=NX*2;LY=NY*2;LZ=NZ*2;}if(KQ==3){LX=NX;LY=NY;LZ=NZ;}}
  size_t nl=(size_t)(NX+1)*(NY+1)*(NZ+1),nh=(size_t)HX*HY*HZ,nL=(size_t)LX*LY*LZ;rumori();U=mal(nl);V=mal(nl);W=mal(nl);U1=mal(nl);V1=mal(nl);W1=mal(nl);U2=mal(nl);V2=mal(nl);W2=mal(nl);Pp=mal(nl);Dv=mal(nl);Tl=mal(nl);Dl=mal(nl);D=mal(nh);T=mal(nh);TMP=mal(nh);CT=mal(nl);for(int i=0;i<3;i++){CA[i]=mal(nl);CB[i]=mal(nl);}
  Ld=mal(nL);Le=mal(nL);S1=mal(nL);S2=mal(nL);Gl=mal(nL);Gg=mal(nL);S3=mal(nL);S4=mal(nL);Lb=mal(nl);Q=mal((size_t)QX*QY*QZ);coordinate(0);coordinate(1);char nome[600];
  if(leggi){FILE*z=fopen(leggi,"rb");int t[5];if(!z||fread(t,4,5,z)!=5||t[0]!=NX||t[1]!=NY||t[2]!=NZ||t[3]!=K){fprintf(stderr,"volume non adatto\n");return 1;}fase=t[4];size_t r=fread(D,4,nh,z);r+=fread(T,4,nh,z);for(int i=0;i<3;i++){r+=fread(CA[i],4,nl,z);r+=fread(CB[i],4,nl,z);}fclose(z);sprintf(nome,"%s/prova.f32",dir);double a=omp_get_wtime();immagine(w,hh,nome,0);printf("immagine %.1f s\n",omp_get_wtime()-a);return 0;}
  inizio();double a0=omp_get_wtime();for(int s=0;s<passi;s++){fase=s;if(s%PERC==0)coordinate(0);if((s+PERC/2)%PERC==0)coordinate(1);
    f u=(s-apre)/(f)dura;apri=s>=apre?forzap*liscio(0,.22f,u)*(1-liscio(.50f,1.f,u)):0;APX=s>=apre?.02f+.92f*liscio(.05f,1.10f,u):0;CALDOAP=s>=apre?1.05f*liscio(0,.15f,u)*(1-liscio(.55f,1.05f,u)):0;LUM=s>=apre?1-.86f*liscio(.55f,1.45f,u):1;sorgente(1.f);{static f E0=-1;if(E0<0)E0=EM;EM=E0*(1+.10f*sinf(6.2832f*3*s/192.f)+.06f*sinf(6.2832f*7*s/192.f+1));}double a=omp_get_wtime();passo(s);double b=omp_get_wtime();
    if(s>=da&&(s-da)%ogni==0){sprintf(nome,"%s/%04d.f32",dir,(s-da)/ogni);immagine(w,hh,nome,0);}
    if(s==salva){sprintf(nome,"%s/volume.bin",dir);FILE*z=fopen(nome,"wb");int t[5]={NX,NY,NZ,K,s};fwrite(t,4,5,z);fwrite(D,4,nh,z);fwrite(T,4,nh,z);for(int i=0;i<3;i++){fwrite(CA[i],4,nl,z);fwrite(CB[i],4,nl,z);}fclose(z);}
    if(s%10==0){f m=0;for(size_t i=0;i<nl;i+=7){f q=fabsf(V[i]);if(q>m)m=q;}printf("passo %d  sim %.2f s  immagine %.2f s  vmax %.2f  cfl %.1f  tot %.0f s\n",s,b-a,omp_get_wtime()-b,m,m*dt/h,omp_get_wtime()-a0);fflush(stdout);}}
  return 0;}
