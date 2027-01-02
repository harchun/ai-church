'use strict';
{
const $=i=>document.getElementById(i),el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e},Q=(s,e=document)=>e.querySelector(s),QA=(s,e=document)=>[...e.querySelectorAll(s)];
const NS='http://www.w3.org/2000/svg',ic=k=>{const s=document.createElementNS(NS,'svg'),u=document.createElementNS(NS,'use');s.setAttribute('aria-hidden','true');u.setAttribute('href','#i-'+k);s.append(u);return s};
const {tr,tf}=I18N,vs=I18N.put,refs=r=>{const t=tr(r),i=t.lastIndexOf(' ');return [t.slice(0,i),t.slice(i+1)]};I18N.dom();
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches,touch=matchMedia('(hover:none) and (pointer:coarse)').matches;
const mod=(a,n)=>(a%n+n)%n,cl=(v,a,b)=>Math.min(b,Math.max(a,v));
let tT;const toast=m=>{$('toast').textContent=m;$('toast').classList.add('on');clearTimeout(tT);tT=setTimeout(()=>$('toast').classList.remove('on'),3600)};
const BARH=()=>$('bar').offsetHeight;

/* ===== 走進世界：world.html 裝在全螢幕的框裡，框裡透過 AISITE 找到這一頁 ===== */
const W={f:null,snap:null,draft:null,back:null,mine:false,ok:false,t:0,off:[],room:null};
/* 世界的即時資料也從這裡接，離開時一起收掉，別人就不會看到你還站在原地 */
const live=q=>({where:(...a)=>live(q.where(...a)),orderBy:(...a)=>live(q.orderBy(...a)),limit:n=>live(q.limit(n)),doc:(...a)=>q.doc(...a),onSnapshot:(...a)=>keep(q.onSnapshot(...a))}),keep=u=>{if(typeof u=='function')W.off.push(u);return u};
const share={use:async n=>{const r=await window.claude?.use(n)??null;return !r?null:n=='db'?{collection:p=>live(r.collection(p)),doc:p=>r.doc(p)}:n=='room'?(W.room=r,{onPeers:(...a)=>keep(r.onPeers(...a)),presence:p=>W.f?r.presence(p):Promise.resolve()}):r}};
let from='#top';/* 進世界之前在哪一頁 */
const shut=()=>{for(const d of QA('dialog[open]'))d.close()};
const enter=(p='',go)=>{
  if(W.f)return;
  if(touch&&!go){W.want=p;$('ask').showModal();return}
  shut();W.back=document.activeElement;W.ok=false;AISITE.place=p;
  const f=W.f=el('iframe'),n=el('p','','正在打開……');
  f.title='AI教堂的島';f.allow='fullscreen; autoplay; gamepad';f.src='world.html'+(p?'#'+p:'');
  f.onload=()=>{f.classList.add('ok');try{f.contentWindow.focus()}catch{}};
  $('play').replaceChildren(n,f);$('play').hidden=false;document.documentElement.classList.add('in');rest();
  clearTimeout(W.t);W.t=setTimeout(()=>{if(W.f&&!W.ok)here(n)},30000);
  if(!/^#world/.test(location.hash)){from=location.hash||'#top';const n=history.length;location.hash='world'+(p?'-'+p:'');W.mine=history.length>n}
};
/* 框打不開時，直接在這一頁換成世界 */
const here=n=>{const b=el('button','bt','換個方式打開');n.textContent='島還沒有打開。';n.append(el('br'),b);W.f.classList.remove('ok');b.onclick=async()=>{b.disabled=true;try{const t=await (await fetch('world.html')).text();document.open();document.write(t);document.close()}catch{b.disabled=false;toast('還是打不開，請檢查網路後重新整理。')}}};
window.AISITE={place:'',claude:share,
  hot:{snapshot:f=>{W.snap=f},ready:f=>f(W.draft||{})},
  hello(){W.ok=true;clearTimeout(W.t)},
  exit(){if(!W.f)return;try{W.draft=W.snap?.()||W.draft}catch{}W.f.remove();W.f=W.snap=null;for(const u of W.off.splice(0))try{u()}catch{}W.room?.presence({x:null,z:null})?.catch?.(()=>{});$('play').hidden=true;$('play').replaceChildren();document.documentElement.classList.remove('in');W.back?.focus?.({preventScroll:true});size();W.em?.();
    const y=scrollY;if(/^#world/.test(location.hash)){hold=1;if(W.mine)history.back();else{location.hash=from;scrollTo(0,y)}}W.mine=false}};
document.addEventListener('click',e=>{const b=e.target.closest('[data-go]');if(b)enter(b.dataset.go)});
$('ask0').onclick=()=>$('ask').close();$('ask1').onclick=()=>{$('ask').close();enter(W.want,1)};

/* ===== 換頁：一個檔案裡有好幾頁，網址的 # 決定看哪一頁 ===== */
const views=QA('.view'),seenAt={},shown=new Set();let now=$('top'),hold=0,click=0,lastH=location.hash;
const lazy=v=>{for(const i of QA('img[data-src]',v)){i.src=i.dataset.src;i.removeAttribute('data-src')}};
const onView={};
const view=v=>{if(v!=now||!shown.has(v)){for(const x of views)x.hidden=x!=v;now=v;document.documentElement.dataset.v=v.id;if(v.id!='top')lazy(v);if(!shown.has(v)){shown.add(v);onView[v.id]?.()}
  for(const a of QA('#nav [data-v]'))a.dataset.v==v.id?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current');size()}};
const goTo=(h,back)=>{const t=h&&h!='#'?$(decodeURIComponent(h.slice(1))):$('top'),v=t?.closest('.view');if(!v)return false;const other=v!=now;view(v);shut();
  if(t.tagName=='DETAILS')t.open=true;
  const s0=seenAt[h||'#top'],y=back&&s0!=null?s0:t==v?0:t.getBoundingClientRect().top+scrollY-($('walk').contains(t)||t.classList.contains('sec')||t==$('places')?BARH():BARH()+18);
  scrollTo({top:y,behavior:other||back||calm||Math.abs(y-scrollY)>9e3?'auto':'smooth'});if(other&&!back){const f=Q('h1',v);if(f){f.tabIndex=-1;f.style.outline='none';f.focus({preventScroll:true})}}return true};
document.addEventListener('click',e=>{const a=e.target.closest('a[href^="#"]');if(!a)return;if(a.dataset.mine!=null)show1('mine');else if(a.dataset.tab=='wait')wait1();else if(a.dataset.tab)show1(a.dataset.tab);else if(a.closest('#nav')&&a.hash=='#wall')show1('');
  seenAt[location.hash||'#top']=scrollY;click=1;setTimeout(()=>click=0,400);nav.classList.remove('open');$('more').setAttribute('aria-expanded',false);if(a.hash==location.hash||a.hash=='#top'&&!location.hash)goTo(a.hash);if(a.dataset.pf!=null)setTimeout(()=>$('pf').hidden||$('ptext').focus({preventScroll:innerWidth<900}),500);if(document.activeElement?.closest('#nav p'))document.activeElement.blur()});
addEventListener('hashchange',()=>{const h=location.hash,m=/^#world(?:-([a-z]+))?$/.exec(h);
  if(m){if(!W.f)enter(m[1]||'')}else{const iw=!!W.f;if(iw){W.mine=false;AISITE.exit()}if((hold||iw)&&(h||'#top')==(lastH||'#top')){}else goTo(h,!click);lastH=h;hold=0}});
const nav=$('nav');$('more').onclick=()=>{const o=nav.classList.toggle('open');$('more').setAttribute('aria-expanded',o)};
for(const d of QA('dialog')){const x=Q('.xx',d);if(x)x.onclick=()=>d.close();d.addEventListener('click',e=>{if(e.target==d)d.close()})}
$('sosb').onclick=$('sosb2').onclick=()=>$('sos').showModal();I18N.sos();I18N.credit($('bcr'));

/* ===== 語言：預設跟著瀏覽器，也可以自己選 ===== */
{const P=$('lgp'),B=$('lgb'),off=()=>{P.hidden=true;B.setAttribute('aria-expanded',false)};
for(const box of [P,$('lgm')])for(const [l,n] of I18N.menu()){const b=el('button','');b.append(n);b.lang=l||I18N.lang;b.setAttribute('aria-pressed',l==I18N.picked);b.onclick=()=>l==I18N.picked?off():I18N.set(l);box.append(b)}
B.onclick=()=>{P.hidden=!P.hidden;B.setAttribute('aria-expanded',!P.hidden);if(!P.hidden)Q('[aria-pressed=true]',P).focus()};
document.addEventListener('click',e=>{if(!P.hidden&&!P.contains(e.target)&&!B.contains(e.target))off()});P.onkeydown=e=>{if(e.key=='Escape'){off();B.focus()}};P.addEventListener('focusout',e=>{if(e.relatedTarget&&!P.contains(e.relatedTarget)&&e.relatedTarget!=B)off()})}
/* 拼音文字的選單字數多，放不下就縮小一點 */
const fitN=()=>{nav.style.removeProperty('--nf');if(innerWidth<1100||I18N.han)return;let f=Math.min(17.5,Math.max(14,innerWidth*.0092));for(;;f-=.4){nav.style.setProperty('--nf',f+'px');if(f<12.6||[...nav.children].reduce((a,c)=>a+c.offsetWidth,0)<=nav.clientWidth-8)break}};fitN();addEventListener('resize',fitN);document.fonts?.ready?.then(fitN);
/* ===== 天色：橫幅第一張、進島的畫面都是訪客那裡此刻的時辰 ===== */
const SKY={dawn:'清晨的聖城，城牆圍著大教堂，後方是高山',noon:'白天的聖城，城牆圍著大教堂，後方是高山',dusk:'黃昏的聖城，城牆圍著大教堂，後方是高山',night:'夜裡的聖城，城牆圍著大教堂，後方是高山'},onSky=[];
let sky='';const skyTo=()=>{const t=I18N.tod();if(t==sky)return;const h=$('hb'),u='s/b/main_'+t+'.webp';h.alt=SKY[t];if(sky){const n=new Image();n.onload=()=>{h.src=u};n.src=u}sky=t;$('play').style.backgroundImage='url(a/key'+(t=='noon'?'':'_'+t)+'.webp)';for(const f of onSky)f(t)};skyTo();setInterval(skyTo,30000);document.addEventListener('visibilitychange',()=>document.hidden||skyTo());

Q('#fab .up').onclick=()=>scrollTo({top:0,behavior:calm?'auto':'smooth'});

/* ===== 島上的地方：座標 xz（公尺，北是 -z）、經文 ===== */
const PL={
chapel:['大教堂',0,-200,'高 155 公尺，兩側是十二扇彩繪玻璃。可以坐下來，也可以點一支蠟燭。','當稱謝進入他的門；當讚美進入他的院。','詩篇 100:4','#c9a14e','坐下來安靜、點一支蠟燭'],
pray:['禱告湖',-9,3,'湖邊的石牆掛著大家寫的禱告，每一個都在水上點一盞燈。','所以你們要彼此認罪，互相代求，使你們可以得醫治。','雅各書 5:16','#d98f3e','寫禱告、為別人代禱'],
verse:['聖經圖書館',100,-32,'整本《和合本》66 卷都在架上，可以翻閱，也可以搜尋。','你的話是我腳前的燈，是我路上的光。','詩篇 119:105','#5b86b8','翻開整本聖經'],
fire:['見證營火',22,4,'圍著炭火坐下，讀別人寫的見證，也可以寫自己的。','耶穌說：「你們來吃早飯。」','約翰福音 21:12','#c9563a','讀別人的見證，寫自己的'],
garden:['靈修花園',38,-14,'玫瑰花園裡放著三篇短短的靈修。','凡勞苦擔重擔的人可以到我這裏來，我就使你們得安息。','馬太福音 11:28','#c77f92','讀一篇短短的靈修'],
bapt:['洗禮堂',-66,-141,'大教堂入口旁的八角形建築，天窗的光落在水池上。你在島上的故事從這裡開始。','一主，一信，一洗','以弗所書 4:5','#5f9a94','受洗，成為同工'],
parish:['堂區中心',-109,-274,'交誼廳、廚房、教室、辦公室，二樓是神父宿舍，中間一個迴廊庭院。每一間都走得進去。','他們天天同心合意恒切的在殿裏，且在家中擘餅，存着歡喜、誠實的心用飯。','使徒行傳 2:46','#4f78b0','坐下來一起吃飯、聽孩子們的故事'],
gate:['聖城南門',0,214,'走過聖徒橋就到。門是一整顆珍珠，門樓上寫著以薩迦的名字。','十二個門是十二顆珍珠，每門是一顆珍珠。城內的街道是精金，好像明透的玻璃。','啟示錄 21:21','#7f9a6a','從珍珠門進城'],
ave:['生命河大道',0,143,'精金的街中間流著生命河，兩岸有十二棵生命樹，各結不同的果子。','天使又指示我在城內街道當中一道生命水的河，明亮如水晶，從神和羔羊的寶座流出來。','啟示錄 22:1','#4a9aa0','沿著河走到大教堂'],
mkt:['市集',-113,8,'五十多個攤子，八間走得進去的店與房子，東西都不用錢。','你們一切乾渴的都當就近水來；沒有銀錢的也可以來。你們都來，買了吃；不用銀錢，不用價值，也來買酒和奶。','以賽亞書 55:1','#c0503a','逛攤子、走進店裡'],
upper:['擺設整齊的大樓',-149,-56,'進門右手邊上樓，長桌、十三個座位、餅和杯都預備好了。','他必指給你們擺設整齊的一間大樓，你們就在那裏為我們預備。','馬可福音 14:15','#8a5a9a','坐到桌旁'],
bell:['鐘樓',-94,-53,'坡道繞十圈，上到 66 公尺高，整座城都看得見。','全地都要向耶和華歡樂；要發起大聲，歡呼歌頌！','詩篇 98:4','#c9a14e','爬上鐘樓，親手敲鐘'],
wall:['城牆步道',62,204,'從門內的石階上到 21 公尺高的牆頂，可以沿著城走一圈。','耶路撒冷啊，我在你城上設立守望的，他們晝夜必不靜默。','以賽亞書 62:6','#4f8a62','沿著牆頂走一圈'],
pool:['畢士大池',142,-266,'兩個水池、五個廊子，在醫治之園裡。','在耶路撒冷，靠近羊門有一個池子，希伯來話叫作畢士大，旁邊有五個廊子。','約翰福音 5:2','#3f7fb0','在池邊坐一會'],
odeon:['露天講堂',160,36,'坐在石階上聽人讀經，也可以站到臺上自己朗讀。','凡聽見我這話就去行的，好比一個聰明人，把房子蓋在磐石上。','馬太福音 7:24','#a89b8b','站在臺上朗讀'],
vine:['葡萄園',388,-17,'東門外的葡萄園，有守望樓和壓酒池，旁邊就是麥田。','我是葡萄樹，你們是枝子。常在我裏面的，我也常在他裏面，這人就多結果子。','約翰福音 15:5','#7a4a86','看葡萄園的守望樓'],
eden:['生命樹',-210,360,'園子當中的生命樹，四道河從這裡分出去。','耶和華神在東方的伊甸立了一個園子，把所造的人安置在那裏。','創世記 2:8','#7fa558','看四道河的源頭'],
ark:['諾亞方舟',491.9,410.8,'停在東南岸的海灣。沿跳板走進船艙，還可以爬上甲板。','我把虹放在雲彩中，這就可作我與地立約的記號了。','創世記 9:13','#a9774a','走進船艙、爬上甲板'],
law:['十戒山',465,-565,'在大教堂右後方。沿石階一路登頂，山頂立著十戒的石版。','「我是耶和華你的神，曾將你從埃及地為奴之家領出來。','出埃及記 20:2','#a89b8b','登頂看十戒石版'],
sea:['過紅海',-114.7,555.8,'在南岸舉起摩西的杖，海水就分開，可以從海底走到對岸。','以色列人下海中走乾地，水在他們的左右作了牆垣。','出埃及記 14:22','#3f9aa8','舉起杖，從海底走過去'],
tent:['會幕與約櫃',-480,-215,'照出埃及記的尺寸搭的會幕。點亮燈臺，一路走到約櫃前。','又當為我造聖所，使我可以住在他們中間。','出埃及記 25:8','#d6b04a','點亮燈臺，走到約櫃前'],
babel:['巴別塔',-470,-490,'沿著坡道走上 66 公尺高的塔頂，那裡可以親手砌磚。','於是耶和華使他們從那裏分散在全地上；他們就停工，不造那城了。','創世記 11:8','#b5673f','走到塔頂，親手砌磚'],
home:['東門外的住所',606,-187,'主教交給你的小屋，屋頂破了，要自己整理。屋後的園子可以種菜，照真的時間長。','至於我和我家，我們必定事奉耶和華。','約書亞記 24:15','#b07a45','整理屋子、種自己的菜'],
hang:['空中花園',-492,70,'登上五層平臺，打開水閘，花園就會開花。','他的神蹟何其大！他的奇事何其盛！他的國是永遠的；他的權柄存到萬代！','但以理書 4:3','#4f78b0','打開水閘，讓花園開花']};
const coin=(k,c)=>{const s=el('span','co');s.style.setProperty('--c',c||PL[k][6]);s.append(ic(k));return s};
/* 離起點（城外大路的南端，0, 360）的直線距離、走路時間、方向 */
const Z0=360,OUT=/^(eden|ark|law|sea|tent|babel|hang|vine|home)$/,far=k=>Math.round(Math.hypot(PL[k][1],PL[k][2]-Z0)),secs=k=>{const s=Math.round(far(k)/7.5),m=Math.floor(s/60);return s<60?tf('{0} 秒',s):s%60?tf('{0} 分 {1} 秒',m,s%60):tf('{0} 分',m)},way=k=>['北','東北','東','東南','南','西南','西','西北'][mod(Math.round(Math.atan2(PL[k][1],Z0-PL[k][2])/Math.PI*4),8)];
const mini=k=>{const s=document.createElementNS(NS,'svg'),X=x=>(22+x*.0252).toFixed(1),Y=z=>(22+(z+150)*.0252).toFixed(1),q=PL[k];s.setAttribute('viewBox','0 0 44 44');s.setAttribute('class','gr');s.setAttribute('aria-hidden','true');for(const [t,o] of [['circle',{cx:22,cy:22,r:19,stroke:'#8d8272',fill:'#ffffff0d'}],['path',{d:`M${X(0)} ${Y(Z0)}L${X(q[1])} ${Y(q[2])}`,'stroke-width':1.6}],['circle',{cx:X(0),cy:Y(Z0),r:1.8,fill:'#b7ab98',stroke:'none'}],['circle',{cx:X(q[1]),cy:Y(q[2]),r:3.4,fill:'currentColor',stroke:'none'}]]){const e=document.createElementNS(NS,t);for(const n in o)e.setAttribute(n,o[n]);s.append(e)}return s};
const D1=$('pd'),place=k=>{const q=PL[k];if(!q)return;const i=Q('img',D1);i.src='s/p/'+k+'.webp';i.alt=tf('島上的{0}',q[0]);$('pdh').replaceChildren(coin(k),q[0]);Q('.d',D1).textContent=q[3];vs(Q('.ve',D1),q[4]);Q('.re',D1).textContent=tr(q[5]);const b=Q('.go',D1);b.textContent='從這裡開始走';b.dataset.go=k;D1.showModal()};
document.addEventListener('click',e=>{const b=e.target.closest('[data-pl]');if(b)place(b.dataset.pl)});
{const T=Q('#tb tbody'),td=(c,...x)=>{const d=el('td',c);d.append(...x);return d},two=(a,b)=>[el('b','',a),el('small','',b)];
const tab=v=>{for(const r of T.children)r.hidden=OUT.test(r.dataset.k)!=v;for(const b of $('plt').children)b.setAttribute('aria-pressed',(b.dataset.o=='1')==v)};for(const b of $('plt').children)b.onclick=()=>tab(b.dataset.o=='1');
for(const k in PL){const q=PL[k],r=el('tr'),b=el('button','n'),[bk,ch]=refs(q[5]);r.dataset.k=k;b.append(coin(k),el('b','',q[0]));r.append(td('',b),td('c2',...two(bk,I18N.src?ch.replace(':',bk=='詩篇'?' 篇 ':' 章 ')+' 節':ch)),td('c3',el('span','wd',q[7])),td('c4',el('b','',tf('{0} 公尺',far(k)))),td('c5',secs(k)),td('c6',mini(k),el('span','',way(k))));r.onclick=e=>{place(k)};T.append(r)}tab(false)}

/* ===== 橫幅 ===== */
const HS=$('hs'),SL=[...HS.children],HT=$('ht'),TT=['走進大教堂','你的住所','聖城','聖經人物','會幕與約櫃','過紅海','諾亞方舟','十戒山','禱告牆','十二扇窗'],N=SL.length;let hi=0,play=!calm,hT=0,hov=0;
const hb=TT.map((t,i)=>{const b=el('button','',t);b.onclick=()=>toS(i);HT.append(b);return b});
const load=i=>{const m=Q('img[data-src]',SL[mod(i,N)]);if(m){m.src=m.dataset.src;m.removeAttribute('data-src')}};
const mark=i=>{hi=i;load(i);load(i+1);load(i-1);SL.forEach((s,k)=>{s.classList.toggle('on',k==i);s.inert=k!=i});const u=innerWidth<1200?[-368,-196,196,368]:[-535,-285,285,535];hb.forEach((b,k)=>{const d=mod(k-i+1,N)-1;b.style.setProperty('--x',(d<3?u[d+1]:u[3]+(d-2)*250)+'px');b.style.opacity=d<3?1:0;b.style.pointerEvents=d<3?'':'none';b.tabIndex=d<3?0:-1;b.setAttribute('aria-current',d==0)});Q('#cnt span').textContent=(i+1)+' / '+N};
const toS=i=>{i=mod(i,N);load(i);const x=i*HS.clientWidth;HS.scrollTo({left:x,behavior:calm||Math.abs(i-hi)>1?'auto':'smooth'});mark(i);arm()};
let hs0;HS.addEventListener('scroll',()=>{clearTimeout(hs0);hs0=setTimeout(()=>{const i=cl(Math.round(HS.scrollLeft/HS.clientWidth),0,N-1);if(i!=hi)mark(i),arm()},90)},{passive:true});
const arm=()=>{clearTimeout(hT);if(play&&!hov)hT=setTimeout(()=>{if(document.hidden||now.id!='top'||W.f||scrollY>innerHeight||Q('dialog[open]'))arm();else toS(hi+1)},7000)};
$('hp').onclick=()=>toS(hi-1);$('hn').onclick=()=>toS(hi+1);HS.onkeydown=e=>{const d={ArrowLeft:-1,ArrowRight:1}[e.key];if(d){e.preventDefault();toS(hi+d)}};
const pb=Q('#cnt button'),pbd=()=>{pb.replaceChildren(ic(play?'pause':'play'));pb.setAttribute('aria-label',play?'暫停輪播':'自動輪播')};pb.onclick=()=>{play=!play;pbd();arm()};pbd();
for(const [a,b] of [['pointerenter',1],['pointerleave',0],['focusin',1],['focusout',0]])$('hero').addEventListener(a,()=>{hov=b;arm()});
addEventListener('resize',()=>{HS.scrollTo({left:hi*HS.clientWidth,behavior:'instant'});mark(hi)});mark(0);addEventListener('load',arm);
/* 火星：只在橫幅看得到時動 */
{const c=$('em'),x=c.getContext('2d');let P=[],w,h,r=0,t0=0,vis=1;const fit=()=>{const d=Math.min(1.5,devicePixelRatio||1);w=c.clientWidth;h=c.clientHeight;c.width=w*d;c.height=h*d;x.setTransform(d,0,0,d,0,0)},born=o=>Object.assign(o,{x:w*(.36+Math.random()*.66),y:h*(1.02+Math.random()*.1),v:10+Math.random()*30,s:.5+Math.pow(Math.random(),3)*2.3,a:Math.random()*6.3,l:0,m:5+Math.random()*7}),
step=t=>{r=0;const dt=Math.min(.05,(t-t0)/1000);t0=t;x.clearRect(0,0,w,h);x.globalCompositeOperation='lighter';for(const p of P){p.l+=dt;if(p.l>p.m||p.y<-9)born(p);p.a+=dt*1.3;p.y-=p.v*dt;p.x+=Math.sin(p.a)*9*dt+p.s*3*dt;const k=Math.sin(Math.min(1,p.l/p.m)*3.14)*(.55+.45*Math.sin(p.a*3.1));x.fillStyle='rgba(255,'+(150+p.s*28|0)+',74,'+(.72*k).toFixed(3)+')';x.beginPath();x.arc(p.x,p.y,p.s,0,6.3);x.fill();if(p.s>1.5){x.fillStyle='rgba(255,150,50,'+(.10*k).toFixed(3)+')';x.beginPath();x.arc(p.x,p.y,p.s*4.4,0,6.3);x.fill()}}go()},go=()=>{if(!r&&vis&&!W.f&&!document.hidden&&now.id=='top')r=requestAnimationFrame(step)};
if(!calm){fit();P=Array.from({length:innerWidth<900?22:46},()=>{const o=born({});o.y=Math.random()*h;o.l=Math.random()*o.m;return o});new IntersectionObserver(E=>{vis=E[E.length-1].isIntersecting;t0=performance.now();go()}).observe(c);addEventListener('resize',fit);document.addEventListener('visibilitychange',go);W.em=go}}
