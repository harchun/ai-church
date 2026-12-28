// 隱函數雕塑 v2：平滑聯集（橢圓管 loft、橢球、圓錐膠囊、體素），區塊剔除、surface nets、網格轉距離場、毛流 LIC
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
typedef float f;
typedef struct{int type,op,s0,n;f k;f a[16];int grid;f b[4];}Pr; // type 0 loft 1 ellipsoid 2 capsule 3 grid ; op 0 union 1 subtract ; b bounding sphere
#define LS 16
// loft sample: c(3) t(3) s(3) n(3) rx ru rd  tparam
static inline f mn(f a,f b){return a<b?a:b;} static inline f mx(f a,f b){return a>b?a:b;}
static inline f ell(f x,f y,f z,f a,f b,f c){f px=x/a,py=y/b,pz=z/c;f k0=sqrtf(px*px+py*py+pz*pz);f qx=px/a,qy=py/b,qz=pz/c;f k1=sqrtf(qx*qx+qy*qy+qz*qz);if(k1<1e-9f)return -mn(a,mn(b,c));return k0*(k0-1.f)/k1;}
static f loft(const f*S,int n,const f*P,f*tt,const f*cp){f best=1e30f;int bi=0;f bt=0;f D2[256],Tq[256];for(int i=0;i<n-1;i++){const f*A=S+i*LS,*B=A+LS;f dx=B[0]-A[0],dy=B[1]-A[1],dz=B[2]-A[2],px=P[0]-A[0],py=P[1]-A[1],pz=P[2]-A[2];f L=dx*dx+dy*dy+dz*dz,t=(px*dx+py*dy+pz*dz)/(L+1e-12f);t=t<0?0:t>1?1:t;f ex=px-dx*t,ey=py-dy*t,ez=pz-dz*t,d=ex*ex+ey*ey+ez*ez;D2[i]=d;Tq[i]=i+t;if(d<best){best=d;bi=i;bt=t;}}
 int end=(bi==0&&bt<=0)||(bi==n-2&&bt>=1);f u=bi+bt;
 if(!end&&n>4){f win=mn(u,n-1-u)+1e-4f;const f*A=S+bi*LS;f r=.5f*mx(A[12],.5f*(A[13]+A[14])),is=1.f/(r*r*.30f+1e-9f),W=1e-6f,U=1e-6f*u;for(int i=0;i<n-1;i++){f q=(D2[i]-best)*is;if(q>7)continue;f k=(Tq[i]-u)/win;k=1-k*k;if(k<=0)continue;f w=expf(-q)*k*k;W+=w;U+=w*Tq[i];}u=U/W;bi=(int)u;if(bi>n-2)bi=n-2;if(bi<0)bi=0;bt=u-bi;}
 const f*A=S+bi*LS,*B=A+LS;f t=bt,q[LS];for(int j=0;j<LS;j++)q[j]=A[j]*(1-t)+B[j]*t;{const f*A0=bi>0?A-LS:A,*B1=bi<n-2?B+LS:B;f t2=t*t,t3=t2*t,h0=2*t3-3*t2+1,h1=t3-2*t2+t,h2=-2*t3+3*t2,h3=t3-t2;for(int j=0;j<15;j++){if(j==3)j=12;f ma=bi>0?.5f*(B[j]-A0[j]):B[j]-A[j],mb_=bi<n-2?.5f*(B1[j]-A[j]):B[j]-A[j];f v=h0*A[j]+h1*ma+h2*B[j]+h3*mb_;q[j]=j<3?v:mx(v,.5f*q[j]);}}
 f dx=P[0]-q[0],dy=P[1]-q[1],dz=P[2]-q[2];f a=dx*q[3]+dy*q[4]+dz*q[5],x=dx*q[6]+dy*q[7]+dz*q[8],y=dx*q[9]+dy*q[10]+dz*q[11];if(tt)*tt=q[15];f rn=y>0?q[13]:q[14];
 if(!end){f l=sqrtf(x*x+y*y),Ld=sqrtf(l*l+a*a);if(l>1e-7f){x*=Ld/l;y*=Ld/l;}else x=Ld;a=0;}f re=mn(q[12],.5f*(q[13]+q[14]))*(end&&u<1?cp[0]:cp[1]);return ell(x,y,a,mx(q[12],1e-4f),mx(rn,1e-4f),mx(re,1e-4f));}
typedef struct{f*v;int n[3];f o[3],h;}Gr;
static Gr GR[16];
void setgrid(int i,f*v,int nx,int ny,int nz,f ox,f oy,f oz,f h){GR[i].v=v;GR[i].n[0]=nx;GR[i].n[1]=ny;GR[i].n[2]=nz;GR[i].o[0]=ox;GR[i].o[1]=oy;GR[i].o[2]=oz;GR[i].h=h;}
static f gsamp(const Gr*g,f x,f y,f z){f p[3]={(x-g->o[0])/g->h,(y-g->o[1])/g->h,(z-g->o[2])/g->h},out=0;int i[3];f w[3];for(int a=0;a<3;a++){f c=p[a];if(c<0){out+=c*c;c=0;}if(c>g->n[a]-1.001f){f e=c-(g->n[a]-1.001f);out+=e*e;c=g->n[a]-1.001f;}i[a]=(int)c;w[a]=c-i[a];}
 int NX=g->n[0],NY=g->n[1];
#define V(a,b,c) g->v[(size_t)(i[2]+c)*NX*NY+(size_t)(i[1]+b)*NX+i[0]+a]
 f r=0;for(int c=0;c<2;c++)for(int b=0;b<2;b++)for(int a=0;a<2;a++)r+=V(a,b,c)*(a?w[0]:1-w[0])*(b?w[1]:1-w[1])*(c?w[2]:1-w[2]);return r+sqrtf(out)*g->h;}
static f prim(const Pr*q,const f*S,const f*P,f*t){if(t)*t=0;switch(q->type){case 0:return loft(S+q->s0*LS,q->n,P,t,q->a);case 1:{const f*a=q->a;f dx=P[0]-a[0],dy=P[1]-a[1],dz=P[2]-a[2];return ell(dx*a[3]+dy*a[4]+dz*a[5],dx*a[6]+dy*a[7]+dz*a[8],dx*a[9]+dy*a[10]+dz*a[11],a[12],a[13],a[14]);}
 case 2:{const f*a=q->a;f dx=a[3]-a[0],dy=a[4]-a[1],dz=a[5]-a[2],px=P[0]-a[0],py=P[1]-a[1],pz=P[2]-a[2];f h=(px*dx+py*dy+pz*dz)/(dx*dx+dy*dy+dz*dz+1e-12f);h=h<0?0:h>1?1:h;if(t)*t=h;px-=dx*h;py-=dy*h;pz-=dz*h;return sqrtf(px*px+py*py+pz*pz)-(a[6]+(a[7]-a[6])*h);}
 case 3:{const f*a=q->a;f dx=P[0]-a[0],dy=P[1]-a[1],dz=P[2]-a[2];f x=(dx*a[3]+dy*a[4]+dz*a[5])/a[12],y=(dx*a[6]+dy*a[7]+dz*a[8])/a[13],z=(dx*a[9]+dy*a[10]+dz*a[11])/a[14];return gsamp(&GR[q->grid],x,y,z)*mn(a[12],mn(a[13],a[14]));}}return 1e9f;}
static inline f smin(f a,f b,f k){if(k<=0)return mn(a,b);f h=mx(k-fabsf(a-b),0.f)/k;return mn(a,b)-h*h*h*k*(1.f/6.f);}
static inline f comb(f F,f d,const Pr*q){return q->op==0?smin(F,d,q->k):-smin(-F,d,q->k);}
static f fieldL(const Pr*Q,const int*L,int nl,const f*S,const f*P){f F=1e6f;for(int j=0;j<nl;j++){const Pr*q=Q+L[j];F=comb(F,prim(q,S,P,0),q);}return F;}
// 全部，但先用包圍球略過太遠的
static f field(const Pr*Q,int nq,const f*S,const f*P){f F=1e6f;for(int i=0;i<nq;i++){const Pr*q=Q+i;f dx=P[0]-q->b[0],dy=P[1]-q->b[1],dz=P[2]-q->b[2],lb=sqrtf(dx*dx+dy*dy+dz*dz)-q->b[3];if(q->op==0?lb>F+q->k*1.01f:lb>q->k-F+1e-6f&&lb>0)continue;F=comb(F,prim(q,S,P,0),q);}return F;}
void evalp(const Pr*Q,int nq,const f*S,const f*P,int n,f*out){
#pragma omp parallel for schedule(dynamic,512)
 for(int i=0;i<n;i++)out[i]=field(Q,nq,S,P+i*3);}
void grad(const Pr*Q,int nq,const f*S,const f*P,int n,f e,f*out){
#pragma omp parallel for schedule(dynamic,256)
 for(int i=0;i<n;i++){f g[3],L=0;for(int a=0;a<3;a++){f p[3]={P[i*3],P[i*3+1],P[i*3+2]};p[a]+=e;f x=field(Q,nq,S,p);p[a]-=2*e;g[a]=x-field(Q,nq,S,p);L+=g[a]*g[a];}L=1/sqrtf(L+1e-20f);for(int a=0;a<3;a++)out[i*3+a]=g[a]*L;}}
// 投影到表面
void proj(const Pr*Q,int nq,const f*S,f*P,int n,int it,f e){
#pragma omp parallel for schedule(dynamic,256)
 for(int i=0;i<n;i++)for(int k=0;k<it;k++){f*q=P+i*3;f F=field(Q,nq,S,q),g[3],L=0;if(fabsf(F)<1e-5f)break;for(int a=0;a<3;a++){f p[3]={q[0],q[1],q[2]};p[a]+=e;f x=field(Q,nq,S,p);p[a]-=2*e;g[a]=(x-field(Q,nq,S,p))/(2*e);L+=g[a]*g[a];}f s=F/(L+1e-6f);f m=.02f;s=s>m?m:s<-m?-m:s;for(int a=0;a<3;a++)q[a]-=g[a]*s;}}
void ao(const Pr*Q,int nq,const f*S,const f*P,const f*N,int n,f r,f*out){
#pragma omp parallel for schedule(dynamic,256)
 for(int i=0;i<n;i++){f o=0,w=0;for(int k=1;k<=6;k++){f h=r*k*k/36.f,p[3]={P[i*3]+N[i*3]*h,P[i*3+1]+N[i*3+1]*h,P[i*3+2]+N[i*3+2]*h};f d=field(Q,nq,S,p);f c=(h-d)/h;c=c<0?0:c>1?1:c;f a=1.f/k;o+=c*a;w+=a;}out[i]=1-o/w;}}
void parts(const Pr*Q,int nq,const f*S,const f*P,int n,f*D,f*Tt){
#pragma omp parallel for schedule(dynamic,256)
 for(int i=0;i<n;i++)for(int j=0;j<nq;j++)D[(size_t)i*nq+j]=prim(Q+j,S,P+i*3,&Tt[(size_t)i*nq+j]);}
void grid(const Pr*Q,int nq,const f*S,const f*o,f h,int nx,int ny,int nz,f*G){const int B=8;int bx=(nx+B-1)/B,by=(ny+B-1)/B,bz=(nz+B-1)/B;f R=h*B*.5f*1.7321f,km=0;for(int i=0;i<nq;i++)if(Q[i].op==0&&Q[i].k>km)km=Q[i].k;
#pragma omp parallel for schedule(dynamic,1) collapse(2)
 for(int c=0;c<bz;c++)for(int b=0;b<by;b++){int*L=malloc(sizeof(int)*nq);f*D=malloc(sizeof(f)*nq);for(int a=0;a<bx;a++){f P[3]={o[0]+h*(a*B+B*.5f),o[1]+h*(b*B+B*.5f),o[2]+h*(c*B+B*.5f)};f F=1e6f;for(int i=0;i<nq;i++){const Pr*q=Q+i;f dx=P[0]-q->b[0],dy=P[1]-q->b[1],dz=P[2]-q->b[2],lb=sqrtf(dx*dx+dy*dy+dz*dz)-q->b[3];if(lb>R*2.6f+km&&lb>F+km+R*2.6f){D[i]=1e6f;continue;}D[i]=prim(q,S,P,0);F=comb(F,D[i],q);}
  int act=fabsf(F)<R*2.4f,nl=0;if(act)for(int i=0;i<nq;i++)if(Q[i].op==0?D[i]<F+R*3.f+km*1.05f:D[i]<R*2.4f+Q[i].k)L[nl++]=i;
  for(int k=c*B;k<nz&&k<(c+1)*B;k++)for(int j=b*B;j<ny&&j<(b+1)*B;j++)for(int i=a*B;i<nx&&i<(a+1)*B;i++){size_t id=((size_t)k*ny+j)*nx+i;if(act){f p[3]={o[0]+h*i,o[1]+h*j,o[2]+h*k};G[id]=fieldL(Q,L,nl,S,p);}else G[id]=F>0?1.f:-1.f;}}free(L);free(D);}}
int nets(const f*G,int nx,int ny,int nz,const f*o,f h,f*V,int maxv,int*I,int maxi,int*ni){int*id=malloc(sizeof(int)*(size_t)nx*ny*nz);int nv=0,n=0;
#define g(i,j,k) G[((size_t)(k)*ny+(j))*nx+(i)]
 for(int k=0;k<nz-1;k++)for(int j=0;j<ny-1;j++)for(int i=0;i<nx-1;i++){size_t c=((size_t)k*ny+j)*nx+i;id[c]=-1;f v[8];int m=0;for(int q=0;q<8;q++){v[q]=g(i+(q&1),j+((q>>1)&1),k+(q>>2));if(v[q]<0)m|=1<<q;}if(m==0||m==255)continue;f p[3]={0,0,0};int e=0;for(int a=0;a<8;a++)for(int d=0;d<3;d++){int b=a|(1<<d);if(b==a)continue;if((v[a]<0)==(v[b]<0))continue;f t=v[a]/(v[a]-v[b]);f x[3]={(f)(a&1),(f)((a>>1)&1),(f)(a>>2)};x[d]+=t;p[0]+=x[0];p[1]+=x[1];p[2]+=x[2];e++;}if(nv>=maxv){free(id);return -1;}V[nv*3]=o[0]+h*(i+p[0]/e);V[nv*3+1]=o[1]+h*(j+p[1]/e);V[nv*3+2]=o[2]+h*(k+p[2]/e);id[c]=nv++;}
 for(int k=1;k<nz-1;k++)for(int j=1;j<ny-1;j++)for(int i=1;i<nx-1;i++){f a=g(i,j,k);for(int d=0;d<3;d++){f b=d==0?g(i+1,j,k):d==1?g(i,j+1,k):g(i,j,k+1);if((a<0)==(b<0))continue;int q[4];
#define C(x,y,z) id[((size_t)(z)*ny+(y))*nx+(x)]
 if(d==0){q[0]=C(i,j-1,k-1);q[1]=C(i,j,k-1);q[2]=C(i,j,k);q[3]=C(i,j-1,k);}else if(d==1){q[0]=C(i-1,j,k-1);q[1]=C(i-1,j,k);q[2]=C(i,j,k);q[3]=C(i,j,k-1);}else{q[0]=C(i-1,j-1,k);q[1]=C(i,j-1,k);q[2]=C(i,j,k);q[3]=C(i-1,j,k);}
 if(q[0]<0||q[1]<0||q[2]<0||q[3]<0)continue;if(n+6>maxi){free(id);return -2;}
 // 選短的對角線
 const f*A=V+q[0]*3,*B2=V+q[1]*3,*C2=V+q[2]*3,*D2=V+q[3]*3;f d0=0,d1=0;for(int z=0;z<3;z++){d0+=(A[z]-C2[z])*(A[z]-C2[z]);d1+=(B2[z]-D2[z])*(B2[z]-D2[z]);}
 int r[6];if(d0<=d1){int s[6]={q[0],q[1],q[2],q[0],q[2],q[3]};memcpy(r,s,sizeof s);}else{int s[6]={q[0],q[1],q[3],q[1],q[2],q[3]};memcpy(r,s,sizeof s);}
 if(a<0)for(int z=0;z<6;z++)I[n++]=r[z];else{for(int z=0;z<6;z+=3){I[n++]=r[z];I[n++]=r[z+2];I[n++]=r[z+1];}}}}
 free(id);*ni=n;return nv;}
// ---- 三角網 -> 距離場 ----
static f tri2(const f*p,const f*a,const f*b,const f*c){ // squared distance point-triangle
 f ab[3],ac[3],ap[3];for(int i=0;i<3;i++){ab[i]=b[i]-a[i];ac[i]=c[i]-a[i];ap[i]=p[i]-a[i];}
#define DT(u,v) (u[0]*v[0]+u[1]*v[1]+u[2]*v[2])
 f d1=DT(ab,ap),d2=DT(ac,ap);f q[3];
#define RET(X,Y,Z) {q[0]=p[0]-(X);q[1]=p[1]-(Y);q[2]=p[2]-(Z);return DT(q,q);}
 if(d1<=0&&d2<=0)RET(a[0],a[1],a[2]);f bp[3]={p[0]-b[0],p[1]-b[1],p[2]-b[2]};f d3=DT(ab,bp),d4=DT(ac,bp);if(d3>=0&&d4<=d3)RET(b[0],b[1],b[2]);
 f vc=d1*d4-d3*d2;if(vc<=0&&d1>=0&&d3<=0){f v=d1/(d1-d3);RET(a[0]+ab[0]*v,a[1]+ab[1]*v,a[2]+ab[2]*v);}
 f cp[3]={p[0]-c[0],p[1]-c[1],p[2]-c[2]};f d5=DT(ab,cp),d6=DT(ac,cp);if(d6>=0&&d5<=d6)RET(c[0],c[1],c[2]);
 f vb=d5*d2-d1*d6;if(vb<=0&&d2>=0&&d6<=0){f w=d2/(d2-d6);RET(a[0]+ac[0]*w,a[1]+ac[1]*w,a[2]+ac[2]*w);}
 f va=d3*d6-d5*d4;if(va<=0&&(d4-d3)>=0&&(d5-d6)>=0){f w=(d4-d3)/((d4-d3)+(d5-d6));RET(b[0]+(c[0]-b[0])*w,b[1]+(c[1]-b[1])*w,b[2]+(c[2]-b[2])*w);}
 f dn=1.f/(va+vb+vc),v=vb*dn,w=vc*dn;RET(a[0]+ab[0]*v+ac[0]*w,a[1]+ab[1]*v+ac[1]*w,a[2]+ab[2]*v+ac[2]*w);}
// G: 無號距離（帶內），X: 三軸奇偶投票（內部=票數）
void m2s(const f*V,const int*I,int nt,const f*o,f h,int nx,int ny,int nz,int band,f*G,unsigned char*X){size_t N=(size_t)nx*ny*nz;for(size_t i=0;i<N;i++){G[i]=1e6f;X[i]=0;}int n[3]={nx,ny,nz};
#pragma omp parallel
 {int th=omp_get_thread_num(),nth=omp_get_num_threads();int z0=nz*(long)th/nth,z1=nz*(long)(th+1)/nth;
 for(int t=0;t<nt;t++){const f*a=V+I[t*3]*3,*b=V+I[t*3+1]*3,*c=V+I[t*3+2]*3;int lo[3],hi[3];for(int d=0;d<3;d++){f x0=mn(a[d],mn(b[d],c[d])),x1=mx(a[d],mx(b[d],c[d]));lo[d]=(int)floorf((x0-o[d])/h)-band;hi[d]=(int)ceilf((x1-o[d])/h)+band;if(lo[d]<0)lo[d]=0;if(hi[d]>n[d]-1)hi[d]=n[d]-1;}if(lo[2]<z0)lo[2]=z0;if(hi[2]>z1-1)hi[2]=z1-1;
  for(int k=lo[2];k<=hi[2];k++)for(int j=lo[1];j<=hi[1];j++)for(int i=lo[0];i<=hi[0];i++){f p[3]={o[0]+h*i,o[1]+h*j,o[2]+h*k};f d=tri2(p,a,b,c);size_t id=((size_t)k*ny+j)*nx+i;if(d<G[id])G[id]=d;}}}
 for(size_t i=0;i<N;i++)if(G[i]<1e5f)G[i]=sqrtf(G[i]);
 for(int ax=0;ax<3;ax++){int u=(ax+1)%3,v=(ax+2)%3;int nu=n[u],nv=n[v],na=n[ax];unsigned char*Pp=calloc((size_t)nu*nv*(na+1),1);
  for(int t=0;t<nt;t++){const f*a=V+I[t*3]*3,*b=V+I[t*3+1]*3,*c=V+I[t*3+2]*3;double e=1.37e-4*h;double A[2]={(a[u]-o[u])/h+e,(a[v]-o[v])/h+e*1.7},B[2]={(b[u]-o[u])/h+e,(b[v]-o[v])/h+e*1.7},C3[2]={(c[u]-o[u])/h+e,(c[v]-o[v])/h+e*1.7};double ar=(B[0]-A[0])*(C3[1]-A[1])-(C3[0]-A[0])*(B[1]-A[1]);if(fabs(ar)<1e-14)continue;
   int i0=(int)ceil(fmin(A[0],fmin(B[0],C3[0]))),i1=(int)floor(fmax(A[0],fmax(B[0],C3[0]))),j0=(int)ceil(fmin(A[1],fmin(B[1],C3[1]))),j1=(int)floor(fmax(A[1],fmax(B[1],C3[1])));if(i0<0)i0=0;if(j0<0)j0=0;if(i1>nu-1)i1=nu-1;if(j1>nv-1)j1=nv-1;
   for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){double w0=((B[0]-i)*(C3[1]-j)-(C3[0]-i)*(B[1]-j))/ar,w1=((C3[0]-i)*(A[1]-j)-(A[0]-i)*(C3[1]-j))/ar,w2=1-w0-w1;if(w0<0||w1<0||w2<0)continue;double z=(w0*a[ax]+w1*b[ax]+w2*c[ax]-o[ax])/h;int q=(int)ceil(z);if(q<0)q=0;if(q>na)q=na;Pp[((size_t)j*nu+i)*(na+1)+q]^=1;}}
  for(int j=0;j<nv;j++)for(int i=0;i<nu;i++){int s=0;for(int q=0;q<na;q++){s^=Pp[((size_t)j*nu+i)*(na+1)+q];if(s){int id[3];id[ax]=q;id[u]=i;id[v]=j;X[((size_t)id[2]*ny+id[1])*nx+id[0]]++;}}}free(Pp);}}
// ---- 雜訊與毛流 ----
static inline unsigned hs(int x,int y,int z){unsigned h=x*374761393u+y*668265263u+z*2147483647u*3u+z*1274126177u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
static inline f hf(int x,int y,int z){return (hs(x,y,z)&0xffffff)/16777216.f;}
static f vno(f x,f y,f z){int i=(int)floorf(x),j=(int)floorf(y),k=(int)floorf(z);x-=i;y-=j;z-=k;f u=x*x*(3-2*x),v=y*y*(3-2*y),w=z*z*(3-2*z);f r=0;for(int c=0;c<2;c++)for(int b=0;b<2;b++)for(int a=0;a<2;a++)r+=hf(i+a,j+b,k+c)*(a?u:1-u)*(b?v:1-v)*(c?w:1-w);return r;}
void noise(const f*P,int n,f s,int oct,f*out){
#pragma omp parallel for schedule(static)
 for(int i=0;i<n;i++){f a=.5f,r=0,q=s,m=0;for(int o=0;o<oct;o++){r+=a*vno(P[i*3]*q+o*17.3f,P[i*3+1]*q+o*9.1f,P[i*3+2]*q+o*31.7f);m+=a;a*=.5f;q*=2.03f;}out[i]=r/m;}}
// worley: F1,F2, 最近點雜湊
void worley(const f*P,int n,f s,f*F1,f*F2,f*H,f*Cp){
#pragma omp parallel for schedule(static)
 for(int i=0;i<n;i++){f x=P[i*3]*s,y=P[i*3+1]*s,z=P[i*3+2]*s;int X=(int)floorf(x),Y=(int)floorf(y),Z=(int)floorf(z);f a=9,b=9,h=0;f cp[3]={0,0,0};for(int c=-1;c<2;c++)for(int e=-1;e<2;e++)for(int d=-1;d<2;d++){int u=X+d,v=Y+e,w=Z+c;f px=u+hf(u,v,w),py=v+hf(u+57,v,w),pz=w+hf(u,v+113,w);f q=sqrtf((px-x)*(px-x)+(py-y)*(py-y)+(pz-z)*(pz-z));if(q<a){b=a;a=q;h=hf(u,v,w+91);cp[0]=px/s;cp[1]=py/s;cp[2]=pz/s;}else if(q<b)b=q;}F1[i]=a;F2[i]=b;H[i]=h;if(Cp){Cp[i*3]=cp[0];Cp[i*3+1]=cp[1];Cp[i*3+2]=cp[2];}}}
// 沿毛流 c 做 LIC：每點沿 ±c 走 L，取 3D 雜訊平均。cur: 彎曲（波浪毛）
void lic(const f*P,const f*C,const f*N,int n,f s,f L,int m,f cur,f*out){
#pragma omp parallel for schedule(dynamic,1024)
 for(int i=0;i<n;i++){const f*c=C+i*3,*nn=N+i*3;f b[3]={c[1]*nn[2]-c[2]*nn[1],c[2]*nn[0]-c[0]*nn[2],c[0]*nn[1]-c[1]*nn[0]};f r=0,w=0;for(int k=-m;k<=m;k++){f t=(f)k/m,d=t*L;f o=cur?cur*(sinf((P[i*3]*c[0]+P[i*3+1]*c[1]+P[i*3+2]*c[2]+d)*90.f+vno(P[i*3]*14,P[i*3+1]*14,P[i*3+2]*14)*14.f)):0;f a=1-t*t;r+=a*vno((P[i*3]+c[0]*d+b[0]*o)*s,(P[i*3+1]+c[1]*d+b[1]*o)*s,(P[i*3+2]+c[2]*d+b[2]*o)*s);w+=a;}out[i]=r/w;}}
