/* ======== 柱廊 ======== */
for(const s of [-1,1]){const A=(r,a)=>[s*Math.cos(a)*r,-69+Math.sin(a)*r],a0=-41*Math.PI/180,a1=61*Math.PI/180,K=30,p=[];for(let i=0;i<=K;i++)p.push(A(56,a0+(a1-a0)*i/K));for(let i=K;i>=0;i--)p.push(A(44.6,a0+(a1-a0)*i/K));const q=s>0?p:p.slice().reverse();
 entB(q,true,18.45,3.9,1.5,tvs,{md:stu,mod:0});lid(offP(q,1.5),22.3,true,tvs);lid(q,18.47,false,tvs);
 for(const [r,f] of [[56.4,1],[44.2,-1]]){const L=[];for(let i=0;i<=K;i++)L.push(A(r,a0+.02+(a1-a0-.04)*i/K));balus((s*f>0)?L:L.reverse(),false,22.3,2,tvs,{ped:0})}}
/* ======== 穹頂 ======== */
{const cz=-259+0,Z=-224,C=(r,k=80)=>rnd2(0,Z,r,k);
put0(sweep(C(27.5),true,plin(3.4,2.6),flat(76.8)),tvs);entB(C(26.2),true,94.6,5.2,2.4,tvs,{md:stu});
for(let i=0;i<20;i++){const a=i/20*TAU,ca=Math.cos(a),sa=Math.sin(a),nx=ca,nz=sa,tx=-sa,tz=ca,ry=Math.atan2(nx,nz);const b=[[-1.7,0],[-1.7,3],[1.7,3],[1.7,0]].map(([u,v])=>[ca*26.1+tx*u+nx*v,Z+sa*26.1+tz*u+nz*v]);entB(b,false,94.6,5.2,1.5,tvs,{md:stu,mod:0});lid(offP(b,1.3),99.7,true,lead);rep(urnG,stu,ca*28,99.7,Z+sa*28,1.3,1.9,1.3)}
for(let i=0;i<12;i++){const a=i/12*TAU+.157,W=onW(Math.cos(a)*26,Z+Math.sin(a)*26,-Math.sin(a),Math.cos(a),Math.cos(a),Math.sin(a));win(W,0,3.9,11.8,81.3,{m:stu,k:.55,d:.8,hood:i%2?3:2})}
put0(sweep(C(25.6),true,corn(2.2,1.2),flat(99.8)),stu);
/* 肋與老虎窗 */
const R=25.15,Y=97,sy=1.22;for(let i=0;i<16;i++){const a=i/16*TAU,p=[];for(let k=0;k<=22;k++){const t=(.06+.88*k/22)*Math.PI/2;p.push([R*Math.cos(t),Y+R*Math.sin(t)*sy])}const W=(x,y,h,d)=>{const ca=Math.cos(a),sa=Math.sin(a);return d?[ca*x-sa*h,y,sa*x+ca*h]:[ca*x-sa*h,y,Z+sa*x+ca*h]};
 put0(sweep(p.slice().reverse().reverse(),false,[[0,-.95],[.55,-.95],[.55,-.5],[.95,-.42],[.95,.42],[.55,.5],[.55,.95],[0,.95]].slice().reverse(),(x,y,h,d)=>W(x,y,h,d)),stu);
 const b=a+TAU/32;[[.30,2.1],[.62,1.6],[.92,1.05]].forEach(([t,z])=>{const x=R*Math.cos(t),y=Y+R*Math.sin(t)*sy;rep(lucG,stu,Math.cos(b)*(x-.4),y-z*.4,Z+Math.sin(b)*(x-.4),z,z,z,Math.atan2(Math.cos(b),Math.sin(b)));rep(lucD,brz,Math.cos(b)*(x-.4),y-z*.4,Z+Math.sin(b)*(x-.4),z,z,z,Math.atan2(Math.cos(b),Math.sin(b)))})}
/* 燈籠亭 */
put0(sweep(C(6.2,40),true,corn(2.2,1.3),flat(125.6)),stu);lid(offP(C(6.2,40),1.2),127.7,true,lead);balus(C(6.6,40),true,127.8,1.5,tvs);put0(new T.CylinderGeometry(3.1,3.1,9.6,24),tvs).position.set(0,132.4,Z);
for(let i=0;i<8;i++){const a=i/8*TAU,b=a+TAU/16;col0(Math.cos(a)*4.4,Z+Math.sin(a)*4.4,.52,127.8,136.4,tvs,stu,-a);const W=onW(Math.cos(b)*3.05,Z+Math.sin(b)*3.05,-Math.sin(b),Math.cos(b),Math.cos(b),Math.sin(b));win(W,0,1.25,5.6,129.2,{m:stu,k:.28,d:.35});const sh=new T.CircleGeometry(1,3);rep(boxG,brz,Math.cos(b)*3,131.8,Z+Math.sin(b)*3,1.15,5,.15,Math.atan2(Math.cos(b),Math.sin(b)))}
entB(C(4.6,40),true,136.4,2,.9,stu,{mod:0});put0(mv(lathe([[5.2,0],[4.9,.4],[3.9,1],[2.7,2.6],[1.7,4.6],[1.2,6.2],[1.5,6.5],[1.5,6.9],[.9,7.2],[.5,8],[0,8.1]],32),0,138.3,Z),lead);for(let i=0;i<8;i++){const a=i/8*TAU;rep(urnG,stu,Math.cos(a)*4.8,138.4,Z+Math.sin(a)*4.8,.6,.8,.6)}}
/* 兩座小穹頂 */
for(const s of [-1,1]){const X=s*30.5,Z=-149,C=r=>rnd2(X,Z,r,40);put0(sweep(C(9.6),true,plin(1.8,1),flat(37.6)),tvs);entB(C(8.9),true,47.2,2.4,1.2,tvs,{md:stu,mod:0});for(let i=0;i<5;i++){const a=i/5*TAU+.31,W=onW(X+Math.cos(a)*8.6,Z+Math.sin(a)*8.6,-Math.sin(a),Math.cos(a),Math.cos(a),Math.sin(a));win(W,0,2.4,6.2,39.8,{m:stu,k:.4,d:.5});rep(boxG,brz,X+Math.cos(a)*8.62,42.8,Z+Math.sin(a)*8.62,2.3,5.8,.12,Math.atan2(Math.cos(a),Math.sin(a)))}
 for(let i=0;i<10;i++){const a=i/10*TAU,p=[];for(let k=0;k<=12;k++){const t=(.05+.85*k/12)*Math.PI/2;p.push([9.05*Math.cos(t),49+9.05*Math.sin(t)*1.15])}put0(sweep(p,false,[[0,.4],[.35,.35],[.35,-.35],[0,-.4]],(x,y,h,d)=>{const ca=Math.cos(a),sa=Math.sin(a);return d?[ca*x-sa*h,y,sa*x+ca*h]:[X+ca*x-sa*h,y,Z+sa*x+ca*h]}),stu)}}
