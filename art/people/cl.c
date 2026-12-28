// 布料（XPBD，小步長）與貼圖用的三角形填色
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define F static inline
static int *hs=0,*hl=0,*hc=0;static int HN=0,HC=0;
F unsigned hk(int x,int y,int z,int m){return ((unsigned)(x*92837111)^(unsigned)(y*689287499)^(unsigned)(z*283923481))&m;}
static void grid(int n,const float*X,float c){int m=1;while(m<n*2)m<<=1;if(m>HC){HC=m;hs=realloc(hs,(m+2)*4);}if(n>HN){HN=n;hl=realloc(hl,n*4);hc=realloc(hc,n*4);}memset(hs,0,(m+2)*4);for(int i=0;i<n;i++){unsigned k=hk((int)floorf(X[i*3]/c),(int)floorf(X[i*3+1]/c),(int)floorf(X[i*3+2]/c),m-1);hc[i]=k;hs[k+1]++;}for(int i=0;i<m;i++)hs[i+1]+=hs[i];for(int i=n-1;i>=0;i--){}
 static int*t=0;static int tn=0;if(m+1>tn){tn=m+1;t=realloc(t,tn*4);}memcpy(t,hs,(m+1)*4);for(int i=0;i<n;i++)hl[t[hc[i]]++]=i;hs[m+1]=m-1;}
// 找最近的身體點
static int *bs=0,*bl=0;static int BM=0;
static void bgrid(int n,const float*X,float c){int m=1;while(m<n*2)m<<=1;bs=realloc(bs,(m+2)*4);bl=realloc(bl,n*4);int*k=malloc(n*4),*t=malloc((m+1)*4);memset(bs,0,(m+2)*4);for(int i=0;i<n;i++){k[i]=hk((int)floorf(X[i*3]/c),(int)floorf(X[i*3+1]/c),(int)floorf(X[i*3+2]/c),m-1);bs[k[i]+1]++;}for(int i=0;i<m;i++)bs[i+1]+=bs[i];memcpy(t,bs,(m+1)*4);for(int i=0;i<n;i++)bl[t[k[i]]++]=i;BM=m-1;free(k);free(t);}
void frame(int n,float*X,float*V,const float*W,const float*U,int nc,const int*C,const float*R,const float*K,int nb,const float*B0,const float*B1,const float*N0,const float*N1,int np,const int*PI_,const float*P1,int sub,float fdt,float grav,float th,float mu,float self,float drag,float vmax,float mus,int dir){
 float h=fdt/sub;const float cs=.03f;int*nn=malloc(n*4*sizeof(int));float*bm=malloc(nb*12);for(int i=0;i<nb*3;i++)bm[i]=.5f*(B0[i]+B1[i]);bgrid(nb,bm,cs);
 for(int i=0;i<n;i++){float bd[4]={1e9f,1e9f,1e9f,1e9f};int*q=nn+i*4;q[0]=q[1]=q[2]=q[3]=-1;int cx=floorf(X[i*3]/cs),cy=floorf(X[i*3+1]/cs),cz=floorf(X[i*3+2]/cs);unsigned seen[27];int ns=0;
  for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(int c=-1;c<2;c++){unsigned k=hk(cx+a,cy+b,cz+c,BM);int dup=0;for(int s=0;s<ns;s++)if(seen[s]==k)dup=1;if(dup)continue;seen[ns++]=k;for(int e=bs[k];e<bs[k+1];e++){int j=bl[e];float dx=X[i*3]-bm[j*3],dy=X[i*3+1]-bm[j*3+1],dz=X[i*3+2]-bm[j*3+2],d=dx*dx+dy*dy+dz*dz;if(d<bd[3]){int s=3;while(s>0&&bd[s-1]>d){bd[s]=bd[s-1];q[s]=q[s-1];s--;}bd[s]=d;q[s]=j;}}}
  if(bd[0]>.05f*.05f)q[0]=-1;}
 free(bm);float*P=malloc(n*12);float*O=malloc(np*12+12);for(int i=0;i<np;i++)for(int k=0;k<3;k++)O[i*3+k]=X[PI_[i]*3+k];
 for(int s=0;s<sub;s++){float t=(s+1.f)/sub;memcpy(P,X,n*12);float dk=expf(-drag*h);
  for(int i=0;i<n;i++){if(W[i]==0)continue;float*v=V+i*3;v[1]-=grav*h;v[0]*=dk;v[1]*=dk;v[2]*=dk;float l=sqrtf(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]);if(l>vmax){l=vmax/l;v[0]*=l;v[1]*=l;v[2]*=l;}X[i*3]+=v[0]*h;X[i*3+1]+=v[1]*h;X[i*3+2]+=v[2]*h;}
  for(int i=0;i<np;i++)for(int k=0;k<3;k++)X[PI_[i]*3+k]=O[i*3+k]+(P1[i*3+k]-O[i*3+k])*t;
  float ih2=1.f/(h*h);int fw=(s+dir)&1;
  for(int q=0;q<nc;q++){int c=fw?q:nc-1-q;int a=C[c*2],b=C[c*2+1];float wa=W[a],wb=W[b],w=wa+wb;if(w==0)continue;float*p=X+a*3,*r=X+b*3;float dx=p[0]-r[0],dy=p[1]-r[1],dz=p[2]-r[2],l=sqrtf(dx*dx+dy*dy+dz*dz)+1e-9f;float e=l-R[c];float g=-e/(w+K[c]*ih2)/l;p[0]+=dx*g*wa;p[1]+=dy*g*wa;p[2]+=dz*g*wa;r[0]-=dx*g*wb;r[1]-=dy*g*wb;r[2]-=dz*g*wb;}
  // 衣服之間
  if(self>0){grid(n,X,self);int m=hs[0]*0;(void)m;int M=1;while(M<n*2)M<<=1;M--;
   for(int i=0;i<n;i++){float*p=X+i*3;int cx=floorf(p[0]/self),cy=floorf(p[1]/self),cz=floorf(p[2]/self);
    for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(int c=-1;c<2;c++){unsigned k=hk(cx+a,cy+b,cz+c,M);for(int e=hs[k];e<hs[k+1];e++){int j=hl[e];if(j<=i)continue;float*r=X+j*3;float dx=p[0]-r[0],dy=p[1]-r[1],dz=p[2]-r[2],d=dx*dx+dy*dy+dz*dz;if(d>=self*self||d<1e-12f)continue;float w=W[i]+W[j];if(w==0)continue;float mx=U[i*3]-U[j*3],my=U[i*3+1]-U[j*3+1],mz=U[i*3+2]-U[j*3+2],rd=mx*mx+my*my+mz*mz;float md=self;if(rd<self*self*4){if(d>rd*.5f)continue;md=sqrtf(rd)*.7f;}
      d=sqrtf(d);if(d>=md)continue;float g=(md-d)/d/w;float ga=g*W[i],gb=g*W[j];p[0]+=dx*ga;p[1]+=dy*ga;p[2]+=dz*ga;r[0]-=dx*gb;r[1]-=dy*gb;r[2]-=dz*gb;
      // 摩擦
      float vx=(p[0]-P[i*3])-(r[0]-P[j*3]),vy=(p[1]-P[i*3+1])-(r[1]-P[j*3+1]),vz=(p[2]-P[i*3+2])-(r[2]-P[j*3+2]);float fa=mus*W[i]/w,fb=mus*W[j]/w;p[0]-=vx*fa;p[1]-=vy*fa;p[2]-=vz*fa;r[0]+=vx*fb;r[1]+=vy*fb;r[2]+=vz*fb;}}}}
  // 身體與地面
  for(int i=0;i<n;i++){if(W[i]==0)continue;float*p=X+i*3;if(p[1]<th){p[1]=th;p[0]-=(p[0]-P[i*3])*.6f;p[2]-=(p[2]-P[i*3+2])*.6f;}const int*q=nn+i*4;if(q[0]<0)continue;float bd=1e9f;int bj=-1;float bp[3],bn[3];
   for(int k=0;k<4;k++){int j=q[k];if(j<0)break;float a[3];for(int c=0;c<3;c++)a[c]=B0[j*3+c]+(B1[j*3+c]-B0[j*3+c])*t;float dx=p[0]-a[0],dy=p[1]-a[1],dz=p[2]-a[2],d=dx*dx+dy*dy+dz*dz;if(d<bd){bd=d;bj=j;}}
   float n0[3];for(int c=0;c<3;c++)n0[c]=N0[bj*3+c]+(N1[bj*3+c]-N0[bj*3+c])*t;float ws=0,cp[3]={0,0,0},cn[3]={0,0,0};
   for(int k=0;k<4;k++){int j=q[k];if(j<0)break;float a[3],m[3];for(int c=0;c<3;c++){a[c]=B0[j*3+c]+(B1[j*3+c]-B0[j*3+c])*t;m[c]=N0[j*3+c]+(N1[j*3+c]-N0[j*3+c])*t;}if(m[0]*n0[0]+m[1]*n0[1]+m[2]*n0[2]<.45f)continue;float dx=p[0]-a[0],dy=p[1]-a[1],dz=p[2]-a[2],w=1.f/(dx*dx+dy*dy+dz*dz+1e-6f);ws+=w;for(int c=0;c<3;c++){cp[c]+=a[c]*w;cn[c]+=m[c]*w;}}
   float l=1.f/(sqrtf(cn[0]*cn[0]+cn[1]*cn[1]+cn[2]*cn[2])+1e-9f);for(int c=0;c<3;c++){bp[c]=cp[c]/ws;bn[c]=cn[c]*l;}
   float dd=(p[0]-bp[0])*bn[0]+(p[1]-bp[1])*bn[1]+(p[2]-bp[2])*bn[2];if(dd<th){float g=th-dd;if(g>.03f)g=.03f;p[0]+=bn[0]*g;p[1]+=bn[1]*g;p[2]+=bn[2]*g;float ux=(p[0]-P[i*3])-(B1[bj*3]-B0[bj*3])/sub,uy=(p[1]-P[i*3+1])-(B1[bj*3+1]-B0[bj*3+1])/sub,uz=(p[2]-P[i*3+2])-(B1[bj*3+2]-B0[bj*3+2])/sub;float un=ux*bn[0]+uy*bn[1]+uz*bn[2];ux-=un*bn[0];uy-=un*bn[1];uz-=un*bn[2];float ul=sqrtf(ux*ux+uy*uy+uz*uz)+1e-9f;float f=mu*(g+2e-5f)/ul;if(f>1)f=1;p[0]-=ux*f;p[1]-=uy*f;p[2]-=uz*f;}}
  for(int i=0;i<n*3;i++)V[i]=(X[i]-P[i])/h;for(int i=0;i<n;i++)if(W[i]==0)V[i*3]=V[i*3+1]=V[i*3+2]=0;}
 free(nn);free(P);free(O);}
// 三角形填色（邊緣向外多畫一點）
void ras(int H,int Wd,int ch,float*img,unsigned char*mk,int nt,const float*uv,const float*A,float pad){
 for(int t=0;t<nt;t++){const float*p=uv+t*6;const float*a=A+t*3*ch;float x0=fminf(p[0],fminf(p[2],p[4])),x1=fmaxf(p[0],fmaxf(p[2],p[4])),y0=fminf(p[1],fminf(p[3],p[5])),y1=fmaxf(p[1],fmaxf(p[3],p[5]));int X0=floorf(x0-pad),X1=ceilf(x1+pad),Y0=floorf(y0-pad),Y1=ceilf(y1+pad);if(X0<0)X0=0;if(Y0<0)Y0=0;if(X1>Wd-1)X1=Wd-1;if(Y1>H-1)Y1=H-1;
  float d=(p[3]-p[5])*(p[0]-p[4])+(p[4]-p[2])*(p[1]-p[5]);if(fabsf(d)<1e-9f)continue;
  float la=sqrtf((p[3]-p[5])*(p[3]-p[5])+(p[4]-p[2])*(p[4]-p[2]))/fabsf(d),lb=sqrtf((p[5]-p[1])*(p[5]-p[1])+(p[0]-p[4])*(p[0]-p[4]))/fabsf(d);float dc=sqrtf((p[0]-p[2])*(p[0]-p[2])+(p[1]-p[3])*(p[1]-p[3]))/fabsf(d);
  for(int y=Y0;y<=Y1;y++)for(int x=X0;x<=X1;x++){float px=x+.5f,py=y+.5f;float u=((p[3]-p[5])*(px-p[4])+(p[4]-p[2])*(py-p[5]))/d,v=((p[5]-p[1])*(px-p[4])+(p[0]-p[4])*(py-p[5]))/d,w=1-u-v;if(u<-pad*la||v<-pad*lb||w<-pad*dc)continue;int in=u>=-1e-4f&&v>=-1e-4f&&w>=-1e-4f;unsigned char*m=mk+y*Wd+x;if(!in&&*m)continue;if(in&&*m==2&&0)continue;float*o=img+(y*Wd+x)*ch;for(int c=0;c<ch;c++)o[c]=u*a[c]+v*a[ch+c]+w*a[ch*2+c];*m=in?2:1;}}}
