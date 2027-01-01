/* ======== 南門外：聖徒橋、進城的大路、旅途的起點 ======== */
const BRST=[];
{const B=mbN(),Z=BR.z,L=23,W=6.4,hD=2.3,y=v=>.06+hD*Math.pow(Math.max(0,Math.cos(v/L*Math.PI/2)),1.4),
/* 三個拱：[中心, 半跨, 起拱高, 拱高] */ARC=[[0,5.7,-.28,2.02],[-12.5,4.7,-.28,1.16],[12.5,4.7,-.28,1.16]],inA=v=>ARC.find(a=>Math.abs(v-a[0])<a[1]),und=(a,v)=>a?a[2]+a[3]*Math.sqrt(Math.max(0,1-((v-a[0])/a[1])**2)):-1.35,
V=(()=>{const S=[];for(let i=0;i<=46;i++)S.push(-L+2*L*i/46);for(const [c,r] of ARC)for(let k=0;k<=22;k++)S.push(c+r*Math.cos(k/22*Math.PI));S.sort((a,b)=>a-b);return S.filter((v,i)=>!i||v-S[i-1]>.02)})(),
FS=s=>s>0?(u,q,d,e)=>e?[d,q,-u]:[W+d,q,Z-u]:(u,q,d,e)=>e?[-d,q,u]:[-W-d,q,Z+u];
BRS.push({x:0,z:Z,a:0,L,W:W-.42,h:hD});
for(let i=0;i<V.length-1;i++){const a=V[i],b=V[i+1],A=inA((a+b)/2),ua=und(A,a),ub=und(A,b);
for(const [p,q,m] of [[-W,-3.3,26],[-3.3,-3.12,2],[-3.12,3.12,26],[3.12,3.3,2],[3.3,W,26]])mbQ(B,[p,y(b),Z+b],[q,y(b),Z+b],[q,y(a),Z+a],[p,y(a),Z+a],m);
if(A)mbQ(B,[-W,ua,Z+a],[W,ua,Z+a],[W,ub,Z+b],[-W,ub,Z+b],24,.55);
mbQ(B,[W,ub,Z+b],[W,ua,Z+a],[W,y(a),Z+a],[W,y(b),Z+b],24);mbQ(B,[-W,ua,Z+a],[-W,ub,Z+b],[-W,y(b),Z+b],[-W,y(a),Z+a],24)}
/* 橋墩露在拱裡的側面 */for(const [c,r,q] of ARC)for(const e of [-1,1]){const v=c+e*r,P=[[-W,-1.35],[W,-1.35],[W,q],[-W,q]].map(p=>[p[0],p[1],Z+v]);mbQ(B,...(e>0?[P[1],P[0],P[3],P[2]]:P),24,.6)}
/* 順著橋面起伏的線腳與欄杆 */
const rail=(pr,m,s,o=1)=>{for(let i=0;i<46;i++){const a=-L+2*L*i/46,b=-L+2*L*(i+1)/46,P=(p,v)=>[s*(W+p[0]),y(v)+p[1],Z+v];for(let j=0;j<pr.length-1;j++){const p=pr[j],q=pr[j+1];s>0?mbQ(B,P(p,b),P(p,a),P(q,a),P(q,b),m,o):mbQ(B,P(p,a),P(p,b),P(q,b),P(q,a),m,o)}}};
const PV=[-19.4,-6.75,6.75,19.4],sq=(x,z,h)=>[[x+h,z-h],[x+h,z+h],[x-h,z+h],[x-h,z-h]];
for(const s of [-1,1]){const F=FS(s);rail([[0,-.44],[.10,-.38],[.16,-.22],[.32,-.14],[.36,-.02],[.36,.10],[.20,.12]],1,s);rail([[.20,.12],[.20,.36],[-.20,.36],[-.20,-.02]],1,s);rail([[-.15,1.02],[.15,1.02],[.21,1.08],[.21,1.18],[.13,1.25],[-.13,1.25],[-.21,1.18],[-.21,1.08],[-.15,1.02]],1,s);rail([[.365,.02],[.385,.05],[.365,.08]],2,s);
for(let i=0;i<98;i++){const v=-L+.24+i*(2*L-.48)/97;if(PV.some(p=>Math.abs(p-v)<.78))continue;const Y=y(v),G=(a,b,c,e)=>e?[a,b,c]:[s*W+a,Y+b,Z+v+c];mbL(B,G,[[.075,.36],[.115,.47],[.060,.78],[.095,1.02]],6,1,.9)}
/* 拱圈與拱心石 */for(const [c,r,q,e] of ARC){const P=[];for(let k=0;k<=26;k++){const t=k/26*Math.PI;P.push([c+r*Math.cos(t),q+e*Math.sin(t)])}mbS(B,P,false,[[.70,0],[.70,.12],[.62,.18],[.16,.18],[.08,.10],[0,.10],[0,-.4]],(a,b,d,k)=>F(a,b,d,k),1);fB(B,F,c-.36,c+.36,q+e-.10,q+e+.86,0,.30,1,0);disc(B,F,c,q+e+.42,.17,.315,2,0,14)}
/* 分水尖：半圓的墩頭 */for(const v of [-6.75,6.75]){const u=s>0?-v:v,G=(a,b,d,e)=>e?[s*d,b,-s*a]:[s*(W+d),b,Z-s*(u+a)];/* 朝外的半圈 */mbL(B,G,[[1.06,-1.35],[1.06,.42],[1.16,.46],[1.16,.60],[.98,.72],[.55,1.02],[0,1.22]],22,24,1,0,0,Math.PI);fB(B,F,u-.66,u+.66,.6,y(v)-.42,0,.20,24,0)}
/* 石像的基座 */PV.forEach((v,i)=>{const X=s*(W+.12),Y=y(v),H=1.72;mbB(B,X-.66,X+.66,Y-.5,Y+.28,Z+v-.66,Z+v+.66,1,'u');mbB(B,X-.54,X+.54,Y+.28,Y+H,Z+v-.54,Z+v+.54,1,'u');mbS(B,sq(X,Z+v,.54),true,corn(.26,.18).map(q=>[q[0],q[1]-.26]),flat(Y+H+.10),1);mbS(B,sq(X,Z+v,.54),true,[[0,.28],[.10,.28],[.10,.34],[.04,.40],[0,.42]],flat(Y),2);mbQ(B,[X-.6,Y+H+.1,Z+v+.6],[X+.6,Y+H+.1,Z+v+.6],[X+.6,Y+H+.1,Z+v-.6],[X-.6,Y+H+.1,Z+v-.6],1);
const w=[[2,4,3,6],[5,0,7,1]][s>0?1:0][i],S=1.36;BRST.push([X,Y+H+.10,Z+v,S,-s*Math.PI/2,w]);PLQ.push([X-s*.552,Y+.98,Z+v,.24,-s*Math.PI/2,w]);SPT.push({x:s*(W-1.1),z:Z+v,r:2.4,t:()=>'讀基座上的字',f:()=>{capt(STV[w][0],STV[w][1],9500);ting(523,.03,2.4)}})});
/* 橋頭的燈柱 */for(const e of [-1,1]){const X=s*(W+.12),z=Z+e*(L+.35),O=(a,b,c,k)=>k?[a,b,c]:[X+a,b,z+c];mbB(B,X-.62,X+.62,-.3,.42,z-.62,z+.62,1,'u');mbB(B,X-.48,X+.48,.42,2.5,z-.48,z+.48,1,'u');mbS(B,sq(X,z,.48),true,corn(.34,.24).map(q=>[q[0],q[1]-.34]),flat(2.72),1);mbQ(B,[X-.6,2.72,z+.6],[X+.6,2.72,z+.6],[X+.6,2.72,z-.6],[X-.6,2.72,z-.6],1);mbL(B,O,[[.30,2.72],[.34,2.86],[.16,2.98],[.12,3.12],[.26,3.22],[.27,3.28]],14,2);mbL(B,O,[[.14,3.26],[.33,3.40],[.42,3.66],[.36,3.94],[.17,4.10]],16,25);mbL(B,O,[[.22,4.06],[.25,4.13],[.12,4.24],[.16,4.36],[.01,4.70]],10,2);rounds.push([X,z,.72])}
boxes.push([s>0?W-.44:-W-.95,s>0?W+.95:-W+.44,Z-L-.4,Z+L+.4])}
CTYL.add1(B);
/* ---- 大路：城門 → 橋 → 起點的圓場 ---- */
{const P=[],N=[],K=[],I=[],q=(x0,x1,z0,z1,h,k)=>{const o=P.length/3;P.push(x0,h,z1,x1,h,z1,x1,h,z0,x0,h,z0);for(let i=0;i<4;i++){N.push(0,1,0);K.push(k)}I.push(o,o+1,o+2,o,o+2,o+3)},side=(x,z0,z1,h,n)=>{const o=P.length/3,a=n>0?[z1,z0]:[z0,z1];P.push(x,-.1,a[0],x,-.1,a[1],x,h,a[1],x,h,a[0]);for(let i=0;i<4;i++){N.push(n,0,0);K.push(11)}I.push(o,o+1,o+2,o,o+2,o+3)};
for(const [a,b] of [[205.9,Z-L+.02],[Z+L-.02,STZ-7.4]]){q(-4.5,4.5,a,b,.065,9);for(const s of [-1,1]){q(s>0?4.5:-5.0,s>0?5.0:-4.5,a,b,.12,4);side(s*5.0,a,b,.12,s);side(s*4.5,a,b,.12,-s)}}
const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('normal',new T.Float32BufferAttribute(N,3));g.setAttribute('aK',new T.Float32BufferAttribute(K,1));g.setIndex(I);const e=new T.Mesh(g,CTYL.fl.material);e.receiveShadow=true;sc.add(e)}
/* 起點：圓場中間一朵十二瓣的石花，指向城門 */
{const C_=mbN(),F=(x,q,z,e)=>e?[x,q,z]:[x,q,STZ+z];mbL(C_,F,[[8.6,-.1],[8.6,.10],[8.46,.13],[7.9,.13]],64,1);mbL(C_,F,[[7.9,.13],[7.9,.09],[0,.09]],64,26);for(const [a,b] of [[7.15,6.98],[4.6,4.45],[1.5,1.38]])mbL(C_,F,[[a,.094],[b,.094]],64,2);for(let i=0;i<12;i++){const t=i/12*TAU2,c=Math.sin(t),s=-Math.cos(t),P=(r,u)=>[c*r-s*u,.096,STZ+s*r+c*u],l=i%3?4.3:6.8,w=i%3?.42:.60;mbQ(C_,P(1.5,0),P(2.6,w),P(l,0),P(2.6,-w),i%3?1:2)}
/* 兩旁的矮牆與石椅 */for(const s of [-1,1]){const a0=s>0?-.62:Math.PI-.62,a1=a0+1.24;mbL(C_,F,[[8.9,0],[8.9,.92],[9.0,.96],[9.0,1.06],[8.2,1.06],[8.2,.96],[8.3,.92],[8.3,.52],[7.62,.52],[7.62,.42],[7.72,.40],[7.72,.09]],24,1,1,0,a0,a1);for(const a of [a0,a1]){const x=Math.cos(a)*8.6,z=STZ+Math.sin(a)*8.6;mbB(C_,x-.42,x+.42,0,1.28,z-.42,z+.42,1,'u');mbB(C_,x-.50,x+.50,1.28,1.40,z-.50,z+.50,1);const G=(p,q,r,e)=>e?[p,q,r]:[x+p,q,z+r];mbL(C_,G,[[.20,1.40],[.24,1.5],[.12,1.58],[.34,1.86],[.30,2.12],[.10,2.30],[.02,2.42]],14,2);rounds.push([x,z,.6])}for(let i=0;i<=8;i++){const a=a0+(a1-a0)*i/8;rounds.push([Math.cos(a)*8.35,STZ+Math.sin(a)*8.35,.62])}}
CTYL.add1(C_)}
/* 夾道的柏樹與玫瑰 */for(let z=214;z<352;z+=8.5){if(Math.abs(z-Z)<L+3)continue;for(const s of [-1,1]){const x=s*8.3,e=1.02+.08*Math.sin(z*1.7+s);cyp.push([x,5.9*e-.05,z,1.25*e,11*e]);rounds.push([x,z,.42]);for(const d of [2.6,4.25,5.9])bu[d==4.25?1:0].push([x+Math.sin(z+d)*.3,.35,z+d,.40+.10*Math.abs(Math.sin(z*3.1+d)),.6,-.02])}}
}
