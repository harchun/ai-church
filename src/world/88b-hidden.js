/* ======== 看不到就不畫 ========
   每一格先用很粗的方塊（房子、城牆、教堂與圖書館的牆和屋頂）在一張 320×160 的小深度圖上畫一次，
   再拿每一批模型的範圍去比：整個被擋在後面的，這一格就不送給顯示卡。影子不受影響。
   方塊都縮在真正的牆裡面，所以只會少省一點，不會把看得到的東西藏掉。 */
const SEE=(()=>{const W=320,H=160,Z=new Float32Array(W*H),BW=W>>3,BH=H>>3,B=new Float32Array(BW*BH),NW=.3,LOW=-14,QS=[],HS=[],S={on:1,n:0,t:0,W,H,Z,QS,HS,/* 教堂與圖書館的裡面現在看不看得到 */op:[1,1,1]};let m=null,P=null;
const X=new Float64Array(12),Y=new Float64Array(12),I=new Float64Array(12),cx=new Float64Array(12),cy=new Float64Array(12),cw=new Float64Array(12);
/* 一片凸多邊形：裁掉鏡頭後面的部分，逐列填進深度圖。存的是 1/距離，取這一小格裡最遠的值 */
const fill=(V,n)=>{let k=0,px=0,py=0,pw=0;for(let i=0;i<=n;i++){const j=(i%n)*3,x=V[j],y=V[j+1],z=V[j+2],a=m[0]*x+m[4]*y+m[8]*z+m[12],b=m[1]*x+m[5]*y+m[9]*z+m[13],w=m[3]*x+m[7]*y+m[11]*z+m[15];if(i&&(pw<NW)!=(w<NW)){const t=(NW-pw)/(w-pw);cx[k]=px+(a-px)*t;cy[k]=py+(b-py)*t;cw[k++]=NW}if(i<n&&w>=NW){cx[k]=a;cy[k]=b;cw[k++]=w}px=a;py=b;pw=w}
if(k<3)return;let y0=1e9,y1=-1e9,x0=1e9,x1=-1e9;for(let i=0;i<k;i++){const q=1/cw[i];I[i]=q;const u=X[i]=(cx[i]*q*.5+.5)*W,v=Y[i]=(cy[i]*q*.5+.5)*H;if(u<x0)x0=u;if(u>x1)x1=u;if(v<y0)y0=v;if(v>y1)y1=v}if(x1<=0||y1<=0||x0>=W||y0>=H)return;
let D=0,i1=1,i2=2;for(let i=1;i<k-1;i++){const d=(X[i]-X[0])*(Y[i+1]-Y[0])-(X[i+1]-X[0])*(Y[i]-Y[0]);if(Math.abs(d)>Math.abs(D)){D=d;i1=i;i2=i+1}}if(Math.abs(D)<.5)return;
const a1=X[i1]-X[0],b1=Y[i1]-Y[0],c1=I[i1]-I[0],a2=X[i2]-X[0],b2=Y[i2]-Y[0],c2=I[i2]-I[0],A=(c1*b2-c2*b1)/D,E=(a1*c2-a2*c1)/D,C=I[0]-A*X[0]-E*Y[0]-(Math.abs(A)+Math.abs(E))*.5;
for(let y=Math.max(0,Math.ceil(y0-.5)),ye=Math.min(H-1,Math.floor(y1-.5));y<=ye;y++){const v=y+.5;let l=1e9,r=-1e9;for(let i=0,j=k-1;i<k;j=i++){const p=Y[j],q=Y[i];if((p<=v)==(q<=v))continue;const x=X[j]+(X[i]-X[j])*(v-p)/(q-p);if(x<l)l=x;if(x>r)r=x}let s=Math.max(0,Math.ceil(l-.5)),e=Math.min(W-1,Math.floor(r-.5));if(s>e)continue;let d=A*(s+.5)+E*v+C;for(let o=y*W+s,t=y*W+e;o<=t;o++){if(d>Z[o])Z[o]=d;d+=A}}};
/* 一片牆：四個角的世界座標 */
S.quad=(...v)=>QS.push(v.flat());
/* 直立的牆：從 (x0,z0) 到 (x1,z1)，高度 y0 到 y1。牆腳往地底下延伸，遠處的東西才不會從牆腳漏出來 */S.wall=(x0,z0,x1,z1,y0,y1)=>{if(y0<=0)y0=LOW;QS.push([x0,y0,z0,x1,y0,z1,x1,y1,z1,x0,y1,z0])};
/* 房子：底面四個角（順著外側）與高度 */S.box=(c,y)=>{let mx=0,mz=0;for(const q of c){mx+=q[0]/4;mz+=q[1]/4}HS.push({c:c.flat(),y,x:mx,z:mz,r:Math.hypot(c[0][0]-mx,c[0][1]-mz,y/2)})};
const V=new Float64Array(12),pl=new T.Frustum();
S.draw=()=>{if(!S.on)return;const t=performance.now(),p=cam.position;m=PVs.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse).elements;pl.setFromProjectionMatrix(PVs);P=pl.planes;Z.fill(0);{const c=camIn(p),d=f=>DOORS.some(q=>q.r<6==f&&q.o>.015);S.op[1]=c==1||d(true);S.op[2]=c==2||d(false)}
for(const q of QS)fill(q,4);
/* 關著的門也擋得住 */for(const q of DOORS)if(q.s>0&&q.o<.015){const w=q.r<6?3.1:2.2,h=q.r<6?9.9:5.1,z=q.r<6?-119:q.z-.45;V[0]=q.x-w;V[1]=LOW;V[2]=z;V[3]=q.x+w;V[4]=LOW;V[5]=z;V[6]=q.x+w;V[7]=h;V[8]=z;V[9]=q.x-w;V[10]=h;V[11]=z;fill(V,4)}
for(const h of HS){let ok=true;const y=h.y/2;for(let i=0;i<4;i++){const n=P[i].normal;if(n.x*h.x+n.y*y+n.z*h.z+P[i].constant<-h.r){ok=false;break}}if(!ok)continue;const c=h.c;if(Math.abs(h.x-p.x)+Math.abs(h.z-p.z)>620)continue;
for(let i=0;i<4;i++){const a=i*2,b=(i*2+2)%8,ax=c[a],az=c[a+1],bx=c[b],bz=c[b+1];/* 朝著鏡頭的面才畫 */if((bz-az)*(p.x-ax)-(bx-ax)*(p.z-az)<=0)continue;V[0]=ax;V[1]=LOW;V[2]=az;V[3]=bx;V[4]=LOW;V[5]=bz;V[6]=bx;V[7]=h.y;V[8]=bz;V[9]=ax;V[10]=h.y;V[11]=az;fill(V,4)}
if(p.y>h.y){V[0]=c[0];V[2]=c[1];V[3]=c[2];V[5]=c[3];V[6]=c[4];V[8]=c[5];V[9]=c[6];V[11]=c[7];V[1]=V[4]=V[7]=V[10]=h.y;fill(V,4)}}
for(let y=0;y<BH;y++)for(let x=0;x<BW;x++){let v=1e9;for(let j=0;j<8;j++){const o=(y*8+j)*W+x*8;for(let i=0;i<8;i++){const q=Z[o+i];if(q<v)v=q}}B[y*BW+x]=v}
S.n=0;S.t+=(performance.now()-t-S.t)*.05};
/* 這個範圍整個被擋住了嗎？ */
S.hid=b=>{if(!S.on||!m)return false;const a=b.min,c=b.max;let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9,q=0;for(let i=0;i<8;i++){const x=i&1?c.x:a.x,y=i&2?c.y:a.y,z=i&4?c.z:a.z,w=m[3]*x+m[7]*y+m[11]*z+m[15];if(w<NW)return false;const k=1/w,u=(m[0]*x+m[4]*y+m[8]*z+m[12])*k,v=(m[1]*x+m[5]*y+m[9]*z+m[13])*k;if(u<x0)x0=u;if(u>x1)x1=u;if(v<y0)y0=v;if(v>y1)y1=v;if(k>q)q=k}
x0=(x0*.5+.5)*W;x1=(x1*.5+.5)*W;y0=(y0*.5+.5)*H;y1=(y1*.5+.5)*H;if(x1<0||y1<0||x0>W||y0>H){S.n++;return true}
const l=Math.max(0,Math.floor(x0)-1),r=Math.min(W-1,Math.floor(x1)+1),d=Math.max(0,Math.floor(y0)-1),u=Math.min(H-1,Math.floor(y1)+1);q*=1.001;
for(let j=d>>3;j<=u>>3;j++)for(let i=l>>3;i<=r>>3;i++){if(B[j*BW+i]>q)continue;const ya=Math.max(d,j*8),yb=Math.min(u,j*8+7),xa=Math.max(l,i*8),xb=Math.min(r,i*8+7);for(let y=ya;y<=yb;y++)for(let x=xa,o=y*W+xa;x<=xb;x++,o++)if(Z[o]<=q)return false}
S.n++;return true};return S})(),PVs=new T.Matrix4();
/* ---- 擋住視線的東西 ---- */
{/* 房子：同一排相連的，接縫不留空 */const E=new Map(),K=(x,z,r)=>Math.round(x)+','+Math.round(z)+','+(Math.round(r*100)),L=CH.map(h=>{const [t,x,z,ry,,,hs,,sx]=h,s=HSE[t],a=Math.cos(ry),b=-Math.sin(ry),w=s.w/2*sx;/* 沿街方向 (a,b) */const A=[x-a*w,z-b*w],C=[x+a*w,z+b*w];for(const [p,i] of [[A,0],[C,1]])for(let dx=-1;dx<=1;dx++)for(let dz=-1;dz<=1;dz++){const k=K(p[0]+dx,p[1]+dz,ry);let q=E.get(k);if(!q)E.set(k,q=[]);q.push([p[0],p[1],i])}return {s,x,z,ry,hs,a,b,w,A,C}});
for(const h of L){const r=Math.max(.45,...h.s.fl.map(f=>f.k=='arc'?f.r||1.5:f.k=='shp'?1.15:f.k=='dor'?.5:.45))+.3,sd=h.s.sid?r:.4,tc=(p,i)=>(E.get(K(p[0],p[1],h.ry))||[]).some(q=>q[2]!=i&&Math.hypot(q[0]-p[0],q[1]-p[1])<.7),l=-h.w+(tc(h.A,0)?-.05:sd),e=h.w-(tc(h.C,1)?-.05:sd),f=-r,g=-h.s.d+(h.s.sid||h.s.bk?r:.6),n=[Math.sin(h.ry),Math.cos(h.ry)],Q=(u,v)=>[h.x+h.a*u+n[0]*v,h.z+h.b*u+n[1]*v];if(e-l<1||f-g<1)continue;SEE.box([Q(l,g),Q(e,g),Q(e,f),Q(l,f)],.24+h.s.H*h.hs-.35)}
/* 城牆：門洞留空；門樓兩旁的塔更高 */const G=CTY.g,HH=CTY.h;for(const [cx,cz,k] of [[0,CTY.z+HH,0],[HH,CTY.z,1],[0,CTY.z-HH,2],[-HH,CTY.z,3]]){const F=FK4(cx,cz,0,k),w=(a,b,y0,y1,d)=>{const p=F(a,0,d),q=F(b,0,d);SEE.wall(p[0],p[2],q[0],q[2],y0,y1)};for(const [a,b] of [[-HH+3,-G-25],[-G+25,-25],[25,G-25],[G+25,HH-3]])w(a,b,0,WTOP-.6,0);
for(const c of [-G,0,G]){const top=(c?GL:GH)-.5;w(c-26,c-5.2,0,WTOP-.6,-2);w(c+5.2,c+26,0,WTOP-.6,-2);w(c-12.5,c+12.5,13.4,WTOP+3.4,-2);for(const s of [-1,1])w(c+s*19.5-5.6,c+s*19.5+5.6,0,top,6.2)}}
/* 大教堂：側牆、高窗層、側廊頂、主屋頂、正面與背面、鼓座與穹頂 */for(const s of [-1,1]){SEE.wall(s*36.4,-278,s*36.4,-124.4,0,33.5);SEE.wall(s*22.15,-278,s*22.15,-124.4,40.6,76.6);SEE.quad([s*37.2,37.6,-278],[s*37.2,37.6,-124.4],[s*22.4,40.2,-124.4],[s*22.4,40.2,-278]);SEE.quad([s*22.6,77.6,-278],[s*22.6,77.6,-124.4],[0,88.4,-124.4],[0,88.4,-278]);SEE.wall(s*2.95,-120.6,s*36.9,-120.6,0,58)}
SEE.wall(-3.1,-120.6,3.1,-120.6,9.9,58);SEE.wall(-22.2,-122.9,22.2,-122.9,58,76.6);SEE.wall(-36.9,-280.2,36.9,-280.2,0,32.4);SEE.wall(-22.2,-280.2,22.2,-280.2,32.4,76.6);
{const R=[[24,78],[24,99],[20.6,112],[12.4,122],[4,126]],N=12;for(let i=0;i<N;i++){const a=i/N*TAU2,b=(i+1)/N*TAU2;for(let j=0;j<R.length-1;j++){const [r,y]=R[j],[q,v]=R[j+1];SEE.quad([Math.cos(a)*r,y,-224+Math.sin(a)*r],[Math.cos(b)*r,y,-224+Math.sin(b)*r],[Math.cos(b)*q,v,-224+Math.sin(b)*q],[Math.cos(a)*q,v,-224+Math.sin(a)*q])}}}
/* 圖書館 */{const {x,z,w,d}=LB;for(const s of [-1,1]){SEE.wall(x+s*w,z-d,x+s*w,z+d,0,17.4);SEE.wall(x+s*2.3,z+d,x+s*w,z+d,0,17.4);SEE.quad([x+s*(w+.2),17.4,z-d],[x+s*(w+.2),17.4,z+d],[x,26.4,z+d],[x,26.4,z-d])}SEE.wall(x-2.4,z+d,x+2.4,z+d,5.05,17.4);SEE.wall(x-w,z-d,x+w,z-d,0,17.4)}}
