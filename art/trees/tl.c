// 樹冠遮蔽（體素光線行進）與多角度貼圖烘焙
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>
static float*G;static int NX,NY,NZ;static float OX,OY,OZ,CS;
void vox_init(int nx,int ny,int nz,float ox,float oy,float oz,float cs){free(G);NX=nx;NY=ny;NZ=nz;OX=ox;OY=oy;OZ=oz;CS=cs;G=calloc((size_t)nx*ny*nz,4);}
void vox_add(int n,const float*p,const float*w){for(int i=0;i<n;i++){float x=(p[i*3]-OX)/CS-.5f,y=(p[i*3+1]-OY)/CS-.5f,z=(p[i*3+2]-OZ)/CS-.5f;int a=floorf(x),b=floorf(y),c=floorf(z);float f=x-a,g=y-b,h=z-c;for(int k=0;k<8;k++){int X=a+(k&1),Y=b+(k>>1&1),Z=c+(k>>2&1);if(X<0||Y<0||Z<0||X>=NX||Y>=NY||Z>=NZ)continue;G[((size_t)Z*NY+Y)*NX+X]+=w[i]*((k&1)?f:1-f)*((k>>1&1)?g:1-g)*((k>>2&1)?h:1-h);}}}
static float smp(float x,float y,float z){x=(x-OX)/CS-.5f;y=(y-OY)/CS-.5f;z=(z-OZ)/CS-.5f;int a=(int)floorf(x),b=(int)floorf(y),c=(int)floorf(z);if(a<0||b<0||c<0||a>=NX-1||b>=NY-1||c>=NZ-1)return 0;float f=x-a,g=y-b,h=z-c;size_t i=((size_t)c*NY+b)*NX+a;size_t dy=NX,dz=(size_t)NX*NY;
#define M(u,v,t) ((u)+((v)-(u))*(t))
return M(M(M(G[i],G[i+1],f),M(G[i+dy],G[i+dy+1],f),g),M(M(G[i+dz],G[i+dz+1],f),M(G[i+dz+dy],G[i+dz+dy+1],f),g),h);}
/* 每點 64 個方向的透光率，回傳 L1 向量（a1）與平均（a0），以及往上的天空可見度 */
void vox_vis(int n,const float*p,float maxd,float*out){const int ND=64;float D[64][3];for(int i=0;i<ND;i++){float y=1-2*(i+.5f)/ND,r=sqrtf(1-y*y),a=i*2.39996323f;D[i][0]=cosf(a)*r;D[i][1]=y;D[i][2]=sinf(a)*r;}
#pragma omp parallel for schedule(dynamic,256)
for(int i=0;i<n;i++){float a0=0,v[3]={0},up=0,wu=0;for(int k=0;k<ND;k++){float t=0;for(float s=CS*.75f;s<maxd;s+=CS*(s<CS*4?.8f:1.4f)){float st=CS*(s<CS*4?.8f:1.4f);t+=smp(p[i*3]+D[k][0]*s,p[i*3+1]+D[k][1]*s,p[i*3+2]+D[k][2]*s)*st;if(t>6)break;}float T=expf(-t);a0+=T;for(int q=0;q<3;q++)v[q]+=T*D[k][q];if(D[k][1]>0){up+=T*(.3f+.7f*D[k][1]);wu+=.3f+.7f*D[k][1];}}out[i*5]=3*v[0]/ND;out[i*5+1]=3*v[1]/ND;out[i*5+2]=3*v[2]/ND;out[i*5+3]=a0/ND;out[i*5+4]=up/wu;}}
/* 烘焙：正投影、z 緩衝、超取樣 */
void bake(int nt,const uint32_t*ix,const float*P,const float*U,const float*B,const uint8_t*kind,int ntex,const uint8_t**TX,const int*TS,int naz,int nel,const float*els,float cy,float hw,float hh,int fw,int fh,int S,uint8_t*A,float*N){
int W=fw*S,H=fh*S;
#pragma omp parallel for schedule(dynamic,1)
for(int f=0;f<naz*nel;f++){int ia=f%naz,ie=f/naz;float az=ia*6.2831853f/naz,el=els[ie]*.01745329f;float V[3]={sinf(az)*cosf(el),sinf(el),cosf(az)*cosf(el)},Rr[3]={cosf(az),0,-sinf(az)},Q[3]={V[1]*Rr[2]-V[2]*Rr[1],V[2]*Rr[0]-V[0]*Rr[2],V[0]*Rr[1]-V[1]*Rr[0]};
float*Z=malloc(4*W*H);uint32_t*I=malloc(4*W*H);float*BU=malloc(8*W*H);for(int i=0;i<W*H;i++){Z[i]=-1e9;I[i]=0xffffffff;}
for(int t=0;t<nt;t++){float x[3],y[3],z[3];for(int k=0;k<3;k++){const float*p=P+3*ix[t*3+k];float a=p[0],b=p[1]-cy,c=p[2];x[k]=((a*Rr[0]+c*Rr[2])/hw*.5f+.5f)*W;y[k]=(.5f-(a*Q[0]+b*Q[1]+c*Q[2])/hh*.5f)*H;z[k]=a*V[0]+b*V[1]+c*V[2];}
float ar=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0]);if(fabsf(ar)<1e-7f)continue;int x0=fmaxf(0,floorf(fminf(x[0],fminf(x[1],x[2])))),x1=fminf(W-1,ceilf(fmaxf(x[0],fmaxf(x[1],x[2])))),y0=fmaxf(0,floorf(fminf(y[0],fminf(y[1],y[2])))),y1=fminf(H-1,ceilf(fmaxf(y[0],fmaxf(y[1],y[2]))));
int kd=kind[t],tx=kd&15,ts=TS[tx];const uint8_t*T=TX[tx];for(int Y=y0;Y<=y1;Y++)for(int X=x0;X<=x1;X++){float px=X+.5f,py=Y+.5f,w1=((px-x[0])*(y[2]-y[0])-(x[2]-x[0])*(py-y[0]))/ar,w2=((x[1]-x[0])*(py-y[0])-(px-x[0])*(y[1]-y[0]))/ar,w0=1-w1-w2;if(w0<0||w1<0||w2<0)continue;float zz=w0*z[0]+w1*z[1]+w2*z[2];int i=Y*W+X;if(zz<=Z[i])continue;
if(kd&16){const float*u0=U+2*ix[t*3],*u1=U+2*ix[t*3+1],*u2=U+2*ix[t*3+2];float u=w0*u0[0]+w1*u1[0]+w2*u2[0],v=w0*u0[1]+w1*u1[1]+w2*u2[1];int tu=(int)(u*ts),tv=(int)(v*ts);tu=tu<0?0:tu>=ts?ts-1:tu;tv=tv<0?0:tv>=ts?ts-1:tv;if(T[(tv*ts+tu)*4+3]<118)continue;}
Z[i]=zz;I[i]=t;BU[i*2]=w1;BU[i*2+1]=w2;}}
for(int Y=0;Y<fh;Y++)for(int X=0;X<fw;X++){float c[3]={0},b[3]={0};int n=0;for(int j=0;j<S;j++)for(int i=0;i<S;i++){int q=(Y*S+j)*W+X*S+i;uint32_t t=I[q];if(t==0xffffffff)continue;n++;float w1=BU[q*2],w2=BU[q*2+1],w0=1-w1-w2;const uint32_t*I3=ix+t*3;float u=w0*U[2*I3[0]]+w1*U[2*I3[1]]+w2*U[2*I3[2]],v=w0*U[2*I3[0]+1]+w1*U[2*I3[1]+1]+w2*U[2*I3[2]+1];int kd=kind[t],tx=kd&15,ts=TS[tx];if(!(kd&16)){u-=floorf(u);v-=floorf(v);}int tu=(int)(u*ts),tv=(int)(v*ts);tu=tu<0?0:tu>=ts?ts-1:tu;tv=tv<0?0:tv>=ts?ts-1:tv;const uint8_t*p=TX[tx]+(tv*ts+tu)*4;for(int k=0;k<3;k++){float g=p[k]/255.f;c[k]+=g*g;b[k]+=w0*B[3*I3[0]+k]+w1*B[3*I3[1]+k]+w2*B[3*I3[2]+k];}}
int ox=ia*fw+X,oy=ie*fh+Y,o=oy*naz*fw+ox;for(int k=0;k<3;k++){A[o*4+k]=n?(uint8_t)fminf(255,sqrtf(c[k]/n)*255+.5f):0;N[o*3+k]=n?b[k]/n:0;}A[o*4+3]=(uint8_t)(n*255/(S*S));}
free(Z);free(I);free(BU);}}
