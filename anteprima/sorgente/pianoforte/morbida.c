// profondita' «morbida»: nei punti fuori fuoco il bordo della profondita' sfuma quanto sfuma il colore. gcc -O3 -march=native -shared -fPIC -fopenmp
#include <math.h>
void morbida(const float*w,const float*r,int W,int H,float*o,int thr){
 #pragma omp parallel for schedule(dynamic,8) num_threads(thr)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){ float wp=w[y*W+x],rp=r[y*W+x]; double a=0,b=0; int R=42;
  for(int j=-R;j<=R;j++){int Y=y+j;if(Y<0||Y>=H)continue;for(int i=-R;i<=R;i++){int X=x+i;if(X<0||X>=W)continue; float d2=i*i+j*j,rq=r[Y*W+X],wq=w[Y*W+X]; if(wq<wp*.985f&&rq>rp)rq=rp; if(rq<.5f)rq=.5f; if(d2>rq*rq)continue; double k=1./(rq*rq); a+=k*wq; b+=k;}}
  o[y*W+x]=b>0?a/b:wp; }
}
