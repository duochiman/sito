// Nuée ardente, terza versione: una nube di fumo vera. Fluido incomprimibile con galleggiamento (griglia MAC, multigrid), densita' ad alta risoluzione
// portata dal vento (MacCormack) con turbolenza sotto griglia, luce con ombre e diffusione multipla (equazione di diffusione). Niente forme disegnate con il rumore.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <omp.h>
#include <immintrin.h>
typedef float f;
#define MINI(a,b) ((a)<(b)?(a):(b))
#define MAXI(a,b) ((a)>(b)?(a):(b))
#define PAR _Pragma("omp parallel for schedule(static)")
#define PARD _Pragma("omp parallel for schedule(dynamic,2)")
static inline f clampf(f x,f a,f b){return x<a?a:x>b?b:x;}
static inline f liscio(f a,f b,f x){f t=clampf((x-a)/(b-a),0,1);return t*t*(3-2*t);}
static int NX=160,NY=88,NZ=64,K=2,MF=1,HX,HY,HZ,MX,MY,MZ,BX,BY,BZ; static f h,dt=1/24.f,tempo=0,LARG;
static f *mal(size_t n){f*p=(f*)aligned_alloc(64,(n*sizeof(f)+127)&~(size_t)63);if(!p){fprintf(stderr,"memoria\n");exit(1);}
  PAR for(long i=0;i<(long)n;i++)p[i]=0; return p;}
static inline f tri(const f*a,int nx,int ny,int nz,f x,f y,f z){
  x=clampf(x,0,nx-1.001f);y=clampf(y,0,ny-1.001f);z=clampf(z,0,nz-1.001f);int i=(int)x,j=(int)y,k=(int)z;f u=x-i,v=y-j,w=z-k;
  const f*p=a+((size_t)k*ny+j)*nx+i;const f*q=p+(size_t)nx*ny;
  f a0=p[0]+u*(p[1]-p[0]),a1=p[nx]+u*(p[nx+1]-p[nx]),b0=q[0]+u*(q[1]-q[0]),b1=q[nx]+u*(q[nx+1]-q[nx]);a0+=v*(a1-a0);b0+=v*(b1-b0);return a0+w*(b0-a0);}
static inline f trie(const f*a,int nx,int ny,int nz,f x,f y,f z,f*lo,f*hi){
  x=clampf(x,0,nx-1.001f);y=clampf(y,0,ny-1.001f);z=clampf(z,0,nz-1.001f);int i=(int)x,j=(int)y,k=(int)z;f u=x-i,v=y-j,w=z-k;
  const f*p=a+((size_t)k*ny+j)*nx+i;const f*q=p+(size_t)nx*ny;f m=p[0],M=p[0];
  #define MM(t) {f e=t;if(e<m)m=e;if(e>M)M=e;}
  MM(p[1])MM(p[nx])MM(p[nx+1])MM(q[0])MM(q[1])MM(q[nx])MM(q[nx+1])
  *lo=m;*hi=M;f a0=p[0]+u*(p[1]-p[0]),a1=p[nx]+u*(p[nx+1]-p[nx]),b0=q[0]+u*(q[1]-q[0]),b1=q[nx]+u*(q[nx+1]-q[nx]);a0+=v*(a1-a0);b0+=v*(b1-b0);return a0+w*(b0-a0);}
#define LP(a,b,t) _mm_add_ps(a,_mm_mul_ps(t,_mm_sub_ps(b,a)))
static inline __m128 tri4(const f*a,int nx,int ny,int nz,f x,f y,f z){
  x=clampf(x,0,nx-1.001f);y=clampf(y,0,ny-1.001f);z=clampf(z,0,nz-1.001f);int i=(int)x,j=(int)y,k=(int)z;__m128 u=_mm_set1_ps(x-i),v=_mm_set1_ps(y-j),w=_mm_set1_ps(z-k);
  const f*p=a+4*(((size_t)k*ny+j)*nx+i);size_t dy=4*(size_t)nx,dz=dy*ny;
  __m128 a0=LP(_mm_loadu_ps(p),_mm_loadu_ps(p+4),u),a1=LP(_mm_loadu_ps(p+dy),_mm_loadu_ps(p+dy+4),u),b0=LP(_mm_loadu_ps(p+dz),_mm_loadu_ps(p+dz+4),u),b1=LP(_mm_loadu_ps(p+dz+dy),_mm_loadu_ps(p+dz+dy+4),u);
  a0=LP(a0,a1,v);b0=LP(b0,b1,v);return LP(a0,b0,w);}
// ---- rumore ripetibile: serve solo a scuotere l'aria e a far sbuffare la sorgente ----
#define R3 96
static f *C4,*G3;
static unsigned hs(unsigned x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static f grad(int i,int j,int k,int per,unsigned s,f x,f y,f z){i=((i%per)+per)%per;j=((j%per)+per)%per;k=((k%per)+per)%per;unsigned q=hs(i+per*(j+per*(k))+s*7919u);
  f a=(q&1023)/1023.f*6.2831853f,c=((q>>10)&1023)/511.5f-1,r=sqrtf(MAXI(0,1-c*c));return x*r*cosf(a)+y*r*sinf(a)+z*c;}
static f perlin(f x,f y,f z,int per,unsigned s){int i=floorf(x),j=floorf(y),k=floorf(z);f u=x-i,v=y-j,w=z-k;f U=u*u*u*(u*(u*6-15)+10),V=v*v*v*(v*(v*6-15)+10),W=w*w*w*(w*(w*6-15)+10);
  #define GR(a,b,c) grad(i+a,j+b,k+c,per,s,u-a,v-b,w-c)
  f a0=GR(0,0,0)+U*(GR(1,0,0)-GR(0,0,0)),a1=GR(0,1,0)+U*(GR(1,1,0)-GR(0,1,0)),b0=GR(0,0,1)+U*(GR(1,0,1)-GR(0,0,1)),b1=GR(0,1,1)+U*(GR(1,1,1)-GR(0,1,1));a0+=V*(a1-a0);b0+=V*(b1-b0);return a0+W*(b0-a0);}
static inline __m128 giro4(const f*a,f x,f y,f z){x-=floorf(x);y-=floorf(y);z-=floorf(z);x*=R3;y*=R3;z*=R3;int i=(int)x,j=(int)y,k=(int)z;__m128 u=_mm_set1_ps(x-i),v=_mm_set1_ps(y-j),w=_mm_set1_ps(z-k);if(i>=R3)i-=R3;if(j>=R3)j-=R3;if(k>=R3)k-=R3;int i1=i+1==R3?0:i+1,j1=j+1==R3?0:j+1,k1=k+1==R3?0:k+1;
  #define Q4(a_,b_,c_) _mm_loadu_ps(a+4*(((size_t)(c_)*R3+(b_))*R3+(a_)))
  __m128 a0=LP(Q4(i,j,k),Q4(i1,j,k),u),a1=LP(Q4(i,j1,k),Q4(i1,j1,k),u),b0=LP(Q4(i,j,k1),Q4(i1,j,k1),u),b1=LP(Q4(i,j1,k1),Q4(i1,j1,k1),u);a0=LP(a0,a1,v);b0=LP(b0,b1,v);return LP(a0,b0,w);}
static inline f giro1(const f*a,f x,f y,f z){x-=floorf(x);y-=floorf(y);z-=floorf(z);x*=R3;y*=R3;z*=R3;int i=(int)x,j=(int)y,k=(int)z;f u=x-i,v=y-j,w=z-k;i%=R3;j%=R3;k%=R3;int i1=(i+1)%R3,j1=(j+1)%R3,k1=(k+1)%R3;
  #define A3(a_,b_,c_) a[((size_t)(c_)*R3+(b_))*R3+(a_)]
  f a0=A3(i,j,k)+u*(A3(i1,j,k)-A3(i,j,k)),a1=A3(i,j1,k)+u*(A3(i1,j1,k)-A3(i,j1,k)),b0=A3(i,j,k1)+u*(A3(i1,j,k1)-A3(i,j,k1)),b1=A3(i,j1,k1)+u*(A3(i1,j1,k1)-A3(i,j1,k1));a0+=v*(a1-a0);b0+=v*(b1-b0);return a0+w*(b0-a0);}
static void rumori(){size_t n=(size_t)R3*R3*R3;C4=mal(4*n);G3=mal(n);f*P=mal(3*n);
  #pragma omp parallel for collapse(2)
  for(int k=0;k<R3;k++)for(int j=0;j<R3;j++)for(int i=0;i<R3;i++){size_t o=((size_t)k*R3+j)*R3+i;f x=(f)i/R3,y=(f)j/R3,z=(f)k/R3;
    for(int c=0;c<3;c++)P[c*n+o]=perlin(x*12,y*12,z*12,12,31+c)+.42f*perlin(x*24,y*24,z*24,24,41+c);
    G3[o]=.5f+.62f*(perlin(x*6,y*6,z*6,6,3)+.5f*perlin(x*12,y*12,z*12,12,4)+.25f*perlin(x*24,y*24,z*24,24,5));}
  #define PP(c,i,j,k) P[(size_t)(c)*n+((size_t)(((k)+R3)%R3)*R3+(((j)+R3)%R3))*R3+(((i)+R3)%R3)]
  double e=0;
  #pragma omp parallel for collapse(2) reduction(+:e)
  for(int k=0;k<R3;k++)for(int j=0;j<R3;j++)for(int i=0;i<R3;i++){size_t o=((size_t)k*R3+j)*R3+i;
    f a=PP(2,i,j+1,k)-PP(2,i,j-1,k)-PP(1,i,j,k+1)+PP(1,i,j,k-1),b=PP(0,i,j,k+1)-PP(0,i,j,k-1)-PP(2,i+1,j,k)+PP(2,i-1,j,k),c=PP(1,i+1,j,k)-PP(1,i-1,j,k)-PP(0,i,j+1,k)+PP(0,i,j-1,k);C4[4*o]=a;C4[4*o+1]=b;C4[4*o+2]=c;e+=a*a+b*b+c*c;}
  f s=1/sqrtf(e/n);for(size_t i=0;i<4*n;i++)C4[i]*=s;free(P);}
// ---- campi ----
static f *U,*V,*W,*X1,*X2,*Tm,*Tm2,*Dl,*Dx,*VC,*OM,*EN,*TA,*TB,*T4,*D,*D2; static unsigned char *AT;
static f *Pl[6],*Rl[6];static int LV=0,LN[6][3];
#define IU(i,j,k) (((size_t)(k)*NY+(j))*(NX+1)+(i))
#define IV(i,j,k) (((size_t)(k)*(NY+1)+(j))*NX+(i))
#define IW(i,j,k) (((size_t)(k)*NY+(j))*NX+(i))
#define IC(i,j,k) (((size_t)(k)*NY+(j))*NX+(i))
static void centri(){PAR for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){f*q=VC+4*IC(i,j,k);q[0]=.5f*(U[IU(i,j,k)]+U[IU(i+1,j,k)]);q[1]=.5f*(V[IV(i,j,k)]+V[IV(i,j+1,k)]);q[2]=.5f*(W[IW(i,j,k)]+W[IW(i,j,k+1)]);q[3]=0;}}
// da dove arriva (segno -1) o dove va (+1) il punto x (in celle, centro cella = intero)
static inline void traccia(f x,f y,f z,f s,f*a,f*b,f*c){f v[4];_mm_storeu_ps(v,tri4(VC,NX,NY,NZ,x,y,z));_mm_storeu_ps(v,tri4(VC,NX,NY,NZ,x+.5f*s*v[0],y+.5f*s*v[1],z+.5f*s*v[2]));*a=x+s*v[0];*b=y+s*v[1];*c=z+s*v[2];}
static void avv(f*src,f*dst,f*aux,int nx,int ny,int nz,f ox,f oy,f oz){ f s=dt/h; // ox..: posizione del nodo 0 rispetto ai centri
  PAR for(int k=0;k<nz;k++)for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){f a,b,c;traccia(i+ox,j+oy,k+oz,-s,&a,&b,&c);aux[((size_t)k*ny+j)*nx+i]=tri(src,nx,ny,nz,a-ox,b-oy,c-oz);}
  PAR for(int k=0;k<nz;k++)for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){size_t o=((size_t)k*ny+j)*nx+i;f a,b,c,lo,hi;traccia(i+ox,j+oy,k+oz,s,&a,&b,&c);f r=tri(aux,nx,ny,nz,a-ox,b-oy,c-oz);traccia(i+ox,j+oy,k+oz,-s,&a,&b,&c);trie(src,nx,ny,nz,a-ox,b-oy,c-oz,&lo,&hi);dst[o]=clampf(aux[o]+.5f*(src[o]-r),lo,hi);}}
// pressione: multigrid, suolo chiuso e altri lati aperti (p=0 sulla faccia)
static void liscia(f*p,const f*r,const int*n,f hh,int it,f w){int nx=n[0],ny=n[1],nz=n[2];size_t dz=(size_t)nx*ny;for(int q=0;q<it*2;q++){int c=q&1;
  PAR for(int k=0;k<nz;k++)for(int j=0;j<ny;j++)for(int i=(j+k+c)&1;i<nx;i+=2){size_t o=((size_t)k*ny+j)*nx+i;f s=0;int m=0;
    if(i){s+=p[o-1];m++;}else m+=2;if(i<nx-1){s+=p[o+1];m++;}else m+=2;if(j){s+=p[o-nx];m++;}if(j<ny-1){s+=p[o+nx];m++;}else m+=2;if(k){s+=p[o-dz];m++;}else m+=2;if(k<nz-1){s+=p[o+dz];m++;}else m+=2;
    f v=(s-hh*hh*r[o])/m;p[o]+=w*(v-p[o]);}}}
static void ciclov(int l){int*n=LN[l];f hh=h*(1<<l);if(l==LV-1){liscia(Pl[l],Rl[l],n,hh,24,1.6f);return;}
  liscia(Pl[l],Rl[l],n,hh,2,1.f);int*m=LN[l+1];int nx=n[0],ny=n[1],nz=n[2];size_t dz=(size_t)nx*ny;f*p=Pl[l],*r=Rl[l];
  PAR for(int K_=0;K_<m[2];K_++)for(int J=0;J<m[1];J++)for(int I=0;I<m[0];I++){f a=0;for(int c=0;c<2;c++)for(int b=0;b<2;b++)for(int e=0;e<2;e++){int i=2*I+e,j=2*J+b,k=2*K_+c;size_t o=((size_t)k*ny+j)*nx+i;f s=0;int q=0;
      if(i){s+=p[o-1];q++;}else q+=2;if(i<nx-1){s+=p[o+1];q++;}else q+=2;if(j){s+=p[o-nx];q++;}if(j<ny-1){s+=p[o+nx];q++;}else q+=2;if(k){s+=p[o-dz];q++;}else q+=2;if(k<nz-1){s+=p[o+dz];q++;}else q+=2;
      a+=r[o]-(s-q*p[o])/(hh*hh);}size_t O=((size_t)K_*m[1]+J)*m[0]+I;Rl[l+1][O]=a*.125f;Pl[l+1][O]=0;}
  ciclov(l+1);f*pc=Pl[l+1];
  PAR for(int k=0;k<nz;k++)for(int j=0;j<ny;j++)for(int i=0;i<nx;i++)p[((size_t)k*ny+j)*nx+i]+=tri(pc,m[0],m[1],m[2],i*.5f-.25f,j*.5f-.25f,k*.5f-.25f);
  liscia(p,r,n,hh,2,1.f);}
static void proietta(f forza_div,f raggio){ f id=1/(dt*h); // divergenza imposta al centro quando la nube si scioglie
  PAR for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){f s=0;if(forza_div>0){f x=(i+.5f)*h-LARG*.5f,y=(j+.5f)*h-.52f;f r=(x*x/2.2f+y*y)/(raggio*raggio);s=forza_div*expf(-r)*h;}Rl[0][IC(i,j,k)]=(U[IU(i+1,j,k)]-U[IU(i,j,k)]+V[IV(i,j+1,k)]-V[IV(i,j,k)]+W[IW(i,j,k+1)]-W[IW(i,j,k)]-s)*id;}
  for(int q=0;q<3;q++)ciclov(0);f*p=Pl[0];f g=dt/h;
  PAR for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<=NX;i++){f a=i<NX?p[IC(i,j,k)]:-p[IC(i-1,j,k)],b=i?p[IC(i-1,j,k)]:-p[IC(i,j,k)];U[IU(i,j,k)]-=g*(a-b);}
  PAR for(int k=0;k<NZ;k++)for(int j=0;j<=NY;j++)for(int i=0;i<NX;i++){if(!j){V[IV(i,j,k)]=0;continue;}f b=p[IC(i,j-1,k)],a=j<NY?p[IC(i,j,k)]:-b;V[IV(i,j,k)]-=g*(a-b);}
  PAR for(int k=0;k<=NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){f a=k<NZ?p[IC(i,j,k)]:-p[IC(i,j,k-1)],b=k?p[IC(i,j,k-1)]:-p[IC(i,j,k)];W[IW(i,j,k)]-=g*(a-b);}}
// parametri del moto
static f GAL=.16f,PESO=.0f,RAFF=.35f,FORZA=.10f,VORT=.35f,TURB=.55f,FT=.030f,GETTO=.16f,EROS=.006f,SVAN=.05f,SALITA=.03f,FREQ=.42f,SOGLIA=.50f,VSORG=.16f,ALTS=.10f;
static f CENTRO;static f sbuffo(f x,f y,f z,f t){ // dove la terra sbuffa: macchie che si spostano e respirano
  f a=giro1(G3,x*FREQ+.013f*t,z*FREQ+.37f,t*VSORG*.35f+.11f),b=giro1(G3,x*FREQ*2.7f+.3f,z*FREQ*2.7f-.02f*t,t*VSORG+.5f);f q=(x-LARG*.5f)/.34f;return liscio(SOGLIA-.10f,SOGLIA+.10f,a*.66f+b*.34f+CENTRO*expf(-q*q));}
static f BORDO=.30f,FONDO=.10f,CENTRO=.10f;
static f RX=0,RZ=.2f;
static f posto(f x,f z){if(RX>0){f a=(x-LARG*.5f)/RX,b=(z-NZ*h*.5f)/RZ;return liscio(1.f,.72f,sqrtf(a*a+b*b));}f u=x/LARG,w=z*NY/NZ/1.f;(void)w;f zz=z/(NZ*h);return liscio(FONDO*.2f,FONDO,u)*liscio(1-FONDO*.2f,1-FONDO,u)*liscio(.06f,.06f+BORDO,zz)*liscio(.94f,.94f-BORDO,zz);}
static void sorgente(f forza){f ik=1.f/K;int ny=(int)(ALTS*1.4f*HY)+1;
  PAR for(int k=0;k<HZ;k++)for(int j=0;j<ny;j++)for(int i=0;i<HX;i++){f x=(i+.5f)*ik*h,y=(j+.5f)*ik*h,z=(k+.5f)*ik*h;f p=posto(x,z);if(p<=0)continue;f s=sbuffo(x,y,z,tempo)*p*liscio(ALTS*1.4f,ALTS*.6f,y);if(s<=.01f)continue;size_t o=((size_t)k*HY+j)*HX+i;f v=s*(.80f+.5f*(giro1(G3,x*1.9f,y*1.9f-tempo*.2f,z*1.9f)-.5f));if(v>D[o])D[o]+=(v-D[o])*MINI(1,dt*9*forza);}
  int mj=(int)(ALTS*1.4f*NY)+1;PAR for(int k=0;k<NZ;k++)for(int j=0;j<mj;j++)for(int i=0;i<NX;i++){f x=(i+.5f)*h,y=(j+.5f)*h,z=(k+.5f)*h;f p=posto(x,z);if(p<=0)continue;f s=sbuffo(x,y,z,tempo)*p*liscio(ALTS*1.4f,ALTS*.6f,y);size_t o=IC(i,j,k);if(s>Tm[o])Tm[o]+=(s-Tm[o])*MINI(1,dt*9*forza);if(j)V[IV(i,j,k)]+=(GETTO*s-V[IV(i,j,k)])*MINI(1,dt*5*s*forza);}}
static void medie(){f w=1.f/(K*K*K);PAR for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){f a=0,m=0;for(int c=0;c<K;c++)for(int b=0;b<K;b++){const f*q=D+((size_t)(k*K+c)*HY+j*K+b)*HX+i*K;for(int e=0;e<K;e++){a+=q[e];if(q[e]>m)m=q[e];}}Dl[IC(i,j,k)]=a*w;Dx[IC(i,j,k)]=m;}}
static void attivi(){ // una cella serve solo se nel punto da cui arriva la sua aria c'era fumo
  size_t n=(size_t)NX*NY*NZ;static f*A=0,*B=0;if(!A){A=mal(n);B=mal(n);}memcpy(A,Dx,sizeof(f)*n);
  for(int asse=0;asse<3;asse++){size_t st=asse==0?1:asse==1?NX:(size_t)NX*NY;int m=asse==0?NX:asse==1?NY:NZ;PAR for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){int p=asse==0?i:asse==1?j:k;size_t o=IC(i,j,k);f a=A[o];for(int q=-2;q<=2;q++)if(p+q>=0&&p+q<m){f b=A[o+(long)q*(long)st];if(b>a)a=b;}B[o]=a;}{f*t=A;A=B;B=t;}}
  f s=dt/h;PAR for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){f a,b,c;traccia(i,j,k,-s,&a,&b,&c);int I=(int)(a+.5f),J=(int)(b+.5f),K_=(int)(c+.5f);I=MINI(NX-1,MAXI(0,I));J=MINI(NY-1,MAXI(0,J));K_=MINI(NZ-1,MAXI(0,K_));AT[IC(i,j,k)]=A[IC(I,J,K_)]>.0015f;}
}
static f pesoA=1;static f FTT;
static f*VT;static int TX,TY,TZ;
static void prepara_vento(){PARD for(int k=0;k<TZ;k++)for(int j=0;j<TY;j++)for(int i=0;i<TX;i++){f x=(i+.5f)*.5f-.5f,y=(j+.5f)*.5f-.5f,z=(k+.5f)*.5f-.5f;__m128 w=tri4(VC,NX,NY,NZ,x,y,z);f e=tri(EN,NX,NY,NZ,x,y,z);
  if(e>1e-4f){f q[4];if(pesoA>.01f){_mm_storeu_ps(q,tri4(TA,NX,NY,NZ,x,y,z));__m128 n=giro4(C4,q[0],q[1],q[2]);n=_mm_add_ps(n,_mm_mul_ps(_mm_set1_ps(.5f),giro4(C4,q[1]*2.13f+.3f,q[2]*2.13f,q[0]*2.13f)));w=_mm_add_ps(w,_mm_mul_ps(_mm_set1_ps(e*pesoA),n));}
    if(pesoA<.99f){_mm_storeu_ps(q,tri4(TB,NX,NY,NZ,x,y,z));__m128 n=giro4(C4,q[0],q[1],q[2]);n=_mm_add_ps(n,_mm_mul_ps(_mm_set1_ps(.5f),giro4(C4,q[1]*2.13f+.3f,q[2]*2.13f,q[0]*2.13f)));w=_mm_add_ps(w,_mm_mul_ps(_mm_set1_ps(e*(1-pesoA)),n));}}
  _mm_store_ps(VT+4*(((size_t)k*TY+j)*TX+i),w);}}
static inline void vento(f x,f y,f z,f s,f*a,f*b,f*c){f v[4];_mm_storeu_ps(v,tri4(VT,TX,TY,TZ,2*x+.5f,2*y+.5f,2*z+.5f));_mm_storeu_ps(v,tri4(VT,TX,TY,TZ,2*(x+.5f*s*v[0])+.5f,2*(y+.5f*s*v[1])+.5f,2*(z+.5f*s*v[2])+.5f));*a=x+s*v[0];*b=y+s*v[1];*c=z+s*v[2];}
static f sciogli=0,sciogliR=.5f,ph=0;
static void alta(){ // densita' ad alta risoluzione, solo dove c'e' fumo
  f s=dt/h,ik=1.f/K;
  PARD for(int k=0;k<HZ;k++)for(int j=0;j<HY;j++){f*q=D2+((size_t)k*HY+j)*HX;const unsigned char*a=AT+IC(0,j/K,k/K);for(int I=0;I<NX;I++){if(!a[I]){for(int e=0;e<K;e++)q[I*K+e]=0;continue;}for(int e=0;e<K;e++){int i=I*K+e;f x,y,z;vento((i+.5f)*ik-.5f,(j+.5f)*ik-.5f,(k+.5f)*ik-.5f,-s,&x,&y,&z);q[i]=(x<-.5f||x>NX-.5f||y<-.5f||y>NY-.5f||z<-.5f||z>NZ-.5f)?0:tri(D,HX,HY,HZ,(x+.5f)*K-.5f,(y+.5f)*K-.5f,(z+.5f)*K-.5f);}}}
  // correzione d'errore: serve un terzo volume solo per la riga, quindi si scrive in posto a fette ritardate
  static f*R=0;size_t sl=(size_t)HX*HY;int nr=omp_get_max_threads();if(!R)R=mal(sl*HZ);(void)nr;
  PARD for(int k=0;k<HZ;k++)for(int j=0;j<HY;j++){size_t r0=((size_t)k*HY+j)*HX;f*q=R+r0;const f*src=D+r0,*aux=D2+r0;const unsigned char*a=AT+IC(0,j/K,k/K);for(int I=0;I<NX;I++){if(!a[I]){for(int e=0;e<K;e++)q[I*K+e]=0;continue;}for(int e=0;e<K;e++){int i=I*K+e;f X=(i+.5f)*ik-.5f,Y=(j+.5f)*ik-.5f,Z=(k+.5f)*ik-.5f,x,y,z,lo,hi;
      vento(X,Y,Z,s,&x,&y,&z);f r=tri(D2,HX,HY,HZ,(x+.5f)*K-.5f,(y+.5f)*K-.5f,(z+.5f)*K-.5f);f d=.5f*(src[i]-r);if(fabsf(d)<1e-4f){q[i]=aux[i];continue;}
      vento(X,Y,Z,-s,&x,&y,&z);if(x<-.5f||x>NX-.5f||y<-.5f||y>NY-.5f||z<-.5f||z>NZ-.5f){q[i]=0;continue;}trie(D,HX,HY,HZ,(x+.5f)*K-.5f,(y+.5f)*K-.5f,(z+.5f)*K-.5f,&lo,&hi);q[i]=clampf(aux[i]+d,lo,hi);}}}
  f*t=D;D=R;R=t;
  PAR for(int k=0;k<HZ;k++)for(int j=0;j<HY;j++){const unsigned char*a=AT+IC(0,j/K,k/K);f*q=D+((size_t)k*HY+j)*HX;f y=(j+.5f)*ik*h-.52f;for(int I=0;I<NX;I++)if(a[I])for(int e=0;e<K;e++){int i=I*K+e;f c=dt*SVAN,m=dt*EROS;if(sciogli>0){f x=(i+.5f)*ik*h-LARG*.5f,r=(x*x/2.4f+y*y)/(sciogliR*sciogliR),g=sciogli*(.45f+1.f*expf(-r));c+=dt*g*1.9f;m+=dt*g*.16f;}f v=q[i]*(1-c)-m;q[i]=v>0?v:0;}}}
static void coordinate(f*C){f ph=(C==TB)?.37f:0;PAR for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){f*q=C+4*IC(i,j,k);q[0]=i*FT+ph;q[1]=j*FT+ph*1.7f;q[2]=k*FT+ph*.6f;q[3]=0;}}
static void portac(f*C){f s=dt/h;PAR for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){f a,b,c;traccia(i,j,k,-s,&a,&b,&c);_mm_storeu_ps(T4+4*IC(i,j,k),tri4(C,NX,NY,NZ,a,b,c));}memcpy(C,T4,sizeof(f)*4*(size_t)NX*NY*NZ);}
#define PERC 28
static void passo(int s,f forza,f apre,f raggioap){
  f pr=ph;ph+=dt*24/PERC;if(floorf(pr)!=floorf(ph))coordinate(TB);if(floorf(pr+.5f)!=floorf(ph+.5f))coordinate(TA);pesoA=fabsf(2.f*(ph-floorf(ph))-1); // TA nasce a meta' giro, TB all'inizio: ognuna pesa zero quando rinasce
  sorgente(forza);medie();centri();
  avv(U,X1,X2,NX+1,NY,NZ,-.5f,0,0);{f*t=U;U=X1;X1=t;}avv(V,X1,X2,NX,NY+1,NZ,0,-.5f,0);{f*t=V;V=X1;X1=t;}avv(W,X1,X2,NX,NY,NZ+1,0,0,-.5f);{f*t=W;W=X1;X1=t;}
  avv(Tm,Tm2,X2,NX,NY,NZ,0,0,0);{f*t=Tm;Tm=Tm2;Tm2=t;}f raf=expf(-dt*RAFF);PAR for(long o=0;o<(long)NX*NY*NZ;o++)Tm[o]*=raf;
  PAR for(int k=0;k<NZ;k++)for(int j=1;j<NY;j++)for(int i=0;i<NX;i++)V[IV(i,j,k)]+=dt*(GAL*.5f*(Tm[IC(i,j,k)]+Tm[IC(i,j-1,k)])-PESO*.5f*(Dl[IC(i,j,k)]+Dl[IC(i,j-1,k)]));
  f fr=.55f,tt=tempo*.03f,at=expf(-dt*.10f);PAR for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){size_t o=IC(i,j,k);f g=dt*FORZA*clampf(Dl[o]*2.5f,0,1);U[IU(i,j,k)]*=at;V[IV(i,j,k)]=V[IV(i,j,k)]*at+dt*.10f*SALITA*(j>0);W[IW(i,j,k)]*=at;if(g<1e-6f)continue;f v[4];f x=(i+.5f)*h*fr,y=(j+.5f)*h*fr,z=(k+.5f)*h*fr;_mm_storeu_ps(v,giro4(C4,x,y-tt,z+tt));U[IU(i,j,k)]+=g*v[0];if(j)V[IV(i,j,k)]+=g*v[1];W[IW(i,j,k)]+=g*v[2];}
  centri();
  // vorticita': tiene vivi i riccioli e misura l'energia che manca sotto la griglia
  static f*ox,*oy,*oz;if(!ox){size_t n=(size_t)NX*NY*NZ;ox=mal(n);oy=mal(n);oz=mal(n);}size_t sy=NX,sz=(size_t)NX*NY;f iq=.5f/h;
  #define C_(c,o) VC[4*(o)+(c)]
  PAR for(int k=1;k<NZ-1;k++)for(int j=1;j<NY-1;j++)for(int i=1;i<NX-1;i++){size_t o=IC(i,j,k);ox[o]=iq*(C_(2,o+sy)-C_(2,o-sy)-C_(1,o+sz)+C_(1,o-sz));oy[o]=iq*(C_(0,o+sz)-C_(0,o-sz)-C_(2,o+1)+C_(2,o-1));oz[o]=iq*(C_(1,o+1)-C_(1,o-1)-C_(0,o+sy)+C_(0,o-sy));OM[o]=sqrtf(ox[o]*ox[o]+oy[o]*oy[o]+oz[o]*oz[o]);}
  PAR for(int k=2;k<NZ-2;k++)for(int j=2;j<NY-2;j++)for(int i=2;i<NX-2;i++){size_t o=IC(i,j,k);f gx=OM[o+1]-OM[o-1],gy=OM[o+sy]-OM[o-sy],gz=OM[o+sz]-OM[o-sz],l=1/(sqrtf(gx*gx+gy*gy+gz*gz)+1e-3f);gx*=l;gy*=l;gz*=l;f e=dt*VORT*h*clampf(Dl[o]*4,0,1);U[IU(i,j,k)]+=e*(gy*oz[o]-gz*oy[o]);V[IV(i,j,k)]+=e*(gz*ox[o]-gx*oz[o]);W[IW(i,j,k)]+=e*(gx*oy[o]-gy*ox[o]);EN[o]=TURB*h*OM[o]*clampf(Dl[o]*6,0,1);}
  double q0=omp_get_wtime();
  {f L=NY*.075f;PAR for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){f a=MINI(MINI(i+.5f,NX-i-.5f),MINI(k+.5f,NZ-k-.5f)),b=NY-j-.5f;f g=a<L?(1-a/L)*(1-a/L):0,q=b<L*.6f?(1-b/(L*.6f)):0;if(g<=0&&q<=0)continue;f m=expf(-dt*(16.f*g+6.f*q));U[IU(i,j,k)]*=m;W[IW(i,j,k)]*=m;f*v=V+IV(i,j,k);if(*v<0||g>0)*v*=m;}
   f M=1.1f;PAR for(long o=0;o<(long)(NX+1)*NY*NZ;o++)U[o]=clampf(U[o],-M,M);PAR for(long o=0;o<(long)NX*(NY+1)*NZ;o++)V[o]=clampf(V[o],-M,M);PAR for(long o=0;o<(long)NX*NY*(NZ+1);o++)W[o]=clampf(W[o],-M,M);}
  proietta(apre,raggioap);centri();attivi();double q1=omp_get_wtime();prepara_vento();double q2=omp_get_wtime();
  alta();if(s%10==0)printf("   pressione %.2f  vento %.2f  densita' %.2f\n",q1-q0,q2-q1,omp_get_wtime()-q2);portac(TA);portac(TB);tempo+=dt;}
// ---- luce ----
static f *Md,*S1,*S2,*S3,*S4,*LC,*Bd,*F1,*F2,*Q1,*Q2;
static f SIG=34,ALB=.93f,GG=.55f,E1=3.2f,E2=.9f,E3=2.6f,E4=.22f,FAMB=.02f,CALO=.34f,BRACE=.0f,MULT=1.f,LUM3=1,LUM=1,CAL0=0;static f*Mq=0;
static f L1[3]={-.50f,.55f,-.67f},L2[3]={-.62f,.62f,.48f},L3[3]={-.10f,-.97f,.20f},L4[3]={.30f,.75f,.59f};
static f hg(const f*l){f c=-l[2],q=1+GG*GG-2*GG*c;return (1-GG*GG)/(12.566f*q*sqrtf(q));} // c: angolo fra la luce che viaggia e la direzione verso la macchina
static void ombra(f*S,const f*L,f sg){ // profondita' ottica verso una luce lontana, a fette lungo l'asse dominante
  f hl=1.f/MY;int su=fabsf(L[1])>=fabsf(L[2]);int n=su?MY:MZ,nb=su?MZ:MY;f p=1/(su?fabsf(L[1]):fabsf(L[2])),ax=L[0]*p,ab=(su?L[2]:L[1])*p,ds=hl*sqrtf(1+ax*ax+ab*ab)*sg*.5f;int verso=(su?L[1]:L[2])>0;
  #define OS(b_,a_,c_) (su?((size_t)(b_)*MY+(c_))*MX+(a_):((size_t)(c_)*MY+(b_))*MX+(a_))
  int ia=(int)floorf(ax),ib=(int)floorf(ab);f fa=ax-ia,fb=ab-ib;
  for(int s=0;s<n;s++){int c=verso?n-1-s:s,cp=verso?c+1:c-1;
    PAR for(int b=0;b<nb;b++){f*q=S+OS(b,0,c);const f*d=Md+OS(b,0,c);if(!s){for(int i=0;i<MX;i++)q[i]=d[i]*ds;continue;}
      int e=b+ib;if(e<-1||e>nb-1){for(int i=0;i<MX;i++)q[i]=d[i]*ds;continue;}int e0=MAXI(e,0),e1=MINI(e+1,nb-1);f we1=(e+1<=nb-1)?fb:0,we0=e>=0?1-fb:0;const f*s0=S+OS(e0,0,cp),*s1=S+OS(e1,0,cp),*d0=Md+OS(e0,0,cp),*d1=Md+OS(e1,0,cp);
      for(int i=0;i<MX;i++){int a=clampf(i+ia,0,MX-1),a1=MINI(a+1,MX-1);f v=((s0[a]+d0[a]*ds)*(1-fa)+(s0[a1]+d0[a1]*ds)*fa)*we0+((s1[a]+d1[a]*ds)*(1-fa)+(s1[a1]+d1[a1]*ds)*fa)*we1;q[i]=d[i]*ds+v;}}}}
static void diffondi(f*F,const f*Q,int it){ // luce diffusa piu' volte dentro il fumo
  f H=1.f/BY,iH=1/(H*H);size_t dz=(size_t)BX*BY;f s0=3.2f;
  #define KP(o) (1.f/(3.f*MAXI(Bd[o]*SIG*.62f,s0)))
  for(int q=0;q<it*2;q++)PAR for(int k=0;k<BZ;k++)for(int j=0;j<BY;j++)for(int i=(j+k+q)&1;i<BX;i+=2){size_t o=((size_t)k*BY+j)*BX+i;f c=KP(o),s=0,m=0,a;
    #define VI(cond,off) {if(cond){a=.5f*(c+KP(o+(off)));s+=a*F[o+(off)];m+=a;}else m+=c*1.2f;}
    VI(i>0,-1)VI(i<BX-1,1)VI(j>0,-(long)BX)VI(j<BY-1,BX)VI(k>0,-(long)dz)VI(k<BZ-1,dz)
    f v=(Q[o]+s*iH)/(m*iH+(1-ALB)*Bd[o]*SIG+1e-6f);F[o]+=1.6f*(v-F[o]);if(F[o]<0)F[o]=0;}}
static void luce(){
  f wm=1.f/(MF*MF*MF);if(MF==1){memcpy(Md,D,sizeof(f)*(size_t)MX*MY*MZ);}else{PAR for(int k=0;k<MZ;k++)for(int j=0;j<MY;j++)for(int i=0;i<MX;i++){f a=0;for(int c=0;c<MF;c++)for(int b=0;b<MF;b++){const f*q=D+((size_t)(k*MF+c)*HY+j*MF+b)*HX+i*MF;for(int e=0;e<MF;e++)a+=q[e];}Md[((size_t)k*MY+j)*MX+i]=a*wm;}}
  f l;for(int q=0;q<4;q++){f*L=q==0?L1:q==1?L2:q==2?L3:L4;l=1/sqrtf(L[0]*L[0]+L[1]*L[1]+L[2]*L[2]);L[0]*=l;L[1]*=l;L[2]*=l;}
  ombra(S1,L1,SIG);ombra(S2,L2,SIG);if(CAL0>0){if(!Mq)Mq=mal((size_t)MX*MY*MZ);PAR for(int k=0;k<MZ;k++)for(int j=0;j<MY;j++){f y=(j+.5f)/MY,m=liscio(CAL0-.10f,CAL0+.04f,y);size_t o=((size_t)k*MY+j)*MX;for(int i=0;i<MX;i++)Mq[o+i]=Md[o+i]*m;}f*q=Md;Md=Mq;ombra(S3,L3,SIG);Md=q;}else ombra(S3,L3,SIG);ombra(S4,L4,SIG*.5f);
  // sorgenti per la diffusione, su griglia grossa
  f rx=(f)MX/BX,ry=(f)MY/BY,rz=(f)MZ/BZ;medie();
  PAR for(int k=0;k<BZ;k++)for(int j=0;j<BY;j++)for(int i=0;i<BX;i++){size_t o=((size_t)k*BY+j)*BX+i;f d=0,t=0;for(int c=0;c<2;c++)for(int b=0;b<2;b++)for(int e=0;e<2;e++){size_t p=IC(2*i+e,2*j+b,2*k+c);d+=Dl[p];t+=Tm[p];}d*=.125f;t*=.125f;Bd[o]=d;
    f x=(i+.5f)*rx-.5f,yy=(j+.5f)*ry-.5f,z=(k+.5f)*rz-.5f,y=(j+.5f)/BY;f a=tri(S1,MX,MY,MZ,x,yy,z),b=tri(S2,MX,MY,MZ,x,yy,z),c=tri(S3,MX,MY,MZ,x,yy,z);
    Q1[o]=ALB*SIG*d*(E1*expf(-a)+E2*expf(-b));f yy2=MAXI(0,y-CAL0);f cad=1/(1+(yy2/CALO)*(yy2/CALO));Q2[o]=ALB*SIG*d*E3*expf(-c)*cad+BRACE*t*t*d*SIG;}
  static int prima=1;diffondi(F1,Q1,prima?160:26);diffondi(F2,Q2,prima?160:26);prima=0;
  f p1=hg(L1)*E1,p2=hg(L2)*E2,p3=hg(L3)*E3,p4=.0796f*E4,iso=.0796f*MULT;f bx=(f)BX/MX,by=(f)BY/MY,bz=(f)BZ/MZ;
  PAR for(int k=0;k<MZ;k++)for(int j=0;j<MY;j++){f y=MAXI(0,(j+.5f)/MY-CAL0),cad=1/(1+(y/CALO)*(y/CALO));for(int i=0;i<MX;i++){size_t o=((size_t)k*MY+j)*MX+i;f*q=LC+4*o;f X=(i+.5f)*bx-.5f,Y=(j+.5f)*by-.5f,Z=(k+.5f)*bz-.5f;
    f m1=tri(F1,BX,BY,BZ,X,Y,Z)*iso,m2=tri(F2,BX,BY,BZ,X,Y,Z)*iso;f a=p1*expf(-S1[o])+p2*expf(-S2[o])+m1,b=(p3*expf(-S3[o])*cad+m2)*LUM3,c=p4*expf(-S4[o])+FAMB*.0796f;
    // tre luci separate: chiaro dall'alto, brace dal basso, cielo; i colori si danno dopo, nello sviluppo
    q[0]=LUM*ALB*a;q[1]=LUM*ALB*b;q[2]=LUM*ALB*c;q[3]=0;}}}
// ---- immagine ----
typedef struct{int w,h;f cx,cy,alt,dist;const char*nome;}Occhio;
static void immagine(Occhio c,const char*file,int fase){
  f*O=mal((size_t)c.w*c.h*4);f DZ=NZ*h,fov=c.alt*.5f/(c.dist+DZ*.5f),asp=(f)c.w/c.h,ez=DZ+c.dist,mh=(f)MY,hh=(f)HY,ds=.95f/HY;
  #pragma omp parallel for schedule(dynamic,4)
  for(int py=0;py<c.h;py++)for(int px=0;px<c.w;px++){
    f sx=((px+.5f)/c.w*2-1)*asp*fov,sy=(1-(py+.5f)/c.h*2)*fov,sz=-1,l=1/sqrtf(sx*sx+sy*sy+1);sx*=l;sy*=l;sz*=l;f t0=c.dist/-sz,t1=ez/-sz;unsigned q=hs(px*1973u+py*9277u+fase*26699u);f t=t0+ds*((q&1023)/1023.f);f Tr=1;__m128 A=_mm_setzero_ps();
    while(t<t1&&Tr>.004f){f x=c.cx+sx*t,y=c.cy+sy*t,z=ez+sz*t;if(x<0||x>LARG||y<0||y>1){t+=h*.5f;continue;}int I=MINI(NX-1,(int)(x*NY)),J=MINI(NY-1,(int)(y*NY)),K_=clampf((int)(z*NY),0,NZ-1);if(!AT[IC(I,J,K_)]){t+=h*.8f;continue;}
      f d=tri(D,HX,HY,HZ,x*hh-.5f,y*hh-.5f,z*hh-.5f);if(d<=.0015f){t+=ds*1.6f;continue;}
      f a=1-expf(-d*SIG*ds);A=_mm_add_ps(A,_mm_mul_ps(_mm_set1_ps(Tr*a),tri4(LC,MX,MY,MZ,x*mh-.5f,y*mh-.5f,z*mh-.5f)));Tr*=1-a;t+=ds;}
    f*o=O+((size_t)py*c.w+px)*4;_mm_storeu_ps(o,A);o[3]=1-Tr;}
  FILE*z=fopen(file,"wb");fwrite(O,sizeof(f),(size_t)c.w*c.h*4,z);fclose(z);free(O);}
static f par(int c,char**v,const char*n,f d){for(int i=1;i<c-1;i++)if(!strcmp(v[i],n))return atof(v[i+1]);return d;}
static const char*stra(int c,char**v,const char*n,const char*d){for(int i=1;i<c-1;i++)if(!strcmp(v[i],n))return v[i+1];return d;}
#define P(n,v_) v_=par(c,v,n,v_)
static void salva(const char*nome,int s){FILE*z=fopen(nome,"wb");int t[6]={NX,NY,NZ,K,s,0};fwrite(t,4,6,z);fwrite(&tempo,4,1,z);size_t n=(size_t)NX*NY*NZ;fwrite(U,4,(size_t)(NX+1)*NY*NZ,z);fwrite(V,4,(size_t)NX*(NY+1)*NZ,z);fwrite(W,4,(size_t)NX*NY*(NZ+1),z);fwrite(Tm,4,n,z);fwrite(TA,4,4*n,z);fwrite(TB,4,4*n,z);fwrite(D,4,(size_t)HX*HY*HZ,z);fclose(z);}
static int riprendi(const char*nome){FILE*z=fopen(nome,"rb");int t[6];if(!z||fread(t,4,6,z)!=6||t[0]!=NX||t[1]!=NY||t[2]!=NZ||t[3]!=K){fprintf(stderr,"stato non adatto\n");exit(1);}size_t n=(size_t)NX*NY*NZ,r=fread(&tempo,4,1,z);r+=fread(U,4,(size_t)(NX+1)*NY*NZ,z);r+=fread(V,4,(size_t)NX*(NY+1)*NZ,z);r+=fread(W,4,(size_t)NX*NY*(NZ+1),z);r+=fread(Tm,4,n,z);r+=fread(TA,4,4*n,z);r+=fread(TB,4,4*n,z);r+=fread(D,4,(size_t)HX*HY*HZ,z);fclose(z);return t[4]+1;}
// parte da uno stato calcolato in piccolo: lo allarga su questa griglia (centri allineati), poi il moto vero crea i dettagli
static void allarga(const char*nome){FILE*z=fopen(nome,"rb");int q[6];if(!z||fread(q,4,6,z)!=6){fprintf(stderr,"stato non trovato\n");exit(1);}int a=q[0],b=q[1],d=q[2],e=q[3];float tt;size_t r=fread(&tt,4,1,z);tempo=tt;size_t n0=(size_t)a*b*d;f h0=1.f/b,ox=.5f*a*h0-.5f*LARG,oz=.5f*d*h0-.5f*NZ*h;
  #define LEGGI(dim,A,B,C) f*S=mal(dim);r+=fread(S,4,dim,z);
  {LEGGI((size_t)(a+1)*b*d,0,0,0) PAR for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<=NX;i++)U[IU(i,j,k)]=tri(S,a+1,b,d,(i*h+ox)*b,(j+.5f)*h*b-.5f,((k+.5f)*h+oz)*b-.5f);free(S);}
  {LEGGI((size_t)a*(b+1)*d,0,0,0) PAR for(int k=0;k<NZ;k++)for(int j=0;j<=NY;j++)for(int i=0;i<NX;i++)V[IV(i,j,k)]=tri(S,a,b+1,d,((i+.5f)*h+ox)*b-.5f,j*h*b,((k+.5f)*h+oz)*b-.5f);free(S);}
  {LEGGI((size_t)a*b*(d+1),0,0,0) PAR for(int k=0;k<=NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++)W[IW(i,j,k)]=tri(S,a,b,d+1,((i+.5f)*h+ox)*b-.5f,(j+.5f)*h*b-.5f,(k*h+oz)*b);free(S);}
  {LEGGI(n0,0,0,0) PAR for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++)Tm[IC(i,j,k)]=tri(S,a,b,d,((i+.5f)*h+ox)*b-.5f,(j+.5f)*h*b-.5f,((k+.5f)*h+oz)*b-.5f);free(S);}
  fseek(z,(long)(8*n0*4),SEEK_CUR);
  {int A=a*e,B=b*e,C=d*e;LEGGI((size_t)A*B*C,0,0,0) f ih=1.f/HY;PAR for(int k=0;k<HZ;k++)for(int j=0;j<HY;j++)for(int i=0;i<HX;i++){f x=((i+.5f)*ih+ox)*B-.5f,zz=((k+.5f)*ih+oz)*B-.5f;D[((size_t)k*HY+j)*HX+i]=(x<-.5f||x>A-.5f||zz<-.5f||zz>C-.5f)?0:tri(S,A,B,C,x,(j+.5f)*ih*B-.5f,zz);}free(S);}
  fclose(z);printf("stato allargato da %dx%dx%d\n",a,b,d);}
int main(int c,char**v){
  NX=par(c,v,"-nx",NX);NY=par(c,v,"-ny",NY);NZ=par(c,v,"-nz",NZ);K=par(c,v,"-k",K);MF=par(c,v,"-mf",K>2?2:1);int passi=par(c,v,"-n",120),w=par(c,v,"-w",640),hv=par(c,v,"-h",360),da=par(c,v,"-da",0),ogni=par(c,v,"-ogni",1),apre=par(c,v,"-apre",99999),dura=par(c,v,"-dura",96),verticale=par(c,v,"-verticale",0),ogsalva=par(c,v,"-ogsalva",0),solo=par(c,v,"-solo",0);const char*dir=stra(c,v,"-dir","out"),*rip=stra(c,v,"-riprendi",0);char nome[600];
  P("-gal",GAL);P("-peso",PESO);P("-raff",RAFF);P("-forza",FORZA);P("-vort",VORT);P("-turb",TURB);P("-ft",FT);P("-getto",GETTO);P("-eros",EROS);P("-svan",SVAN);P("-salita",SALITA);P("-freq",FREQ);P("-soglia",SOGLIA);P("-vsorg",VSORG);P("-alts",ALTS);P("-bordo",BORDO);P("-fondo",FONDO);P("-centro",CENTRO);
  P("-sig",SIG);P("-alb",ALB);P("-gg",GG);P("-e1",E1);P("-e2",E2);P("-e3",E3);P("-e4",E4);P("-famb",FAMB);P("-calo",CALO);P("-brace",BRACE);P("-mult",MULT);P("-dt",dt);P("-ph",ph);P("-rx",RX);P("-rz",RZ);P("-cal0",CAL0);f dtv=par(c,v,"-dtv",dt);
  P("-l1x",L1[0]);P("-l1y",L1[1]);P("-l1z",L1[2]);P("-l2x",L2[0]);P("-l2y",L2[1]);P("-l2z",L2[2]);P("-l3x",L3[0]);P("-l3y",L3[1]);P("-l3z",L3[2]);
  f cy=par(c,v,"-cy",.53f),alt=par(c,v,"-alt",.90f),dist=par(c,v,"-dist",1.5f),fap=par(c,v,"-fapre",1.2f);
  h=1.f/NY;LARG=NX*h;HX=NX*K;HY=NY*K;HZ=NZ*K;MX=HX/MF;MY=HY/MF;MZ=HZ/MF;BX=NX/2;BY=NY/2;BZ=NZ/2;
  size_t n=(size_t)NX*NY*NZ,ns=(size_t)(NX+1)*(NY+1)*(NZ+1),nh=(size_t)HX*HY*HZ,nm=(size_t)MX*MY*MZ,nb=(size_t)BX*BY*BZ;
  U=mal(ns);V=mal(ns);W=mal(ns);X1=mal(ns);X2=mal(ns);Tm=mal(n);Tm2=mal(n);Dl=mal(n);Dx=mal(n);VC=mal(4*n);OM=mal(n);EN=mal(n);TA=mal(4*n);TB=mal(4*n);T4=mal(4*n);AT=calloc(n,1);TX=2*NX;TY=2*NY;TZ=2*NZ;VT=mal(32*n);D=mal(nh);D2=mal(nh);
  {int a=NX,b=NY,d=NZ;while(LV<6){LN[LV][0]=a;LN[LV][1]=b;LN[LV][2]=d;Pl[LV]=mal((size_t)a*b*d);Rl[LV]=mal((size_t)a*b*d);LV++;if(a%2||b%2||d%2||MINI(a,MINI(b,d))<=8)break;a/=2;b/=2;d/=2;}printf("livelli %d\n",LV);}
  Md=mal(nm);S1=mal(nm);S2=mal(nm);S3=mal(nm);S4=mal(nm);LC=mal(4*nm);Bd=mal(nb);F1=mal(nb);F2=mal(nb);Q1=mal(nb);Q2=mal(nb);rumori();coordinate(TA);coordinate(TB);
  Occhio o1={w,hv,LARG*.5f,cy,alt,dist,"o"},o2={(int)par(c,v,"-vw",576),(int)par(c,v,"-vh",1024),LARG*.5f,cy,alt,dist,"v"};int s0=0;if(rip)s0=riprendi(rip);{const char*al=stra(c,v,"-allarga",0);if(al)allarga(al);}
  if(solo){medie();centri();attivi();luce();sprintf(nome,"%s/0000.f32",dir);immagine(o1,nome,0);return 0;}
  double a0=omp_get_wtime();for(int s=s0;s<passi;s++){double a=omp_get_wtime();f u=(s-apre)/(f)dura;f fo=1,ap=0;if(s>=apre){fo=1-liscio(0,.16f,u);ap=fap*liscio(.02f,.22f,u)*(1-liscio(.55f,1.f,u));sciogli=liscio(.0f,.62f,u)*(1+.8f*liscio(.7f,1,u));sciogliR=.34f+.5f*u;LUM3=1-.85f*liscio(.15f,.80f,u);LUM=1-.35f*liscio(.35f,1.f,u);}
    if(s>=da)dt=dtv;passo(s,fo,ap,.30f);double b=omp_get_wtime(),e=b;int fatto=0;if(s>=da&&(s-da)%ogni==0){fatto=1;luce();e=omp_get_wtime();sprintf(nome,"%s/%04d.f32",dir,(s-da)/ogni);immagine(o1,nome,s);if(verticale){sprintf(nome,"%s/v%04d.f32",dir,(s-da)/ogni);immagine(o2,nome,s);}}
    if(ogsalva&&s&&s%ogsalva==0){sprintf(nome,"%s/stato.bin.t",dir);salva(nome,s);char n2[600];sprintf(n2,"%s/stato.bin",dir);rename(nome,n2);}
    if(s%10==0||fatto){f m=0;double md=0;long at=0;for(size_t i=0;i<n;i++){f q=fabsf(VC[4*i+1]);if(q>m)m=q;md+=Dl[i];at+=AT[i];}if(s%10==0){printf("passo %d  moto %.2f s  luce %.2f  immagine %.2f  vmax %.3f  cfl %.2f  fumo %.4f  attivi %.0f%%  tot %.0f s\n",s,b-a,e-b,omp_get_wtime()-e,m,m*dt/h,md/n,100.*at/n,omp_get_wtime()-a0);fflush(stdout);}}}
  return 0;}
