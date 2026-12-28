// 體積雲天空：離線計算，輸出 日光(3 個太陽高度)、環境光、透光率
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <pthread.h>
#define PI 3.14159265f
static int W=2048,H=341,NT=2;static float EMIN=-1.5f,PW=1.7f;
static float *OUT[6];
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static inline float mixf(float a,float b,float t){return a+(b-a)*t;}
static inline float remap(float v,float a,float b,float c,float d){return c+(v-a)/(b-a)*(d-c);}
static unsigned hsh(unsigned x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static float rnd3(int x,int y,int z,int s){return (hsh((unsigned)(x*73856093)^(unsigned)(y*19349663)^(unsigned)(z*83492791)^(unsigned)(s*2654435761u))&0xffffff)/16777215.f;}
static float grad(int x,int y,int z,int s,float fx,float fy,float fz){unsigned h=hsh((unsigned)(x*73856093)^(unsigned)(y*19349663)^(unsigned)(z*83492791)^(unsigned)(s*961748941u))&15;float u=h<8?fx:fy,v=h<4?fy:(h==12||h==14)?fx:fz;return ((h&1)?-u:u)+((h&2)?-v:v);}
#define MD(a,n) (((a)%(n)+(n))%(n))
static float perlin(float x,float y,float z,int P,int s){int X=floorf(x),Y=floorf(y),Z=floorf(z);float fx=x-X,fy=y-Y,fz=z-Z;float u=fx*fx*fx*(fx*(fx*6-15)+10),v=fy*fy*fy*(fy*(fy*6-15)+10),w=fz*fz*fz*(fz*(fz*6-15)+10);float r[8];for(int i=0;i<8;i++){int a=i&1,b=i>>1&1,c=i>>2&1;r[i]=grad(MD(X+a,P),MD(Y+b,P),MD(Z+c,P),s,fx-a,fy-b,fz-c);}
 float a=mixf(mixf(r[0],r[1],u),mixf(r[2],r[3],u),v),b=mixf(mixf(r[4],r[5],u),mixf(r[6],r[7],u),v);return mixf(a,b,w);}
static float worley(float x,float y,float z,int P,int s){int X=floorf(x),Y=floorf(y),Z=floorf(z);float m=9;for(int c=-1;c<2;c++)for(int b=-1;b<2;b++)for(int a=-1;a<2;a++){int i=MD(X+a,P),j=MD(Y+b,P),k=MD(Z+c,P);float dx=X+a+rnd3(i,j,k,s)-x,dy=Y+b+rnd3(i,j,k,s+1)-y,dz=Z+c+rnd3(i,j,k,s+2)-z;float d=dx*dx+dy*dy+dz*dz;if(d<m)m=d;}return 1-cl(sqrtf(m),0,1);}
#define NB 128
#define ND 64
static float *B,*Dn;
static float wf(float x,float y,float z,int f,int s){return worley(x*f,y*f,z*f,f,s)*.625f+worley(x*f*2,y*f*2,z*f*2,f*2,s+7)*.25f+worley(x*f*4,y*f*4,z*f*4,f*4,s+13)*.125f;}
static void *mkn(void*q){long t=(long)q;for(int k=t;k<NB;k+=NT)for(int j=0;j<NB;j++)for(int i=0;i<NB;i++){float x=(i+.5f)/NB,y=(j+.5f)/NB,z=(k+.5f)/NB;float p=0,a=1,n=0;for(int o=0,f=4;o<6;o++,f*=2){p+=a*perlin(x*f,y*f,z*f,f,o*3+1);n+=a;a*=.55f;}p=cl(p/n*1.35f*.5f+.5f,0,1);float w=wf(x,y,z,4,21);float pw=remap(p,0,1,w,1);pw=cl(remap(p,1-w*1.0f-.0f,1,0,1)*.45f+pw*.55f,0,1);float w2=wf(x,y,z,8,57);B[(k*NB+j)*NB+i]=cl(remap(pw,(1-w2)*.42f,1,0,1),0,1);}
 for(int k=t;k<ND;k+=NT)for(int j=0;j<ND;j++)for(int i=0;i<ND;i++){float x=(i+.5f)/ND,y=(j+.5f)/ND,z=(k+.5f)/ND;Dn[(k*ND+j)*ND+i]=wf(x,y,z,4,91);}return 0;}
static inline float samp(const float*T,int N,float x,float y,float z){x*=N;y*=N;z*=N;int X=(int)floorf(x),Y=(int)floorf(y),Z=(int)floorf(z);float fx=x-X,fy=y-Y,fz=z-Z;int m=N-1,x0=X&m,x1=(X+1)&m,y0=Y&m,y1=(Y+1)&m,z0=Z&m,z1=(Z+1)&m;
 const float*a=T+(z0*N+y0)*N,*b=T+(z0*N+y1)*N,*c=T+(z1*N+y0)*N,*d=T+(z1*N+y1)*N;
 float p=mixf(mixf(a[x0],a[x1],fx),mixf(b[x0],b[x1],fx),fy),q=mixf(mixf(c[x0],c[x1],fx),mixf(d[x0],d[x1],fx),fy);return mixf(p,q,fz);}
static float vn2(float x,float y,int s){int X=floorf(x),Y=floorf(y);float fx=x-X,fy=y-Y;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);return mixf(mixf(rnd3(X,Y,0,s),rnd3(X+1,Y,0,s),fx),mixf(rnd3(X,Y+1,0,s),rnd3(X+1,Y+1,0,s),fx),fy);}
static float fb2(float x,float y,int s,int o){float v=0,a=.5f,n=0;for(int i=0;i<o;i++){v+=a*vn2(x,y,s+i);n+=a;a*=.5f;x=x*2.03f+3.1f;y=y*2.03f+7.7f;}return v/n;}
static const float RP=600.f,BASE=1.0f,TOP=4.7f;
/* 雲量分布：四周地平線有成群的積雲，頭頂留出藍天 */
#define WN 1024
#define WS 80.f
static float *Wc,*Wt;
static void mkw(){for(int j=0;j<WN;j++)for(int i=0;i<WN;i++){float x=((i+.5f)/WN-.5f)*WS,z=((j+.5f)/WN-.5f)*WS,r=sqrtf(x*x+z*z),a=atan2f(x,z);
 float c=fb2(x*.165f+11,z*.165f+4,5,4),big=fb2(x*.05f+2,z*.05f+9,31,3);
 float v=ss(.44f,.68f,c)*.75f+ss(.42f,.7f,big)*.45f-.10f; v*=mixf(.55f,1.18f,ss(2.0f,10.f,r));
 /* 主角雲：教堂後方偏左、十戒山後方、海面 */
 const float P[7][4]={{2.66f,13.5f,3.6f,.95f},{-2.62f,14.5f,3.9f,.95f},{2.0f,17,4.0f,.8f},{-1.62f,15,3.6f,.75f},{.35f,15,4.2f,.95f},{-.72f,17,4.2f,.8f},{1.22f,14,3.2f,.75f}};
 float ty=.20f+.32f*ss(.45f,.75f,big);
 for(int k=0;k<7;k++){float px=sinf(P[k][0])*P[k][1],pz=cosf(P[k][0])*P[k][1],d=sqrtf((x-px)*(x-px)+(z-pz)*(z-pz))/P[k][2];float g=expf(-d*d*1.4f);v+=P[k][3]*1.25f*g*(.6f+.8f*c);ty+=.86f*powf(g,1.35f)*(.72f+.5f*c);}
 Wc[j*WN+i]=cl(v,0,1.42);Wt[j*WN+i]=cl(ty,0,1);(void)a;}}
static inline float wmap(const float*T,float x,float z){x=(x/WS+.5f)*WN-.5f;z=(z/WS+.5f)*WN-.5f;if(x<0||z<0||x>WN-2||z>WN-2)return .35f;int X=x,Z=z;float fx=x-X,fz=z-Z;const float*a=T+Z*WN+X;return mixf(mixf(a[0],a[1],fx),mixf(a[WN],a[WN+1],fx),fz);}
static inline float alt(const float*p){float y=p[1]+RP;return sqrtf(p[0]*p[0]+y*y+p[2]*p[2])-RP;}
static float dens(const float*p,int det){float h=(alt(p)-BASE)/(TOP-BASE);if(h<=0||h>=1)return 0;float c=wmap(Wc,p[0],p[2]);if(c<.10f)return 0;float t=wmap(Wt,p[0],p[2]);float ht=mixf(.16f,.98f,t);float hh=h/ht;if(hh>=1)return 0;
 float g=ss(0,.055f/ht,h)*mixf(1.f,0.f,powf(cl(hh,0,1),1.8f));
 float b=samp(B,NB,p[0]*.158f,p[1]*.19f+.13f,p[2]*.158f);
 float cv=(c-.05f)*(.30f+.70f*g); float d=remap(b,1-cv,1,0,1)*cl(g*2.2f,0,1); if(d<=0)return 0;
 d*=1.35f;
 if(det){float q=samp(Dn,ND,p[0]*1.02f+h*.2f,p[1]*1.02f,p[2]*1.02f+.31f),q2=samp(Dn,ND,p[0]*3.7f,p[1]*3.7f+.2f,p[2]*3.7f);float m=q*.68f+q2*.32f;m=mixf(1-m,m,cl(h*7,0,1));d=remap(d,m*.46f*(1-.32f*cl(d,0,1)),1,0,1);if(d<=0)return 0;}
 return cl(d*2.6f,0,1)*mixf(.55f,1.f,cl(h*3,0,1));}
static const float SIG=26.f;
static inline float hg(float c,float g){float k=1+g*g-2*g*c;return (1-g*g)/(k*sqrtf(k)*4*PI);}
static float SD[3][3];
static float od(const float*p,const float*s){float o=0,t=0;static const float st[9]={.02f,.035f,.055f,.09f,.14f,.22f,.36f,.6f,1.0f};for(int i=0;i<9;i++){float m=t+st[i]*.5f;float q[3]={p[0]+s[0]*m,p[1]+s[1]*m,p[2]+s[2]*m};o+=dens(q,i<4)*st[i];t+=st[i];if(o*SIG>14)break;}return o*SIG;}
static void *row(void*q){long th=(long)q;for(int r=th;r<H;r+=NT){float v=1-(r+.5f)/H,el=(EMIN+(90-EMIN)*powf(v,PW))*PI/180;
 for(int c=0;c<W;c++){float az=((c+.5f)/W-.5f)*2*PI;float d[3]={cosf(el)*sinf(az),sinf(el),cosf(el)*cosf(az)};
 float S[3]={0,0,0},A=0,T=1;
 if(d[1]>-.03f){/* 與球殼的交點 */float by=(0+RP)*d[1],cc0=RP*RP-(RP+BASE)*(RP+BASE),cc1=RP*RP-(RP+TOP)*(RP+TOP);float t0=-by+sqrtf(by*by-cc0),t1=-by+sqrtf(by*by-cc1);if(t1>42)t1=42;
  float t=t0+rnd3(c,r,3,9)*.03f;int empty=0;float cs[3];for(int k=0;k<3;k++)cs[k]=d[0]*SD[k][0]+d[1]*SD[k][1]+d[2]*SD[k][2];
  float ph[3][3];for(int k=0;k<3;k++)for(int o=0;o<3;o++){float g=powf(.62f,o);ph[k][o]=(hg(cs[k],.62f*g)*.60f+hg(cs[k],-.18f*g)*.40f)*4*PI;}
  while(t<t1&&T>.004f){float ds=fmaxf(.022f,t*.0021f);if(empty>5)ds*=2.4f;float p[3]={d[0]*t,d[1]*t,d[2]*t};float D=dens(p,1);
   if(D>0){if(empty>5){t-=ds*.8f;empty=0;continue;}empty=0;float h=(alt(p)-BASE)/(TOP-BASE),ex=D*SIG*ds,tr=expf(-ex),w=T*(1-tr);
    float fade=expf(-t*.030f);
    for(int k=0;k<3;k++){float o=od(p,SD[k]),L=0,a=1,b=1;for(int j=0;j<3;j++){L+=a*ph[k][j]*expf(-o*b);a*=.52f;b*=.30f;}float pw=1-.55f*expf(-ex*0-D*SIG*.09f);S[k]+=w*L*pw;}
    A+=w*(.32f+.68f*ss(0,.85f,h))*(1-.35f*D)*1.0f;(void)fade;T*=tr;}
   else empty++;t+=ds;}
  if(T<.004f)T=0;
  /* 高空卷雲 */
  if(d[1]>.02f){float tc=(-by+sqrtf(by*by-(RP*RP-(RP+8.f)*(RP+8.f))));float x=d[0]*tc,z=d[2]*tc;float wx=fb2(x*.05f,z*.05f,71,3)*9;float u=(x*.82f+z*.57f)*.055f+wx*.12f,vv=(-x*.57f+z*.82f)*.21f+wx*.5f;float f=fb2(u*1.4f+3,vv,81,6),m=fb2(x*.022f+5,z*.022f+1,97,3);float cir=ss(.46f,.80f,f)*ss(.40f,.66f,m)*ss(.02f,.16f,d[1])*.55f;float w=T*cir;for(int k=0;k<3;k++)S[k]+=w*(.55f+.55f*hg(cs[k],.6f)*4*PI*.25f);A+=w*.55f;T*=1-cir;}}
 int i=r*W+c;for(int k=0;k<3;k++)OUT[k][i]=S[k];OUT[3][i]=A;OUT[4][i]=T;}
 if(th==0&&r%40==0){fprintf(stderr,"%d ",r);}}return 0;}
int main(int n,char**a){if(n>1)W=atoi(a[1]);if(n>2)H=atoi(a[2]);
 float az=atan2f(-.6810f,.3745f),E[3]={26,39.04f,9};float da[3]={0,0,-.12f};for(int k=0;k<3;k++){float e=E[k]*PI/180,z=az+da[k];SD[k][0]=cosf(e)*sinf(z);SD[k][1]=sinf(e);SD[k][2]=cosf(e)*cosf(z);fprintf(stderr,"sun %f %f %f\n",SD[k][0],SD[k][1],SD[k][2]);}
 B=malloc(NB*NB*NB*4);Dn=malloc(ND*ND*ND*4);Wc=malloc(WN*WN*4);Wt=malloc(WN*WN*4);pthread_t p[8];for(long i=0;i<NT;i++)pthread_create(&p[i],0,mkn,(void*)i);for(int i=0;i<NT;i++)pthread_join(p[i],0);mkw();
 for(int k=0;k<5;k++)OUT[k]=calloc(W*(size_t)H,4);for(long i=0;i<NT;i++)pthread_create(&p[i],0,row,(void*)i);for(int i=0;i<NT;i++)pthread_join(p[i],0);
 FILE*f=fopen("sky.f32","wb");for(int k=0;k<5;k++)fwrite(OUT[k],4,W*(size_t)H,f);fclose(f);fprintf(stderr,"done\n");return 0;}
