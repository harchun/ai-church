// 正交深度圖與遮蔽。gcc -O3 -march=native -ffast-math -shared -fPIC -fopenmp rast.c -o rast.so -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
// tri: n*9 (x,y,z) 像素座標；zb: H*W；id 可為 NULL
void rast(const float*t,int n,float*zb,int W,int H){for(int q=0;q<n;q++){const float*a=t+q*9,*b=a+3,*c=a+6;float x0=fminf(a[0],fminf(b[0],c[0])),x1=fmaxf(a[0],fmaxf(b[0],c[0])),y0=fminf(a[1],fminf(b[1],c[1])),y1=fmaxf(a[1],fmaxf(b[1],c[1]));int i0=(int)floorf(x0),i1=(int)ceilf(x1),j0=(int)floorf(y0),j1=(int)ceilf(y1);if(i0<0)i0=0;if(j0<0)j0=0;if(i1>W-1)i1=W-1;if(j1>H-1)j1=H-1;if(i0>i1||j0>j1)continue;float d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);if(fabsf(d)<1e-9)continue;float k=1/d;for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){float px=i+.5f,py=j+.5f,u=((b[0]-px)*(c[1]-py)-(b[1]-py)*(c[0]-px))*k,v=((c[0]-px)*(a[1]-py)-(c[1]-py)*(a[0]-px))*k,w=1-u-v;if(u<-1e-4f||v<-1e-4f||w<-1e-4f)continue;float z=u*a[2]+v*b[2]+w*c[2];float*p=zb+j*W+i;if(z>*p)*p=z;}}}
// 同上，順便記下是哪一塊（顏色用）
void rastid(const float*t,const int*id,int n,float*zb,int*ib,float*nb,int W,int H){for(int q=0;q<n;q++){const float*a=t+q*9,*b=a+3,*c=a+6;float x0=fminf(a[0],fminf(b[0],c[0])),x1=fmaxf(a[0],fmaxf(b[0],c[0])),y0=fminf(a[1],fminf(b[1],c[1])),y1=fmaxf(a[1],fmaxf(b[1],c[1]));int i0=(int)floorf(x0),i1=(int)ceilf(x1),j0=(int)floorf(y0),j1=(int)ceilf(y1);if(i0<0)i0=0;if(j0<0)j0=0;if(i1>W-1)i1=W-1;if(j1>H-1)j1=H-1;if(i0>i1||j0>j1)continue;float d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);if(fabsf(d)<1e-9)continue;float k=1/d;for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){float px=i+.5f,py=j+.5f,u=((b[0]-px)*(c[1]-py)-(b[1]-py)*(c[0]-px))*k,v=((c[0]-px)*(a[1]-py)-(c[1]-py)*(a[0]-px))*k,w=1-u-v;if(u<-1e-4f||v<-1e-4f||w<-1e-4f)continue;float z=u*a[2]+v*b[2]+w*c[2];int p=j*W+i;if(z>zb[p]){zb[p]=z;ib[p]=id[q];}}}}
// 地平線遮蔽：高度 h（像素單位），R 最大半徑（像素），nd 方向數
void ao(const float*h,float*o,int W,int H,float R,int nd,int ns){
#pragma omp parallel for schedule(dynamic,8)
for(int j=0;j<H;j++)for(int i=0;i<W;i++){float h0=h[j*W+i],s=0;for(int d=0;d<nd;d++){float a=(d+.5f*((i*7+j*13)&1))/nd*6.2831853f,cx=cosf(a),cy=sinf(a),mx=0;for(int k=1;k<=ns;k++){float r=R*powf((k-.3f*((i*5+j*3)&3)/3.f)/ns,1.7f);if(r<1)r=k*.7f+.3f;int x=(int)(i+cx*r+.5f),y=(int)(j+cy*r+.5f);if(x<0||y<0||x>=W||y>=H)break;float t=(h[y*W+x]-h0)/r;t*=1-.6f*r/R;if(t>mx)mx=t;}s+=1-mx/sqrtf(1+mx*mx);}o[j*W+i]=s/nd;}}
