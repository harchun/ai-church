/* ---- 住在園子裡的動物：等樹都長好了，再各自找空地 ---- */
const zPut=(k,x,z,s,a,o={})=>{const q=animal(k,s);q.e.position.set(x,HL(x,z),z);q.e.rotation.y=a;Object.assign(q,o);return q},
/* k 種類、n 幾隻、r 活動範圍；kid 最後幾隻是小的；hn 第一隻有大角；ks 小的多大 */
zGroup=(k,x,z,n,r,o={})=>{const K=ZKS[k],L=[];for(let i=0;i<n;i++){const kid=i>=n-(o.kid||0),s=(kid?(o.ks||.54):(i?.95:1.05)*(o.s||1))*(.96+zr()*.08);let X=x,Z=z,ok=false;for(let q=0;q<90&&!ok;q++){const a=zr()*6.283,d=Math.sqrt(zr())*r*(q<50?.8:1.5);X=x+Math.cos(a)*d;Z=z+Math.sin(a)*d;ok=zFree(X,Z,.5+(K.bw||.3)*1.6)&&!zoo.some(p=>Math.hypot(p.e.position.x-X,p.e.position.z-Z)<((ZKS[p.k].bl||.4)*p.s+(K.bl||.4)*s)*1.25+.5)}
if(!ok)continue;const q=zPut(k,X,Z,s,zr()*6.283,kid?{kid:1,nm:o.kn}:{hn:i?0:o.hn,nm:i||!o.hn?0:o.mn});zHerd(q,x,z,r);L.push(q)}return L},
zPlace=()=>{const G=zGroup;
G('sheep',-24,27,8,9,{kid:2,kn:'小羊',hn:'ram',mn:'公羊'});G('sheep',-68,-12,4,8,{kid:1,kn:'小羊'});G('sheep',18,31,6,8,{kid:1,kn:'小羊',hn:'ram',mn:'公羊'});
G('goat',196,-168,5,13,{kid:1,kn:'小山羊'});G('goat',-168,18,3,9,{kid:1,kn:'小山羊'});
G('deer',-20,42,4,10,{kid:1,kn:'小鹿',hn:'stag',mn:'公鹿',ks:.56});G('deer',66,20,3,10,{hn:'stag',mn:'公鹿'});G('deer',-132,-86,4,11,{kid:1,kn:'小鹿',hn:'stag',mn:'公鹿',ks:.56});G('deer',120,60,3,11,{});
G('ox',104,34,4,13,{kid:1,kn:'牛犢',ks:.50});
G('donkey',52,58,2,8,{kid:1,kn:'驢駒',ks:.62});G('donkey',-190,58,2,8,{});
G('camel',-186,72,3,12,{});G('camel',-196,-178,2,10,{});
G('giraffe',-112,-22,3,16,{kid:1,kn:'小長頸鹿',ks:.56});
G('elephant',-74,86,3,14,{kid:1,kn:'小象',ks:.42});G('elephant',182,-30,2,15,{});
G('lion',-104,-88,1,9,{});G('lioness',-104,-88,2,9,{});G('lion',44,40,1,9,{s:.97});G('lioness',44,40,1,9,{});
G('rabbit',9,40,4,5,{});G('rabbit',-64,-33,3,6,{});
G('peacock',14,-9,1,6,{});G('peacock',-93,-37,1,7,{});G('peacock',80,4,1,7,{});
G('leopard',-122,-118,1,10,{s:.72});G('leopard',150,-30,1,12,{s:.72});G('wolf',-158,-110,2,14,{})
/* 上方舟的隊伍：一公一母，往跳板走 */for(const [k,u,w] of [['ox',-20,122],['camel',21,112],['donkey',-3,104],['goat',5,116],['wolf',-15,107],['leopard',27,124]]){const [tx,tz]=fromArk(0,156);for(const sd of [-1,1]){let X,Z,ok=false;for(let q=0;q<60&&!ok;q++){const a=q*2.4,d=q*.13;[X,Z]=fromArk(u+sd*(ZKS[k].bw+.75)+Math.cos(a)*d,w+Math.sin(a)*d+sd*.5);ok=zFree(X,Z,.7+ZKS[k].bw)&&!zoo.some(p=>Math.hypot(p.e.position.x-X,p.e.position.z-Z)<.9+ZKS[k].bw+(ZKS[p.k].bw||.3))}if(!ok)continue;const q=zPut(k,X,Z,(k=='leopard'?.72:1)*(sd<0?1.03:.95),Math.atan2(tx-X,tz-Z)+sd*.12);q.h={v:0,st0:1}}}};

const bg=new T.BufferGeometry();bg.setAttribute('position',new T.Float32BufferAttribute([0,0,.35,0,0,-.3,1.1,.12,-.15],3));bg.computeVertexNormals();const bm=new T.MeshStandardMaterial({color:'#e8e8e8',side:T.DoubleSide}),birds=[];for(let i=0;i<0;i++){const g=new T.Group(),a=new T.Mesh(bg,bm),b=new T.Mesh(bg,bm);const h=new T.Group();h.scale.x=-1;h.add(b);g.add(a,h);sc.add(g);birds.push({g,a,b,c:i<12?[EDEN.x,EDEN.z,26,30]:[0,-224,80,150],o:i*.5+(i%3)*.17,q:(i%5)*1.6})}
animals=(dt,t)=>{zTick(dt,t);dvTick(dt,t);
  for(const b of birds){const a=t*.16+b.o*.55,[x,z,r,y]=b.c,R2=r+b.q;b.g.position.set(x+Math.cos(a)*R2,y+Math.sin(t*.5+b.o)*2+b.q,z+Math.sin(a)*R2);b.g.rotation.y=-a;const w=Math.sin(t*7+b.o*3)*.6;b.a.rotation.z=w;b.b.rotation.z=w}flow.offset.y=t*.9%1};

const ARKW={kt:ARKT};
