/* ======== 大教堂外觀 ======== */
const ZF=-124,ZB=-281.5,bayZ=i=>-131.4-16.25*i,winZ=i=>-139.5-16.25*i,rev=(s,p)=>s>0?p:p.map(q=>[-q[0],q[1]]).reverse();
/* 沿側牆前進、遇到壁柱就外凸的路徑 */
const jog=(x,z0,z1,cs,hw,p)=>{const r=[[x,z0]];for(const c of [...cs].sort((a,b)=>a-b)){r.push([x,c-hw],[x+p,c-hw],[x+p,c+hw],[x,c+hw])}r.push([x,z1]);return r};
for(const s of [-1,1]){const cs=Array.from({length:10},(_,i)=>bayZ(i)).filter(z=>z>ZB+3),W=onW(s*37.5,0,0,1,s,0),ry=s*Math.PI/2;
 put0(sweep(rev(s,jog(37.5,ZB,ZF,cs,2.6,1)),false,plin(4.2,1.1),flat(0)),tvs);
 for(const z of cs){rep(pilB,tvs,s*37.5,0,z,.01,.01,.01);pil(s*37.5,z,ry,3.6,1.25,3.9,32.6,tvs,stu)}
 entB(rev(s,jog(37.5,ZB,ZF,cs,2.1,1)),false,32.6,6.2,2.6,tvs,{md:stu});
 balus(rev(s,[[38.4,ZB+1],[38.4,ZF-1]]),false,38.8,3.2,tvs,{ped:16.25,urn:1.25});
 for(let i=0;i<9;i++){win(W,winZ(i),8.2,24.2,5.9,{m:stu,k:1,d:1,hood:0});panl(W,winZ(i),6.6,1.1+3.2,5.0,.01,tvs)}
 /* 斜頂 */{const p=[],n=[],a=[s*39.5,38.7],b=[s*22.4,40.9],q=[[a,ZB],[b,ZB],[b,ZF],[a,ZF]].map(([k,z])=>[k[0],k[1],z]);const f=s>0?[0,2,1,0,3,2]:[0,1,2,0,2,3];for(const k of f){p.push(...q[k]);n.push(s*.127,.992,0)}const e=put0(rawG(p,n),lead)}
 for(const z of [-214,-234]){gi=z>-220?1:2;pane(10,27.5,s*22.95,43.75,z,ry);win(onW(s*22.8,0,0,1,s,0),z,10.1,27.6,43.7,{m:stu,k:.8,d:.9})}
 add(box(.24,37,155),trav,s*22.7,58.6,-201.3);add(box(.24,34,155),trav,s*37.46,17,-201.3);
 /* 渦卷扶壁 */{const sh=new T.Shape();sh.moveTo(0,0);sh.lineTo(12.5,0);sh.lineTo(12.5,1.2);sh.quadraticCurveTo(12.9,3.6,10.6,3.7);sh.quadraticCurveTo(8.9,3.6,9.2,2.3);sh.quadraticCurveTo(5,2.4,3.2,8.6);sh.quadraticCurveTo(3.6,11.6,1.4,11.8);sh.lineTo(0,11.8);sh.closePath();const g=new T.ExtrudeGeometry(sh,{depth:1.5,bevelEnabled:true,bevelSize:.18,bevelThickness:.18,bevelSegments:2,curveSegments:10});g.translate(0,0,-.75);if(s<0)g.rotateY(Math.PI);const G=g.toNonIndexed(),D=new T.CylinderGeometry(1,1,1,20);D.rotateX(Math.PI/2);for(const z of cs){rep(G,tvs,s*22.6,40,z,1,1,1);for(const [x,y,r] of [[10.9,42.1,1.05],[1.7,50.2,1.05]])for(const e of [-1,1])rep(volG,stu,s*(22.6+x),y,z+e*.95,r,r,.25)}}
 /* 高窗層 */const W2=onW(s*22.75,0,0,1,s,0),ks=cs.filter(z=>z>-205||z<-245);for(const z of ks)pil(s*22.75,z,ry,2.8,.9,52,71.5,tvs,stu);
 for(const i of [0,1,2,3,7,8]){win(W2,winZ(i),6.6,11.6,41.4,{m:stu,k:.85,d:.9,hood:i%2?3:2});panl(W2,winZ(i),7.6,61,69.5,.8,stu);rep(garG,stu,s*22.8,66.6,winZ(i),3,2.6,.9,ry)}
 entB(rev(s,jog(22.75,ZB,ZF,ks,1.7,.7)),false,71.5,6,2.1,tvs,{md:stu});}
/* 背面 */
{const W=onW(0,-281.25,1,0,0,-1);entB([[-37.5,-281.25],[-22.75,-281.25]],false,32.6,6.2,2.6,tvs,{md:stu});entB([[22.75,-281.25],[37.5,-281.25]],false,32.6,6.2,2.6,tvs,{md:stu});entB([[-22.75,-281.25],[22.75,-281.25]],false,71.5,6,2.1,tvs,{md:stu});for(const x of [-35,-24.6,24.6,35])pil(x,-281.25,Math.PI,3.6,1.25,3.9,32.6,tvs,stu);for(const x of [-20.6,20.6])pil(x,-281.25,Math.PI,2.8,.9,40,71.5,tvs,stu);put0(sweep(rnd2(0,51.5,16.3,64),true,fram(2.4,1.8),(a,b,c,d)=>W(a,b,c,d)),stu);
/* 北門大街直直對著這一面：和裡面一樣的五扇彩窗，石牆、基座、壁柱都和兩側接起來 */
add(box(75,32.7,.12),trav,0,16.35,-281.27);{const q=new T.Shape();q.moveTo(-22.7,32.6);q.lineTo(22.7,32.6);q.lineTo(22.7,77.2);q.lineTo(-22.7,77.2);q.closePath();const h=new T.Path();h.absarc(0,51.5,17.4,0,TAU,true);q.holes.push(h);const g=new T.ShapeGeometry(q,48).toNonIndexed();g.rotateY(Math.PI);put0(g,trav).position.z=-281.33}
const Z=-281.25,cs=[[-35,2.3,1],[-24.6,2.4,1],[-18,1.75,.65],[-5.75,1.45,.65],[5.75,1.45,.65],[18,1.75,.65],[24.6,2.4,1],[35,2.3,1]],L=[[-37.5,Z+2.4],[-37.5,Z]];for(const [c,h,p] of cs)L.push([c-h,Z],[c-h,Z-p],[c+h,Z-p],[c+h,Z]);L.push([37.5,Z],[37.5,Z+2.4]);put0(sweep(L,false,plin(4.2,1.1),flat(0)),tvs);
for(const x of [-18,-5.75,5.75,18])pil(x,Z,Math.PI,Math.abs(x)>9?2.6:2.0,.9,3.9,30.7,tvs,stu);corB([[-22.75,Z],[22.75,Z]],false,30.7,1.9,1.6,tvs,{md:stu});
for(const [x,i] of [[11.5,9],[0,10],[-11.5,11]]){gi=i;pane(7.5,21,x,8.5,Z-.17,Math.PI);win(W,x,7.6,21.1,8.45,{m:stu,k:.85,d:.9,hood:0});panl(W,x,6.4,5.1,7.3,.35,stu)}
for(const [x,i] of [[29.8,6],[-29.8,8]]){gi=i;pane(5.2,16.6,x,8.5,Z-.17,Math.PI);win(W,x,5.3,16.7,8.45,{m:stu,k:.7,d:.9,hood:0});panl(W,x,4.6,5.1,7.3,.35,stu);panl(W,x,5.6,27.2,31.4,.4,stu);rep(garG,stu,x,30.1,Z-.15,2.6,2.2,.9,Math.PI)}
for(const x of [-21,21])panl(W,x,1.9,7.2,27.6,.35,stu);boxes.push([-39.4,39.4,Z-2.2,Z+.6])}
/* 主屋頂山牆線腳 */
for(const [z,n] of [[-46.5*0-125.4+0*1,1]]){const W=onW(0,-121.8,1,0,0,n);put0(sweep([[25.6,77.4],[0,90.2],[-25.6,77.4]],false,[[1.6,0],[1.6,2.4],[1.1,2.2],[.7,1.5],[.6,.9],[0,.7],[0,0]],W),stu);entB([[22.75,-121.75],[-22.75,-121.75]],false,71.5,6,2.1,tvs,{md:stu});for(const x of [-20.6,-7,7,20.6])pil(x,-121.75,0,2.6,.8,61.5,71.5,tvs,stu,)}
