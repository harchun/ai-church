// 方向一致的馬賽克小磚：以旋轉後的方形距離做 Lloyd。gcc -O3 -march=native -ffast-math -shared -fPIC -fopenmp tess.c -o tess.so -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
void tess(int W,int H,const float*th,int n,float*cx,float*cy,float s,int it,int*lab,float*gap){int g=(int)ceilf(s*1.6f),gw=W/g+3,gh=H/g+3;int*hd=malloc(sizeof(int)*gw*gh),*nx=malloc(sizeof(int)*n);float*ca=malloc(4*n),*sa=malloc(4*n);double*sx=malloc(8*n),*sy=malloc(8*n);int*ct=malloc(4*n);
for(int q=0;q<=it;q++){for(int i=0;i<gw*gh;i++)hd[i]=-1;for(int i=0;i<n;i++){int x=(int)cx[i],y=(int)cy[i];x=x<0?0:x>=W?W-1:x;y=y<0?0:y>=H?H-1:y;float t=th[y*W+x];ca[i]=cosf(t);sa[i]=sinf(t);int b=(y/g+1)*gw+x/g+1;nx[i]=hd[b];hd[b]=i;}
#pragma omp parallel for schedule(dynamic,16)
for(int y=0;y<H;y++)for(int x=0;x<W;x++){int gx=x/g+1,gy=y/g+1,b1=-1;float d1=1e9,d2=1e9;for(int j=gy-1;j<=gy+1;j++)for(int i=gx-1;i<=gx+1;i++){if(i<0||j<0||i>=gw||j>=gh)continue;for(int k=hd[j*gw+i];k>=0;k=nx[k]){float dx=x+.5f-cx[k],dy=y+.5f-cy[k],u=fabsf(dx*ca[k]+dy*sa[k]),v=fabsf(-dx*sa[k]+dy*ca[k]),d=(u>v?u:v)+.18f*(u<v?u:v);if(d<d1){d2=d1;d1=d;b1=k;}else if(d<d2)d2=d;}}lab[y*W+x]=b1;gap[y*W+x]=d2-d1;}
if(q==it)break;memset(sx,0,8*n);memset(sy,0,8*n);memset(ct,0,4*n);for(int y=0;y<H;y++)for(int x=0;x<W;x++){int k=lab[y*W+x];if(k<0)continue;sx[k]+=x+.5;sy[k]+=y+.5;ct[k]++;}for(int i=0;i<n;i++)if(ct[i]){cx[i]=sx[i]/ct[i];cy[i]=sy[i]/ct[i];}}
free(hd);free(nx);free(ca);free(sa);free(sx);free(sy);free(ct);}
