/* ===== 讀經用的每日經文 ===== */
const V=[['耶和華是我的牧者，我必不至缺乏。','詩篇 23:1'],['凡勞苦擔重擔的人可以到我這裏來，我就使你們得安息。','馬太福音 11:28'],['神愛世人，甚至將他的獨生子賜給他們，叫一切信他的，不至滅亡，反得永生。','約翰福音 3:16'],['神是我們的避難所，是我們的力量，是我們在患難中隨時的幫助。','詩篇 46:1'],['你的話是我腳前的燈，是我路上的光。','詩篇 119:105'],['你們要將一切的憂慮卸給神，因為他顧念你們。','彼得前書 5:7'],['我要向山舉目；我的幫助從何而來？我的幫助從造天地的耶和華而來。','詩篇 121:1–2'],['如今常存的有信，有望，有愛，這三樣，其中最大的是愛。','哥林多前書 13:13'],['因今天在大衛的城裏，為你們生了救主，就是主基督。','路加福音 2:11']];
const D=new Date(),today=D.getMonth()==11&&(D.getDate()==24||D.getDate()==25)?8:Math.floor((new Date(D.getFullYear(),D.getMonth(),D.getDate())-new Date(D.getFullYear(),0,1))/864e5)%8;

/* ===== 狀態列：今天的經文和十二個地方輪流 ===== */
{const A=$('tk'),L=['',...Object.keys(PL)];let i=0,t=0,h=0;const put=()=>{const k=L[i];if(!k){A.href='#bible';delete A.dataset.k;A.replaceChildren(coin('verse'),el('b','','今天的經文'),el('span','mid',tr(V[today][0])),el('span','rt gx',tr(V[today][1])));if(innerWidth<1200)A.children[1].append(el('small','',tr(V[today][1])))}
  else{const q=PL[k],m=el('span','mid');m.append(el('b','',tf('{0} 公尺',far(k))),el('small','',tf('走過去 {0}',secs(k))));A.href='#places';A.dataset.k=k;const n=el('b','',q[0]);A.replaceChildren(coin(k),n,m,mini(k));if(innerWidth<1200)n.append(el('small','',tf('離入口 {0} 公尺',far(k))))}},
next=()=>{clearTimeout(t);t=setTimeout(()=>{if(h||document.hidden||now.id!='top'||W.f)return next();A.classList.add('f');setTimeout(()=>{i=mod(i+1,L.length);put();A.classList.remove('f');next()},350)},i?5200:9000)};
A.addEventListener('click',e=>{if(A.dataset.k){e.preventDefault();e.stopPropagation();place(A.dataset.k)}},true);for(const [a,b] of [['pointerenter',1],['pointerleave',0],['focus',1],['blur',0]])A.addEventListener(a,()=>{h=b});put();if(!calm)next()}

/* ===== 最新消息 ===== */
const NW=[
['2027.01.03','b','堂區中心蓋好了，每一間都走得進去','交誼廳生著爐火，廚房在烤餅，教室正在上課，二樓是神父的房間。房子圍著一座有噴泉的庭院，累了就在迴廊坐一會。','s/p/parish.webp',['go:parish','到堂區中心']],
['2027.01.03','g','大教堂裡多了聖體小堂和告解室','東側廊有一間安靜的小堂，紅燈一直亮著，可以跪下來。對面是三座告解室。祭台前的讀經台上，攤開的是約翰福音第一章。','s/p/quiet.webp',['go:door','走進大教堂']],
['2027.01.03','b','門廊兩端有坡道，馬車可以停在門口','不想走階梯，就從兩端的坡道上去。東邊蓋了下車的亭子和停馬車的棚子，坐上馬車，可以直接到島上別的地方。','s/p/coach.webp',['go:door','到大教堂門口']],
['2027.01.02','g','主教在門口問你：願不願意受洗？','大教堂入口旁蓋了一座洗禮堂。受洗以後就是同工，主教會帶你到東門外的住所。已經受洗過的人，跟他說一聲就好。','s/p/bapt.webp',['go:door','去找主教']],
['2027.01.02','r','城裡有九個人，等你去認識','麵包師、木匠、琴師、牧羊人，每個人都有自己的故事。跟他們聊天、送他們你種的菜、把福音講給他們聽，就能從同工一路晉升到主任牧師，園子也會跟著變大。','s/p/folk.webp',['go:mkt','到市集走走']],
['2027.01.02','g','東門外有一間屋子，要交給你整理','屋頂破了，地上都是落葉，爐子也熄了很久。木頭在附近撿得到，工具都在屋裡，要靠你自己動手。','s/p/home.webp',['#places','看島上的地方']],
['2027.01.02','r','屋後有一塊園子，菜照真的時間長','韭菜四個小時就能割，西瓜要五天，一共六種。忘了澆水也不會枯，只會停下來等你。收成放進寄賣箱，天亮前會有人來收。','s/p/farm.webp',['#places','看島上的地方']],
['2027.01.02','g','大家都能禱告，別人為你代禱','把你的禱告寫下來，掛到牆上。看見的人按「為他代禱」，也可以留一句代禱的話。每一次代禱，島上的大教堂就多一支蠟燭。','s/b/wall.webp',['#wall','到禱告牆']],
['2027.01.02','b','十戒山的轉角鋪了平臺','登山石階的四個轉角都改成半月形的石板平臺，靠欄杆有石椅，可以停下來看海。','s/p/law2.webp',['go:law','到十戒山走走']],
['2026.12.28','b','大教堂四周建起一座聖城','城牆圍著大教堂，十二座珍珠門、十二個坊、五百多棟房子，中間是精金的街和生命河。島也擴大了，園子、方舟和十戒山都在城外。','s/b/main_noon.webp',['go:gate','從南門進城']],
['2026.12.28','r','市集開張，東西都不用錢','五十多個攤子，八間店與房子可以走進去。最北邊那一間有樓梯，上去是擺設整齊的大樓。','s/p/mkt.webp',['go:mkt','到市集走走']],
['2026.12.28','b','鐘樓和城牆都可以爬上去','鐘樓 66 公尺高，頂上的鐘可以親手敲。城牆 21 公尺高，沿著牆頂能走一圈。','s/p/bell.webp',['go:bell','去爬鐘樓']],
['2026.12.28','g','每一個禱告，點亮城裡一扇窗','寫下禱告，湖上多一盞燈，城裡也有一扇窗亮起來。別人為你代禱，那扇窗會更亮。','s/p/ave_n.webp',['#pf','寫禱告']],
['2026.12.27','r','網站和島上現在有 13 種語言','語言跟著你的瀏覽器自動切換，右上角的地球也可以自己選。島上刻的字、彩繪玻璃的題字和整本聖經，都換成那個語言通行的譯本。','s/p/verse.webp',['#about-bible','看各語言的聖經譯本']],
['2026.12.27','g','島上的天色跟著你當地的太陽','清晨、白晝、黃昏、夜晚照你所在的時區換，橫幅、世界地圖和島上都是同一個時辰。','s/b/main_night.webp',['#map','看世界地圖']],
['2026.12.27','r','網站換成新的樣子','首頁改成橫幅、消息、禱告、地方、彩繪玻璃一區一區排下來。島嶼介紹多了插旗的世界地圖，可以從清晨轉到夜晚，也能一尊一尊看大教堂裡的石像。禱告牆、讀經和十二扇窗各有自己的一頁。','s/b/main_dusk.webp',['#island','看島嶼介紹']],
['2026.12.27','r','線上教會改名為 AI教堂','名字換了，島、禱告牆和你寫過的禱告都還在原來的地方。從現在起，由這個網站走進島上。','s/door.webp',['go:','走進教堂']],
['2026.12.27','b','廣場立起銅海，雲柱火柱停在會幕上方','十二隻銅牛馱著銅海，出自列王紀上第七章。白天會幕上方有雲柱，到了夜裡是火柱，出自出埃及記第十三章。','s/st/153.webp',['go:chapel','從大教堂開始走']],
['2026.12.27','b','大教堂的十二扇彩繪玻璃全部重畫','從創造天地到五旬節，十二扇窗的人物、衣褶和鉛線都重新畫過。白天太陽照進來，玻璃的顏色會落在地上。','s/b/glass.webp',['#windows','看十二扇窗']],
['2026.12.27','b','八尊大理石像立在大教堂中殿','彼得、保羅、摩西、大衛、以賽亞、以利亞、約翰、安得烈。走近可以讀基座上的字。','s/h/n_people.webp',['#people','看八個人物']],
['2026.12.27','b','銅門刻上十幅聖經故事','大教堂的正門換成銅門，左右一共十幅浮雕。走近了，門會自己打開。','s/st/177.webp',['go:chapel','從大教堂開始走']],
['2026.12.27','g','島上的動物全部重做','獅子、大象、長頸鹿、駱駝、綿羊和鴿子，走路的步子和身上的毛都重新做過。園子裡有一處，豺狼與綿羊羔同居，出自以賽亞書第十一章。','s/b/ark.webp',['go:eden','從生命樹開始走']],
['2026.12.26','g','加入配樂、旅程與拍照','每個地方有自己的音樂。按 J 可以照著聖經的次序走十二站，按 F 可以拍照。','s/p/hang.webp',['#how','看怎麼走']],
['2026.12.26','g','天空、草木與光影重做','雲、草地、樹、水面和遠山都換了新的做法，一天分成清晨、白晝、黃昏、夜晚。','s/st/016.webp',['#map','看世界地圖']],
['2026.12.26','b','紅海、會幕、巴別塔與空中花園開放','舉起摩西的杖，海水會分開；會幕照出埃及記的尺寸搭；巴別塔可以走到塔頂；空中花園要打開水閘才會開花。','s/p/sea.webp',['#places','看島上的地方']],
['2026.12.25','b','聖經圖書館開放','整本《和合本》66 卷都放上書架，可以翻閱，也可以搜尋。','s/p/verse.webp',['#bible','讀經']],
['2026.12.25','b','伊甸園與諾亞方舟出現在島上','教堂外面變成一大片園子，四道河從中間流出去；方舟停在東南岸的海灣。','s/p/eden.webp',['#map','看世界地圖']],
['2026.12.25','r','線上教會開放','一座教堂、一面禱告牆，還有營火和花園。那天還叫線上教會。','s/p/pray.webp',['#wall','到禱告牆']]];
const BG={r:['r','bell'],g:['g','star'],b:['','chapel']},badge=t=>{const s=el('span','bd '+BG[t][0]);s.append(ic(BG[t][1]));return s};
NW.forEach((n,i)=>{const d=el('details'),s=el('summary'),b=el('div','bo'),m=el('img'),a=el(n[5][0][0]=='#'?'a':'button','bt',n[5][1]);d.id='n'+i;s.append(badge(n[1]),el('span','',n[2]),el('time','',n[0]));m.loading='lazy';m.alt='';m.src=n[4];if(n[5][0][0]=='#')a.href=n[5][0];else a.dataset.go=n[5][0].slice(3);b.append(el('p','',n[3]),m,a);d.append(s,b);$('nf').append(d);
  if(i<6){const l=el('li'),h=el('a');h.href='#n'+i;h.append(badge(n[1]),el('span','',n[2]),el('time','',n[0]));l.append(h);$('nh').append(l)}});

/* ===== 靈修短文、影片 ===== */
const AR=[['黑夜裡先聽見消息的人','路加福音 2:8–14',['耶穌降生的消息，先傳給在野地裡守夜的牧羊人。他們沒有準備好，也沒有離開工作崗位；光是在他們值班的時候照過來的。','也許你今天也在守著什麼：一個病人、一份工作、一段還沒有答案的等待。好消息不要求你先把黑夜處理完。','想一想：此刻你在守著什麼？'],'s/a/0.webp',[41,1,8]],['先來，再放下','馬太福音 11:28–30',['耶穌對勞苦擔重擔的人說的第一句話是「到我這裡來」。他沒有要人先整理好自己，也沒有要人先解釋重擔從哪裡來。','我們常常想先放下才敢來。次序其實相反：先來，然後才慢慢放得下。','想一想：有什麼事，你一直覺得「等我好一點再禱告」？'],'s/a/1.webp',[39,10,28]],['替別人拿一會','加拉太書 6:2',['互相擔當重擔，不表示你要解決對方的問題。有時只是記得他的名字，在禱告裡替他拿一會。','湖邊的每一盞燈背後都是一個人。你不必說出很好的話，一句「我為你禱告」就已經是陪伴。','想一想：今天可以為哪一個人停留一分鐘？'],'s/a/2.webp',[47,5,2]]];
const tile=(o,im,lb,t,me,pl)=>{const s=el('span','im'),i=el('img'),m=el('span','me');i.loading='lazy';i.alt='';i.src=im;s.append(i);if(pl)s.append(ic('play'));o.className='ca';o.append(s,el('span','lb',lb),el('b','',t),m);for(const x of me)m.append(el('span','',x));return o};
const AD=$('ad');AR.forEach(a=>{const b=el('button');b.onclick=()=>{$('adh').textContent=a[0];Q('.re',AD).textContent=tr(a[1]);Q('.g>div',AD).replaceChildren(...a[2].map(p=>el('p','',p)));Q('.bt',AD).onclick=()=>{AD.close();location.hash='rd';ref(...a[4])};AD.showModal()};$('rl').append(tile(b,a[3],'靈修',a[0],[tr(a[1])]))});
{const a=el('a');a.href='#bible';$('rl').append(tile(a,'s/a/3.webp','今天的經文',tr(V[today][0]),[tr(V[today][1])]))}
const FM=/*FILMS*/[]/*END*/,VD=$('vd'),vv=Q('video',VD);
const film=k=>{const f=FM.find(q=>q[0]==k);if(!f)return;vv.poster='s/f/'+k+'.webp';vv.src='s/f/'+k+'.mp4';$('vdh').textContent=f[1];Q('p',VD).textContent=f[2];const b=Q('.go',VD);b.textContent=f[4];b.dataset.go=f[3];VD.showModal();vv.play().catch(()=>{})};
VD.addEventListener('close',()=>{vv.pause();vv.removeAttribute('src');vv.load()});
if(FM.length==1)$('fl4').classList.add('one');FM.forEach(f=>{const b=el('button');b.dataset.film=f[0];$('fl4').append(tile(b,'s/f/'+f[0]+'.webp','影片',f[1],[tf('{0} 秒',f[5]),PL[f[3]][0]],1))});
document.addEventListener('click',e=>{const b=e.target.closest('[data-film]');if(b)film(b.dataset.film)});

/* ===== 十二扇窗 ===== */
const WV=[['起初神創造天地。','創世記 1:1','鴿子、日月、海洋與走獸','#5c5a47','創造'],['園子當中又有生命樹和分別善惡的樹。','創世記 2:9','結滿果子的生命樹','#535c3b','生命樹'],['我把虹放在雲彩中，這就可作我與地立約的記號了。','創世記 9:13','方舟、彩虹與獻祭的挪亞','#4e525c','方舟與虹'],['你向天觀看，數算眾星，能數得過來嗎？','創世記 15:5','星空下的亞伯拉罕','#21295c','亞伯拉罕數星'],['我是耶和華你的神，曾將你從埃及地為奴之家領出來。','出埃及記 20:2','摩西與兩塊石版','#5c3522','十戒'],['耶和華是我的牧者，我必不至缺乏。','詩篇 23:1','彈琴的大衛與羊群','#5c553b','大衛'],['因今天在大衛的城裏，為你們生了救主，就是主基督。','路加福音 2:11','伯利恆的馬槽','#353c5c','伯利恆'],['耶穌說：「不用他們去，你們給他們吃吧！」','馬太福音 14:16','五餅二魚','#595c59','五餅二魚'],['我是好牧人；好牧人為羊捨命。','約翰福音 10:11','肩上扛著羊的牧人','#5c4829','好牧人'],['神愛世人，甚至將他的獨生子賜給他們，叫一切信他的，不至滅亡，反得永生。','約翰福音 3:16','十字架','#5c2a22','十字架'],['不要驚恐！你們尋找那釘十字架的拿撒勒人耶穌，他已經復活了，不在這裏。','馬可福音 16:6','復活的耶穌與空墳墓','#5c493b','復活'],['他們就都被聖靈充滿，按着聖靈所賜的口才說起別國的話來。','使徒行傳 2:4','五旬節，火焰落在門徒頭上','#5c321e','五旬節']];
const row=$('row'),pic=i=>'s/g/'+(I18N.src?'':'n')+String(i).padStart(2,'0')+'.webp',cap=i=>{if(I18N.src)return'';const c=el('canvas','pt');c.width=600;c.height=74;c.setAttribute('aria-hidden','true');I18N.plate(c.getContext('2d'),i,300,37,600,74,50);return c},old=i=>i<6?'舊約':'新約';let wi=-1;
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
const MP=/*PINS*/{}/*END*/,TM=[['morning','清晨','M24 30a10 10 0 0 1 20 0M4 38h40M14 38v0M24 12v5M10 20l3 3M38 20l-3 3'],['noon','白晝','M24 15a9 9 0 1 0 0 18a9 9 0 0 0 0-18zM24 4v5M24 39v5M4 24h5M39 24h5M10 10l3.500 3.500M34.500 34.500L38 38M10 38l3.500-3.500M34.500 13.500L38 10'],['dusk','黃昏','M14 30a10 10 0 0 1 20 0M4 30h40M10 37h28M17 43h14M24 8v6M9 16l4 4M39 16l-4 4'],['night','夜晚','M38 30A17 17 0 1 1 20 9a13 13 0 0 0 18 21zM36 9v6M33 12h6']];
onView.island=()=>{const I=$('mi');TM.forEach(([k],i)=>{const m=el('img');m.alt=i?'':'從空中看整座島';m.dataset.k=k;m.src='s/m4/'+k+'.webp';I.append(m)});
  for(const c of 'abc'){const m=el('img','cl '+c);m.alt='';m.src='s/u/cloud.webp';m.style.opacity='';I.append(m)}
  const LN=document.createElementNS(NS,'svg');LN.setAttribute('viewBox','0 0 100 100');LN.setAttribute('preserveAspectRatio','none');LN.setAttribute('class','mln');LN.setAttribute('aria-hidden','true');I.append(LN);
  for(const k in MP){const [x,y,dx,dy]=MP[k],b=el('button','fg'+(OUT.test(k)?'':' n')+(k=='verse'?' r':''));b.style.left=x+dx+'%';b.style.top=y+dy+'%';b.style.zIndex=Math.round(2+(y+dy)/10);if(k!='law'&&Math.hypot(dx,dy)>1.5){const p=document.createElementNS(NS,'path');p.setAttribute('d',`M${x} ${y}L${x+dx} ${y+dy}`);p.setAttribute('vector-effect','non-scaling-stroke');LN.append(p)}b.innerHTML='<svg viewBox="0 0 78 130" aria-hidden="true"><ellipse cx="39" cy="116" rx="23" ry="9.500" fill="#211a13" stroke="#b8975a" stroke-width="1.500"/><ellipse cx="39" cy="112" rx="16" ry="6.500" fill="#735a37" stroke="#ecd096" stroke-width="1.500"/><path d="M39 9v103" stroke="#e3c88f" stroke-width="3.200"/><path d="M17 15h44" stroke="#ecd39c" stroke-width="4"/><path d="M20 17h38v64l-9.500-8-9.500 10-9.500-10-9.500 8z" fill="var(--f)" stroke="#e8cf9a" stroke-width="1.400"/><path d="M20 17h38v9H20z" fill="#0003" stroke="none"/><path d="M25 20v50M53 20v50" stroke="#ffffff40" stroke-width="1"/><use href="#i-'+k+'" x="24" y="30" width="30" height="30" color="#fff4d6" stroke-width="3.400"/></svg>';/* 名字另外放一層，永遠在旗子上面，不會被隔壁的旗子蓋住 */const t=el('span','fgl'+(k=='verse'?' r':''),PL[k][0]);t.style.left=b.style.left;t.style.top=b.style.top;t.setAttribute('aria-hidden','true');b.setAttribute('aria-label',PL[k][0]);b.onpointerenter=()=>t.classList.add('on');b.onpointerleave=()=>t.classList.remove('on');b.onclick=()=>place(k);I.append(b,t)}
  const rg=Q('#dial .rg'),B=TM.map(([k,n,d],i)=>{const b=el('button'),s=document.createElementNS(NS,'svg'),p=document.createElementNS(NS,'path');s.setAttribute('viewBox','0 0 48 48');s.setAttribute('aria-hidden','true');p.setAttribute('d',d);s.append(p);b.append(s);b.style.setProperty('--a',i*90+'deg');b.setAttribute('aria-label',n);b.title=n;b.onclick=()=>{own=1;set(i)};b.onfocus=()=>{if(b.matches(':focus-visible')&&cu!=i){own=1;set(i)}};rg.append(b);return b});let ro=0,cu=0;
  const set=i=>{const d=mod(i-cu+1,4)-1;ro-=d*90;cu=i;rg.style.setProperty('--r',ro+'deg');B.forEach((b,k)=>b.setAttribute('aria-pressed',k==i));for(const m of QA('#mi>img[data-k]'))m.classList.toggle('on',m.dataset.k==TM[i][0]);$('dl').textContent=I18N.TODS[i]==I18N.tod()?tf('{0}（此刻）',TM[i][1]):TM[i][1];$('map').dataset.t=TM[i][0]};let own=0;set(I18N.TODS.indexOf(I18N.tod()));onSky.push(t=>{if(!own)set(I18N.TODS.indexOf(t))});
  const mw=$('mw');requestAnimationFrame(()=>{if(innerWidth<1200)mw.scrollLeft=(mw.scrollWidth-mw.clientWidth)*.5});
  load0()};

/* ===== 人物 ===== */
const MN={
peter:['彼得','得著鑰匙的漁夫','本名西門，在加利利海邊打魚。耶穌給他起名叫磯法，繙出來就是彼得。','#7a3415',[['網','撒網的漁夫','馬太福音 4:18'],['水','走在水面上','馬太福音 14:29'],['認','認出基督','馬太福音 16:16'],['雞','雞叫以先','路加福音 22:61'],['牧','受託餵養羊','約翰福音 21:17']]],
paul:['保羅','從逼迫教會的人，變成傳福音的人','原名掃羅，往大馬色的路上遇見耶穌，從此走遍各地。新約有許多書信是他寫的。','#6b1f1a',[['逼','殘害教會','使徒行傳 8:3'],['光','大馬色路上','使徒行傳 9:3'],['路','受差遣遠行','使徒行傳 13:4'],['信','在捆鎖中寫信','腓立比書 1:13'],['跑','跑盡當跑的路','提摩太後書 4:7']]],
moses:['摩西','領以色列人出埃及','在埃及王宮長大。八十歲去見法老，領百姓過了紅海。','#7a2a12',[['箱','蒲草箱裡的嬰孩','出埃及記 2:3'],['火','荊棘的火焰','出埃及記 3:2'],['海','過紅海','出埃及記 14:21'],['石','領受石版','出埃及記 31:18'],['望','遙望應許之地','申命記 34:4']]],
david:['大衛','牧羊的少年，後來作了王','耶西最小的兒子。會彈琴，寫了許多詩篇；作王以後犯過大罪，也痛切地悔改。','#6a4a14',[['羊','放羊的少年','撒母耳記上 16:11'],['膏','受膏','撒母耳記上 16:13'],['石','對上歌利亞','撒母耳記上 17:49'],['冠','作以色列的王','撒母耳記下 5:3'],['歌','寫詩的王','撒母耳記下 23:1']]],
isaiah:['以賽亞','看見寶座的先知','在猶大四個王的年間作先知。他責備百姓的罪，也預言有一位要來，名叫以馬內利。','#4a2a5e',[['座','看見高高的寶座','以賽亞書 6:1'],['炭','炭火沾口','以賽亞書 6:7'],['差','請差遣我','以賽亞書 6:8'],['兆','以馬內利的兆頭','以賽亞書 7:14'],['慰','安慰我的百姓','以賽亞書 40:1']]],
elijah:['以利亞','在微小的聲音裡遇見神','在亞哈王的年間作先知。他在迦密山上求神降火，也曾坐在羅騰樹下灰心求死。','#8a3a10',[['鴉','烏鴉叼餅和肉來','列王紀上 17:6'],['火','天上降下火來','列王紀上 18:38'],['聲','微小的聲音','列王紀上 19:12'],['衣','外衣搭給以利沙','列王紀上 19:19'],['旋','乘旋風升天','列王紀下 2:11']]],
john:['約翰','寫下「神就是愛」的人','西庇太的兒子。教會傳統認為，約翰福音裡「耶穌所愛的那門徒」就是他。','#1f4a6b',[['船','在船上補網','馬太福音 4:21'],['懷','挨近耶穌的懷裏','約翰福音 13:23'],['母','接受託付','約翰福音 19:26'],['墓','先跑到墳墓','約翰福音 20:4'],['島','拔摩海島','啟示錄 1:9']]],
andrew:['安得烈','總是帶人去見耶穌','彼得的兄弟。他找來了哥哥，找來了帶著五餅二魚的孩童，也把希利尼人的請求告訴耶穌。','#1d5148',[['從','跟從耶穌','約翰福音 1:40'],['哥','找著哥哥西門','約翰福音 1:41'],['網','立刻捨了網','馬太福音 4:20'],['餅','五餅二魚的孩童','約翰福音 6:9'],['引','告訴耶穌','約翰福音 12:22']]]};
const SP={peter:[.24,0],paul:[.24,0],moses:[.165,-5],david:[.215,-5],isaiah:[.197,3],elijah:[.125,0],john:[.25,0],andrew:[.178,1]};
let mk='';const man=k=>{if(k==mk)return;mk=k;const q=MN[k],P=$('ps');let m=Q(`img[data-k="${k}"]`,P);if(!m){m=el('img');m.dataset.k=k;m.alt=tf('{0}的大理石像',q[0]);m.src='s/h/'+k+'.webp';m.style.setProperty('--h',SP[k][0]);m.style.setProperty('--dx',SP[k][1]+'%');P.append(m);m.getBoundingClientRect()}for(const i of P.children)i.classList.toggle('on',i==m);$('people').style.setProperty('--g',q[3]);
  Q('#pi h3').textContent=q[0];const [b,p]=Q('#pi .bx').children;b.textContent=q[1];p.textContent=q[2];Q('#pi ol').replaceChildren(...q[4].map(([c,t,r],n)=>{const l=el('li'),b=el('button'),i=el('i','',/^zh/.test(I18N.lang)?c:['I','II','III','IV','V'][n]);i.setAttribute('aria-hidden','true');b.append(i,t);b.title=tr(r);b.onclick=()=>goRef(r);l.append(b);return l}));
  for(const b of $('pb').children)b.setAttribute('aria-pressed',b.dataset.k==k)};
for(const k in MN){const b=el('button','dm');b.dataset.k=k;b.append(ic(k));b.setAttribute('aria-label',MN[k][0]);b.title=MN[k][0];b.onclick=()=>man(k);$('pb').append(b)}
const goRef=r=>{const [b,c,v]=I18N.at(r);location.hash='rd';ref(b,c-1,v)};
