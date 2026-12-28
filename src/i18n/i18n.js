/* 語言與時辰：網站和島上的世界共用這一份。
   語言跟著瀏覽器，時辰跟著這台裝置的時區；兩個都可以自己改。 */
(()=>{
'use strict';
const LANGS=[['zh-Hant','繁體中文'],['zh-Hans','简体中文'],['en','English'],['ja','日本語'],['ko','한국어'],['es','Español'],['pt','Português'],['fr','Français'],['de','Deutsch'],['it','Italiano'],['ru','Русский'],['vi','Tiếng Việt'],['th','ไทย'],['fil','Filipino']];
const LS={get(k){try{return localStorage.getItem('church-'+k)||''}catch{return ''}},set(k,v){try{v?localStorage.setItem('church-'+k,v):localStorage.removeItem('church-'+k)}catch{}}};
/* 世界裝在網站的框裡時，跟網站用同一種語言 */
const host=(()=>{try{return parent!==window&&parent.AISITE&&parent.I18N||null}catch{return null}})();

/* ===== 語言 ===== */
const known=l=>LANGS.some(q=>q[0]==l),
one=t=>{t=String(t).toLowerCase().replace(/_/g,'-');const p=t.split('-')[0];if(p=='zh'||p=='yue'||p=='cmn')return /hant|-tw|-hk|-mo/.test(t)||p=='yue'&&!/hans|-cn/.test(t)?'zh-Hant':'zh-Hans';if(p=='tl')return 'fil';return known(p)?p:''},
auto=()=>{for(const t of navigator.languages?.length?navigator.languages:[navigator.language||'en']){const l=one(t);if(l)return l}return 'en'},
memo=(/church-lang=([\w-]*)/.exec(window.name)||[])[1]||'',
picked=host?host.picked:[LS.get('lang'),memo].find(known)||'',
lang=host?host.lang:picked||auto(),han=/^(zh|ja)/.test(lang),src=lang=='zh-Hant';
const root=document.documentElement;root.lang=lang;

/* 每一種語言的字體：黑體、楷體（紙條與經文）、宋體（刻字與標題） */
const SF='system-ui,"Segoe UI","PingFang TC","Microsoft JhengHei",sans-serif',LA='"Source Sans 3",'+SF,EB='"EB Garamond","Iowan Old Style",Georgia,"Noto Serif TC","PMingLiU",serif',
FT={
'zh-Hant':['"Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif','"LXGW WenKai TC","BiauKai","DFKai-SB",serif','"Noto Serif TC","Songti TC","PMingLiU",serif','LXGW+WenKai+TC:wght@400;700&family=Noto+Sans+TC:wght@400;500;700&family=Noto+Serif+TC:wght@700;900'],
'zh-Hans':['"Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif','"Kaiti SC","STKaiti","KaiTi","Noto Serif SC",serif','"Noto Serif SC","Songti SC","SimSun",serif','Noto+Sans+SC:wght@400;500;700&family=Noto+Serif+SC:wght@400;700;900'],
ja:['"Noto Sans JP","Hiragino Sans","Yu Gothic UI","Meiryo",sans-serif','"Klee One","Hiragino Mincho ProN","Yu Mincho",serif','"Shippori Mincho","Hiragino Mincho ProN","Yu Mincho",serif','Klee+One:wght@400;600&family=Noto+Sans+JP:wght@400;500;700&family=Shippori+Mincho:wght@700;800'],
ko:['"Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif','"Gowun Batang","AppleMyungjo","Batang",serif','"Noto Serif KR","AppleMyungjo","Batang",serif','Gowun+Batang:wght@400;700&family=Noto+Sans+KR:wght@400;500;700&family=Noto+Serif+KR:wght@700;900'],
la:[LA,EB,'"Cinzel","EB Garamond",Georgia,serif','Cinzel:wght@700;900&family=EB+Garamond:wght@400;600;700&family=Source+Sans+3:wght@400;500;700'],
cy:[LA,EB,'"Playfair Display SC","Playfair Display","EB Garamond",Georgia,serif','EB+Garamond:wght@400;600;700&family=Playfair+Display+SC:wght@700;900&family=Source+Sans+3:wght@400;500;700'],
th:['"Noto Sans Thai","Leelawadee UI","Thonburi",'+SF,'"Noto Serif Thai","Leelawadee UI",serif','"Noto Serif Thai","Leelawadee UI",serif','Noto+Sans+Thai:wght@400;500;700&family=Noto+Serif+Thai:wght@500;700;900']},
FQ=FT[lang]||(/^(ru|vi)$/.test(lang)?FT.cy:FT.la),f={sans:FQ[0],kai:FQ[1],serif:FQ[2]};
for(const k in f)root.style.setProperty('--'+k,f[k]);
{const l=document.createElement('link');l.rel='stylesheet';l.href='https://fonts.googleapis.com/css2?family='+FQ[3]+'&display=swap';document.head.append(l)}
root.classList.add(han?'han':'alph');

/* 語言包：在主程式之前同步載入，畫面先不顯示，換好字才亮起來 */
if(!src){
  const s=document.createElement('style');s.textContent='html.i18n-wait body{visibility:hidden}html:lang(ko) body{word-break:keep-all;overflow-wrap:anywhere}';document.head.append(s);root.classList.add('i18n-wait');setTimeout(()=>root.classList.remove('i18n-wait'),6000);
  if(document.readyState=='loading'&&document.currentScript)document.write('<script src="l/'+lang+'.js"><\/script>');
}
const pack=()=>{if(!window.I18N_PACK&&!src)try{const x=new XMLHttpRequest();x.open('GET','l/'+lang+'.js',false);x.send();const t=x.responseText;window.I18N_PACK=JSON.parse(t.slice(t.indexOf('{'),t.lastIndexOf('}')+1))}catch(e){console.error('i18n',e);window.I18N_PACK={}}return window.I18N_PACK||{}};

const miss=new Set(),REF=/^(\S+) (\d+):(\d+)(?:[–-](\d+))?$/,ZHB='創世記 出埃及記 利未記 民數記 申命記 約書亞記 士師記 路得記 撒母耳記上 撒母耳記下 列王紀上 列王紀下 歷代志上 歷代志下 以斯拉記 尼希米記 以斯帖記 約伯記 詩篇 箴言 傳道書 雅歌 以賽亞書 耶利米書 耶利米哀歌 以西結書 但以理書 何西阿書 約珥書 阿摩司書 俄巴底亞書 約拿書 彌迦書 那鴻書 哈巴谷書 西番雅書 哈該書 撒迦利亞書 瑪拉基書 馬太福音 馬可福音 路加福音 約翰福音 使徒行傳 羅馬書 哥林多前書 哥林多後書 加拉太書 以弗所書 腓立比書 歌羅西書 帖撒羅尼迦前書 帖撒羅尼迦後書 提摩太前書 提摩太後書 提多書 腓利門書 希伯來書 雅各書 彼得前書 彼得後書 約翰一書 約翰二書 約翰三書 猶大書 啟示錄'.split(' ');
/* 日文的經文帶著讀音：漢字《かな》 */
const RB=/([\u3400-\u9fff\uf900-\ufaff々〆ヶ]+)《([^》]*)》/g,plain=s=>lang=='ja'&&s?s.replace(/《[^》]*》/g,''):s;
/* 出處在每一種譯本裡的節數不一定一樣，這裡查得到就用它自己的 */
const at=r=>{const n=pack().n?.[r];if(n)return n;const m=REF.exec(r);return m?[ZHB.indexOf(m[1]),+m[2],+m[3],+(m[4]||0)]:null},
refOf=(b,c,v,w)=>{const p=pack();return src?ZHB[b]+(c?' '+c+(v?':'+v:''):''):(b==18&&c&&p.ps||p.bn?.[b]||ZHB[b])+(c?' '+c+(v?(p.sep||':')+v+(w?'–'+w:''):''):'')},
R=r=>{if(src)return r;const n=at(r);return n&&n[0]>=0?refOf(...n):r};
const look=s=>{if(src||s==null||s==='')return s;const p=pack(),v=p.q?.[s]??p.t?.[s];if(v!=null)return v;if(REF.test(s))return R(s);miss.add(s);return s},
tr=s=>plain(look(s)),
PR=(()=>{try{return new Intl.PluralRules(lang)}catch{return null}})(),
tf=(s,...a)=>{let v=tr(s);if(v.includes('|')){const q=v.split('|'),k=PR?PR.select(Number(a[0])):'other';v=q[q.length==3?(k=='one'?0:k=='few'?1:2):k=='one'?0:1]}return v.replace(/\{(\d)\}/g,(_,i)=>a[i])};
/* 放一句經文進去：日文在字上面標讀音 */
const put=(e,s)=>rich(e,look(s)),rich=(e,v)=>{if(lang!='ja'||!v?.includes('《')){e.textContent=v;return e}e.textContent='';let i=0;for(const m of v.matchAll(RB)){if(m.index>i)e.append(v.slice(i,m.index));const r=document.createElement('ruby'),t=document.createElement('rt');t.textContent=m[2];r.append(m[1],t);e.append(r);i=m.index+m[0].length}e.append(v.slice(i));return e};
/* 把寫在 HTML 裡的字換掉 */
const CJ=/[\u3400-\u9fff]/,ATT=['aria-label','placeholder','title','alt','label','data-n'],
dom=(top=document.body)=>{if(!src){const w=document.createTreeWalker(top,5);let n;while(n=w.nextNode()){if(n.nodeType==3){if(/^(SCRIPT|STYLE)$/.test(n.parentNode.nodeName)||!CJ.test(n.data))continue;if(n.parentNode.closest('[translate=no]'))continue;const s=n.data,t=s.trim().replace(/\s+/g,' ');n.data=s.match(/^\s*/)[0]+tr(t)+s.match(/\s*$/)[0]}else for(const a of ATT){const v=n.getAttribute(a);if(v&&CJ.test(v))n.setAttribute(a,tr(v))}}
  document.title=tr(document.title);const d=document.querySelector('meta[name=description]');if(d)d.content=tr(d.content)}
  root.classList.remove('i18n-wait')};
/* 換語言：記住選擇，重新打開這一頁 */
const hold=[],set=l=>{if(host){host.set(l);return}LS.set('lang',l);try{window.name=l?'church-lang='+l:''}catch{}for(const q of hold)try{q()}catch{}location.reload()};
const day=t=>{const d=new Date(t);if(isNaN(d))return '';if(src||lang=='zh-Hans'||lang=='ja')return (d.getMonth()+1)+'月'+d.getDate()+'日';try{return new Intl.DateTimeFormat(lang,{month:'short',day:'numeric'}).format(d)}catch{return (d.getMonth()+1)+'/'+d.getDate()}};
/* 語言選單的項目：第一項是「自動」 */
const menu=()=>[['',tf('自動（{0}）',LANGS.find(q=>q[0]==auto())[1])],...LANGS];
/* 找書卷：每一種語言自己的書名、中文、英文都認得 */
const nz=s=>s.normalize('NFKD').replace(/[\u0300-\u036f\u0e47-\u0e4e.\s-]/g,'').toLowerCase().normalize('NFC'),EN='genesis exodus leviticus numbers deuteronomy joshua judges ruth 1samuel 2samuel 1kings 2kings 1chronicles 2chronicles ezra nehemiah esther job psalms proverbs ecclesiastes songofsolomon isaiah jeremiah lamentations ezekiel daniel hosea joel amos obadiah jonah micah nahum habakkuk zephaniah haggai zechariah malachi matthew mark luke john acts romans 1corinthians 2corinthians galatians ephesians philippians colossians 1thessalonians 2thessalonians 1timothy 2timothy titus philemon hebrews james 1peter 2peter 1john 2john 3john jude revelation'.split(' ');
const find=q=>{q=q.normalize('NFKC').trim();const m=/^(.*?[^\d\s:.,])\s*第?\s*(\d{1,3})\s*(?:[篇章장편:.,\s]\s*(\d{1,3})?)?\s*(?:[節节절])?\s*$/.exec(q);if(!m)return null;const w=nz(m[1]);if(!w)return null;const p=pack(),L=[(p.bn||ZHB).map(nz),ZHB.map(nz),EN];if(p.ps&&nz(p.ps)==w)return [18,+m[2],+m[3]||0];for(const B of L){const i=B.indexOf(w);if(i>=0)return [i,+m[2],+m[3]||0]}if(w.length>1||CJ.test(w)||/[\uac00-\ud7af]/.test(w))for(const B of L){const i=B.findIndex(b=>b.startsWith(w));if(i>=0)return [i,+m[2],+m[3]||0]}return null};

/* ===== 時辰：用這個時區的代表城市算太陽的高度 ===== */
const TZ='/*TZ*/',tz=(()=>{try{return Intl.DateTimeFormat().resolvedOptions().timeZone||''}catch{return ''}})(),
place=(()=>{const i=tz.indexOf('/'),r=i<0?'':tz.slice(0,i),n=i<0?tz:tz.slice(i+1),g=TZ.split('|').find(q=>q.startsWith(r+':'))?.slice(r.length+1).split(',').find(q=>q.startsWith(n+' '));if(g){const [,a,o,c]=g.split(' ');return [+a,+o,c]}return [30,-new Date().getTimezoneOffset()/4,'']})(),cc=place[2],
sun=(t=Date.now(),[la,lo]=place)=>{const D=Math.PI/180,d=t/864e5+2440587.5-2451545,g=D*(357.529+.98560028*d),L=D*(280.459+.98564736*d+1.915*Math.sin(g)+.02*Math.sin(2*g)),e=D*23.437,dc=Math.asin(Math.sin(e)*Math.sin(L)),ra=Math.atan2(Math.cos(e)*Math.sin(L),Math.cos(L)),h0=D*((18.697374558+24.06570982441908*d)*15+lo)-ra,h=Math.atan2(Math.sin(h0),Math.cos(h0)),a=D*la;return {alt:Math.asin(Math.sin(a)*Math.sin(dc)+Math.cos(a)*Math.cos(dc)*Math.cos(h))/D,max:90-Math.abs(la-dc/D),up:h<0}},
/* 曙光初現到太陽升高一點是清晨；太陽低下來到天全黑是黃昏 */
hour=t=>{const s=sun(t);return s.alt<-6?'night':s.max<4?s.up?'dawn':'dusk':s.up&&s.alt<Math.min(12,.5*s.max)?'dawn':!s.up&&s.alt<Math.min(9,.45*s.max)?'dusk':'noon'},
TODS=['dawn','noon','dusk','night'];
let kept=host?null:LS.get('sky');
const fixed=()=>{const v=host?host.fixed():kept;return TODS.includes(v)?v:''},tod=()=>fixed()||hour(),setTod=v=>{if(host){host.setTod(v);return}kept=v;LS.set('sky',v)};

/* ===== 求助電話：照這台裝置的時區給當地的號碼 ===== */
const SOS={TW:[[['1925','安心專線'],['1995','生命線']],'119|110'],HK:[[['2389 2222','香港撒瑪利亞防止自殺會'],['2896 0000','The Samaritans']],'999'],MO:[[['2852 5222','澳門明愛生命熱線']],'999'],CN:[[['12356','全国统一心理援助热线']],'120|110'],SG:[[['1767','Samaritans of Singapore'],['1771','national mindline']],'995|999'],MY:[[['03-7627 2929','Befrienders Kuala Lumpur'],['15999','Talian Kasih']],'999'],
JP:[[['0120-279-338','よりそいホットライン'],['0120-061-338','#いのちSOS']],'119|110'],KR:[[['109','자살예방 상담전화'],['1577-0199','정신건강 위기상담전화']],'119|112'],US:[[['988','Suicide & Crisis Lifeline']],'911'],CA:[[['988','Suicide Crisis Helpline']],'911'],GB:[[['116 123','Samaritans']],'999'],IE:[[['116 123','Samaritans']],'112|999'],AU:[[['13 11 14','Lifeline']],'000'],NZ:[[['1737','Need to talk?']],'111'],ZA:[[['0800 567 567','Suicide Crisis Line']],'10177|10111'],IN:[[['14416','Tele MANAS']],'112'],PH:[[['0917 899 8727','NCMH Crisis Hotline, Globe/TM'],['0919 057 1553','NCMH Crisis Hotline, Smart/TNT'],['1553','NCMH Crisis Hotline, landline']],'911'],VN:[[['096 306 1414','Đường dây nóng Ngày mai, 13:00–20:30, thứ Tư đến Chủ nhật']],'115|113'],TH:[[['1323','สายด่วนสุขภาพจิต']],'1669|191'],
ES:[[['024','Línea 024']],'112'],MX:[[['800 911 2000','Línea de la Vida']],'911'],AR:[[['0800 999 0091','Línea Nacional de Salud Mental'],['135','Centro de Asistencia al Suicida, desde Buenos Aires']],'911'],CO:[[['106','Línea 106']],'123'],CL:[[['*4141','Línea Prevención del Suicidio']],'131|133'],UY:[[['0800 0767','Línea de prevención del suicidio']],'911'],BR:[[['188','CVV']],'192|190'],PT:[[['1411','Linha Nacional de Prevenção do Suicídio']],'112'],FR:[[['3114','Numéro national de prévention du suicide']],'112|15'],BE:[[['0800 32 123','Centre de Prévention du Suicide'],['1813','Zelfmoordlijn']],'112'],CH:[[['143','Die Dargebotene Hand, La Main Tendue, Telefono Amico']],'144'],LU:[[['45 45 45','SOS Détresse']],'112'],DE:[[['0800 111 0 111','TelefonSeelsorge'],['116 123','TelefonSeelsorge']],'112'],AT:[[['142','Telefonseelsorge']],'112'],IT:[[['02 2327 2327','Telefono Amico Italia, 9:00–24:00']],'112'],RU:[[['+7 495 989-50-50','МЧС России']],'112'],NL:[[['113','113 Zelfmoordpreventie']],'112'],UA:[[['7333','Lifeline Ukraine']],'112']},
land=()=>{try{return new Intl.DisplayNames([lang],{type:'region',style:'short'}).of(cc)}catch{return cc}},FH='findahelpline.com',
/* 句子裡的網址變成可以點的連結 */
link=(e,t)=>{e.textContent='';t.split(FH).forEach((q,i)=>{if(i){const a=document.createElement('a');a.href='https://'+FH;a.target='_blank';a.rel='noopener';a.textContent=FH;e.append(a)}e.append(q)});return e},
sos=()=>{const q=SOS[cc],s=tr('、');for(const e of document.querySelectorAll('[data-sos]'))link(e,q?tf('如果你正處在危險中，或有傷害自己的念頭，請不要只留言。可以撥 {0}；緊急狀況請撥 {1}。',q[0].map(([n,t])=>tf('{0}（{1}）',n,t)).join(s),q[1].split('|').join(s)):tr('如果你正處在危險中，或有傷害自己的念頭，請不要只留言。請打當地的緊急電話，或到 findahelpline.com 找你所在地的專線。'));
  const L=document.getElementById('sosl'),N=document.getElementById('sosn');if(L){const add=(a,b)=>{const t=document.createElement('dt'),d=document.createElement('dd');t.textContent=a;d.textContent=b;L.append(t,d)};if(q){for(const [n,t] of q[0])add(n,t);add(q[1].split('|').join(s),tr('緊急狀況'))}link(N,q?tf('以上是{0}的電話。如果你在別的地方，到 findahelpline.com 可以找到當地的專線。',land()):tr('請打當地的緊急電話，或到 findahelpline.com 找你所在地的專線。'))}},
/* 每一種語言用的聖經譯本與授權 */
PD='公有領域',VER=[['zh-Hant','《和合本》，1919',PD],['zh-Hans','《和合本》，1919',PD],['en','Berean Standard Bible',PD],['ja','文語訳聖書（明治元訳 1887、大正改訳 1917）',PD],['ko','성경전서 개역한글판, 1961, 대한성서공회','著作財產權已屆滿'],['es','Reina-Valera 1909',PD],['pt','Bíblia Livre, Diego Santos, Mario Sérgio, Marco Teles','CC BY 3.0 BR'],['fr','Louis Segond 1910',PD],['de','Lutherbibel 1912',PD],['it','La Sacra Bibbia Riveduta, 1927',PD],['ru','Синодальный перевод',PD],['vi','Kinh Thánh, bản 1934',PD],['th','Thai King James Version, © 2003 Philip Pope','CC BY-NC-ND 4.0'],['fil','Ang Dating Biblia, 1905',PD]],
credit=u=>{if(!u)return;for(const [l,t,c] of VER){const e=document.createElement('li'),b=document.createElement('b');b.textContent=LANGS.find(q=>q[0]==l)[1];b.lang=l;const v=document.createElement('span');v.lang=l;v.textContent=t;e.append(b,'　',v,'　'+tr(c));u.append(e)}},
/* 紙條上不該出現的電話：有國碼的、零開頭的，或是一長串號碼 */
phone=n=>(n.match(/\+?\d[\d\s().-]{6,}\d/g)||[]).some(m=>{const d=m.replace(/\D/g,'').length;return m[0]=='+'?d>=8&&d<=15:/^(19|20)\d\d[.\-\s]\d/.test(m)?false:m[0]=='0'?d>=9&&d<=12:d>=10&&d<=12});

/* ===== 刻字：同樣大小的框，放不下就換行，再放不下就縮小 ===== */
const fontOK=(s,px='900 60px')=>Promise.race([document.fonts?.load?.(px+' '+f.serif.split(',')[0],s)||Promise.resolve(),new Promise(k=>setTimeout(k,5000))]).catch(()=>{}),
seg=(()=>{let S=null;try{S=/^(th|ja|zh)/.test(lang)?new Intl.Segmenter(lang,{granularity:'word'}):null}catch{}return s=>S?[...S.segment(s)].reduce((a,q)=>{a.length&&/^[\s\p{P}]+$/u.test(q.segment)?a[a.length-1]+=q.segment:a.push(q.segment);return a},[]):s.match(/\S+\s*/g)||[s]})(),
wrapT=(c,A,W)=>{const L=[];let l='';for(const w of A){if(l&&c.measureText((l+w).trimEnd()).width>W){L.push(l.trimEnd());l=w}else l+=w}L.push(l.trimEnd());return L},
/* 泰文、越南文的聲調疊在字上面：多留一點高度，照字真正的上下緣置中 */TALL_={th:['ป๊ฎู',.42],vi:['Ấộ',.2]}[lang],
fitT=(c,s,x,y,W,H,px,o={})=>{const A=seg(s),lh=o.lh||1.2,F=o.f||f.serif,wt=o.w||900,mx=o.n||9,X=TALL_?TALL_[1]:0;c.textBaseline='middle';c.textAlign=o.a||'center';for(let p=px;;p*=.96){c.font=wt+' '+p+'px '+F;let L=null;for(let n=1;n<=mx&&n*p*lh+X*p<=H+p*(lh-1);n++){const q=wrapT(c,A,W);if(q.length>n)continue;if(n>1){let a=W*.4,b=W;for(let i=0;i<9;i++){const m=(a+b)/2;wrapT(c,A,m).length<=n&&A.every(w=>c.measureText(w.trimEnd()).width<=m)?b=m:a=m}L=wrapT(c,A,b)}else L=q;if(L.some(q=>c.measureText(q).width>W))L=null;break}if(L||p<9){L=L||[s];let dy=0;if(X){const m=c.measureText(TALL_[0]);dy=(m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)/2}L.forEach((q,i)=>{const Y=y+dy+(i-(L.length-1)/2)*p*lh;if(o.hi){c.fillStyle=o.hi;c.fillText(q,x+p*.028,Y+p*.04)}if(o.ink)c.fillStyle=o.ink;c.fillText(q,x,Y)});return p}}},
/* 十二扇窗與玫瑰窗下面牌子上的字；中文畫在圖裡，其他語言寫在空白的牌子上 */
WC=['起初神創造天地','園子當中又有生命樹','我把虹放在雲彩中','向天觀看數算眾星','我是耶和華你的神','耶和華是我的牧者','為你們生了救主','你們給他們吃吧','我是好牧人','神愛世人','他已經復活了','都被聖靈充滿','凡勞苦擔重擔的人可以到我這裏來'],
plate=async(c,k,x,y,w,h,px)=>{const t=plain(look(WC[k])).replace(/[.。]$/,'');await fontOK(t);c.globalAlpha=.93;c.fillStyle='#1b120a';fitT(c,t,x,y,w,h,px,{n:2,lh:1.08})};

window.I18N={lang,picked,TODS,han,src,f,LANGS,menu,set,hold,tr,tf,look,put,rich,plain,R,at,refOf,find,dom,day,miss,cc,tz,sun,hour,tod,fixed,setTod,sos,credit,phone,land,fontOK,fitT,plate,get ver(){return VER.find(q=>q[0]==lang)},get books(){return src?ZHB:pack().bn||ZHB},get bible(){return src?'a/bible.json':'a/b_'+lang+'.json'}};
})();
