// 軟體描繪：黏土預覽與貼圖預覽
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float f;
// V: clip-space ready -> we do projection here. M: 3x4 view (row major), fx,fy,cx,cy ; ortho flag
void ras(const f*V,const f*N,const f*C,const f*UV,const int*I,int nt,const f*M,f fo,f cx,f cy,int ortho,int W,int H,f*Z,f*OUT/*W*H*9: nx ny nz r g b u v tri*/){
 for(size_t i=0;i<(size_t)W*H;i++)Z[i]=1e30f;
 for(int t=0;t<nt;t++){f s[3][3];const int*q=I+t*3;int bad=0;for(int k=0;k<3;k++){const f*p=V+q[k]*3;f x=M[0]*p[0]+M[1]*p[1]+M[2]*p[2]+M[3],y=M[4]*p[0]+M[5]*p[1]+M[6]*p[2]+M[7],z=M[8]*p[0]+M[9]*p[1]+M[10]*p[2]+M[11];if(!ortho&&z<1e-3f){bad=1;break;}f w=ortho?1.f:1.f/z;s[k][0]=cx+fo*x*w;s[k][1]=cy-fo*y*w;s[k][2]=z;}
  if(bad)continue;f A=(s[1][0]-s[0][0])*(s[2][1]-s[0][1])-(s[2][0]-s[0][0])*(s[1][1]-s[0][1]);if(fabsf(A)<1e-9f)continue;
  f x0=fminf(s[0][0],fminf(s[1][0],s[2][0])),x1=fmaxf(s[0][0],fmaxf(s[1][0],s[2][0])),y0=fminf(s[0][1],fminf(s[1][1],s[2][1])),y1=fmaxf(s[0][1],fmaxf(s[1][1],s[2][1]));
  int a0=(int)fmaxf(0,floorf(x0)),a1=(int)fminf(W-1,ceilf(x1)),b0=(int)fmaxf(0,floorf(y0)),b1=(int)fminf(H-1,ceilf(y1));
  for(int j=b0;j<=b1;j++)for(int i=a0;i<=a1;i++){f px=i+.5f,py=j+.5f;f w0=((s[1][0]-px)*(s[2][1]-py)-(s[2][0]-px)*(s[1][1]-py))/A,w1=((s[2][0]-px)*(s[0][1]-py)-(s[0][0]-px)*(s[2][1]-py))/A,w2=1-w0-w1;if(w0<0||w1<0||w2<0)continue;f z;if(ortho)z=w0*s[0][2]+w1*s[1][2]+w2*s[2][2];else{f a=w0/s[0][2],b=w1/s[1][2],c=w2/s[2][2];z=1.f/(a+b+c);w0=a*z;w1=b*z;w2=c*z;}
   size_t id=(size_t)j*W+i;if(z>=Z[id])continue;Z[id]=z;f*o=OUT+id*9;for(int c=0;c<3;c++){o[c]=w0*N[q[0]*3+c]+w1*N[q[1]*3+c]+w2*N[q[2]*3+c];o[3+c]=C?w0*C[q[0]*3+c]+w1*C[q[1]*3+c]+w2*C[q[2]*3+c]:.72f;}
   if(UV){o[6]=w0*UV[q[0]*2]+w1*UV[q[1]*2]+w2*UV[q[2]*2];o[7]=w0*UV[q[0]*2+1]+w1*UV[q[1]*2+1]+w2*UV[q[2]*2+1];}o[8]=t;}}}
