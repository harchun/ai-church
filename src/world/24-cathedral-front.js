/* ======== 正立面 ======== */
{const F=onW(0,-116.5,1,0,0,1),cx=[10,20.5,31,42];
/* 簷部：柱子上方略微前凸 */
const fr=(z,p)=>{const r=[[46.2,-124]];r.push([46.2,z]);for(const c of [42,31,20.5,10,-10,-20.5,-31,-42])r.push([c+3,z],[c+3,z+p],[c-3,z+p],[c-3,z]);r.push([-46.2,z],[-46.2,-124]);return r},E=fr(-111.2,.55);
entB(E,false,43,8.6,2.9,tvs,{md:stu});put0(box(92.4,8.4,12.6),trav).position.set(0,47.2,-117.6);lid([[-49,-124],[-49,-108.4],[49,-108.4],[49,-124]],51.55,true,lead);
/* 門廊天花 */
coffA(18,2,(u,v,d)=>[-45.6+u*91.2,42.95-.6+d*.6,-116.4+v*5.1],{as:1,a:stu,b:blu,r:.8});
for(const x of cx)for(const s of [-1,1])pil(s*x,-116.5,0,4.2,.7,0,43,tvs,stu);
/* 山花 */
const G=onW(0,-111.4,1,0,0,1),y0=51.6;{const sh=new T.Shape();sh.moveTo(-26,0);sh.lineTo(26,0);sh.lineTo(0,11.6);sh.closePath();const g=new T.ExtrudeGeometry(sh,{depth:8,bevelEnabled:false});g.translate(0,y0,-119.6);put0(g,trav);
 const rk=[[27,y0],[0,y0+12.05],[-27,y0]];put0(sweep(rk,false,[[2.6,0],[2.6,3.6],[2.3,3.5],[1.7,3.1],[1.6,2.3],[1.1,2.2],[.9,1.3],[.5,1.1],[.45,.6],[0,.5],[0,0]],G),stu);
 for(const s of [-1,1])for(let i=1;i<17;i++){const t=i/17,p=G(s*27*(1-t),y0+12.05*t-.35,.4,0);rep(dn0,stu,p[0],p[1],p[2],.85,.85,1.3,0,true,0,-s*.42)}
 /* 浮雕：光芒與花環 */put0(sweep(rnd2(0,y0+4.4,2.7,36),true,fram(.7,.8),G),gilt);rep(disG,blu,0,y0+4.4,-111.25,2.7,2.7,.5);rep(boxG,gilt,0,y0+4.4,-110.9,.5,3.9,.35);rep(boxG,gilt,0,y0+5,-110.9,2.5,.5,.35);for(let i=0;i<32;i++){const a=i/32*TAU,ca=Math.cos(a),sa=Math.sin(a),lim=sa>0?(7.3-Math.abs(ca)*1.2):sa<-.2?4/Math.max(.35,-sa):7.5,l=Math.min(i%2?1.9:3.2,lim-3.5);if(l<.5)continue;const r=3.45+l/2;rep(rayG,gilt,ca*r,y0+4.4+sa*r,-111.3,.3,l,.25,0,false,0,a-Math.PI/2)}for(const s of [-1,1])rep(garG,stu,s*12.6,y0+2.6,-111.35,5.2,2.3,1.3)}
/* 頂樓與欄杆 */
const A=[[45,-124],[45,-116.5],[-45,-116.5],[-45,-124]];put0(sweep(A,false,corn(2.6,1.7),flat(58.6)),stu);for(const s of [-1,1])for(const x of [31,42.4])pil(s*x,-116.5,0,2.6,.7,51.8,58.6,tvs,stu);for(const s of [-1,1]){for(const x of [36.7]){panl(F,s*x,6,53.2,57.6,.7,stu)}balus([[s>0?45:-26,-117.4],[s>0?26:-45,-117.4]],false,61.2,2.9,tvs,{ped:9.5})}
/* 角柱與側面 */
for(const s of [-1,1]){pil(s*45,-120.3,s*Math.PI/2,4,1,0,43,tvs,stu);put0(sweep(rev(s,[[45,-124],[45,-116.5]]),false,plin(3.4,1),flat(0)),tvs)}
put0(sweep([[45,-116.5],[7.2,-116.5]],false,plin(2.6,.5),flat(0)),tvs);put0(sweep([[-7.2,-116.5],[-45,-116.5]],false,plin(2.6,.5),flat(0)),tvs);
/* 門與窗的石框 */
for(const s of [-1,1]){for(const [x,h] of [[15.25,2],[36.5,3]]){const M=(a,b,c,d)=>F(d?a:a+s*x,b,d?c:c+.0,d);put0(sweep([[3.5,0],[3.5,17.6],[-3.5,17.6],[-3.5,0]],false,fram(1.25,1.1),M),stu);
  const L=(yy,hw,H,P)=>put0(sweep([[hw,0],[hw,P*.35],[-hw,P*.35],[-hw,0]],false,corn(H,P*.65),(a,b,c,d)=>{const q=F(d?a:a+s*x,0,b,d);return d?[q[0],c,q[2]]:[q[0],yy+c,q[2]]}),stu);L(19.2,4.9,1.5,2.4);for(const e of [-1,1])rep(mod0,stu,s*x+e*4.35,16.6,-116.4,1,2.6,1.5);
  const r=h==2?[[5.9,20.6],[0,22.9],[-5.9,20.6]]:Array.from({length:15},(_,i)=>{const a=i/14*2-1;return [-a*5.9,20.6+2.2*(1-a*a)]});put0(sweep(r,false,[[.8,0],[.8,1.9],[.5,1.7],[.25,1.1],[0,1],[0,0]],M),stu);
  }
 for(const x of [25.75,36.5,15.25])win(F,s*x,6.1,16.4,23.4,{m:stu,k:.8,d:.9});
 /* 壁龕：牆上真的挖進去的半圓龕，龕頂是扇貝 */const nx=s*25.75;put0(sweep(arcP(5.6,14.5,3.4),false,fram(1,1.1),(a,b,c,d)=>F(d?a:a+nx,b,c,d)),stu);NI.push([nx,4.6,-117.15,5.0,0]);rep(pedG,stu,nx,2.3,-116.9,3.5,2.17,3.0);
 {const zf=-116.5,r=2.8,D=2.75,y1=15.1,B=(x0,x1,ya,yb,za,zb)=>add(new T.BoxGeometry(x1-x0,yb-ya,zb-za),trav,(x0+x1)/2,(ya+yb)/2,(za+zb)/2),X=(a,b)=>s>0?[a,b]:[-b,-a];B(...X(6.25,22.95),0,60,-124,zf);B(...X(28.55,45),0,60,-124,zf);B(...X(22.95,28.55),0,3.4,-124,zf);B(...X(22.95,28.55),17.9,60,-124,zf);B(...X(22.95,28.55),3.4,17.9,-124,zf-D-.05);
 const sh=new T.Shape();sh.moveTo(-r,y1);sh.lineTo(-r,17.9);sh.lineTo(r,17.9);sh.lineTo(r,y1);sh.absarc(0,y1,r,0,Math.PI,false);put0(mv(new T.ShapeGeometry(sh,24),nx,0,zf),trav);
 const grd=(nu,nv,f,m)=>{const p=[],ix=[];for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++)p.push(...f(i/nu,j/nv));for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const a=j*(nu+1)+i,b=a+1,c=a+nu+1,d=c+1;ix.push(a,b,d,a,d,c)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);g.computeVertexNormals();put0(g.toNonIndexed(),m)};
 grd(28,1,(u,v)=>{const a=u*Math.PI;return [nx-r*Math.cos(a),3.4+(y1-3.4)*v,zf-D*Math.sin(a)]},tvs);
 grd(88,14,(u,v)=>{const a=u*Math.PI,t=.06+.94*v,R=t*(1-.030*Math.abs(Math.cos(a*5.5))),x=R*Math.cos(a),y=R*Math.sin(a),q=Math.sqrt(Math.max(0,1-t*t)),k=.27*Math.pow(t,.8)*(1-Math.abs(Math.cos(a*5.5)))-.05*t;return [nx-r*x,y1+r*y,zf-D*q-k*(.35+.65*q)-.02]},stu);
 {const P=[];for(let i=0;i<=28;i++){const a=i/28*Math.PI;P.push([nx+r*Math.cos(a),zf-D*Math.sin(a)])}put0(sweep(P,false,[[0,0],[.10,.02],[.20,.10],[.20,.22],[.13,.27],[.13,.36],[.05,.44],[0,.46]],flat(14.72)),stu)}
 /* 基座的名字 */PLQ.push([nx,3.42,-115.37,.92,0,s<0?0:1])}}
/* 中央大門：巨拱、藻井拱腹、小神龕門 */
win(F,0,13.6,25.4,0,{m:stu,k:1.9,d:1.8});win(F,0,12.7,15.2,27.4,{m:stu,k:1.1,d:1.2});
for(const s of [-1,1]){col0(s*4.95,-115.6,.62,.1,9.4,marble,gilt);pil(s*4.95,-116.9,0,1.3,.4,.1,9.4,marble,gilt)}
entB([[6,-117],[6,-114.7],[-6,-114.7],[-6,-117]],false,9.4,1.9,.9,stu,{md:gilt});lid([[-6,-117],[-6,-114.6],[6,-114.6],[6,-117]],9.42,false,stu);
{const P=onW(0,-116.6,1,0,0,1);const sh=new T.Shape();sh.moveTo(-6,0);sh.lineTo(6,0);sh.lineTo(0,3);sh.closePath();const g=new T.ExtrudeGeometry(sh,{depth:1.6,bevelEnabled:false});g.translate(0,11.3,-116.9);put0(g,stu);{const RK=[[6.75,11.3],[0,14.72],[-6.75,11.3]];put0(sweep(RK,false,[[.62,0],[.62,2.42],[.56,2.44],...bow([.56,2.40],[.40,2.12],'s',4),[.36,2.10],[.36,1.86],[.26,1.84],[.26,1.62],...bow([.26,1.58],[.10,1.44],'n',3),[0,1.42],[0,0]],P),stu);put0(sweep(RK,false,[[.66,2.30],[.66,2.47],[.60,2.47],[.60,2.30]],P),gilt,{cast:false});const l=Math.hypot(6.75,3.42),a=Math.atan2(3.42,6.75);for(const s of [-1,1])for(let i=1;i<27;i++){const t=i/27,q=P(s*6.75*(1-t),11.3+3.42*t+.02,1.40,0);rep(dn0,stu,q[0],q[1],q[2],.13,.15,.20,0,false,0,-s*a)}}
}}
