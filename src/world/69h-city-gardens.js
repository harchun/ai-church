/* ======== 城裡的園子與城外的農地：樹籬、花叢、石椅、葡萄園、果園、麥捆 ======== */
{const rr=(()=>{let s=4177;return()=>(s=s*16807%2147483647)/2147483647})(),
bush=(k,x,z,s,y)=>bu[k].push([x,.35,z,s,.6,y??HL(x,z)-.02]),
cy=(x,z,s)=>{const Y=HL(x,z)-.05;cyp.push([x,5.9*s+Y,z,1.25*s,11*s]);rounds.push([x,z,.36*s]);ocA([x,z,.4])},
palm=(x,z,h)=>{pt.push([x,h/2+HL(x,z)+.02,z,1.2,h]);rounds.push([x,z,.3]);ocA([x,z,.4])},
tree=(k,x,z,h,sm)=>{const Y=HL(x,z)-.05;TR.push([x,z,h??rr(),k,sm?Y+.001:0,Y]);rounds.push([x,z,sm?.3:.6]);ocA([x,z,.6,sm?3:5])},
row=(x0,z0,x1,z1,st,f)=>{const n=Math.max(1,Math.round(Math.hypot(x1-x0,z1-z0)/st));for(let i=0;i<=n;i++)f(x0+(x1-x0)*i/n,z0+(z1-z0)*i/n,i)},
/* 園子裡能種東西的地方：不壓到路、建築與已經有的樹 */ok=(x,z,p=.8)=>bpR(x,z)>11.9&&!inBld(x,z,.3)&&!PTH.some(q=>x>q[0]-p&&x<q[1]+p&&z>q[2]-p&&z<q[3]+p)&&!PBR.some(q=>x>q[0]+2-p&&x<q[1]-2+p&&z>q[2]+2-p&&z<q[3]-2+p)&&!FNT.some(q=>Math.hypot(x-q[0],z-q[1])<4.4+p),
fre=(x,z,d)=>bpR(x,z)>11.9&&!ocN(x,z,()=>d),
/* 沿著步道兩旁的花籬 */hedge=(x0,z0,x1,z1,k,s=.42,st=1.25,y)=>row(x0,z0,x1,z1,st,(x,z,i)=>{if(ok(x,z,.35))bush(k<0?(i%5==2?1:0):k,x+rr()*.16-.08,z+rr()*.16-.08,s*(.9+rr()*.22),y)}),
/* 石椅 */BN=[],seat=(x,z,ry)=>{if(ok(x,z,.3)){BN.push([x,z,ry,HL(x,z)-.01]);const c=Math.abs(Math.cos(ry))>.5;boxes.push(c?[x-1.0,x+1.0,z-.32,z+.32]:[x-.32,x+.32,z-1.0,z+1.0])}};
/* 每一條步道：兩旁花籬，路口留空；長的路邊擺石椅 */
for(const [a,b,c,d] of PTH){if(a<=-60&&b<=60&&d-c>60||a>=60&&b<=76&&d-c>60||c<-290)continue;const L=b-a>d-c;if(L){for(const [z,k] of [[c-.75,0],[d+.75,0]]){hedge(a+.8,z,b-.8,z,-1);row(a+7,z,b-7,z,13,(x,zz,i)=>{if(b-a>30&&i%2==(z>c?1:0))seat(x,z>c?c+.62:c+.62,z>c?0:0)})}}else for(const x of [a-.75,b+.75])hedge(x,c+.8,x,d-.8,-1)}
/* 醫治之園：池邊兩排柏樹，屋前屋後是玫瑰與果樹 */
for(const x of [107.5,176.5])row(x,-287,x,-245,5.2,(X,z)=>cy(X,z,.72));row(114,-291.5,170,-291.5,5.6,(x,z)=>cy(x,z,.62));
for(const x of [92,99,185,192])row(x,-300,x,-222,8.4,(X,z,i)=>{if(ok(X,z,1.6)&&fre(X,z,4))tree([3,2,3,1][i%4],X,z,.25+rr()*.5,1)});
for(const z of [-190,-198,-206])for(const x of [92,99,185,192])if(ok(x,z,1.6)&&fre(x,z,4))tree(3,x,z,.3+rr()*.4,1);
for(const [x0,x1] of [[104,135],[149,180]])for(const z of [-163.2,-147,-141])hedge(x0,z,x1,z,z==-147?1:-1,.40,1.35);
/* 文教區：學生坐在大樹下讀書 */
for(const x of [122.3,135.7])for(const z of [22,32,42,52,62,72,-68,-78])if(ok(x,z,1.4)&&fre(x,z,5))tree(z%4?2:0,x,z,.15+rr()*.3,0);
{const p=PUB.find(q=>q.k=='odeon'),t=CTYL.od.TH+Math.PI;for(let i=-6;i<=6;i++){const a=t+i*.235,x=p.x+Math.cos(a)*22.6,z=p.z+Math.sin(a)*22.6;if(x<184&&ok(x,z,.4))cy(x,z,.74+.04*(i&1))}}
for(const z of [-76,-70])row(142,z,196,z,9,(x,Z,i)=>{if(fre(x,Z,5))tree(i%2?3:1,x,Z,.3,1)});
/* 萬國之園：棕樹、柏樹、橄欖、杏樹，各國的樹都種在一起 */
for(const s of [-1,1]){row(-142+s*5.2,-164.5,-142+s*5.2,-138,5.3,(x,z)=>palm(x,z,7.6));row(-142+s*27,-242,-142+s*27,-166,7.6,(x,z,i)=>{if(ok(x,z,1.2)&&fre(x,z,4))i%3==0?palm(x,z,8.2):i%3==1?cy(x,z,.86):tree(3,x,z,.5,1)});for(const z of [-150,-143])hedge(-142+s*8,z,-142+s*50,z,z==-150?-1:1,.42,1.35);row(-142+s*40,-236,-142+s*40,-168,11,(x,z,i)=>{if(ok(x,z,2)&&fre(x,z,6))tree(i%3,x,z,.4,0)})}
row(-166,-206,-118,-206,8,(x,z,i)=>{if(ok(x,z,1.5)&&fre(x,z,4))i%2?cy(x,z,.8):tree(3,x,z,.4,1)});
/* 客店的後園 */for(const z of [-262,-286])row(-130,z,-116,z,7,(x,Z,i)=>{if(ok(x,Z,1.4)&&fre(x,Z,4))tree(i%2?1:3,x,Z,.4,1)});for(const z of [-262,-286])row(-100,z,-90,z,7,(x,Z)=>{if(ok(x,Z,1.4)&&fre(x,Z,4))tree(3,x,Z,.4,1)});
/* 教堂兩旁：沿著步道的柏樹大道 */
for(const s of [-1,1]){row(s*57.6,-286,s*57.6,-126,10,(x,z)=>{if(fre(x,z,2))cy(x,z,1.12)});hedge(s*58.7,-289,s*58.7,-122,-1,.40,1.7);for(const b of BEDS)if(b[0]*s>0)hedge(s*77.4,b[2]+.8,s*77.4,b[3]-.8,-1,.44,1.5,.14);for(let z=-280;z<-120;z+=20)seat(s*60.9,z,Math.PI/2)}
/* ---- 城外：葡萄園（木樁、鐵絲與一行行的葡萄樹） ---- */
{const f=FLD.find(q=>q[0]=='vine'),PO_=[],WR=mbN();for(let z=f[3]+2;z<f[4]-1;z+=3){row(f[1]+2,z,f[2]-2,z,1.32,(x,Z,i)=>{if(rr()<.96)bush(i%2?0:2,x+rr()*.2-.1,Z+rr()*.12-.06,.40+rr()*.09)});row(f[1]+1.2,z,f[2]-1.2,z,7.4,(x,Z)=>PO_.push([x,Z,rr()*.3,HL(x,Z)]))}
const B=mbN();mbL(B,(x,y,z,e)=>[x,y,z],[[.055,-.2],[.05,1.65],[0,1.70]],6,4);CTYL.many(B,PO_,0);
/* 守望樓與酒醡（以賽亞書 5:2） */{const x=f[1]-9,z=(f[3]+f[4])/2+6,T0=mbN(),F=(a,b,c,e)=>e?[a,b,c]:[x+a,HL(x,z)+b,z+c];mbL(T0,F,[[3.4,-.3],[3.4,.5],[3.15,.7],[2.8,5.6]],22,24);mbL(T0,F,[[2.8,5.6],[3.15,5.75],[3.2,6.0],[3.0,6.1]],22,1);for(let i=0;i<6;i++){const a=i/6*TAU2;fCol(T0,F,Math.cos(a)*2.55,Math.sin(a)*2.55,6.05,8.3,.15,0,1,8)}mbL(T0,F,[[3.3,8.3],[3.3,8.5],[2.2,9.5],[0,10.5]],18,5);mbL(T0,F,[[0,8.3],[3.3,8.3]],18,24,.6);mbL(T0,F,[[3.0,6.08],[0,6.08]],22,24);{const Fd=(u,y,d,e)=>e?[-d,y,u]:[x-3.28-d,HL(x,z)+y,z+u];mbP(T0,Fd,arcP(1.2,2.3,-.1,8),[],.10,4);mbS(T0,arcP(1.2,2.3,-.1,8),false,[[.24,-.2],[.24,.18],[0,.18]],(p,q,r,e)=>Fd(p,q,r,e),1)}
/* 酒醡：上下兩個石槽 */const wx=x-1,wz=z+9,y0=HL(wx,wz);for(const [a,b,c,d,h] of [[-2.2,2.2,-1.6,1.6,.75],[-1.1,1.1,2.0,3.6,.42]]){mbB(T0,wx+a,wx+b,y0-.2,y0+h,wz+c,wz+c+.3,24,'u');mbB(T0,wx+a,wx+b,y0-.2,y0+h,wz+d-.3,wz+d,24,'u');mbB(T0,wx+a,wx+a+.3,y0-.2,y0+h,wz+c+.3,wz+d-.3,24,'ufb');mbB(T0,wx+b-.3,wx+b,y0-.2,y0+h,wz+c+.3,wz+d-.3,24,'ufb');const g=new T.PlaneGeometry(b-a-.6,d-c-.6);g.rotateX(-Math.PI/2);const e=new T.Mesh(g,sm('#4a0f22',{roughness:.12}));e.position.set(wx+(a+b)/2,y0+h-.16,wz+(c+d)/2);e.receiveShadow=true;sc.add(e)}boxes.push([wx-2.4,wx+2.4,wz-1.8,wz+3.8]);CTYL.add1(T0);rounds.push([x,z,3.5]);SPT.push({x:x-3.4,z:z+4,r:7,t:()=>'看葡萄園的守望樓',f:()=>capt('他刨挖園子，撿去石頭，栽種上等的葡萄樹，在園中蓋了一座樓，又鑿出壓酒池。','以賽亞書 5:2',10000)})}}
/* 果園與橄欖園：一行行對齊 */
for(const f of FLD)if(f[0]=='orch'||f[0]=='olive')for(let z=f[3]+5;z<f[4]-3;z+=8.6)for(let x=f[1]+5;x<f[2]-3;x+=8.6)tree(f[0]=='olive'?0:[2,1,3][Math.round(z/8.6)%3]??2,x+rr()*.7-.35,z+rr()*.7-.35,.15+rr()*.35,1);
/* 麥田：收割過的一角堆著麥捆，留給窮人和寄居的（利未記 23:22） */
{const f=FLD[0],S=[],B=mbN(),F=(x,y,z,e)=>[x,y,z];mbL(B,F,[[.30,0],[.17,.46],[.15,.52],[.20,.62],[.36,.98],[.30,1.06],[0,1.02]],12,28);mbL(B,F,[[.165,.45],[.19,.49],[.165,.54]],12,4);for(let i=0;i<9;i++){const cx=f[1]-5-(i%3)*4.6,cz=f[3]+14+Math.floor(i/3)*7.5+rr();if(WDf(cx,cz)<2)continue;for(let k=0;k<7;k++){const a=k/7*TAU2;S.push([cx+Math.cos(a)*.42,cz+Math.sin(a)*.42,a,HL(cx,cz)-.02,1+rr()*.15])}rounds.push([cx,cz,.95])}CTYL.many(B,S);SPT.push({x:f[1]-9,z:f[3]+21,r:9,t:()=>'看田角的麥捆',f:()=>capt('在你們的地收割莊稼，不可割盡田角，也不可拾取所遺落的；要留給窮人和寄居的。','利未記 23:22',10000)})}
/* 石椅的樣子 */
{const B=mbN(),F=(x,y,z,e)=>[x,y,z];mbB(B,-1.0,1.0,.40,.50,-.27,.27,1);mbB(B,-.96,.96,.36,.40,-.23,.23,1,'t');for(const s of [-1,1]){mbB(B,s*.72-.11,s*.72+.11,0,.36,-.19,.19,1,'tu');mbB(B,s*.72-.15,s*.72+.15,0,.07,-.23,.23,1,'u')}CTYL.many(B,BN)}
}
