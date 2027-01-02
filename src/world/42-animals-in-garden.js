/* ---- 住在園子裡的動物：等樹都長好了，再各自找空地 ---- */
const zPut=(k,x,z,s,a,o={})=>{const q=animal(k,s);q.e.position.set(x,HL(x,z),z);q.e.rotation.y=a;Object.assign(q,o);return q},
/* k 種類、n 幾隻、r 活動範圍；kid 最後幾隻是小的；hn 第一隻有大角；ks 小的多大 */
zGroup=(k,x,z,n,r,o={})=>{const K=ZKS[k],L=[];for(let i=0;i<n;i++){const kid=i>=n-(o.kid||0),s=(kid?(o.ks||.54):(i?.95:1.05)*(o.s||1))*(.96+zr()*.08);let X=x,Z=z,ok=false;for(let q=0;q<90&&!ok;q++){const a=zr()*6.283,d=Math.sqrt(zr())*r*(q<50?.8:1.5);X=x+Math.cos(a)*d;Z=z+Math.sin(a)*d;ok=zFree(X,Z,.5+(K.bw||.3)*1.6)&&!zoo.some(p=>Math.hypot(p.e.position.x-X,p.e.position.z-Z)<((ZKS[p.k].bl||.4)*p.s+(K.bl||.4)*s)*1.25+.5)}
if(!ok)continue;const q=zPut(k,X,Z,s,zr()*6.283,kid?{kid:1,nm:o.kn}:{hn:i?0:o.hn,nm:i||!o.hn?0:o.mn});zHerd(q,x,z,r);L.push(q)}return L},
zPlace=()=>{const G=zGroup;
const E=EDEN,H=HAN;
/* 城裡的園子 */G('rabbit',9,40,4,5,{});G('peacock',14,-9,1,6,{});G('peacock',80,4,1,7,{});G('deer',64,24,3,9,{kid:1,kn:'小鹿',ks:.56});
/* 南門外 */G('sheep',-32,346,8,9,{kid:2,kn:'小羊',hn:'ram',mn:'公羊'});G('sheep',34,338,6,8,{kid:1,kn:'小羊',hn:'ram',mn:'公羊'});G('deer',-84,330,4,10,{kid:1,kn:'小鹿',hn:'stag',mn:'公鹿',ks:.56});G('donkey',62,356,2,8,{kid:1,kn:'驢駒',ks:.62});G('ox',138,336,4,13,{kid:1,kn:'牛犢',ks:.50});G('lion',70,312,1,9,{s:.97});G('lioness',70,312,1,9,{});G('deer',236,330,3,11,{});
/* 伊甸園 */G('sheep',E.x+12,E.z+48,4,8,{kid:1,kn:'小羊'});G('lion',E.x-24,E.z-30,1,9,{});G('lioness',E.x-24,E.z-30,2,9,{});G('rabbit',E.x+16,E.z+27,3,6,{});G('peacock',E.x-13,E.z+23,1,7,{});G('leopard',KNOW.x+10,KNOW.z+10,1,10,{s:.72});G('deer',E.x-88,E.z+22,4,11,{kid:1,kn:'小鹿',hn:'stag',mn:'公鹿',ks:.56});G('elephant',E.x+6,E.z+100,3,14,{kid:1,kn:'小象',ks:.42});G('giraffe',-392,250,3,16,{kid:1,kn:'小長頸鹿',ks:.56});
/* 西邊與北邊 */G('goat',H.x+50,H.z-24,3,9,{kid:1,kn:'小山羊'});G('donkey',H.x+28,H.z+20,2,8,{});G('camel',H.x+32,H.z+34,3,12,{});G('camel',TAB.x+34,TAB.z+22,2,10,{});G('wolf',-446,-24,2,14,{});G('deer',-404,-318,3,12,{hn:'stag',mn:'公鹿'});G('deer',-70,-520,4,12,{kid:1,kn:'小鹿',hn:'stag',mn:'公鹿',ks:.56});G('ox',96,-540,4,14,{kid:1,kn:'牛犢',ks:.50});G('goat',MX-39,MC+177,5,13,{kid:1,kn:'小山羊'});
/* 東邊的草原 */G('elephant',446,34,3,15,{kid:1,kn:'小象',ks:.42});G('giraffe',470,-86,3,17,{kid:1,kn:'小長頸鹿',ks:.56});G('elephant',548,-190,2,15,{});G('lion',404,-34,1,9,{});G('lioness',404,-34,2,9,{});G('leopard',556,-40,1,12,{s:.72});G('deer',400,150,4,12,{hn:'stag',mn:'公鹿'});/* 阿摩司的羊 */G('sheep',575,-149,7,7,{kid:1,kn:'小豆'})
/* 拉車的、棚子裡歇著的驢：站著不走 */for(const [x,z,r,s] of CTYL.ASS||[]){const q=zPut('donkey',x,z,s,r);q.e.position.y=.07;q.h={v:0,st0:1}}
/* 上方舟的隊伍：一公一母，往跳板走 */for(const [k,u,w] of [['ox',-20,122],['camel',21,112],['donkey',-3,104],['goat',5,116],['wolf',-15,107],['leopard',27,124]]){const [tx,tz]=fromArk(0,156);for(const sd of [-1,1]){let X,Z,ok=false;for(let q=0;q<60&&!ok;q++){const a=q*2.4,d=q*.13;[X,Z]=fromArk(u+sd*(ZKS[k].bw+.75)+Math.cos(a)*d,w+Math.sin(a)*d+sd*.5);ok=zFree(X,Z,.7+ZKS[k].bw)&&!zoo.some(p=>Math.hypot(p.e.position.x-X,p.e.position.z-Z)<.9+ZKS[k].bw+(ZKS[p.k].bw||.3))}if(!ok)continue;const q=zPut(k,X,Z,(k=='leopard'?.72:1)*(sd<0?1.03:.95),Math.atan2(tx-X,tz-Z)+sd*.12);q.h={v:0,st0:1}}}};

const bg=new T.BufferGeometry();bg.setAttribute('position',new T.Float32BufferAttribute([0,0,.35,0,0,-.3,1.1,.12,-.15],3));bg.computeVertexNormals();const bm=new T.MeshStandardMaterial({color:'#e8e8e8',side:T.DoubleSide}),birds=[];for(let i=0;i<0;i++){const g=new T.Group(),a=new T.Mesh(bg,bm),b=new T.Mesh(bg,bm);const h=new T.Group();h.scale.x=-1;h.add(b);g.add(a,h);sc.add(g);birds.push({g,a,b,c:i<12?[EDEN.x,EDEN.z,26,30]:[0,-224,80,150],o:i*.5+(i%3)*.17,q:(i%5)*1.6})}
animals=(dt,t)=>{zTick(dt,t);dvTick(dt,t);
  for(const b of birds){const a=t*.16+b.o*.55,[x,z,r,y]=b.c,R2=r+b.q;b.g.position.set(x+Math.cos(a)*R2,y+Math.sin(t*.5+b.o)*2+b.q,z+Math.sin(a)*R2);b.g.rotation.y=-a;const w=Math.sin(t*7+b.o*3)*.6;b.a.rotation.z=w;b.b.rotation.z=w}flow.offset.y=t*.9%1};

const ARKW={kt:ARKT};
