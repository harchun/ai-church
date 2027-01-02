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
  const f=W.f=el('iframe'),n=el('p','',tr('正在打開……'));
  f.title=tr('AI教堂的島');f.allow='fullscreen; autoplay; gamepad';f.src='world.html'+(p?'#'+p:'');
  f.onload=()=>{f.classList.add('ok');try{f.contentWindow.focus()}catch{}};
  $('play').replaceChildren(n,f);$('play').hidden=false;document.documentElement.classList.add('in');rest();
  clearTimeout(W.t);W.t=setTimeout(()=>{if(W.f&&!W.ok)here(n)},30000);
  if(!/^#world/.test(location.hash)){from=location.hash||'#top';const n=history.length;location.hash='world'+(p?'-'+p:'');W.mine=history.length>n}
};
/* 框打不開時，直接在這一頁換成世界 */
const here=n=>{const b=el('button','bt',tr('換個方式打開'));n.textContent=tr('島還沒有打開。');n.append(el('br'),b);W.f.classList.remove('ok');b.onclick=async()=>{b.disabled=true;try{const t=await (await fetch('world.html')).text();document.open();document.write(t);document.close()}catch{b.disabled=false;toast(tr('還是打不開，請檢查網路後重新整理。'))}}};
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
const SKY={dawn:tr('清晨的聖城，城牆圍著大教堂，後方是高山'),noon:tr('白天的聖城，城牆圍著大教堂，後方是高山'),dusk:tr('黃昏的聖城，城牆圍著大教堂，後方是高山'),night:tr('夜裡的聖城，城牆圍著大教堂，後方是高山')},onSky=[];
let sky='';const skyTo=()=>{const t=I18N.tod();if(t==sky)return;const h=$('hb'),u='s/b/main_'+t+'.webp';h.alt=SKY[t];if(sky){const n=new Image();n.onload=()=>{h.src=u};n.src=u}sky=t;$('play').style.backgroundImage='url(a/key'+(t=='noon'?'':'_'+t)+'.webp)';for(const f of onSky)f(t)};skyTo();setInterval(skyTo,30000);document.addEventListener('visibilitychange',()=>document.hidden||skyTo());

Q('#fab .up').onclick=()=>scrollTo({top:0,behavior:calm?'auto':'smooth'});

/* ===== 島上的地方：座標 xz（公尺，北是 -z）、經文 ===== */
const PL={
chapel:[tr('大教堂'),0,-200,tr('高 155 公尺，兩側是十二扇彩繪玻璃。可以坐下來，也可以點一支蠟燭。'),'當稱謝進入他的門；當讚美進入他的院。','詩篇 100:4','#c9a14e',tr('坐下來安靜、點一支蠟燭')],
pray:[tr('禱告湖'),-9,3,tr('湖邊的石牆掛著大家寫的禱告，每一個都在水上點一盞燈。'),'所以你們要彼此認罪，互相代求，使你們可以得醫治。','雅各書 5:16','#d98f3e',tr('寫禱告、為別人代禱')],
verse:[tr('聖經圖書館'),100,-32,tr('整本《和合本》66 卷都在架上，可以翻閱，也可以搜尋。'),'你的話是我腳前的燈，是我路上的光。','詩篇 119:105','#5b86b8',tr('翻開整本聖經')],
fire:[tr('見證營火'),22,4,tr('圍著炭火坐下，讀別人寫的見證，也可以寫自己的。'),'耶穌說：「你們來吃早飯。」','約翰福音 21:12','#c9563a',tr('讀別人的見證，寫自己的')],
garden:[tr('靈修花園'),38,-14,tr('玫瑰花園裡放著三篇短短的靈修。'),'凡勞苦擔重擔的人可以到我這裏來，我就使你們得安息。','馬太福音 11:28','#c77f92',tr('讀一篇短短的靈修')],
bapt:[tr('洗禮堂'),-66,-141,tr('大教堂入口旁的八角形建築，天窗的光落在水池上。你在島上的故事從這裡開始。'),tr('一主，一信，一洗'),'以弗所書 4:5','#5f9a94',tr('受洗，成為同工')],
parish:[tr('堂區中心'),-109,-274,tr('交誼廳、廚房、教室、辦公室，二樓是神父宿舍，中間一個迴廊庭院。每一間都走得進去。'),tr('他們天天同心合意恒切的在殿裏，且在家中擘餅，存着歡喜、誠實的心用飯。'),'使徒行傳 2:46','#4f78b0',tr('坐下來一起吃飯、聽孩子們的故事')],
gate:[tr('聖城南門'),0,214,tr('走過聖徒橋就到。門是一整顆珍珠，門樓上寫著以薩迦的名字。'),tr('十二個門是十二顆珍珠，每門是一顆珍珠。城內的街道是精金，好像明透的玻璃。'),'啟示錄 21:21','#7f9a6a',tr('從珍珠門進城')],
ave:[tr('生命河大道'),0,143,tr('精金的街中間流著生命河，兩岸有十二棵生命樹，各結不同的果子。'),'天使又指示我在城內街道當中一道生命水的河，明亮如水晶，從神和羔羊的寶座流出來。','啟示錄 22:1','#4a9aa0',tr('沿著河走到大教堂')],
mkt:[tr('市集'),-113,8,tr('五十多個攤子，八間走得進去的店與房子，東西都不用錢。'),tr('你們一切乾渴的都當就近水來；沒有銀錢的也可以來。你們都來，買了吃；不用銀錢，不用價值，也來買酒和奶。'),'以賽亞書 55:1','#c0503a',tr('逛攤子、走進店裡')],
upper:[tr('擺設整齊的大樓'),-149,-56,tr('進門右手邊上樓，長桌、十三個座位、餅和杯都預備好了。'),tr('他必指給你們擺設整齊的一間大樓，你們就在那裏為我們預備。'),'馬可福音 14:15','#8a5a9a',tr('坐到桌旁')],
bell:[tr('鐘樓'),-94,-53,tr('坡道繞十圈，上到 66 公尺高，整座城都看得見。'),tr('全地都要向耶和華歡樂；要發起大聲，歡呼歌頌！'),'詩篇 98:4','#c9a14e',tr('爬上鐘樓，親手敲鐘')],
wall:[tr('城牆步道'),62,204,tr('從門內的石階上到 21 公尺高的牆頂，可以沿著城走一圈。'),tr('耶路撒冷啊，我在你城上設立守望的，他們晝夜必不靜默。'),'以賽亞書 62:6','#4f8a62',tr('沿著牆頂走一圈')],
pool:[tr('畢士大池'),142,-266,tr('兩個水池、五個廊子，在醫治之園裡。'),tr('在耶路撒冷，靠近羊門有一個池子，希伯來話叫作畢士大，旁邊有五個廊子。'),'約翰福音 5:2','#3f7fb0',tr('在池邊坐一會')],
odeon:[tr('露天講堂'),160,36,tr('坐在石階上聽人讀經，也可以站到臺上自己朗讀。'),tr('凡聽見我這話就去行的，好比一個聰明人，把房子蓋在磐石上。'),'馬太福音 7:24','#a89b8b',tr('站在臺上朗讀')],
vine:[tr('葡萄園'),388,-17,tr('東門外的葡萄園，有守望樓和壓酒池，旁邊就是麥田。'),tr('我是葡萄樹，你們是枝子。常在我裏面的，我也常在他裏面，這人就多結果子。'),'約翰福音 15:5','#7a4a86',tr('看葡萄園的守望樓')],
eden:[tr('生命樹'),-210,360,tr('園子當中的生命樹，四道河從這裡分出去。'),'耶和華神在東方的伊甸立了一個園子，把所造的人安置在那裏。','創世記 2:8','#7fa558',tr('看四道河的源頭')],
ark:[tr('諾亞方舟'),491.9,410.8,tr('停在東南岸的海灣。沿跳板走進船艙，還可以爬上甲板。'),'我把虹放在雲彩中，這就可作我與地立約的記號了。','創世記 9:13','#a9774a',tr('走進船艙、爬上甲板')],
law:[tr('十戒山'),465,-565,tr('在大教堂右後方。沿石階一路登頂，山頂立著十戒的石版。'),'「我是耶和華你的神，曾將你從埃及地為奴之家領出來。','出埃及記 20:2','#a89b8b',tr('登頂看十戒石版')],
sea:[tr('過紅海'),-114.7,555.8,tr('在南岸舉起摩西的杖，海水就分開，可以從海底走到對岸。'),'以色列人下海中走乾地，水在他們的左右作了牆垣。','出埃及記 14:22','#3f9aa8',tr('舉起杖，從海底走過去')],
tent:[tr('會幕與約櫃'),-480,-215,tr('照出埃及記的尺寸搭的會幕。點亮燈臺，一路走到約櫃前。'),'又當為我造聖所，使我可以住在他們中間。','出埃及記 25:8','#d6b04a',tr('點亮燈臺，走到約櫃前')],
babel:[tr('巴別塔'),-470,-490,tr('沿著坡道走上 66 公尺高的塔頂，那裡可以親手砌磚。'),'於是耶和華使他們從那裏分散在全地上；他們就停工，不造那城了。','創世記 11:8','#b5673f',tr('走到塔頂，親手砌磚')],
home:[tr('東門外的住所'),606,-187,tr('主教交給你的小屋，屋頂破了，要自己整理。屋後的園子可以種菜，照真的時間長。'),tr('至於我和我家，我們必定事奉耶和華。'),'約書亞記 24:15','#b07a45',tr('整理屋子、種自己的菜')],
hang:[tr('空中花園'),-492,70,tr('登上五層平臺，打開水閘，花園就會開花。'),'他的神蹟何其大！他的奇事何其盛！他的國是永遠的；他的權柄存到萬代！','但以理書 4:3','#4f78b0',tr('打開水閘，讓花園開花')]};
const coin=(k,c)=>{const s=el('span','co');s.style.setProperty('--c',c||PL[k][6]);s.append(ic(k));return s};
/* 離起點（城外大路的南端，0, 360）的直線距離、走路時間、方向 */
const Z0=360,OUT=/^(eden|ark|law|sea|tent|babel|hang|vine|home)$/,far=k=>Math.round(Math.hypot(PL[k][1],PL[k][2]-Z0)),secs=k=>{const s=Math.round(far(k)/7.5),m=Math.floor(s/60);return s<60?tf('{0} 秒',s):s%60?tf('{0} 分 {1} 秒',m,s%60):tf('{0} 分',m)},way=k=>[tr('北'),tr('東北'),tr('東'),tr('東南'),tr('南'),tr('西南'),tr('西'),tr('西北')][mod(Math.round(Math.atan2(PL[k][1],Z0-PL[k][2])/Math.PI*4),8)];
const mini=k=>{const s=document.createElementNS(NS,'svg'),X=x=>(22+x*.0252).toFixed(1),Y=z=>(22+(z+150)*.0252).toFixed(1),q=PL[k];s.setAttribute('viewBox','0 0 44 44');s.setAttribute('class','gr');s.setAttribute('aria-hidden','true');for(const [t,o] of [['circle',{cx:22,cy:22,r:19,stroke:'#8d8272',fill:'#ffffff0d'}],['path',{d:`M${X(0)} ${Y(Z0)}L${X(q[1])} ${Y(q[2])}`,'stroke-width':1.6}],['circle',{cx:X(0),cy:Y(Z0),r:1.8,fill:'#b7ab98',stroke:'none'}],['circle',{cx:X(q[1]),cy:Y(q[2]),r:3.4,fill:'currentColor',stroke:'none'}]]){const e=document.createElementNS(NS,t);for(const n in o)e.setAttribute(n,o[n]);s.append(e)}return s};
const D1=$('pd'),place=k=>{const q=PL[k];if(!q)return;const i=Q('img',D1);i.src='s/p/'+k+'.webp';i.alt=tf('島上的{0}',q[0]);$('pdh').replaceChildren(coin(k),q[0]);Q('.d',D1).textContent=q[3];vs(Q('.ve',D1),q[4]);Q('.re',D1).textContent=tr(q[5]);const b=Q('.go',D1);b.textContent=tr('從這裡開始走');b.dataset.go=k;D1.showModal()};
document.addEventListener('click',e=>{const b=e.target.closest('[data-pl]');if(b)place(b.dataset.pl)});
{const T=Q('#tb tbody'),td=(c,...x)=>{const d=el('td',c);d.append(...x);return d},two=(a,b)=>[el('b','',a),el('small','',b)];
const tab=v=>{for(const r of T.children)r.hidden=OUT.test(r.dataset.k)!=v;for(const b of $('plt').children)b.setAttribute('aria-pressed',(b.dataset.o=='1')==v)};for(const b of $('plt').children)b.onclick=()=>tab(b.dataset.o=='1');
for(const k in PL){const q=PL[k],r=el('tr'),b=el('button','n'),[bk,ch]=refs(q[5]);r.dataset.k=k;b.append(coin(k),el('b','',q[0]));r.append(td('',b),td('c2',...two(bk,I18N.src?ch.replace(':',bk=='詩篇'?tr(' 篇 '):tr(' 章 '))+tr(' 節'):ch)),td('c3',el('span','wd',q[7])),td('c4',el('b','',tf('{0} 公尺',far(k)))),td('c5',secs(k)),td('c6',mini(k),el('span','',way(k))));r.onclick=e=>{place(k)};T.append(r)}tab(false)}

/* ===== 橫幅 ===== */
const HS=$('hs'),SL=[...HS.children],HT=$('ht'),TT=[tr('走進大教堂'),tr('你的住所'),tr('聖城'),tr('聖經人物'),tr('會幕與約櫃'),tr('過紅海'),tr('諾亞方舟'),tr('十戒山'),tr('禱告牆'),tr('十二扇窗')],N=SL.length;let hi=0,play=!calm,hT=0,hov=0;
const hb=TT.map((t,i)=>{const b=el('button','',t);b.onclick=()=>toS(i);HT.append(b);return b});
const load=i=>{const m=Q('img[data-src]',SL[mod(i,N)]);if(m){m.src=m.dataset.src;m.removeAttribute('data-src')}};
const mark=i=>{hi=i;load(i);load(i+1);load(i-1);SL.forEach((s,k)=>{s.classList.toggle('on',k==i);s.inert=k!=i});const u=innerWidth<1200?[-368,-196,196,368]:[-535,-285,285,535];hb.forEach((b,k)=>{const d=mod(k-i+1,N)-1;b.style.setProperty('--x',(d<3?u[d+1]:u[3]+(d-2)*250)+'px');b.style.opacity=d<3?1:0;b.style.pointerEvents=d<3?'':'none';b.tabIndex=d<3?0:-1;b.setAttribute('aria-current',d==0)});Q('#cnt span').textContent=(i+1)+' / '+N};
const toS=i=>{i=mod(i,N);load(i);const x=i*HS.clientWidth;HS.scrollTo({left:x,behavior:calm||Math.abs(i-hi)>1?'auto':'smooth'});mark(i);arm()};
let hs0;HS.addEventListener('scroll',()=>{clearTimeout(hs0);hs0=setTimeout(()=>{const i=cl(Math.round(HS.scrollLeft/HS.clientWidth),0,N-1);if(i!=hi)mark(i),arm()},90)},{passive:true});
const arm=()=>{clearTimeout(hT);if(play&&!hov)hT=setTimeout(()=>{if(document.hidden||now.id!='top'||W.f||scrollY>innerHeight||Q('dialog[open]'))arm();else toS(hi+1)},7000)};
$('hp').onclick=()=>toS(hi-1);$('hn').onclick=()=>toS(hi+1);HS.onkeydown=e=>{const d={ArrowLeft:-1,ArrowRight:1}[e.key];if(d){e.preventDefault();toS(hi+d)}};
const pb=Q('#cnt button'),pbd=()=>{pb.replaceChildren(ic(play?'pause':'play'));pb.setAttribute('aria-label',play?tr('暫停輪播'):tr('自動輪播'))};pb.onclick=()=>{play=!play;pbd();arm()};pbd();
for(const [a,b] of [['pointerenter',1],['pointerleave',0],['focusin',1],['focusout',0]])$('hero').addEventListener(a,()=>{hov=b;arm()});
addEventListener('resize',()=>{HS.scrollTo({left:hi*HS.clientWidth,behavior:'instant'});mark(hi)});mark(0);addEventListener('load',arm);
/* 火星：只在橫幅看得到時動 */
{const c=$('em'),x=c.getContext('2d');let P=[],w,h,r=0,t0=0,vis=1;const fit=()=>{const d=Math.min(1.5,devicePixelRatio||1);w=c.clientWidth;h=c.clientHeight;c.width=w*d;c.height=h*d;x.setTransform(d,0,0,d,0,0)},born=o=>Object.assign(o,{x:w*(.36+Math.random()*.66),y:h*(1.02+Math.random()*.1),v:10+Math.random()*30,s:.5+Math.pow(Math.random(),3)*2.3,a:Math.random()*6.3,l:0,m:5+Math.random()*7}),
step=t=>{r=0;const dt=Math.min(.05,(t-t0)/1000);t0=t;x.clearRect(0,0,w,h);x.globalCompositeOperation='lighter';for(const p of P){p.l+=dt;if(p.l>p.m||p.y<-9)born(p);p.a+=dt*1.3;p.y-=p.v*dt;p.x+=Math.sin(p.a)*9*dt+p.s*3*dt;const k=Math.sin(Math.min(1,p.l/p.m)*3.14)*(.55+.45*Math.sin(p.a*3.1));x.fillStyle='rgba(255,'+(150+p.s*28|0)+',74,'+(.72*k).toFixed(3)+')';x.beginPath();x.arc(p.x,p.y,p.s,0,6.3);x.fill();if(p.s>1.5){x.fillStyle='rgba(255,150,50,'+(.10*k).toFixed(3)+')';x.beginPath();x.arc(p.x,p.y,p.s*4.4,0,6.3);x.fill()}}go()},go=()=>{if(!r&&vis&&!W.f&&!document.hidden&&now.id=='top')r=requestAnimationFrame(step)};
if(!calm){fit();P=Array.from({length:innerWidth<900?22:46},()=>{const o=born({});o.y=Math.random()*h;o.l=Math.random()*o.m;return o});new IntersectionObserver(E=>{vis=E[E.length-1].isIntersecting;t0=performance.now();go()}).observe(c);addEventListener('resize',fit);document.addEventListener('visibilitychange',go);W.em=go}}
/* ===== 讀經用的每日經文 ===== */
const V=[['耶和華是我的牧者，我必不至缺乏。','詩篇 23:1'],['凡勞苦擔重擔的人可以到我這裏來，我就使你們得安息。','馬太福音 11:28'],['神愛世人，甚至將他的獨生子賜給他們，叫一切信他的，不至滅亡，反得永生。','約翰福音 3:16'],['神是我們的避難所，是我們的力量，是我們在患難中隨時的幫助。','詩篇 46:1'],['你的話是我腳前的燈，是我路上的光。','詩篇 119:105'],['你們要將一切的憂慮卸給神，因為他顧念你們。','彼得前書 5:7'],['我要向山舉目；我的幫助從何而來？我的幫助從造天地的耶和華而來。','詩篇 121:1–2'],['如今常存的有信，有望，有愛，這三樣，其中最大的是愛。','哥林多前書 13:13'],['因今天在大衛的城裏，為你們生了救主，就是主基督。','路加福音 2:11']];
const D=new Date(),today=D.getMonth()==11&&(D.getDate()==24||D.getDate()==25)?8:Math.floor((new Date(D.getFullYear(),D.getMonth(),D.getDate())-new Date(D.getFullYear(),0,1))/864e5)%8;

/* ===== 狀態列：今天的經文和十二個地方輪流 ===== */
{const A=$('tk'),L=['',...Object.keys(PL)];let i=0,t=0,h=0;const put=()=>{const k=L[i];if(!k){A.href='#bible';delete A.dataset.k;A.replaceChildren(coin('verse'),el('b','',tr('今天的經文')),el('span','mid',tr(V[today][0])),el('span','rt gx',tr(V[today][1])));if(innerWidth<1200)A.children[1].append(el('small','',tr(V[today][1])))}
  else{const q=PL[k],m=el('span','mid');m.append(el('b','',tf('{0} 公尺',far(k))),el('small','',tf('走過去 {0}',secs(k))));A.href='#places';A.dataset.k=k;const n=el('b','',q[0]);A.replaceChildren(coin(k),n,m,mini(k));if(innerWidth<1200)n.append(el('small','',tf('離入口 {0} 公尺',far(k))))}},
next=()=>{clearTimeout(t);t=setTimeout(()=>{if(h||document.hidden||now.id!='top'||W.f)return next();A.classList.add('f');setTimeout(()=>{i=mod(i+1,L.length);put();A.classList.remove('f');next()},350)},i?5200:9000)};
A.addEventListener('click',e=>{if(A.dataset.k){e.preventDefault();e.stopPropagation();place(A.dataset.k)}},true);for(const [a,b] of [['pointerenter',1],['pointerleave',0],['focus',1],['blur',0]])A.addEventListener(a,()=>{h=b});put();if(!calm)next()}

/* ===== 最新消息 ===== */
const NW=[
['2027.01.03','b',tr('堂區中心蓋好了，每一間都走得進去'),tr('交誼廳生著爐火，廚房在烤餅，教室正在上課，二樓是神父的房間。房子圍著一座有噴泉的庭院，累了就在迴廊坐一會。'),'s/p/parish.webp',['go:parish',tr('到堂區中心')]],
['2027.01.03','g',tr('大教堂裡多了聖體小堂和告解室'),tr('東側廊有一間安靜的小堂，紅燈一直亮著，可以跪下來。對面是三座告解室。祭台前的讀經台上，攤開的是約翰福音第一章。'),'s/p/quiet.webp',['go:door',tr('走進大教堂')]],
['2027.01.03','b',tr('門廊兩端有坡道，馬車可以停在門口'),tr('不想走階梯，就從兩端的坡道上去。東邊蓋了下車的亭子和停馬車的棚子，坐上馬車，可以直接到島上別的地方。'),'s/p/coach.webp',['go:door',tr('到大教堂門口')]],
['2027.01.02','g',tr('主教在門口問你：願不願意受洗？'),tr('大教堂入口旁蓋了一座洗禮堂。受洗以後就是同工，主教會帶你到東門外的住所。已經受洗過的人，跟他說一聲就好。'),'s/p/bapt.webp',['go:door',tr('去找主教')]],
['2027.01.02','r',tr('城裡有九個人，等你去認識'),tr('麵包師、木匠、琴師、牧羊人，每個人都有自己的故事。跟他們聊天、送他們你種的菜、把福音講給他們聽，就能從同工一路晉升到主任牧師，園子也會跟著變大。'),'s/p/folk.webp',['go:mkt',tr('到市集走走')]],
['2027.01.02','g',tr('東門外有一間屋子，要交給你整理'),tr('屋頂破了，地上都是落葉，爐子也熄了很久。木頭在附近撿得到，工具都在屋裡，要靠你自己動手。'),'s/p/home.webp',['#places',tr('看島上的地方')]],
['2027.01.02','r',tr('屋後有一塊園子，菜照真的時間長'),tr('韭菜四個小時就能割，西瓜要五天，一共六種。忘了澆水也不會枯，只會停下來等你。收成放進寄賣箱，天亮前會有人來收。'),'s/p/farm.webp',['#places',tr('看島上的地方')]],
['2027.01.02','g',tr('大家都能禱告，別人為你代禱'),tr('把你的禱告寫下來，掛到牆上。看見的人按「為他代禱」，也可以留一句代禱的話。每一次代禱，島上的大教堂就多一支蠟燭。'),'s/b/wall.webp',['#wall',tr('到禱告牆')]],
['2027.01.02','b',tr('十戒山的轉角鋪了平臺'),tr('登山石階的四個轉角都改成半月形的石板平臺，靠欄杆有石椅，可以停下來看海。'),'s/p/law2.webp',['go:law',tr('到十戒山走走')]],
['2026.12.28','b',tr('大教堂四周建起一座聖城'),tr('城牆圍著大教堂，十二座珍珠門、十二個坊、五百多棟房子，中間是精金的街和生命河。島也擴大了，園子、方舟和十戒山都在城外。'),'s/b/main_noon.webp',['go:gate',tr('從南門進城')]],
['2026.12.28','r',tr('市集開張，東西都不用錢'),tr('五十多個攤子，八間店與房子可以走進去。最北邊那一間有樓梯，上去是擺設整齊的大樓。'),'s/p/mkt.webp',['go:mkt',tr('到市集走走')]],
['2026.12.28','b',tr('鐘樓和城牆都可以爬上去'),tr('鐘樓 66 公尺高，頂上的鐘可以親手敲。城牆 21 公尺高，沿著牆頂能走一圈。'),'s/p/bell.webp',['go:bell',tr('去爬鐘樓')]],
['2026.12.28','g',tr('每一個禱告，點亮城裡一扇窗'),tr('寫下禱告，湖上多一盞燈，城裡也有一扇窗亮起來。別人為你代禱，那扇窗會更亮。'),'s/p/ave_n.webp',['#pf',tr('寫禱告')]],
['2026.12.27','r',tr('網站和島上現在有 13 種語言'),tr('語言跟著你的瀏覽器自動切換，右上角的地球也可以自己選。島上刻的字、彩繪玻璃的題字和整本聖經，都換成那個語言通行的譯本。'),'s/p/verse.webp',['#about-bible',tr('看各語言的聖經譯本')]],
['2026.12.27','g',tr('島上的天色跟著你當地的太陽'),tr('清晨、白晝、黃昏、夜晚照你所在的時區換，橫幅、世界地圖和島上都是同一個時辰。'),'s/b/main_night.webp',['#map',tr('看世界地圖')]],
['2026.12.27','r',tr('網站換成新的樣子'),tr('首頁改成橫幅、消息、禱告、地方、彩繪玻璃一區一區排下來。島嶼介紹多了插旗的世界地圖，可以從清晨轉到夜晚，也能一尊一尊看大教堂裡的石像。禱告牆、讀經和十二扇窗各有自己的一頁。'),'s/b/main_dusk.webp',['#island',tr('看島嶼介紹')]],
['2026.12.27','r',tr('線上教會改名為 AI教堂'),tr('名字換了，島、禱告牆和你寫過的禱告都還在原來的地方。從現在起，由這個網站走進島上。'),'s/door.webp',['go:',tr('走進教堂')]],
['2026.12.27','b',tr('廣場立起銅海，雲柱火柱停在會幕上方'),tr('十二隻銅牛馱著銅海，出自列王紀上第七章。白天會幕上方有雲柱，到了夜裡是火柱，出自出埃及記第十三章。'),'s/st/153.webp',['go:chapel',tr('從大教堂開始走')]],
['2026.12.27','b',tr('大教堂的十二扇彩繪玻璃全部重畫'),tr('從創造天地到五旬節，十二扇窗的人物、衣褶和鉛線都重新畫過。白天太陽照進來，玻璃的顏色會落在地上。'),'s/b/glass.webp',['#windows',tr('看十二扇窗')]],
['2026.12.27','b',tr('八尊大理石像立在大教堂中殿'),tr('彼得、保羅、摩西、大衛、以賽亞、以利亞、約翰、安得烈。走近可以讀基座上的字。'),'s/h/n_people.webp',['#people',tr('看八個人物')]],
['2026.12.27','b',tr('銅門刻上十幅聖經故事'),tr('大教堂的正門換成銅門，左右一共十幅浮雕。走近了，門會自己打開。'),'s/st/177.webp',['go:chapel',tr('從大教堂開始走')]],
['2026.12.27','g',tr('島上的動物全部重做'),tr('獅子、大象、長頸鹿、駱駝、綿羊和鴿子，走路的步子和身上的毛都重新做過。園子裡有一處，豺狼與綿羊羔同居，出自以賽亞書第十一章。'),'s/b/ark.webp',['go:eden',tr('從生命樹開始走')]],
['2026.12.26','g',tr('加入配樂、旅程與拍照'),tr('每個地方有自己的音樂。按 J 可以照著聖經的次序走十二站，按 F 可以拍照。'),'s/p/hang.webp',['#how',tr('看怎麼走')]],
['2026.12.26','g',tr('天空、草木與光影重做'),tr('雲、草地、樹、水面和遠山都換了新的做法，一天分成清晨、白晝、黃昏、夜晚。'),'s/st/016.webp',['#map',tr('看世界地圖')]],
['2026.12.26','b',tr('紅海、會幕、巴別塔與空中花園開放'),tr('舉起摩西的杖，海水會分開；會幕照出埃及記的尺寸搭；巴別塔可以走到塔頂；空中花園要打開水閘才會開花。'),'s/p/sea.webp',['#places',tr('看島上的地方')]],
['2026.12.25','b',tr('聖經圖書館開放'),tr('整本《和合本》66 卷都放上書架，可以翻閱，也可以搜尋。'),'s/p/verse.webp',['#bible',tr('讀經')]],
['2026.12.25','b',tr('伊甸園與諾亞方舟出現在島上'),tr('教堂外面變成一大片園子，四道河從中間流出去；方舟停在東南岸的海灣。'),'s/p/eden.webp',['#map',tr('看世界地圖')]],
['2026.12.25','r',tr('線上教會開放'),tr('一座教堂、一面禱告牆，還有營火和花園。那天還叫線上教會。'),'s/p/pray.webp',['#wall',tr('到禱告牆')]]];
const BG={r:['r','bell'],g:['g','star'],b:['','chapel']},badge=t=>{const s=el('span','bd '+BG[t][0]);s.append(ic(BG[t][1]));return s};
NW.forEach((n,i)=>{const d=el('details'),s=el('summary'),b=el('div','bo'),m=el('img'),a=el(n[5][0][0]=='#'?'a':'button','bt',n[5][1]);d.id='n'+i;s.append(badge(n[1]),el('span','',n[2]),el('time','',n[0]));m.loading='lazy';m.alt='';m.src=n[4];if(n[5][0][0]=='#')a.href=n[5][0];else a.dataset.go=n[5][0].slice(3);b.append(el('p','',n[3]),m,a);d.append(s,b);$('nf').append(d);
  if(i<6){const l=el('li'),h=el('a');h.href='#n'+i;h.append(badge(n[1]),el('span','',n[2]),el('time','',n[0]));l.append(h);$('nh').append(l)}});

/* ===== 靈修短文、影片 ===== */
const AR=[[tr('黑夜裡先聽見消息的人'),'路加福音 2:8–14',[tr('耶穌降生的消息，先傳給在野地裡守夜的牧羊人。他們沒有準備好，也沒有離開工作崗位；光是在他們值班的時候照過來的。'),tr('也許你今天也在守著什麼：一個病人、一份工作、一段還沒有答案的等待。好消息不要求你先把黑夜處理完。'),tr('想一想：此刻你在守著什麼？')],'s/a/0.webp',[41,1,8]],[tr('先來，再放下'),'馬太福音 11:28–30',[tr('耶穌對勞苦擔重擔的人說的第一句話是「到我這裡來」。他沒有要人先整理好自己，也沒有要人先解釋重擔從哪裡來。'),tr('我們常常想先放下才敢來。次序其實相反：先來，然後才慢慢放得下。'),tr('想一想：有什麼事，你一直覺得「等我好一點再禱告」？')],'s/a/1.webp',[39,10,28]],[tr('替別人拿一會'),'加拉太書 6:2',[tr('互相擔當重擔，不表示你要解決對方的問題。有時只是記得他的名字，在禱告裡替他拿一會。'),tr('湖邊的每一盞燈背後都是一個人。你不必說出很好的話，一句「我為你禱告」就已經是陪伴。'),tr('想一想：今天可以為哪一個人停留一分鐘？')],'s/a/2.webp',[47,5,2]]];
const tile=(o,im,lb,t,me,pl)=>{const s=el('span','im'),i=el('img'),m=el('span','me');i.loading='lazy';i.alt='';i.src=im;s.append(i);if(pl)s.append(ic('play'));o.className='ca';o.append(s,el('span','lb',lb),el('b','',t),m);for(const x of me)m.append(el('span','',x));return o};
const AD=$('ad');AR.forEach(a=>{const b=el('button');b.onclick=()=>{$('adh').textContent=a[0];Q('.re',AD).textContent=tr(a[1]);Q('.g>div',AD).replaceChildren(...a[2].map(p=>el('p','',p)));Q('.bt',AD).onclick=()=>{AD.close();location.hash='rd';ref(...a[4])};AD.showModal()};$('rl').append(tile(b,a[3],tr('靈修'),a[0],[tr(a[1])]))});
{const a=el('a');a.href='#bible';$('rl').append(tile(a,'s/a/3.webp',tr('今天的經文'),tr(V[today][0]),[tr(V[today][1])]))}
const FM=[["walk",tr("從空中走進大教堂"),tr("鏡頭從島的上空落下，過橋進城，沿著生命河穿過園子，經過廣場的銅海，走進銅門，最後抬頭看見穹頂。"),"chapel",tr("走進大教堂"),8],["sea",tr("紅海分開"),tr("海水在兩旁立起成牆，百姓從海底的乾地走過去。"),"sea",tr("從紅海岸邊開始走"),8],["ark",tr("停在岸邊的諾亞方舟"),tr("黃昏的海灣，虹掛在方舟上方。"),"ark",tr("從諾亞方舟開始走"),8],["lake",tr("夜裡的禱告湖"),tr("湖上漂著燈。在牆上寫一個禱告，水上就多一盞。"),"pray",tr("從禱告湖開始走"),8]],VD=$('vd'),vv=Q('video',VD);
const film=k=>{const f=FM.find(q=>q[0]==k);if(!f)return;vv.poster='s/f/'+k+'.webp';vv.src='s/f/'+k+'.mp4';$('vdh').textContent=f[1];Q('p',VD).textContent=f[2];const b=Q('.go',VD);b.textContent=f[4];b.dataset.go=f[3];VD.showModal();vv.play().catch(()=>{})};
VD.addEventListener('close',()=>{vv.pause();vv.removeAttribute('src');vv.load()});
if(FM.length==1)$('fl4').classList.add('one');FM.forEach(f=>{const b=el('button');b.dataset.film=f[0];$('fl4').append(tile(b,'s/f/'+f[0]+'.webp',tr('影片'),f[1],[tf('{0} 秒',f[5]),PL[f[3]][0]],1))});
document.addEventListener('click',e=>{const b=e.target.closest('[data-film]');if(b)film(b.dataset.film)});

/* ===== 十二扇窗 ===== */
const WV=[['起初神創造天地。','創世記 1:1',tr('鴿子、日月、海洋與走獸'),'#5c5a47',tr('創造')],['園子當中又有生命樹和分別善惡的樹。','創世記 2:9',tr('結滿果子的生命樹'),'#535c3b',tr('生命樹')],['我把虹放在雲彩中，這就可作我與地立約的記號了。','創世記 9:13',tr('方舟、彩虹與獻祭的挪亞'),'#4e525c',tr('方舟與虹')],['你向天觀看，數算眾星，能數得過來嗎？','創世記 15:5',tr('星空下的亞伯拉罕'),'#21295c',tr('亞伯拉罕數星')],['我是耶和華你的神，曾將你從埃及地為奴之家領出來。','出埃及記 20:2',tr('摩西與兩塊石版'),'#5c3522',tr('十戒')],['耶和華是我的牧者，我必不至缺乏。','詩篇 23:1',tr('彈琴的大衛與羊群'),'#5c553b',tr('大衛')],['因今天在大衛的城裏，為你們生了救主，就是主基督。','路加福音 2:11',tr('伯利恆的馬槽'),'#353c5c',tr('伯利恆')],['耶穌說：「不用他們去，你們給他們吃吧！」','馬太福音 14:16',tr('五餅二魚'),'#595c59',tr('五餅二魚')],['我是好牧人；好牧人為羊捨命。','約翰福音 10:11',tr('肩上扛著羊的牧人'),'#5c4829',tr('好牧人')],['神愛世人，甚至將他的獨生子賜給他們，叫一切信他的，不至滅亡，反得永生。','約翰福音 3:16',tr('十字架'),'#5c2a22',tr('十字架')],['不要驚恐！你們尋找那釘十字架的拿撒勒人耶穌，他已經復活了，不在這裏。','馬可福音 16:6',tr('復活的耶穌與空墳墓'),'#5c493b',tr('復活')],['他們就都被聖靈充滿，按着聖靈所賜的口才說起別國的話來。','使徒行傳 2:4',tr('五旬節，火焰落在門徒頭上'),'#5c321e',tr('五旬節')]];
const row=$('row'),pic=i=>'s/g/'+(I18N.src?'':'n')+String(i).padStart(2,'0')+'.webp',cap=i=>{if(I18N.src)return'';const c=el('canvas','pt');c.width=600;c.height=74;c.setAttribute('aria-hidden','true');I18N.plate(c.getContext('2d'),i,300,37,600,74,50);return c},old=i=>i<6?tr('舊約'):tr('新約');let wi=-1;
for(const [i,c] of [[0,'#3b5d86'],[2,'#7d6a3c'],[4,'#8a4528'],[6,'#3d4b8c'],[8,'#8c6a30'],[10,'#6d4688']]){const q=WV[i],b=el('button','cd'),s=el('span','im'),m=el('img'),p=el('span','pq'),[bk]=refs(q[1]);b.style.setProperty('--c',c);m.loading='lazy';m.alt=q[2];m.src='s/c/'+i+'.webp';s.append(m);p.append(el('i','',old(i)),el('b','',q[4]),el('span','',tr(q[1])));b.append(s,p,el('span','ft',old(i)+' › '+bk));b.onclick=()=>big(i);$('cg').append(b)}
const wins=WV.map((q,i)=>{const li=el('li'),b=el('button'),m=el('img'),s=el('i');m.dataset.src=pic(i);m.alt=tf('{0}，{1}',q[2],tr(q[1]));m.width=480;m.height=1440;const w=el('span','wi');w.append(m,cap(i));b.append(w);b.onclick=()=>{big(i)};s.setAttribute('aria-hidden','true');li.append(b,s);row.append(li);return li});
onView.windows=()=>wins.forEach((l,i)=>l.lastChild.style.setProperty('--im',`url(${pic(i)})`));
const light=i=>{i=cl(i,0,11);if(i==wi)return;wi=i;wins.forEach((l,k)=>l.classList.toggle('on',k==i));$('wbody').style.setProperty('--tint',WV[i][3]);const [o,n,p,s]=$('wv').children;o.textContent=old(i);n.textContent=WV[i][4];vs(p,WV[i][0]);s.textContent=tr(WV[i][1]);$('wp').disabled=!i;$('wn').disabled=i==11};
const stepW=()=>wins[1].offsetLeft-wins[0].offsetLeft||1,toW=i=>{i=cl(i,0,11);if(now.id=='windows')row.scrollTo({left:i*stepW(),behavior:calm?'auto':'smooth'})};
row.addEventListener('scroll',()=>light(Math.round(row.scrollLeft/stepW())),{passive:true});$('wp').onclick=()=>toW(wi-1);$('wn').onclick=()=>toW(wi+1);
row.onkeydown=e=>{const d={ArrowLeft:-1,ArrowRight:1}[e.key];if(d){e.preventDefault();toW(wi+d)}};light(0);
const BG0=$('big');let bi=0;const big=i=>{bi=mod(i,12);const q=WV[bi],m=Q('img',BG0),[p,s]=Q('.tx',BG0).children;m.src='a/'+(I18N.src?'g':'n')+bi+'.webp';Q('.pt',BG0)?.remove();m.after(cap(bi));m.alt=q[2];vs(p,q[0]);s.textContent=tr(q[1]);BG0.classList.remove('z');if(!BG0.open)BG0.showModal();toW(bi)};
Q('img',BG0).onclick=()=>BG0.classList.toggle('z');BG0.addEventListener('click',e=>{if(e.target.className=='fr')BG0.close()});
BG0.onkeydown=e=>{const d={ArrowLeft:-1,ArrowRight:1}[e.key];if(d){e.preventDefault();big(bi+d)}};

/* ===== 世界地圖：旗子插在真的位置上，盤子轉一格換一個時辰 ===== */
const MP={"chapel": [50.17, 37.62, 0, -0.71], "pray": [48.26, 56.12, -4.6, 6.76], "verse": [53.26, 54.39, 4.2, 4.62], "gate": [46.76, 64.62, 1.4, 4.8], "mkt": [43.71, 54.1, -5.0, 6.04], "bell": [44.95, 47.77, -3.6, -6.4], "pool": [55.84, 45.89, 3.4, -4.27], "eden": [33.78, 74.71, 0, 0.0], "ark": [74.98, 87.34, 0, -0.53], "law": [68.6, 28.34, 1.6, -0.53], "sea": [35.03, 93.46, 0, 0.0], "tent": [32.16, 44.36, -1.0, -0.71], "babel": [35.82, 33.03, 0.8, -0.53], "hang": [26.53, 54.65, -1.2, 1.24], "vine": [66.23, 58.01, 1.6, 0.0], "home": [74.4, 51.4, 0, 0]},TM=[['morning',tr('清晨'),'M24 30a10 10 0 0 1 20 0M4 38h40M14 38v0M24 12v5M10 20l3 3M38 20l-3 3'],['noon',tr('白晝'),'M24 15a9 9 0 1 0 0 18a9 9 0 0 0 0-18zM24 4v5M24 39v5M4 24h5M39 24h5M10 10l3.500 3.500M34.500 34.500L38 38M10 38l3.500-3.500M34.500 13.500L38 10'],['dusk',tr('黃昏'),'M14 30a10 10 0 0 1 20 0M4 30h40M10 37h28M17 43h14M24 8v6M9 16l4 4M39 16l-4 4'],['night',tr('夜晚'),'M38 30A17 17 0 1 1 20 9a13 13 0 0 0 18 21zM36 9v6M33 12h6']];
onView.island=()=>{const I=$('mi');TM.forEach(([k],i)=>{const m=el('img');m.alt=i?'':tr('從空中看整座島');m.dataset.k=k;m.src='s/m4/'+k+'.webp';I.append(m)});
  for(const c of 'abc'){const m=el('img','cl '+c);m.alt='';m.src='s/u/cloud.webp';m.style.opacity='';I.append(m)}
  const LN=document.createElementNS(NS,'svg');LN.setAttribute('viewBox','0 0 100 100');LN.setAttribute('preserveAspectRatio','none');LN.setAttribute('class','mln');LN.setAttribute('aria-hidden','true');I.append(LN);
  for(const k in MP){const [x,y,dx,dy]=MP[k],b=el('button','fg'+(OUT.test(k)?'':' n')+(k=='verse'?' r':''));b.style.left=x+dx+'%';b.style.top=y+dy+'%';b.style.zIndex=Math.round(2+(y+dy)/10);if(k!='law'&&Math.hypot(dx,dy)>1.5){const p=document.createElementNS(NS,'path');p.setAttribute('d',`M${x} ${y}L${x+dx} ${y+dy}`);p.setAttribute('vector-effect','non-scaling-stroke');LN.append(p)}b.innerHTML='<svg viewBox="0 0 78 130" aria-hidden="true"><ellipse cx="39" cy="116" rx="23" ry="9.500" fill="#211a13" stroke="#b8975a" stroke-width="1.500"/><ellipse cx="39" cy="112" rx="16" ry="6.500" fill="#735a37" stroke="#ecd096" stroke-width="1.500"/><path d="M39 9v103" stroke="#e3c88f" stroke-width="3.200"/><path d="M17 15h44" stroke="#ecd39c" stroke-width="4"/><path d="M20 17h38v64l-9.500-8-9.500 10-9.500-10-9.500 8z" fill="var(--f)" stroke="#e8cf9a" stroke-width="1.400"/><path d="M20 17h38v9H20z" fill="#0003" stroke="none"/><path d="M25 20v50M53 20v50" stroke="#ffffff40" stroke-width="1"/><use href="#i-'+k+'" x="24" y="30" width="30" height="30" color="#fff4d6" stroke-width="3.400"/></svg>';/* 名字另外放一層，永遠在旗子上面，不會被隔壁的旗子蓋住 */const t=el('span','fgl'+(k=='verse'?' r':''),PL[k][0]);t.style.left=b.style.left;t.style.top=b.style.top;t.setAttribute('aria-hidden','true');b.setAttribute('aria-label',PL[k][0]);b.onpointerenter=()=>t.classList.add('on');b.onpointerleave=()=>t.classList.remove('on');b.onclick=()=>place(k);I.append(b,t)}
  const rg=Q('#dial .rg'),B=TM.map(([k,n,d],i)=>{const b=el('button'),s=document.createElementNS(NS,'svg'),p=document.createElementNS(NS,'path');s.setAttribute('viewBox','0 0 48 48');s.setAttribute('aria-hidden','true');p.setAttribute('d',d);s.append(p);b.append(s);b.style.setProperty('--a',i*90+'deg');b.setAttribute('aria-label',n);b.title=n;b.onclick=()=>{own=1;set(i)};b.onfocus=()=>{if(b.matches(':focus-visible')&&cu!=i){own=1;set(i)}};rg.append(b);return b});let ro=0,cu=0;
  const set=i=>{const d=mod(i-cu+1,4)-1;ro-=d*90;cu=i;rg.style.setProperty('--r',ro+'deg');B.forEach((b,k)=>b.setAttribute('aria-pressed',k==i));for(const m of QA('#mi>img[data-k]'))m.classList.toggle('on',m.dataset.k==TM[i][0]);$('dl').textContent=I18N.TODS[i]==I18N.tod()?tf('{0}（此刻）',TM[i][1]):TM[i][1];$('map').dataset.t=TM[i][0]};let own=0;set(I18N.TODS.indexOf(I18N.tod()));onSky.push(t=>{if(!own)set(I18N.TODS.indexOf(t))});
  const mw=$('mw');requestAnimationFrame(()=>{if(innerWidth<1200)mw.scrollLeft=(mw.scrollWidth-mw.clientWidth)*.5});
  load0()};

/* ===== 人物 ===== */
const MN={
peter:[tr('彼得'),tr('得著鑰匙的漁夫'),tr('本名西門，在加利利海邊打魚。耶穌給他起名叫磯法，繙出來就是彼得。'),'#7a3415',[[tr('網'),tr('撒網的漁夫'),'馬太福音 4:18'],[tr('水'),tr('走在水面上'),'馬太福音 14:29'],[tr('認'),tr('認出基督'),'馬太福音 16:16'],[tr('雞'),tr('雞叫以先'),'路加福音 22:61'],[tr('牧'),tr('受託餵養羊'),'約翰福音 21:17']]],
paul:[tr('保羅'),tr('從逼迫教會的人，變成傳福音的人'),tr('原名掃羅，往大馬色的路上遇見耶穌，從此走遍各地。新約有許多書信是他寫的。'),'#6b1f1a',[[tr('逼'),tr('殘害教會'),'使徒行傳 8:3'],[tr('光'),tr('大馬色路上'),'使徒行傳 9:3'],[tr('路'),tr('受差遣遠行'),'使徒行傳 13:4'],[tr('信'),tr('在捆鎖中寫信'),'腓立比書 1:13'],[tr('跑'),tr('跑盡當跑的路'),'提摩太後書 4:7']]],
moses:[tr('摩西'),tr('領以色列人出埃及'),tr('在埃及王宮長大。八十歲去見法老，領百姓過了紅海。'),'#7a2a12',[[tr('箱'),tr('蒲草箱裡的嬰孩'),'出埃及記 2:3'],[tr('火'),tr('荊棘的火焰'),'出埃及記 3:2'],[tr('海'),tr('過紅海'),'出埃及記 14:21'],[tr('石'),tr('領受石版'),'出埃及記 31:18'],[tr('望'),tr('遙望應許之地'),'申命記 34:4']]],
david:[tr('大衛'),tr('牧羊的少年，後來作了王'),tr('耶西最小的兒子。會彈琴，寫了許多詩篇；作王以後犯過大罪，也痛切地悔改。'),'#6a4a14',[[tr('羊'),tr('放羊的少年'),'撒母耳記上 16:11'],[tr('膏'),tr('受膏'),'撒母耳記上 16:13'],[tr('石'),tr('對上歌利亞'),'撒母耳記上 17:49'],[tr('冠'),tr('作以色列的王'),'撒母耳記下 5:3'],[tr('歌'),tr('寫詩的王'),'撒母耳記下 23:1']]],
isaiah:[tr('以賽亞'),tr('看見寶座的先知'),tr('在猶大四個王的年間作先知。他責備百姓的罪，也預言有一位要來，名叫以馬內利。'),'#4a2a5e',[[tr('座'),tr('看見高高的寶座'),'以賽亞書 6:1'],[tr('炭'),tr('炭火沾口'),'以賽亞書 6:7'],[tr('差'),tr('請差遣我'),'以賽亞書 6:8'],[tr('兆'),tr('以馬內利的兆頭'),'以賽亞書 7:14'],[tr('慰'),tr('安慰我的百姓'),'以賽亞書 40:1']]],
elijah:[tr('以利亞'),tr('在微小的聲音裡遇見神'),tr('在亞哈王的年間作先知。他在迦密山上求神降火，也曾坐在羅騰樹下灰心求死。'),'#8a3a10',[[tr('鴉'),tr('烏鴉叼餅和肉來'),'列王紀上 17:6'],[tr('火'),tr('天上降下火來'),'列王紀上 18:38'],[tr('聲'),tr('微小的聲音'),'列王紀上 19:12'],[tr('衣'),tr('外衣搭給以利沙'),'列王紀上 19:19'],[tr('旋'),tr('乘旋風升天'),'列王紀下 2:11']]],
john:[tr('約翰'),tr('寫下「神就是愛」的人'),tr('西庇太的兒子。教會傳統認為，約翰福音裡「耶穌所愛的那門徒」就是他。'),'#1f4a6b',[[tr('船'),tr('在船上補網'),'馬太福音 4:21'],[tr('懷'),tr('挨近耶穌的懷裏'),'約翰福音 13:23'],[tr('母'),tr('接受託付'),'約翰福音 19:26'],[tr('墓'),tr('先跑到墳墓'),'約翰福音 20:4'],[tr('島'),tr('拔摩海島'),'啟示錄 1:9']]],
andrew:[tr('安得烈'),tr('總是帶人去見耶穌'),tr('彼得的兄弟。他找來了哥哥，找來了帶著五餅二魚的孩童，也把希利尼人的請求告訴耶穌。'),'#1d5148',[[tr('從'),tr('跟從耶穌'),'約翰福音 1:40'],[tr('哥'),tr('找著哥哥西門'),'約翰福音 1:41'],[tr('網'),tr('立刻捨了網'),'馬太福音 4:20'],[tr('餅'),tr('五餅二魚的孩童'),'約翰福音 6:9'],[tr('引'),tr('告訴耶穌'),'約翰福音 12:22']]]};
const SP={peter:[.24,0],paul:[.24,0],moses:[.165,-5],david:[.215,-5],isaiah:[.197,3],elijah:[.125,0],john:[.25,0],andrew:[.178,1]};
let mk='';const man=k=>{if(k==mk)return;mk=k;const q=MN[k],P=$('ps');let m=Q(`img[data-k="${k}"]`,P);if(!m){m=el('img');m.dataset.k=k;m.alt=tf('{0}的大理石像',q[0]);m.src='s/h/'+k+'.webp';m.style.setProperty('--h',SP[k][0]);m.style.setProperty('--dx',SP[k][1]+'%');P.append(m);m.getBoundingClientRect()}for(const i of P.children)i.classList.toggle('on',i==m);$('people').style.setProperty('--g',q[3]);
  Q('#pi h3').textContent=q[0];const [b,p]=Q('#pi .bx').children;b.textContent=q[1];p.textContent=q[2];Q('#pi ol').replaceChildren(...q[4].map(([c,t,r],n)=>{const l=el('li'),b=el('button'),i=el('i','',/^zh/.test(I18N.lang)?c:['I','II','III','IV','V'][n]);i.setAttribute('aria-hidden','true');b.append(i,t);b.title=tr(r);b.onclick=()=>goRef(r);l.append(b);return l}));
  for(const b of $('pb').children)b.setAttribute('aria-pressed',b.dataset.k==k)};
for(const k in MN){const b=el('button','dm');b.dataset.k=k;b.append(ic(k));b.setAttribute('aria-label',MN[k][0]);b.title=MN[k][0];b.onclick=()=>man(k);$('pb').append(b)}
const goRef=r=>{const [b,c,v]=I18N.at(r);location.hash='rd';ref(b,c-1,v)};

/* ===== 沿路走進去：捲到哪裡，鏡頭就走到哪裡 =====
   K 是拍攝時的鏡頭：[格, 位置 xyz, 看向 xyz, 視角]。有了它就能算出相鄰兩格怎麼對齊，
   兩格之間照走路的方向放大、疊化，不會一格一格跳。 */
const TALL=matchMedia('(max-aspect-ratio:3/4)').matches;
const K=[[0,-190,150,560,18,22,-150,50],[14,-128,104,486,8,24,-140,52],[28,-58,52,424,2,22,-124,55],[40,-14,17,382,0,16,-112,58],[50,0,4.4,348,0,13,-110,61],[60,0,3.4,310,0,13,-110,62],[66,0,4.2,288,0,12.6,-110,62],[74,0,2.6,252,0,13,-110,62],[84,0,2.3,212,0,14,-110,62],[92,0,2.9,184,0,14,-110,62],[104,0,3.0,130,0,14,-110,62],[114,0,2.8,84,0,13,-110,62],[122,0,2.0,56,0,12,-110,62],[130,0,1.8,22,0,12,-110,62],[142,0,1.8,-14,0,13,-112,62],[150,3,1.8,-32,.6,12,-112,62],[158,14.5,1.9,-52,3,9,-104,62],[164,17.5,1.9,-67.5,6,9.5,-114,63],[170,10.5,1.95,-86.5,1.2,9,-124,64],[176,1.6,2,-101,0,7.5,-140,64],[182,0,2,-112.5,0,9,-170,64],[188,0,2,-124,0,14,-224,64],[198,0,2.2,-151,0,17,-224,64],[206,0,2.4,-173,0,22,-225,64],[216,0,2.8,-193,0,42,-226,65],[228,0,3,-205,0,84,-226,67],[240,0,3.2,-215,0,114,-225.4,60]];
if(TALL){K[0].splice(4,4,-14,22,-150,62);K[1].splice(4,4,-10,24,-140,63);for(const k of K.slice(2))k[7]+=8}
const mono=(xs,ys)=>{const n=xs.length,d=[],m=[];for(let i=0;i<n-1;i++)d.push((ys[i+1]-ys[i])/(xs[i+1]-xs[i]));m[0]=d[0]*.6;for(let i=1;i<n-1;i++)m[i]=d[i-1]*d[i]<=0?0:3*(xs[i+1]-xs[i-1])/((2*xs[i+1]-xs[i]-xs[i-1])/d[i-1]+(xs[i+1]+xs[i]-2*xs[i-1])/d[i]);m[n-1]=d[n-2];return x=>{let i=0;while(i<n-2&&x>xs[i+1])i++;const h=xs[i+1]-xs[i],t=(x-xs[i])/h,a=t*t,b=a*t;return (2*b-3*a+1)*ys[i]+(b-2*a+t)*h*m[i]+(3*a-2*b)*ys[i+1]+(b-a)*h*m[i+1]}};
const F1=K[K.length-1][0],ST=TALL?2:1,M=F1/ST,FW=TALL?540:1600,FH=TALL?960:900,SH=4,sh=i=>i/SH|0,CAM=(C=>Array.from({length:M+1},(_,i)=>C.map(f=>f(i*ST))))([1,2,3,4,5,6,7].map(j=>mono(K.map(k=>k[0]),K.map(k=>k[j]))));
/* 把島上的一點投影到第 i 格的畫面：[橫, 直, 每公尺多大] */
const proj=(i,X)=>{const [a,b,c,d,e,f,v]=CAM[i],n=(p)=>{const l=Math.hypot(...p);return p.map(q=>q/l)},x=(p,q)=>[p[1]*q[2]-p[2]*q[1],p[2]*q[0]-p[0]*q[2],p[0]*q[1]-p[1]*q[0]],o=(p,q)=>p[0]*q[0]+p[1]*q[1]+p[2]*q[2],w=n([d-a,e-b,f-c]),r=n(x(w,[0,1,0])),u=x(r,w),g=[X[0]-a,X[1]-b,X[2]-c],z=Math.max(2,o(g,w)),t=Math.tan(v*Math.PI/360)*z;return [.5+.5*o(g,r)/(t*FW/FH),.5-.5*o(g,u)/t,1/t]};
const aim=i=>{const f=i*ST;return f<178?[0,13,-117]:f<214?[0,14,-262]:[0,98,-224]};
const walk=$('walk'),stage=$('stage'),cv=$('cv'),cx=cv.getContext('2d'),caps=QA('.cap').map(e=>({e,a:+e.dataset.a,b:+e.dataset.b,n:e.dataset.n,r:e.classList.contains('r')}));
const blob=new Map(),bmp=new Map(),busy=new Set(),dec=new Set();let cur=0,tgt=0,raf=0,last=0,deep=1,seen=0;
const lev=i=>i<5||i%16==0?0:i%8==0?1:i%4==0?2:i%2==0?3:4,at=()=>cl(Math.round(tgt),0,M);
const pull=()=>{while(busy.size<6){let b=-1,s=1e9;const c=at();for(let i=0;i<=M;i++){if(blob.has(i)||busy.has(sh(i))||lev(i)>deep)continue;const q=lev(i)*40+Math.abs(i-c);if(q<s){s=q;b=i}}if(b<0)return;const q=sh(b),F=x=>{for(let k=q*SH;k<q*SH+SH&&k<=M;k++)blob.set(k,x)};busy.add(q);
  fetch((TALL?'s/m2/':'s/w2/')+String(q).padStart(3,'0')+'.webp').then(r=>r.ok?r.blob():Promise.reject()).then(x=>{F(x);kick()},()=>F(null)).finally(()=>{busy.delete(q);pull()})}};
/* 一個檔案裡有四格：整張解一次，要用的幾格一起裁下來 */
const held=(i,c)=>{if(lev(i)==0)return true;const q=sh(i)*SH;for(let k=q;k<q+SH;k++)if(Math.abs(k-c)<11)return true;return false},open=()=>{const c=at();for(const [i,b] of bmp)if(!held(i,c)&&Math.abs(i-cur)>11){b.close();bmp.delete(i)}
  for(let d=0;d<11&&dec.size<8;d++)for(const i of [c+d,c-d])one(i);for(let i=0;i<=M&&dec.size<5;i++)if(lev(i)==0)one(i)};
const one=i=>{const b=blob.get(i);if(!b||bmp.has(i)||dec.has(i))return;const c=at(),q=sh(i)*SH,K=[];for(let k=q;k<q+SH&&k<=M;k++)if(!bmp.has(k)&&!dec.has(k)&&(k==i||held(k,c))){dec.add(k);K.push(k)}
  createImageBitmap(b).then(m=>Promise.all(K.map(k=>createImageBitmap(m,k%SH*FW,0,FW,FH).then(x=>{bmp.set(k,x)}))).finally(()=>m.close())).catch(()=>{for(const k of K)blob.set(k,null)}).finally(()=>{for(const k of K)dec.delete(k);kick()})};
const put=(m,s,a,X,Y,B,al)=>{const w=cv.width,h=cv.height;s=Math.max(s,w/(FW*B),h/(FH*B));const W_=FW*B*s,H_=FH*B*s,l=cl(X-a[0]*W_,w-W_,0),t=cl(Y-a[1]*H_,h-H_,0);cx.globalAlpha=al;cx.drawImage(m,l,t,W_,H_)};
const paint=()=>{let L=-1,U=-1;for(const i of bmp.keys()){if(i<=cur&&i>L)L=i;if(i>cur&&(U<0||i<U))U=i}if(L<0)L=U;if(L<0)return;const w=cv.width,h=cv.height,B=Math.max(w/FW,h/FH)/.94*(1+br);
  if(U<0||U==L){put(bmp.get(L),1,[.5,.5],w/2,h/2,B,1);return}
  const t=(cur-L)/(U-L),X=aim(U),a=proj(L,X),b=proj(U,X),r=b[2]/a[2],x=w/2+(a[0]+(b[0]-a[0])*t-.5)*FW*B,y=h/2+(a[1]+(b[1]-a[1])*t-.5)*FH*B,k=cl((t-.12)/.76,0,1);
  put(bmp.get(L),Math.pow(r,t),a,x,y,B,1);if(k>0)put(bmp.get(U),Math.pow(r,t-1),b,x,y,B,k*k*(3-2*k))};
let capOn=null;
const words=()=>{const f=cur*ST,c=caps.find(q=>f>=q.a&&f<=q.b)||null;stage.style.setProperty('--k',c?.92:0);if(c!==capOn){capOn?.e.classList.remove('on');c?.e.classList.add('on');if(c)stage.classList.toggle('r',c.r);capOn=c}};
const kick=()=>{if(!raf&&!calm)raf=requestAnimationFrame(tick)};
/* 捲動停下來就停在完整的一格上，畫面才銳利；停在最上面時，鏡頭慢慢前後呼吸 */
let br=0,moved=0,t0=0;
const tick=t=>{raf=0;const dt=Math.min(.05,(t-last)/1000||.016),rest=tgt<.02&&seen&&!W.f&&cur<.05,to=t-moved>140?Math.round(tgt):tgt,d=to-cur;last=t;
  cur+=d*(1-Math.exp(-dt*7));if(Math.abs(d)<.004)cur=to;if(!rest)t0=t;br+=((rest?.035*(.5-.5*Math.cos((t-t0)*.0004)):0)-br)*(1-Math.exp(-dt*3));if(Math.abs(br)<1e-4&&!rest)br=0;
  open();if(!W.f&&seen){paint();words()}if(cur!=to||to!=tgt&&t-moved<=160||rest||br)kick();else if(t-moved<=140)setTimeout(kick,160)};
const size=()=>{if(W.f||!stage.clientWidth){scroll();return}const d=Math.min(devicePixelRatio||1,1.5),w=Math.round(Math.min(1920,stage.clientWidth*d)),h=Math.round(w*stage.clientHeight/stage.clientWidth);if(cv.width!=w||cv.height!=h){cv.width=w;cv.height=h;cx.imageSmoothingQuality='high'}scroll()};
const dots=QA('#dots a').map(a=>[a,$(a.hash.slice(1))]);
const scroll=()=>{Q('#fab .up').classList.toggle('no',scrollY<500);if(now.id!='island'||W.f){seen=0;return}const b=BARH(),r=walk.getBoundingClientRect(),h=r.height-stage.clientHeight,p=cl((b-r.top)/h,0,1);seen=r.bottom>b&&r.top<innerHeight;
  if(seen&&r.top<innerHeight*.6&&deep<4){deep=navigator.connection?.saveData?2:4;pull()}if(p*M!=tgt){tgt=p*M;moved=performance.now()}if(seen)kick();
  let on=dots[0][0];for(const [a,s] of dots)if(s.getBoundingClientRect().top<innerHeight*.45)on=a;for(const [a] of dots)a==on?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current')};
const rest=()=>{for(const b of bmp.values())b.close();bmp.clear();cv.width=cv.height=1};
/* 走到「島嶼介紹」才開始載入沿路的畫面 */
const load0=()=>{if(calm)return;$('key').src='s/'+(TALL?'m':'st')+'/000.webp';new ResizeObserver(size).observe(stage);setTimeout(pull,300);man('peter')};
if(calm){walk.classList.add('still');const B=$('stills');B.hidden=false;B.append(...caps.slice(1).map(q=>{const f=el('figure'),i=el('img'),c=el('figcaption'),n=Math.round((q.a+Math.min(q.b,240))/2);i.loading='lazy';i.alt=q.n;i.src='s/st/'+String(n).padStart(3,'0')+'.webp';c.append(el('b','',q.n),Q('p',q.e).textContent);f.append(i,c);return f}))}
addEventListener('scroll',scroll,{passive:true});addEventListener('resize',size);

/* ===== 禱告牆：和島上同一份 ===== */
/* 禱告牆的規則，網站和島共用這一支（建置時接進去）。 牆上只有一種東西：禱告。誰都可以寫，寫了就掛上牆；看見的人按「為他代禱」，想說話的再寫一句。沒有「徵求代禱」這種貼文。 2027 年 1 月 2 日早上曾經分成代禱、禱告、感謝三種，那時的紙條（資料裡的 kind、cat）現在都當作禱告，這兩欄不看也不寫 */ const PRAY=[tr('為他代禱'),tr('已為他代禱')],my1=p=>!!mine.get(p.id)?.own,late=(a,b)=>b.at-a.at, /* 每一個禱告各有幾個人代禱 */ tally=()=>{const m=new Map();for(const a of amens)m.set(a.pid,(m.get(a.pid)||0)+1);return m}, /* 四種看法：空白是全部；wait 等人代禱，就是別人寫的、還沒有人代禱的；done 已蒙應允；mine 我寫的。 在「等人代禱」裡剛按過的先留在 kept1，換到別的看法再拿掉，紙條才不會一按就不見 */ kept1=new Set(),seen1=(f,n)=>f=='wait'?prayers.filter(p=>!p.done&&!my1(p)&&(!n.get(p.id)||kept1.has(p.id))):f=='done'?prayers.filter(p=>p.done):f=='mine'?[...DIARY.all(),...prayers.filter(my1)].sort(late):prayers, /* 標籤後面的數字：等人代禱的，按一次就少一個 */ tagN=(f,n)=>(f=='wait'?seen1(f,n).filter(p=>!n.get(p.id)):seen1(f,n)).length||'', /* 那天早上還可以寫「只留給自己」的禱告，只存在那個瀏覽器裡。現在不再寫新的，寫過的自己還看得到、刪得掉 */ DIARY={L:null, all(){if(!this.L)try{const a=JSON.parse(localStorage.getItem('church-diary')||'[]');this.L=Array.isArray(a)?a.filter(q=>q&&q.id&&typeof q.text=='string'):[]}catch{this.L=[]}return this.L}, del(id){this.L=this.all().filter(q=>q.id!=id);try{localStorage.setItem('church-diary',JSON.stringify(this.L))}catch{}}};
let db=null,uid=null,prayers=[],replies=[],amens=[],mine=new Map(),lit=null,tab='',state=tr('正在走到湖邊……'),home=tr('正在走到湖邊……');
const cards=new Map(),when=I18N.day;
/* 不是每個打開連結的人都能寫：一開始就說清楚，告訴他哪裡可以寫；被退回時也不丟掉他寫的字 */
let ro=false;const read=t=>{ro=true;$('wst').classList.add('ro');$('pf').hidden=true;$('rop').hidden=false;$('rop').firstElementChild.textContent=t;draw()};
const say=e=>{const c=e?.code||'';if(/denied|invalid_argument|granted|forbidden|unauth/.test(c)){$('pmsg').hidden=false;$('pmsg').textContent=tr('沒有掛上去。這個連結目前還沒有開放你寫；你寫的字還在，可以先複製起來。');toast(tr('這個連結目前還沒有開放你寫。'))}else toast(c=='quota_exceeded'?tr('牆上的空間滿了，暫時掛不上去。'):tr('沒有送出，請稍後再試一次。'))};
const guard=async(b,f)=>{if(!db){toast(tr('要登入 Claude 才能寫在牆上。'));return false}b.disabled=true;try{await f();$('pmsg').hidden=true;return true}catch(e){say(e);return false}finally{b.disabled=false}};
/* 沒有人管理，所以送出前先擋下個資與連結 */
const safe=t=>{const n=t.normalize('NFKC'),bad=/https?:|www\.|line\.me/i.test(n)?tr('連結'):/[\w.+-]+@[\w-]+\.\w/.test(n)?tr('電子郵件'):I18N.phone(n)?tr('電話號碼'):/(^|[^A-Za-z0-9])[A-Za-z][1289]\d{8}(?!\d)/.test(n)?tr('身分證字號'):'';if(bad)toast(tf('內容裡好像有{0}，請拿掉後再送出。',bad));return !bad};
const note=async(id,v)=>{const o={...(mine.get(id)||{}),...v};if(uid)await db.collection('data/users/'+uid).doc(id).set(o);mine.set(id,o)};
const twice=(b,label,f)=>{let t;b.type='button';b.textContent=label;b.onclick=()=>{if(b.dataset.s){clearTimeout(t);delete b.dataset.s;b.textContent=label;f()}else{b.dataset.s=1;b.textContent=tr('再按一次確定刪除');t=setTimeout(()=>{delete b.dataset.s;b.textContent=label},4000)}}};
/* 換看法。從「為別人代禱」進來，如果每一個都有人代禱了，就看全部 */
const show1=f=>{kept1.clear();tab=f;draw()},wait1=()=>show1(tagN('wait',tally())?'wait':'');
for(const b of QA('#pfl button')){const n=el('span','',b.textContent);b.replaceChildren(n,el('small',''));b.onclick=()=>show1(b.dataset.f)}
const card=p=>{
  if(p.me){const c=el('article','slip pv'),m=el('p','me'),r=el('div','rw'),del=el('button');m.append(el('span','pvt',tr('只有你看得到')),el('span','',when(p.at)));twice(del,tr('刪除'),()=>{DIARY.del(p.id);draw()});r.append(del);c.append(el('p','tx',p.text),m,r);return {c,me:1}}
  const c=el('article','slip'),t=el('p','tx'),m=el('p','me'),r=el('div','rw'),nb=el('p','nb'),am=el('button','am'),aw=el('span'),done=el('button'),del=el('button'),rp=el('div','rp'),sd=el('div','sd'),i=el('textarea'),s=el('button','',tr('送出'));
  let h=0;for(const x of p.id)h=(h*31+x.charCodeAt(0))%997;c.style.setProperty('--a',((h%7)-3)*.32+'deg');
  i.maxLength=300;i.rows=2;am.append(ic('pray'),aw);r.append(am,done,del);sd.append(i,s);c.append(t,m,nb,r,rp,sd);
  am.onclick=()=>guard(am,async()=>{const a=mine.get(p.id)?.amen;if(a){await db.doc('amens/'+a).delete();await note(p.id,{amen:null})}else{kept1.add(p.id);const d=db.collection('amens').doc();await d.set({pid:p.id});await note(p.id,{amen:d.id});toast(tr('你為他代禱了，島上的大教堂多了一支蠟燭'))}draw()});
  done.onclick=()=>guard(done,()=>db.doc('prayers/'+p.id).update({done:!prayers.find(x=>x.id==p.id)?.done}));
  twice(del,tr('刪除'),()=>guard(del,async()=>{for(const x of replies.filter(x=>x.pid==p.id))await db.doc('replies/'+x.id).delete();for(const x of amens.filter(x=>x.pid==p.id))await db.doc('amens/'+x.id).delete();await db.doc('prayers/'+p.id).delete()}));
  s.onclick=async()=>{const x=i.value.trim();if(x&&safe(x)&&await guard(s,async()=>{const d=db.collection('replies').doc();await d.set({pid:p.id,text:x,at:Date.now()});await note(d.id,{own:true})}))i.value=''};
  i.onkeydown=e=>{if(e.key=='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();s.click()}};
  return {c,t,m,nb,am,aw,done,del,rp,sd,i}};
const draw=()=>{const L=$('ls'),n=tally(),vis=seen1(tab,n).slice();if(lit)vis.sort((a,b)=>(b.id==lit)-(a.id==lit));
  for(const b of QA('#pfl button')){b.setAttribute('aria-pressed',b.dataset.f==tab);b.lastChild.textContent=tagN(b.dataset.f,n)}
  const ids=new Set(vis.map(p=>p.id));for(const [id,k] of cards)if(!ids.has(id)){k.c.remove();cards.delete(id)}
  vis.forEach((p,x)=>{let k=cards.get(p.id);if(!k)cards.set(p.id,k=card(p));if(L.children[x]!==k.c&&!k.c.contains(document.activeElement))L.insertBefore(k.c,L.children[x]||null);else if(!k.c.isConnected)L.append(k.c);
    k.c.classList.toggle('lit',p.id==lit);if(k.me)return;k.t.textContent=p.text||'';
    /* 別人寫的：為他代禱，按了之後可以再寫一句。自己寫的：看得到有幾個人為你代禱，可以回他們一句 */
    const my=mine.get(p.id)||{},cnt=n.get(p.id)||0,R=replies.filter(r=>r.pid==p.id).sort((a,b)=>a.at-b.at),hint=my.own?tr('跟為你代禱的人說一句話'):tr('寫一句為他代禱的話');
    k.m.replaceChildren(el('b','',p.name||tr('一位弟兄姊妹')),el('span','',when(p.at)));if(cnt&&!my.own)k.m.append(el('span','n',tf('{0} 人代禱',cnt)));if(p.done)k.m.append(el('span','ok',tr('已蒙應允')));
    k.nb.hidden=!cnt||!my.own;if(!k.nb.hidden)k.nb.textContent=tf('{0} 個人為你代禱',cnt);
    k.am.hidden=ro||!!my.own;k.aw.textContent=PRAY[my.amen?1:0];k.am.classList.toggle('y',!!my.amen);k.am.setAttribute('aria-pressed',!!my.amen);
    k.del.hidden=k.done.hidden=ro||!my.own;k.done.textContent=p.done?tr('改回等候中'):tr('標為已蒙應允');k.sd.hidden=ro||!(my.own?cnt||R.length:my.amen);k.i.placeholder=hint;k.i.setAttribute('aria-label',hint);
    k.rp.replaceChildren(...R.map(r=>{const d=el('div','',r.text||'');d.append(el('time','',when(r.at)));if(mine.get(r.id)?.own){const b=el('button');b.style.marginLeft='8px';twice(b,tr('刪除'),()=>guard(b,()=>db.doc('replies/'+r.id).delete()));d.append(b)}return d}))});
  $('pcount').textContent=prayers.length?tf('湖上有 {0} 盞燈',prayers.length):'';$('fl').hidden=!prayers.length&&!DIARY.all().length;$('cut').hidden=prayers.length>3;$('emp').hidden=!!vis.length;$('hi').hidden=$('cut').hidden&&$('emp').hidden;$('emp').textContent=!prayers.length?state:tab=='wait'?tr('牆上的禱告都有人代禱了。'):tr('這裡還沒有。');drawH(n)};
/* 首頁的五個禱告，和狀態列右邊的燈 */
let hf='';const drawH=(n=tally())=>{const v=seen1(hf,n).filter(p=>!p.me).slice(0,5),N=prayers.length,[,,mi,rt]=$('lamps').children,how=p=>{const c=n.get(p.id);if(p.done)return tr('已蒙應允');return c?tf('{0} 人代禱',c):tr('等人代禱')};
  for(const b of QA('#pt button'))b.setAttribute('aria-pressed',b.dataset.f==hf);
  $('ph').replaceChildren(...v.length?v.map(p=>{const l=el('li'),a=el('a'),i=el('span','co lp');i.append(ic('pray'));a.href='#wall';a.onclick=()=>{lit=p.id;show1('')};a.append(i,el('span','x',p.text||''),el('span','c',how(p)),el('span','c',p.name||tr('未留名')),el('time','',when(p.at)));l.append(a);return l}):[(()=>{const l=el('li','none'),b=el('a','bt',ro?tr('到禱告牆'):tr('寫禱告'));b.href=ro?'#wall':'#pf';if(!ro)b.dataset.pf='';l.append(el('p','',!N?home:hf=='wait'?tr('牆上的禱告都有人代禱了。'):tr('這裡還沒有。')),b);return l})()]);
  mi.textContent=tr('每一個禱告，水上就有一盞燈');/* 還在連線的時候先不說要登入 */const wt=!db&&home=='正在走到湖邊……';rt.firstChild.textContent=N?tf('{0} 盞燈',N):db?tr('等第一盞燈'):wt?home:tr('登入後可以看');rt.lastChild.textContent=N?tf('最近一盞 {0}',when(prayers[0].at)):db?tr('寫下禱告就點亮'):wt?'':tr('用 Claude 帳號登入')};
for(const b of QA('#pt button'))b.onclick=()=>{hf=b.dataset.f;drawH()};
$('pf').onsubmit=async e=>{e.preventDefault();const text=$('ptext').value.trim(),name=$('pname').value.trim();if(!text||!safe(text+' '+name))return;let id;
  if(await guard($('psend'),async()=>{const d=db.collection('prayers').doc();id=d.id;await d.set({text,name,at:Date.now(),done:false});await note(id,{own:true})})){$('ptext').value='';lit=id;show1('');toast(tr('掛上去了，島上的湖也多了一盞燈'));$('ls').firstElementChild?.scrollIntoView({block:'center',behavior:calm?'auto':'smooth'})}};
const rows=s=>s.docs.map(d=>({...d.data(),id:d.id}));
(async()=>{const use=async n=>{try{return await window.claude?.use(n)??null}catch{return null}},slow=setTimeout(()=>{state=tr('還沒連上禱告牆，請稍候，或確認已登入 Claude。');draw()},10000);
  const [d,u]=await Promise.all([use('db'),use('user')]);if(!d){clearTimeout(slow);state='';home=tr('登入 Claude 之後，就能在這裡讀到大家寫的禱告。');read(tr('這面牆要登入 Claude 才看得到。登入之後重新整理這一頁，就能讀到大家寫的禱告。'));return}
  db=d;try{uid=await u?.id()??null;if(await u?.can?.('data.write')===false)read(tr('你可以讀牆上的禱告，在心裡為他們代禱。這個連結目前還沒有開放你寫。'))}catch{}
  if(uid)db.collection('data/users/'+uid).onSnapshot(s=>{mine=new Map(s.docs.map(x=>[x.id,x.data()]));draw()},()=>{});
  db.collection('prayers').orderBy('at','desc').limit(300).onSnapshot(s=>{if(!s.metadata.fromCache){clearTimeout(slow);home=state=ro?tr('牆上還沒有人寫。'):tr('牆上還沒有人寫。你可以掛上第一個禱告。')}prayers=rows(s);draw()},()=>{clearTimeout(slow);home=state=tr('連線中斷了，請重新整理頁面。');draw()});
  db.collection('replies').onSnapshot(s=>{replies=rows(s);draw()},()=>{});db.collection('amens').onSnapshot(s=>{amens=rows(s);draw()},()=>{})})();


/* 石牆上的經文：中文、日文直排，其他橫排 */
{const c=$('cut'),L=/^zh/.test(I18N.lang)?[tr('你們祈求，就給你們；'),tr('尋找，就尋見；'),'叩門，就給你們開門。'].map(s=>el('span','',tr(s))):I18N.look('你們祈求，就給你們；尋找，就尋見；叩門，就給你們開門。').split(/(?<=。)/).map(s=>I18N.rich(el('span'),s));c.append(...L,el('cite','',tr('馬太福音 7:7')))}

/* ===== 讀經 ===== */
let vi=0;
const showV=i=>{vi=mod(i,V.length);vs($('vt'),V[vi][0]);$('vr').textContent=vi==today?tf('{0}，今日經文',tr(V[vi][1])):tr(V[vi][1])};showV(today);$('vx').onclick=()=>showV(vi+1);
$('vc').onclick=async()=>{try{await navigator.clipboard.writeText(tf('{0}（{1}）',tr(V[vi][0]),tr(V[vi][1])));toast(tr('已複製經文'))}catch{toast(tr('無法複製，請直接選取文字'))}};
const BN=I18N.books;
let BB=null,bp=null,cb=42,cc=0;try{const q=JSON.parse(localStorage.getItem('church-bible')||'null');if(q&&BN[q[0]]){cb=q[0];cc=q[1]|0}}catch{}
{const g=(t,a,b)=>{const o=el('optgroup');o.label=t;for(let i=a;i<b;i++){const e=el('option','',BN[i]);e.value=i;o.append(e)}return o};$('bbook').append(g(tr('舊約'),0,39),g(tr('新約'),39,66))}
const BT=$('bt'),loadB=()=>BB?Promise.resolve(true):bp||(bp=(async()=>{BT.textContent=tr('正在翻開聖經……');try{const r=await fetch(I18N.bible);if(!r.ok)throw r.status;const z=Uint8Array.from(atob((await r.json()).z),c=>c.charCodeAt(0)),u=new Uint8Array(await new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());BB=JSON.parse(new TextDecoder().decode(u.subarray(4,4+new DataView(u.buffer).getUint32(0,true)))).b;return true}catch(e){bp=null;BT.textContent=tr('聖經全文沒有載入，請檢查網路後再試一次。');return false}})());
const chap=async v=>{if(!await loadB())return;const C=BB[cb];cc=cl(cc,0,C.length-1);$('bbook').value=cb;$('bchap').replaceChildren(...C.map((_,i)=>{const e=el('option','',tf(cb==18?'第 {0} 篇':'第 {0} 章',i+1));e.value=i;return e}));$('bchap').value=cc;const p=el('p');let hit;C[cc].forEach((t,i)=>{if(!t)return;let n=i+1;while(n<C[cc].length&&!C[cc][n])n++;const s=I18N.rich(el('span'),t);p.append(el('sup','',n>i+1?i+1+'–'+n:String(i+1)),s);if(v>i&&v<=n){s.className='hit';hit=s}});BT.replaceChildren(el('h3','',I18N.refOf(cb,cc+1)),p);BT.scrollTop=hit?hit.offsetTop-BT.offsetTop-BT.clientHeight/3:0;$('bp').disabled=!cb&&!cc;$('bn').disabled=cb==65&&cc==BB[65].length-1;try{localStorage.setItem('church-bible',JSON.stringify([cb,cc]))}catch{}};
const ref=(b,c,v)=>{cb=b;cc=c;return chap(v)};
$('bbook').onchange=()=>ref(+$('bbook').value,0);$('bchap').onchange=()=>ref(cb,+$('bchap').value);
$('bp').onclick=async()=>{if(!await loadB())return;if(cc)cc--;else if(cb){cb--;cc=BB[cb].length-1}chap()};$('bn').onclick=async()=>{if(!await loadB())return;if(cc<BB[cb].length-1)cc++;else if(cb<65){cb++;cc=0}chap()};
$('vf').onclick=()=>{const [b,c,v]=I18N.at(V[vi][1]);ref(b,c-1,v).then(()=>{if(innerWidth<900)$('rd').scrollIntoView({behavior:calm?'auto':'smooth'})})};
/* 找字：不分大小寫與重音；中文把「裡」「上帝」當成和合本的「裏」「神」；日文不管讀音 */
const fold=I18N.src?s=>s.replace(/裡/g,'裏').replace(/上帝/g,'神'):s=>I18N.plain(s).replace(/[\u00c0-\u024f\u1e00-\u1eff]/g,c=>c.normalize('NFD')[0]).replace(/[’‘]/g,"'").toLowerCase();
$('bf').onsubmit=async e=>{e.preventDefault();const q0=$('bq').value.trim().normalize('NFKC');if(!q0||!await loadB())return;const m=I18N.find(q0);if(m&&BB[m[0]]?.[m[1]-1]){ref(m[0],m[1]-1,m[2]||undefined);return}
  const q=fold(q0.normalize('NFC')),R=[];let n=0;BB.forEach((X,b)=>X.forEach((C,c)=>C.forEach((t,v)=>{if(fold(t).includes(q)&&++n<=200)R.push([b,c,v,I18N.plain(t)])})));BT.replaceChildren(el('h3','',n>200?tf('「{1}」出現在 {0} 節，先列出前 200 節',n,q0):n?tf('「{1}」出現在 {0} 節',n,q0):tf('找不到「{0}」',q0)),...R.map(([b,c,v,t])=>{const o=el('button'),i=fold(t).indexOf(q);o.append(el('b','',I18N.refOf(b,c+1,v+1)),t.slice(0,i),el('span','hit',t.slice(i,i+q.length)),t.slice(i+q.length));o.onclick=()=>ref(b,c,v+1);return o}));BT.scrollTop=0};
$('bq').oninput=e=>{if(!e.target.value&&BB)chap()};
onView.bible=()=>{if(!BB&&!bp)chap()};
{const [,t,c]=I18N.ver;$('bv').textContent=(I18N.han?'':' ')+(I18N.src?tr('聖經採用 1919 年的《和合本》。'):tf('聖經採用 {0}。',t));$('bver').textContent=I18N.src?tr('《和合本》1919 年版，66 卷全文。括號內是譯者小註。'):tf('{0}，66 卷全文。',t)+(/^CC/.test(c)?' '+c:'')}


/* ===== 怎麼走：按真的鍵盤，石頭鍵也會跟著按下去 ===== */
const KD={KeyW:['W',tr('往前走')],KeyA:['A',tr('往左走')],KeyS:['S',tr('往後退')],KeyD:['D',tr('往右走')],Shift:['Shift',tr('跑步，和方向鍵一起按')],KeyE:['E',tr('互動：開門、點燈、拿東西、跟人說話')],KeyC:['C',tr('跪下')],KeyM:['M',tr('打開地圖，選一個地方過去')],KeyJ:['J',tr('旅程：照著聖經的次序走十二站')],KeyF:['F',tr('拍照')],KeyB:['B',tr('打開背包')],KeyR:['R',tr('晉升：看自己的職分，和每個人跟你有多熟')],Escape:['Esc',tr('放開滑鼠，打開選單')]};
const KR=[['Escape'],['KeyQ','KeyW','KeyE','KeyR','KeyT','KeyY','KeyU'],['KeyA','KeyS','KeyD','KeyF','KeyG','KeyH','KeyJ'],['Shift','KeyZ','KeyX','KeyC','KeyV','KeyB','KeyN','KeyM']],kb={};
const tell=k=>{const d=$('kd'),q=KD[k];d.replaceChildren(el('b','',q?q[0]:tr('滑鼠環顧，W A S D 走')),q?q[1]:tr('按按看你鍵盤上的鍵，或是點這裡的鍵。'))};
for(const r of KR){const d=el('div');for(const k of r){const q=KD[k],b=el('button',(q?'k':'')+(q&&q[0].length>1?' w':''),q?q[0]:k.slice(3));if(q){kb[k]=b;b.onclick=()=>{press(k,1);setTimeout(()=>press(k,0),260)}}else{b.tabIndex=-1;b.disabled=true;b.setAttribute('aria-hidden','true')}d.append(b)}$('kb').append(d)}
const press=(k,v)=>{kb[k]?.classList.toggle('on',!!v);if(v)tell(k)},code=e=>/^Shift/.test(e.code)?'Shift':e.code;let hw=0;tell();
new IntersectionObserver(E=>{hw=E[E.length-1].isIntersecting},{threshold:.25}).observe($('how'));
const typing=()=>/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName);
addEventListener('keydown',e=>{if(hw&&!W.f&&!typing()&&!e.ctrlKey&&!e.metaKey&&!e.altKey&&KD[code(e)])press(code(e),1)});addEventListener('keyup',e=>press(code(e),0));


/* ===== 換新版時，把寫到一半的字和走到一半的世界放回來 ===== */
const FS=['ptext','pname'];/* 換語言時頁面會重開：寫到一半的字先存著 */I18N.hold.push(()=>{let g=W.draft;try{g=W.snap?.()||g}catch{}sessionStorage.setItem('church-draft',JSON.stringify({...Object.fromEntries(FS.map(i=>[i,$(i).value])),game:g,...(W.f?{world:AISITE.place||''}:{})}))});
const boot=d=>{try{const q=JSON.parse(sessionStorage.getItem('church-draft')||'null');if(q){sessionStorage.removeItem('church-draft');d={...q,...d}}}catch{}for(const i of FS)if(typeof d?.[i]=='string'&&d[i])$(i).value=d[i];W.draft=d?.game||null;const m=/^#world(?:-([a-z]+))?$/.exec(location.hash);if(typeof d?.world=='string')enter(d.world,1);else if(m)enter(m[1]||'')};
draw();shown.add($('top'));if(location.hash&&!/^#world/.test(location.hash))goTo(location.hash,1);scroll();
try{const h=window.claude?.hot;h?.snapshot?.(()=>{let g=W.draft;try{g=W.snap?.()||g}catch{}return {...Object.fromEntries(FS.map(i=>[i,$(i).value])),game:g,...(W.f?{world:AISITE.place}:{})}});h?.ready?h.ready(boot):boot(h?.data)}catch{boot()}
}
