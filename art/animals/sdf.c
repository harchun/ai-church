// 隱函數雕塑：平滑聯集的橢圓管、橢球、圓錐膠囊與掃描體素；稀疏取樣、surface nets
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
typedef float f;
typedef struct{int type,op,s0,n;f k;f a[16];int grid;}Pr; // type 0 loft 1 ellipsoid 2 capsule 3 grid ; op 0 union 1 subtract
// loft sample: cx cy cz  tx ty tz  sx sy sz(side)  nx ny nz(dorsal)  rx ru rd  t
#define LS 16
static inline f mn(f a,f b){return a<b?a:b;} static inline f mx(f a,f b){return a>b?a:b;}
static inline f ell(f x,f y,f z,f a,f b,f c){f px=x/a,py=y/b,pz=z/c;f k0=sqrtf(px*px+py*py+pz*pz);f qx=px/a,qy=py/b,qz=pz/c;f k1=sqrtf(qx*qx+qy*qy+qz*qz);if(k1<1e-9f)return -mn(a,mn(b,c));return k0*(k0-1.f)/k1;}
static f loft(const f*S,int n,const f*P,f*tt){f best=1e30f;int bi=0;f bt=0;for(int i=0;i<n-1;i++){const f*A=S+i*LS,*B=A+LS;f dx=B[0]-A[0],dy=B[1]-A[1],dz=B[2]-A[2],px=P[0]-A[0],py=P[1]-A[1],pz=P[2]-A[2];f L=dx*dx+dy*dy+dz*dz,t=(px*dx+py*dy+pz*dz)/(L+1e-12f);t=t<0?0:t>1?1:t;f ex=px-dx*t,ey=py-dy*t,ez=pz-dz*t,d=ex*ex+ey*ey+ez*ez;f r=(A[12]*(1-t)+B[12]*t);d=sqrtf(d)-r*.0f;if(d<best){best=d;bi=i;bt=t;}}
 const f*A=S+bi*LS,*B=A+LS;f t=bt,q[LS];for(int j=0;j<LS;j++)q[j]=A[j]*(1-t)+B[j]*t;f dx=P[0]-q[0],dy=P[1]-q[1],dz=P[2]-q[2];f a=dx*q[3]+dy*q[4]+dz*q[5],x=dx*q[6]+dy*q[7]+dz*q[8],y=dx*q[9]+dy*q[10]+dz*q[11];if(tt)*tt=q[15];f rn=y>0?q[13]:q[14];
 int end=(bi==0&&t<=0)||(bi==n-2&&t>=1);if(!end)a=0;f re=mn(q[12],.5f*(q[13]+q[14]))*.9f;return ell(x,y,a,mx(q[12],1e-4f),mx(rn,1e-4f),mx(re,1e-4f));}
typedef struct{f*v;int n[3];f o[3],h;}Gr;
static Gr GR[8];
void setgrid(int i,f*v,int nx,int ny,int nz,f ox,f oy,f oz,f h){GR[i].v=v;GR[i].n[0]=nx;GR[i].n[1]=ny;GR[i].n[2]=nz;GR[i].o[0]=ox;GR[i].o[1]=oy;GR[i].o[2]=oz;GR[i].h=h;}
static f gsamp(const Gr*g,f x,f y,f z){f p[3]={(x-g->o[0])/g->h,(y-g->o[1])/g->h,(z-g->o[2])/g->h},out=0;int i[3];f w[3];for(int a=0;a<3;a++){f c=p[a];if(c<0){out+=c*c;c=0;}if(c>g->n[a]-1.001f){f e=c-(g->n[a]-1.001f);out+=e*e;c=g->n[a]-1.001f;}i[a]=(int)c;w[a]=c-i[a];}
 int NX=g->n[0],NY=g->n[1];
#define V(a,b,c) g->v[(size_t)(i[2]+c)*NX*NY+(size_t)(i[1]+b)*NX+i[0]+a]
 f r=0;for(int c=0;c<2;c++)for(int b=0;b<2;b++)for(int a=0;a<2;a++)r+=V(a,b,c)*(a?w[0]:1-w[0])*(b?w[1]:1-w[1])*(c?w[2]:1-w[2]);return r+sqrtf(out)*g->h;}
static f prim(const Pr*q,const f*S,const f*P,f*t){if(t)*t=0;switch(q->type){case 0:return loft(S+q->s0*LS,q->n,P,t);case 1:{const f*a=q->a;f dx=P[0]-a[0],dy=P[1]-a[1],dz=P[2]-a[2];return ell(dx*a[3]+dy*a[4]+dz*a[5],dx*a[6]+dy*a[7]+dz*a[8],dx*a[9]+dy*a[10]+dz*a[11],a[12],a[13],a[14]);}
 case 2:{const f*a=q->a;f dx=a[3]-a[0],dy=a[4]-a[1],dz=a[5]-a[2],px=P[0]-a[0],py=P[1]-a[1],pz=P[2]-a[2];f h=(px*dx+py*dy+pz*dz)/(dx*dx+dy*dy+dz*dz+1e-12f);h=h<0?0:h>1?1:h;if(t)*t=h;px-=dx*h;py-=dy*h;pz-=dz*h;return sqrtf(px*px+py*py+pz*pz)-(a[6]+(a[7]-a[6])*h);}
 case 3:{const f*a=q->a;// 旋轉平移縮放後取樣
  f dx=P[0]-a[0],dy=P[1]-a[1],dz=P[2]-a[2];f x=(dx*a[3]+dy*a[4]+dz*a[5])/a[12],y=(dx*a[6]+dy*a[7]+dz*a[8])/a[12],z=(dx*a[9]+dy*a[10]+dz*a[11])/a[12];return gsamp(&GR[q->grid],x,y,z)*a[12];}}return 1e9f;}
static inline f smin(f a,f b,f k){if(k<=0)return mn(a,b);f h=mx(k-fabsf(a-b),0.f)/k;return mn(a,b)-h*h*h*k*(1.f/6.f);}
static f field(const Pr*Q,int nq,const f*S,const f*P){f F=1e6f;for(int i=0;i<nq;i++){const Pr*q=Q+i;f d=prim(q,S,P,0);if(q->op==0)F=smin(F,d,q->k);else F=-smin(-F,d,q->k);}return F;}
void evalp(const Pr*Q,int nq,const f*S,const f*P,int n,f*out){
#pragma omp parallel for schedule(dynamic,512)
 for(int i=0;i<n;i++)out[i]=field(Q,nq,S,P+i*3);}
void parts(const Pr*Q,int nq,const f*S,const f*P,int n,f*D,f*Tt){
#pragma omp parallel for schedule(dynamic,256)
 for(int i=0;i<n;i++)for(int j=0;j<nq;j++)D[(size_t)i*nq+j]=prim(Q+j,S,P+i*3,&Tt[(size_t)i*nq+j]);}
// dense grid with coarse culling
void grid(const Pr*Q,int nq,const f*S,const f*o,f h,int nx,int ny,int nz,f*G){const int B=8;int bx=(nx+B-1)/B,by=(ny+B-1)/B,bz=(nz+B-1)/B;f R=h*B*.5f*1.7321f*2.2f;
#pragma omp parallel for schedule(dynamic,1) collapse(2)
 for(int c=0;c<bz;c++)for(int b=0;b<by;b++)for(int a=0;a<bx;a++){f P[3]={o[0]+h*(a*B+B*.5f),o[1]+h*(b*B+B*.5f),o[2]+h*(c*B+B*.5f)};f d=field(Q,nq,S,P);int act=fabsf(d)<R;for(int k=c*B;k<nz&&k<(c+1)*B;k++)for(int j=b*B;j<ny&&j<(b+1)*B;j++)for(int i=a*B;i<nx&&i<(a+1)*B;i++){size_t id=((size_t)k*ny+j)*nx+i;if(act){f p[3]={o[0]+h*i,o[1]+h*j,o[2]+h*k};G[id]=field(Q,nq,S,p);}else G[id]=d>0?1.f:-1.f;}}}
// surface nets
int nets(const f*G,int nx,int ny,int nz,const f*o,f h,f*V,int maxv,int*I,int maxi,int*ni){int*id=malloc(sizeof(int)*(size_t)nx*ny*nz);int nv=0,n=0;
#define g(i,j,k) G[((size_t)(k)*ny+(j))*nx+(i)]
 for(int k=0;k<nz-1;k++)for(int j=0;j<ny-1;j++)for(int i=0;i<nx-1;i++){size_t c=((size_t)k*ny+j)*nx+i;id[c]=-1;f v[8];int m=0;for(int q=0;q<8;q++){v[q]=g(i+(q&1),j+((q>>1)&1),k+(q>>2));if(v[q]<0)m|=1<<q;}if(m==0||m==255)continue;f p[3]={0,0,0};int e=0;for(int a=0;a<8;a++)for(int d=0;d<3;d++){int b=a|(1<<d);if(b==a)continue;if((v[a]<0)==(v[b]<0))continue;f t=v[a]/(v[a]-v[b]);f x[3]={(f)(a&1),(f)((a>>1)&1),(f)(a>>2)};x[d]+=t;p[0]+=x[0];p[1]+=x[1];p[2]+=x[2];e++;}if(nv>=maxv){free(id);return -1;}V[nv*3]=o[0]+h*(i+p[0]/e);V[nv*3+1]=o[1]+h*(j+p[1]/e);V[nv*3+2]=o[2]+h*(k+p[2]/e);id[c]=nv++;}
 for(int k=1;k<nz-1;k++)for(int j=1;j<ny-1;j++)for(int i=1;i<nx-1;i++){f a=g(i,j,k);for(int d=0;d<3;d++){f b=d==0?g(i+1,j,k):d==1?g(i,j+1,k):g(i,j,k+1);if((a<0)==(b<0))continue;int q[4];
#define C(x,y,z) id[((size_t)(z)*ny+(y))*nx+(x)]
 if(d==0){q[0]=C(i,j-1,k-1);q[1]=C(i,j,k-1);q[2]=C(i,j,k);q[3]=C(i,j-1,k);}else if(d==1){q[0]=C(i-1,j,k-1);q[1]=C(i-1,j,k);q[2]=C(i,j,k);q[3]=C(i,j,k-1);}else{q[0]=C(i-1,j-1,k);q[1]=C(i,j-1,k);q[2]=C(i,j,k);q[3]=C(i-1,j,k);}
 if(q[0]<0||q[1]<0||q[2]<0||q[3]<0)continue;if(n+6>maxi){free(id);return -2;}if(a<0){I[n++]=q[0];I[n++]=q[1];I[n++]=q[2];I[n++]=q[0];I[n++]=q[2];I[n++]=q[3];}else{I[n++]=q[0];I[n++]=q[2];I[n++]=q[1];I[n++]=q[0];I[n++]=q[3];I[n++]=q[2];}}}
 free(id);*ni=n;return nv;}
