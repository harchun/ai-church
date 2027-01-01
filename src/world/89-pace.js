/* 畫面的節奏
   FNQ：已經送出、顯示卡還沒畫完的格數。已經有兩格在排隊就先不送下一格：排得越長，滑鼠轉頭到畫面跟上就越慢
   PG_：量顯示卡每一格真正花的時間。超出預算就馬上降一點解析度，有餘裕才慢慢升回來 */
let FS=0;const FQ=[],FNQ=[],PG_={x:null,q:[],L:[],k:0,g:0,sk:0,bad:0,good:0,dn:-1e9,up:-1e9,w:90000,n:0},PGB=10.5,
qPr=v=>{pr=Math.round(v*100)/100;rd.setPixelRatio(pr);size()},
fnBusy=now=>{if(FNQ.off)return false;const g=rd.getContext();while(FNQ.length){const d=now-FNQ[0].t>700;if(!d&&g.getSyncParameter(FNQ[0].s,g.SYNC_STATUS)!=g.SIGNALED)break;g.deleteSync(FNQ.shift().s);if(d&&(FNQ.to=(FNQ.to||0)+1)>5)FNQ.off=1/* 這個瀏覽器不回報，就不管它 */}return FNQ.length>1},
fnPush=now=>{const g=rd.getContext();if(FNQ.off||!g.fenceSync)return;const s=g.fenceSync(g.SYNC_GPU_COMMANDS_COMPLETE,0);if(s){FNQ.push({s,t:now});g.flush()}},
qgB=()=>{if(GQ.on||PG_.a||PG_.x===0||PG_.q.length>3||PG_.k++%3)return;const g=rd.getContext();if(!PG_.x&&!(PG_.x=g.getExtension('EXT_disjoint_timer_query_webgl2')||0))return;const q=g.createQuery();g.beginQuery(PG_.x.TIME_ELAPSED_EXT,q);PG_.a=q},
qgE=()=>{if(!PG_.a)return;rd.getContext().endQuery(PG_.x.TIME_ELAPSED_EXT);PG_.q.push(PG_.a);PG_.a=null},
qgP=()=>{const g=rd.getContext();while(PG_.q.length&&g.getQueryParameter(PG_.q[0],g.QUERY_RESULT_AVAILABLE)){const q=PG_.q.shift(),v=g.getQueryParameter(q,g.QUERY_RESULT)/1e6;g.deleteQuery(q);if(!g.getParameter(PG_.x.GPU_DISJOINT_EXT)&&v>0&&v<300)PG_.L.push(v)}if(GQ.on&&!GQ.only&&GQ.r['主']&&PG_.k++%3==0){let s=0;for(const n in GQ.r)s+=GQ.r[n]*(n=='影'?SHW.a:1);PG_.L.push(s)}},
/* 流暢度紀錄：只留在玩家自己的瀏覽器裡（church-pf），不會送到任何地方；Shift+L 也看得到。每 15 秒一筆：
   [幾分幾秒, x, z, ≤18、≤26、≤35、≤51、≤101、更久的格數, 平均毫秒, 顯示卡毫秒, 程式毫秒, 等顯示卡的次數, 解析度, 畫質, 視窗有沒有在最前面] */
PFL={h:[0,0,0,0,0,0],s:0,n:0,g:0,gn:0,k:0,t:0,R:null},
pfRec=(now,g,sk)=>{const P=PFL;for(const v of FQ){P.h[v<18?0:v<26?1:v<35?2:v<51?3:v<101?4:5]++;P.s+=v;P.n++}if(g){P.g+=g;P.gn++}P.k+=sk;if(!P.t)P.t=now;if(now-P.t<15000)return;
if(!P.R){let r='';try{const x=rd.getContext().getExtension('WEBGL_debug_renderer_info');r=x?rd.getContext().getParameter(x.UNMASKED_RENDERER_WEBGL):''}catch{}P.R={at:Date.now(),gpu:String(r).slice(0,90),win:[innerWidth,innerHeight,devicePixelRatio],ld:[LD.tw,LD.t0,LD.t1,LD.t2,LD.t3].map(v=>Math.round(v||0)),L:[]}}
P.R.L.push([Math.round(now/1000),Math.round(pos.x),Math.round(pos.z),...P.h,+(P.s/P.n).toFixed(1),P.gn?+(P.g/P.gn).toFixed(1):0,+(UI.cj||0).toFixed(1),P.k,pr,(SET.q=='auto'?'a':'')+(UI.aq||SET.q)[0],document.hasFocus()?1:0]);if(P.R.L.length>160)P.R.L.splice(1,1);P.R.st=LF.L.slice(-30);
P.h.fill(0);P.s=P.n=P.g=P.gn=P.k=0;P.t=now;let o=[];try{o=JSON.parse(SV('pf')||'[]')}catch{}if(!Array.isArray(o))o=[];o=o.filter(q=>q&&q.at!=P.R.at).slice(-4);o.push(P.R);SV('pf',JSON.stringify(o))},
qTick=(raw,now)=>{const Z=()=>{FQ.length=FS=PG_.L.length=PG_.sk=PG_.bad=0};if(document.visibilityState!='visible'||raw>1500){Z();return}slowT+=(Math.min(raw,140)-slowT)*.03;FQ.push(raw);FS+=raw;
const N=PG_.L.length;if(!(N>=9||FQ.length>=90)||FQ.length<20)return;
/* g：顯示卡每格毫秒（去掉最高的兩個）；量不到時，用「多少格來不及畫」來推 */
const a=PG_.L.slice().sort((x,y)=>x-y).slice(0,Math.max(1,N-2)),avg=FS/FQ.length,sk=PG_.sk/(FQ.length+PG_.sk),mx=Math.max(...FQ);let g=N>=5?a.reduce((s,v)=>s+v,0)/a.length:sk>.08||avg>21?PGB*1.25:sk==0&&avg<17.4?PGB*.7:PGB;
const busy=now<(UI.bz||0),L=UI.ql=UI.ql||[];PG_.g=g;L.push(Math.round(now/1000)+'s '+(N>=5?g.toFixed(1):'–')+'/'+avg.toFixed(0)+'/'+mx.toFixed(0)+(sk?' 等'+Math.round(sk*100)+'%':'')+' @'+pr.toFixed(2)+(UI.aq&&UI.aq!='high'?UI.aq:''));if(L.length>24)L.shift();
if(!UI.auto&&!UI.pf)pfRec(now,N>=5?g:0,PG_.sk);
if(UI.auto&&N>=5){const k=UI.auto.i,G=UI.gp=UI.gp||[],q=G[k]=G[k]||[0,0,0,0];q[0]+=g;q[1]++;q[2]=Math.max(q[2],g);q[3]=pr}
FQ.length=FS=PG_.L.length=PG_.sk=0;if(SET.q!='auto'||UI.pf)return;
const q=UI.aq||'high',set=(p,t)=>{if(t&&t!=q){UI.aq=t;setQ()}if(Math.abs(p-pr)>.02&&!UI.fix)qPr(p);PG_.bad=PG_.good=0};
if(g>PGB*1.07){PG_.good=0;if(++PG_.bad<(g>PGB*1.3?1:2)&&!(sk>.15))return;
 if(now-PG_.up<60000)PG_.w=Math.min(6e5,PG_.w*2);PG_.dn=now;const v=Math.min(pr-.05,pr*Math.sqrt(PGB*.9/g));
 if(pr>1.02&&!UI.fix)set(Math.max(1,v));else if(q!='low')set(pr,q=='high'?'mid':'low');else if(pr>.7&&!UI.fix)set(Math.max(.7,v));else PG_.bad=0;return}
PG_.bad=0;
/* 顯示卡有空、畫面卻慢：是處理器來不及，少畫一點 */
if(!busy&&avg>24&&(UI.cj||0)>13&&g<PGB*.8){if(++PG_.n>5&&q=='high'){PG_.n=0;PG_.dn=now;set(pr,'mid');PG_.w=6e5}return}PG_.n=0;
const nx=Math.min(UI.p0,pr*Math.sqrt(PGB*.84/g));
if(now-PG_.dn>PG_.w&&now-PG_.up>8000&&(q!='high'&&g<PGB*.72||q=='high'&&!UI.fix&&nx-pr>.07)){if(++PG_.good>10){PG_.up=now;q!='high'?set(pr,q=='low'?'mid':'high'):set(nx)}}else PG_.good=0};
