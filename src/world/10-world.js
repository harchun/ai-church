/* ---------- 3D 世界 ---------- */
const LAKE={x:-25,z:0,r:12},FIRE={x:22,z:4},GARDEN={x:38,z:-14},WALLP={x:-9,z:3},EDEN={x:-210,z:360},KNOW={x:-272,z:424},BR={z:284},R=720,ZC=-150,MX=465,MC=-565,MR=150,MH=180,CK=2.5,kz=z=>-14+(z+14)*CK;
/* 聖城：以教堂為中心的正方形（啟示錄 21:16）。z 中心、h 半邊長、g 門與門相隔、w 牆厚、H 牆高 */
const CTY={z:-110,h:320,g:210,w:8,H:24},ctyD=(x,z)=>Math.max(Math.abs(x),Math.abs(z-CTY.z))-CTY.h;
/* 地形：1 公尺一格，LX、LZ 是把座標換成格子的位移 */
const STZ=360,LX=R+20,LZ=R+20-ZC,LN=LX*2,MUV=`(w+vec2(${LX+.5},${LZ+.5}))/${LN}.`;
/* 登山石階。轉角不是兩段直接折回來（上面那段會懸在下面那段頭上），而是先走到往外挑出的半月平臺，繞到另一邊再往上。
   MP：每一段石階 [起點 x,z,高, 終點 x,z,高]；LDG：每一座平臺，x、z 是半圓的圓心，m 朝山裡、t 朝來的那段，r 半徑，n 內側的深度 */
const MP=[],LDG=[];{const P=[[0,148.2,0],[57,116,29],[-57,91,70],[46,62.5,113],[-32,41,151],[1,9.4,180]].map(p=>[p[0]+MX,p[1]+MC,p[2]]),Q=3.15,W=2.95,un=(p,q)=>{const l=Math.hypot(q[0]-p[0],q[1]-p[1]);return [(q[0]-p[0])/l,(q[1]-p[1])/l]};let s=P[0];for(let i=1;i<P.length;i++){const c=P[i];if(i==P.length-1){MP.push([s[0],s[1],P[i-1][2],...c]);break}
const a=un(c,P[i-1]),b=un(c,P[i+1]),l=Math.hypot(a[0]+b[0],a[1]+b[1]),m=[(a[0]+b[0])/l,(a[1]+b[1])/l];let t=[-m[1],m[0]];if(a[0]*t[0]+a[1]*t[1]<0)t=[m[1],-m[0]];const C_=a[0]*m[0]+a[1]*m[1],k=W*Math.sqrt(1-C_*C_);MP.push([s[0],s[1],P[i-1][2],c[0]+t[0]*Q,c[1]+t[1]*Q,c[2]]);LDG.push({x:c[0]-m[0]*k,z:c[1]-m[1]*k,m,t,r:Q+W*C_,n:2*k,h:c[2]});s=[c[0]-t[0]*Q,c[1]-t[1]*Q]}}
/* 離平臺中間那一塊多遠（邊緣是 2.9，和石階的半寬一樣），以及最近的那一點 */
const ldD=(q,x,z)=>{const X=x-q.x,Z=z-q.z,u=X*q.t[0]+Z*q.t[1],v=X*q.m[0]+Z*q.m[1],K=q.r-2.9,l=Math.hypot(u,v),a=v>0?Math.max(-K,Math.min(K,u)):l>K?u/l*K:u,b=v>0?0:l>K?v/l*K:v;return {d:Math.hypot(u-a,v-b),px:q.x+a*q.t[0]+b*q.m[0],pz:q.z+a*q.t[1]+b*q.m[1],h:q.h,v}},
flD=([a,c,h,e,f,g],x,z)=>{const u=e-a,v=f-c,t=Math.max(0,Math.min(1,((x-a)*u+(z-c)*v)/(u*u+v*v))),px=a+u*t,pz=c+v*t;return {d:Math.hypot(x-px,z-pz),px,pz,h:h+(g-h)*t}};
/* 最近的那一段路；人和山的形狀都跟著它 */
const onPath=(x,z)=>{let b={d:1e9};for(const f of MP){const q=flD(f,x,z);if(q.d<b.d)b=q}for(const l of LDG)if(Math.abs(x-l.x)<40&&Math.abs(z-l.z)<40){const q=ldD(l,x,z);if(q.d<b.d)b=q}return b};
const pathH=(x,z)=>{const L=MP.map(f=>flD(f,x,z)).concat(LDG.map(l=>ldD(l,x,z)));let m=1e9,s=0,w=0;for(const q of L)m=Math.min(m,q.d);for(const q of L){const k=Math.max(0,1-(q.d-m)/1.8);if(k>0){s+=q.h*k*k;w+=k*k}}return s/w};
const top=(x,z)=>{let h=-9;for(const f of MP){const q=flD(f,x,z);if(q.d<3.2)h=Math.max(h,q.h)}for(const l of LDG){const q=ldD(l,x,z);if(q.d<3.2)h=Math.max(h,q.h)}return h};
/* 石橋的拱面。a：0 南北向、1 東西向；L 半長、W 半寬、h 拱高 */ const BRS=[],brY=(x,z)=>{for(const b of BRS){const u=b.a?z-b.z:x-b.x,v=b.a?x-b.x:z-b.z;if(Math.abs(u)<b.W&&Math.abs(v)<b.L)return .06+b.h*Math.pow(Math.cos(v/b.L*Math.PI/2),1.4)}return null};
/* 建築裡外的地面高度：人、鴿子和鏡頭都踩在真正的地板上 */
const FLR=(x,z)=>{const ax=Math.abs(x);if(z<-10&&z>-279.5){if(ax<46.3){if(z<-124&&ax<35){if(z<-253.4&&z>-273.5&&ax<11.2){const e=Math.max(ax-9.6,z+255.2);if(ax<3.72&&z>-265.05&&z<-261.03)return 1;return e<=0?.84:Math.max(.175,.84-.16*Math.ceil(e/.45))}return ax<2.15&&z>-237?.225:.175}if(z<=-102.75&&z>=-117.75)return .225;if(z<-117.7&&z>=-124&&ax<2.8)return .216}if(x*x+(z+69)*(z+69)<3306)return .15}const lx=Math.abs(x-100);if(lx<18&&z>-56&&z<.05){if(z<-8.4)return lx<14.7?(lx<2.2?.184:.15):null;return z<-3.95?.32:z<-1.95?.25:.18}return null};
let ctyG=()=>null,/* 東門外的住所：屋裡的地板 */homY=()=>null,footY=(x,z)=>gy(x,z);const gy=(x,z)=>{{const h=FLR(x,z);if(h!=null)return h}{const h=ctyG(x,z);if(h!=null)return h}{const h=homY(x,z);if(h!=null)return h}{const h=SCH(x,z);if(h!=null)return h}const [u,v]=toArk(x,z);if(v>148&&v<188&&Math.abs(u)<43)return v<164.4?(Math.abs(u)<2.2?(v-148)/16.4*5:0):5;const d=Math.hypot(x-MX,z-MC);return d>MR+.5?(brY(x,z)??gyO(x,z)):d<9.6?MH:pathH(x,z)};
/* 方舟以島心為軸轉到東南岸；船內計算都用轉正後的座標 */
const AA=.72,AC=Math.cos(AA),AS=Math.sin(AA),toArk=(x,z)=>[x*AC-(z-ZC)*AS,x*AS+(z-ZC)*AC+150-R],fromArk=(x,z)=>[x*AC+(z-150+R)*AS,-x*AS+(z-150+R)*AC+ZC];
