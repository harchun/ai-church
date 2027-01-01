/* ======== 城裡怎麼走：每一處地面的高度、擋路的牆、可以上去的鐘樓與城牆 ======== */
{const {x:bx,z:bz}=BEL,OD=CTYL.od,HL_=PUB.find(p=>p.k=='hall'),PL_=PUB.find(p=>p.k=='pool'),H=CTY.h;
/* 鐘樓坡道的位置：從南面正中算起，繞一圈是 0 到 4 */
CTYL.bp=(x,z)=>{const a=x-bx,b=z-bz,p=Math.abs(a),q=Math.abs(b),r=b>=p?(a/b+1)/2:a>=q?1+(-b/a+1)/2:-b>=p?2+(-a/-b+1)/2:3+(b/p+1)/2;return (r+3.5)%4};
/* 城裡的地面；不在城裡、或是在園子的草地上就交給地形 */
ctyG=(x,z)=>{const c=ctyD(x,z);if(c>5)return null;{const y=brY(x,z);if(y!=null)return y}if(c>-4.1)return .06;const k=CTYL.fk(x,z);
for(const q of CTYL.IN||[])if(x>q[0]&&x<q[1]&&z>q[2]&&z<q[3])return q[4];if(Math.abs(x-HL_.x)<HL_.w/2+.8&&Math.abs(z-HL_.z)<HL_.d/2+.8)return .26;if(Math.abs(x-PL_.x)<PL_.w/2+1&&Math.abs(z-PL_.z)<PL_.d/2+1)return .24;
const r=Math.hypot(x-OD.x,z-OD.z);if(r<19){if(r<5.4)return .5;const a=Math.atan2(z-OD.z,x-OD.x)-OD.TH-Math.PI,w=Math.abs(Math.atan2(Math.sin(a),Math.cos(a)));if(r>OD.r0&&w<Math.PI/2+.36)return r<OD.r0+9.2?.52+.42*Math.floor((r-OD.r0)/.92):.10+4.2;return .06}
return k>0?CTYL.fy(k):null};
/* 樓上的地面：傳回這一點所有高於地面的樓層 */const UP=[];CTYL.LV=CTYL.LV||[];
const lev=(x,z)=>{UP.length=0;const c=ctyD(x,z);if(c>-14&&c<14){/* 城牆上 */if(c>-3.75&&c<3.4)UP.push(WTOP);else for(const s of WST)if(x>s.x0&&x<s.x1&&z>s.z0&&z<s.z1){const t=((s.k%2?z:x)-s.a)/(s.b-s.a);UP.push(Math.max(0,Math.min(1,t))*WTOP)}
for(const g of CTY.G){const u=g.k==0?x-g.x:g.k==2?g.x-x:g.k==1?g.z-z:z-g.z,d=g.k==0?z-g.z:g.k==2?g.z-z:g.k==1?x-g.x:g.x-x;if(Math.abs(u)<26.6&&d>-8.9&&d<-3.1){UP.push(WTOP);break}}
for(const a of [-H,H])for(const b of [CTY.z-H,CTY.z+H])if(Math.hypot(x-a,z-b)<8)UP.push(WTOP)}
const p=Math.abs(x-bx),q=Math.abs(z-bz),m=Math.max(p,q);if(m<5.6){const P=CTYL.bp(x,z);if(m>=2.6)for(let k=0;k<10;k++)UP.push(BELR*(k+P/4));if(m<2.6||P<2.7)UP.push(BELT)}for(const f of CTYL.LV)f(x,z,UP);return UP};
/* 腳下是哪一層：不高於現在位置一步的最高那一層 */footY=(x,z,y)=>{let b=gy(x,z);if(ctyD(x,z)<16)for(const h of lev(x,z))if(h<=y+.95&&h>b)b=h;/* 在樓上時，下面沒有東西接著就不能走 */return b};
/* 鐘樓的牆：南面留門 */const A=6.5,I=2.6,t=.9;SOL.push([bx-A,bx+.5,bz+A-t,bz+A,-1,BELT+20],[bx+2.5,bx+A,bz+A-t,bz+A,-1,BELT+20],[bx+.5,bx+2.5,bz+A-t,bz+A,4.5,BELT+20],[bx-A,bx+A,bz-A,bz-A+t,-1,BELT+20],[bx-A,bx-A+t,bz-A,bz+A,-1,BELT+20],[bx+A-t,bx+A,bz-A,bz+A,-1,BELT+20],[bx-I,bx+I,bz-I,bz+I,-1,BELT-1]);
/* 角樓的牆：步道那一層，斜的四面擋住 */for(const a of [-H,H])for(const b of [CTY.z-H,CTY.z+H])for(const i of [-1,1])for(const j of [-1,1])SOL.push([a+i*7.4-1.3,a+i*7.4+1.3,b+j*7.4-1.3,b+j*7.4+1.3,WTOP-2,WTOP+9]);
/* 十戒山平臺上的石墩與石椅 */SOL.push(...LDG.sol);/* 門樓：塔與門額在步道那一層也擋路 */for(const g of CTY.G){const R=(u0,u1,d0,d1,y0,y1)=>{const P=(u,d)=>g.k==0?[g.x+u,g.z+d]:g.k==2?[g.x-u,g.z-d]:g.k==1?[g.x+d,g.z-u]:[g.x-d,g.z+u],a=P(u0,d0),b=P(u1,d1);SOL.push([Math.min(a[0],b[0]),Math.max(a[0],b[0]),Math.min(a[1],b[1]),Math.max(a[1],b[1]),y0,y1])};R(-26,26,-.3,5,WTOP-1,WTOP+40);R(-13.4,13.4,-2.9,0,WTOP-1,WTOP+12)}
/* 房子與公共建築：一排一排的，擋住整排 */const seen=new Set();for(const [T_,x,z,ry,,,,,sx] of CH){const s=HSE[T_],n=[Math.sin(ry),Math.cos(ry)],w=s.w*sx/2,d=s.d,c=Math.abs(n[1])>.5,cx=x-n[0]*d/2,cz=z-n[1]*d/2,hw=c?w:d/2,hh=c?d/2:w,p=s.sid&&s.w<14&&s.fl[0].n==1;if(p){/* 門樓：中間走得過去 */const o=2.0;if(c){boxes.push([cx-hw,x-o,cz-hh,cz+hh],[x+o,cx+hw,cz-hh,cz+hh])}else boxes.push([cx-hw,cx+hw,cz-hh,z-o],[cx-hw,cx+hw,z+o,cz+hh]);continue}boxes.push([cx-hw,cx+hw,cz-hh,cz+hh])}
}
