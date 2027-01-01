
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

/* ===== 禱告牆：和島上同一份。代禱、禱告、感謝三種分開 ===== */
/*PRAYER*/
let db=null,uid=null,prayers=[],replies=[],amens=[],mine=new Map(),lit=null,state='正在走到湖邊……',home='正在走到湖邊……';
const cards=new Map(),when=I18N.day;
/* 不是每個打開連結的人都能寫：一開始就說清楚，被退回時也不丟掉他寫的字 */
let ro=false;const read=t=>{ro=true;$('wst').classList.add('ro');$('rop').hidden=false;$('rop').firstElementChild.textContent=t;form();draw()};
const say=e=>{const c=e?.code||'';if(/denied|invalid_argument|granted|forbidden|unauth/.test(c)){$('pmsg').hidden=false;$('pmsg').textContent='沒有掛上去。這個連結目前還沒有開放你寫；你寫的字還在，可以先複製起來。';toast('這個連結目前還沒有開放你寫。')}else toast(c=='quota_exceeded'?'牆上的空間滿了，暫時掛不上去。':'沒有送出，請稍後再試一次。')};
const guard=async(b,f)=>{if(!db){toast('要登入 Claude 才能寫在牆上。');return false}b.disabled=true;try{await f();$('pmsg').hidden=true;return true}catch(e){say(e);return false}finally{b.disabled=false}};
/* 沒有人管理，所以送出前先擋下個資與連結 */
const safe=t=>{const n=t.normalize('NFKC'),bad=/https?:|www\.|line\.me/i.test(n)?'連結':/[\w.+-]+@[\w-]+\.\w/.test(n)?'電子郵件':I18N.phone(n)?'電話號碼':/(^|[^A-Za-z0-9])[A-Za-z][1289]\d{8}(?!\d)/.test(n)?'身分證字號':'';if(bad)toast(tf('內容裡好像有{0}，請拿掉後再送出。',bad));return !bad};
const note=async(id,v)=>{const o={...(mine.get(id)||{}),...v};if(uid)await db.collection('data/users/'+uid).doc(id).set(o);mine.set(id,o)};
const twice=(b,label,f)=>{let t;b.type='button';b.textContent=label;b.onclick=()=>{if(b.dataset.s){clearTimeout(t);delete b.dataset.s;b.textContent=label;f()}else{b.dataset.s=1;b.textContent='再按一次確定刪除';t=setTimeout(()=>{delete b.dataset.s;b.textContent=label},4000)}}};
/* 表單跟著選的那一種換：問句、提示、要不要選類別、要給誰看。不能掛上牆的人，還是可以寫只留給自己的禱告 */
let tab='',lamp=p=>kindOf(p)!='pray';const kind=()=>ro?'pray':$('pkind').value,only=()=>kind()=='pray'&&(ro||Q('[name=pv]:checked').value=='me');
const form=()=>{const k=kind(),me=only();Q('[name=pk][value='+k+']').checked=true;$('pk').hidden=ro;const [h,q,w]=KT[k];$('pkh').textContent=h;$('pq').textContent=q;$('ptext').placeholder=w;$('ptext').maxLength=me?3000:600;$('pv').hidden=ro||k!='pray';$('pwho').hidden=me;$('pcl').hidden=k!='ask';$('pnt').hidden=me;$('pnm').hidden=!me;$('psend').textContent=me?'獻上這個禱告':'掛到牆上'};
const pick=k=>{$('pkind').value=k;form()};for(const r of QA('[name=pk]'))r.onchange=()=>pick(r.value);for(const r of QA('[name=pv]'))r.onchange=form;
const show1=f=>{tab=f;draw()};for(const b of QA('#pfl button')){const n=el('span','',b.textContent);b.replaceChildren(n,el('small',''));b.onclick=()=>show1(b.dataset.f)}$('pst').onchange=()=>draw();
const card=p=>{
  if(p.me){const c=el('article','slip pv pray'),m=el('p','me'),r=el('div','rw'),del=el('button');m.append(el('span','kd',KN.pray),el('span','pvt','只有你看得到'),el('span','',when(p.at)));twice(del,'刪除',()=>{DIARY.del(p.id);draw()});r.append(del);c.append(el('p','tx',p.text),m,r);return {c,me:1}}
  const c=el('article','slip'),t=el('p','tx'),m=el('p','me'),r=el('div','rw'),am=el('button'),done=el('button'),del=el('button'),rp=el('div','rp'),f=el('div','sd'),i=el('input'),s=el('button','','回應');
  let h=0;for(const x of p.id)h=(h*31+x.charCodeAt(0))%997;c.style.setProperty('--a',((h%7)-3)*.32+'deg');
  i.maxLength=300;i.placeholder='留一句鼓勵';i.setAttribute('aria-label','回應這則代禱');i.autocomplete='off';r.append(am,done,del);f.append(i,s);c.append(t,m,r);/* 禱告是對神說的，別人只同心說阿們，不回話 */if(kindOf(p)!='pray')c.append(rp,f);
  am.onclick=()=>guard(am,async()=>{const a=mine.get(p.id)?.amen;if(a){await db.doc('amens/'+a).delete();await note(p.id,{amen:null})}else{const d=db.collection('amens').doc();await d.set({pid:p.id});await note(p.id,{amen:d.id})}draw()});
  done.onclick=()=>guard(done,()=>db.doc('prayers/'+p.id).update({done:!prayers.find(x=>x.id==p.id)?.done}));
  twice(del,'刪除',()=>guard(del,async()=>{for(const x of replies.filter(x=>x.pid==p.id))await db.doc('replies/'+x.id).delete();for(const x of amens.filter(x=>x.pid==p.id))await db.doc('amens/'+x.id).delete();await db.doc('prayers/'+p.id).delete()}));
  s.onclick=async()=>{const x=i.value.trim();if(x&&safe(x)&&await guard(s,async()=>{const d=db.collection('replies').doc();await d.set({pid:p.id,text:x,at:Date.now()});await note(d.id,{own:true})}))i.value=''};
  i.onkeydown=e=>{if(e.key=='Enter'&&!e.isComposing){e.preventDefault();s.click()}};
  return {c,t,m,am,done,del,rp}};
const my1=p=>!!mine.get(p.id)?.own,late=(a,b)=>b.at-a.at;
const draw=()=>{const L=$('ls'),st=$('pst').value,me=DIARY.all(),of=f=>f=='mine'?[...me,...prayers.filter(my1)].sort(late):f=='pray'?[...me,...prayers.filter(p=>kindOf(p)=='pray')].sort(late):f?prayers.filter(p=>kindOf(p)==f):prayers,vis=(tab=='ask'&&st?of(tab).filter(p=>!p.done==(st=='open')):of(tab)).slice();if(lit)vis.sort((a,b)=>(b.id==lit)-(a.id==lit));
  for(const b of QA('#pfl button')){b.setAttribute('aria-pressed',b.dataset.f==tab);b.lastChild.textContent=of(b.dataset.f).length||''}$('pst').hidden=tab!='ask';
  const ids=new Set(vis.map(p=>p.id));for(const [id,k] of cards)if(!ids.has(id)){k.c.remove();cards.delete(id)}
  vis.forEach((p,n)=>{let k=cards.get(p.id);if(!k)cards.set(p.id,k=card(p));if(L.children[n]!==k.c&&!k.c.contains(document.activeElement))L.insertBefore(k.c,L.children[n]||null);else if(!k.c.isConnected)L.append(k.c);
    k.c.classList.toggle('lit',p.id==lit);if(k.me)return;const kd=kindOf(p);k.c.classList.add(kd);k.t.textContent=p.text||'';k.m.replaceChildren(el('span','kd',KN[kd]),el('b','',p.name||'一位弟兄姊妹'),...kd=='ask'&&p.cat?[el('span','',tr(p.cat))]:[],el('span','',when(p.at)));if(kd=='ask'&&p.done)k.m.append(el('span','ok','已蒙應允'));
    const my=mine.get(p.id)||{},cnt=amens.filter(a=>a.pid==p.id).length;k.am.textContent=!ro?KB[kd][my.amen?1:0]+(cnt?' '+cnt:''):kd=='ask'?tf('{0} 個人為這件事代禱',cnt):kd=='pray'?tf('{0} 個人同心說阿們',cnt):tf('{0} 個人一起感謝',cnt);k.am.disabled=ro;k.am.hidden=ro&&!cnt;k.am.classList.toggle('y',!!my.amen);k.am.setAttribute('aria-pressed',!!my.amen);k.del.hidden=ro||!my.own;k.done.hidden=k.del.hidden||kd!='ask';k.done.textContent=p.done?'改回等候中':'標為已蒙應允';
    k.rp.replaceChildren(...replies.filter(r=>r.pid==p.id).sort((a,b)=>a.at-b.at).map(r=>{const d=el('div','',r.text||'');d.append(el('time','',when(r.at)));if(mine.get(r.id)?.own){const b=el('button');b.style.marginLeft='8px';twice(b,'刪除',()=>guard(b,()=>db.doc('replies/'+r.id).delete()));d.append(b)}return d}))});
  const nl=prayers.filter(lamp).length;$('pcount').textContent=nl&&tab!='pray'?tf('湖上有 {0} 盞燈',nl):'';$('fl').hidden=!prayers.length&&!me.length;$('cut').hidden=prayers.length>3;$('emp').hidden=!!vis.length;$('hi').hidden=$('cut').hidden&&$('emp').hidden;$('emp').textContent=prayers.length?'這裡還沒有。':state;drawH()};
/* 首頁的五則，和狀態列右邊的燈 */
let hf='';const drawH=()=>{const v=prayers.filter(p=>!hf||kindOf(p)==hf).slice(0,5),n=prayers.length,ls=prayers.filter(lamp),[,,mi,rt]=$('lamps').children;
  for(const b of QA('#pt button'))b.setAttribute('aria-pressed',b.dataset.f==hf);
  $('ph').replaceChildren(...v.length?v.map(p=>{const l=el('li'),a=el('a'),i=el('span','co lp');i.append(ic('pray'));a.href='#wall';a.onclick=()=>{lit=p.id;show1('')};a.append(i,el('span','x',p.text||''),el('span','c',KN[kindOf(p)]),el('span','c',p.name||'未留名'),el('time','',when(p.at)));l.append(a);return l}):[(()=>{const l=el('li','none'),b=el('a','bt',ro?'到禱告牆':'寫一則代禱');b.href=ro?'#wall':'#pf';if(!ro)b.dataset.pf='';l.append(el('p','',n?'這裡還沒有。':home),b);return l})()]);
  mi.textContent='每一則代禱，水上就有一盞燈';rt.firstChild.textContent=ls.length?tf('{0} 盞燈',ls.length):db?'等第一盞燈':'登入後可以看';rt.lastChild.textContent=ls.length?tf('最近一盞 {0}',when(ls[0].at)):db?'寫一則代禱就點亮':'用 Claude 帳號登入'};
for(const b of QA('#pt button'))b.onclick=()=>{hf=b.dataset.f;drawH()};
/* 島在同一頁的框裡開著：那邊寫了只留給自己的禱告，這邊也跟著出現 */addEventListener('storage',e=>{if(e.key=='church-diary'){DIARY.L=null;draw()}});
const seeIt=()=>$('ls').firstElementChild?.scrollIntoView({block:'center',behavior:calm?'auto':'smooth'});
$('pf').onsubmit=async e=>{e.preventDefault();const text=$('ptext').value.trim(),name=$('pname').value.trim(),k=kind();if(!text)return;
  if(only()){const q=DIARY.add(text);$('ptext').value='';lit=q.id;show1('pray');toast(DIARY.ok?'獻上了。這個禱告只留在你這裡':'這個瀏覽器不讓網頁存東西，關掉這一頁，禱告就不會留著');seeIt();return}
  if(!safe(text+' '+name))return;let id;
  if(await guard($('psend'),async()=>{const d=db.collection('prayers').doc();id=d.id;await d.set({text,name,kind:k,cat:k=='ask'?$('pcat').value:'',at:Date.now(),done:false});await note(id,{own:true})})){$('ptext').value='';lit=id;show1(k);toast(k=='pray'?'掛上去了，島上的大教堂也多了一支蠟燭':'掛上去了，島上的湖也多了一盞燈');seeIt()}};
const rows=s=>s.docs.map(d=>({...d.data(),id:d.id}));
(async()=>{const use=async n=>{try{return await window.claude?.use(n)??null}catch{return null}},slow=setTimeout(()=>{state='還沒連上牆上的代禱，請稍候，或確認已登入 Claude。';draw()},10000);
  const [d,u]=await Promise.all([use('db'),use('user')]);if(!d){clearTimeout(slow);state='';home='登入 Claude 之後，就能在這裡讀到大家寫的代禱。';read('這面牆要登入 Claude 才看得到。登入之後重新整理這一頁，就能讀到大家寫的代禱。');return}
  db=d;try{uid=await u?.id()??null;if(await u?.can?.('data.write')===false)read('你可以讀牆上的代禱，在心裡為他們禱告。這個連結目前還沒有開放你寫。')}catch{}
  if(uid)db.collection('data/users/'+uid).onSnapshot(s=>{mine=new Map(s.docs.map(x=>[x.id,x.data()]));draw()},()=>{});
  db.collection('prayers').orderBy('at','desc').limit(300).onSnapshot(s=>{if(!s.metadata.fromCache){clearTimeout(slow);home=state=ro?'牆上還沒有人寫。':'牆上還沒有人寫。你可以掛上第一張。'}prayers=rows(s);draw()},()=>{clearTimeout(slow);home=state='連線中斷了，請重新整理頁面。';draw()});
  db.collection('replies').onSnapshot(s=>{replies=rows(s);draw()},()=>{});db.collection('amens').onSnapshot(s=>{amens=rows(s);draw()},()=>{})})();


/* 石牆上的經文：中文、日文直排，其他橫排 */
{const c=$('cut'),L=/^zh/.test(I18N.lang)?['你們祈求，就給你們；','尋找，就尋見；','叩門，就給你們開門。'].map(s=>el('span','',tr(s))):I18N.look('你們祈求，就給你們；尋找，就尋見；叩門，就給你們開門。').split(/(?<=。)/).map(s=>I18N.rich(el('span'),s));c.append(...L,el('cite','',tr('馬太福音 7:7')))}

/* ===== 讀經 ===== */
let vi=0;
const showV=i=>{vi=mod(i,V.length);vs($('vt'),V[vi][0]);$('vr').textContent=vi==today?tf('{0}，今日經文',tr(V[vi][1])):tr(V[vi][1])};showV(today);$('vx').onclick=()=>showV(vi+1);
$('vc').onclick=async()=>{try{await navigator.clipboard.writeText(tf('{0}（{1}）',tr(V[vi][0]),tr(V[vi][1])));toast('已複製經文')}catch{toast('無法複製，請直接選取文字')}};
const BN=I18N.books;
let BB=null,bp=null,cb=42,cc=0;try{const q=JSON.parse(localStorage.getItem('church-bible')||'null');if(q&&BN[q[0]]){cb=q[0];cc=q[1]|0}}catch{}
{const g=(t,a,b)=>{const o=el('optgroup');o.label=t;for(let i=a;i<b;i++){const e=el('option','',BN[i]);e.value=i;o.append(e)}return o};$('bbook').append(g('舊約',0,39),g('新約',39,66))}
const BT=$('bt'),loadB=()=>BB?Promise.resolve(true):bp||(bp=(async()=>{BT.textContent='正在翻開聖經……';try{const r=await fetch(I18N.bible);if(!r.ok)throw r.status;const z=Uint8Array.from(atob((await r.json()).z),c=>c.charCodeAt(0)),u=new Uint8Array(await new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());BB=JSON.parse(new TextDecoder().decode(u.subarray(4,4+new DataView(u.buffer).getUint32(0,true)))).b;return true}catch(e){bp=null;BT.textContent='聖經全文沒有載入，請檢查網路後再試一次。';return false}})());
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
{const [,t,c]=I18N.ver;$('bv').textContent=(I18N.han?'':' ')+(I18N.src?'聖經採用 1919 年的《和合本》。':tf('聖經採用 {0}。',t));$('bver').textContent=I18N.src?'《和合本》1919 年版，66 卷全文。括號內是譯者小註。':tf('{0}，66 卷全文。',t)+(/^CC/.test(c)?' '+c:'')}


/* ===== 怎麼走：按真的鍵盤，石頭鍵也會跟著按下去 ===== */
const KD={KeyW:['W','往前走'],KeyA:['A','往左走'],KeyS:['S','往後退'],KeyD:['D','往右走'],Shift:['Shift','跑步，和方向鍵一起按'],KeyE:['E','互動：開門、點燈、拿東西、跟人說話'],KeyC:['C','跪下'],KeyM:['M','打開地圖，選一個地方過去'],KeyJ:['J','旅程：照著聖經的次序走十二站'],KeyN:['N','換時辰：清晨、白晝、黃昏、夜晚'],KeyF:['F','拍照'],Escape:['Esc','放開滑鼠，打開選單']};
const KR=[['Escape'],['KeyQ','KeyW','KeyE','KeyR','KeyT','KeyY','KeyU'],['KeyA','KeyS','KeyD','KeyF','KeyG','KeyH','KeyJ'],['Shift','KeyZ','KeyX','KeyC','KeyV','KeyB','KeyN','KeyM']],kb={};
const tell=k=>{const d=$('kd'),q=KD[k];d.replaceChildren(el('b','',q?q[0]:'滑鼠環顧，W A S D 走'),q?q[1]:'按按看你鍵盤上的鍵，或是點這裡的鍵。')};
for(const r of KR){const d=el('div');for(const k of r){const q=KD[k],b=el('button',(q?'k':'')+(q&&q[0].length>1?' w':''),q?q[0]:k.slice(3));if(q){kb[k]=b;b.onclick=()=>{press(k,1);setTimeout(()=>press(k,0),260)}}else{b.tabIndex=-1;b.disabled=true;b.setAttribute('aria-hidden','true')}d.append(b)}$('kb').append(d)}
const press=(k,v)=>{kb[k]?.classList.toggle('on',!!v);if(v)tell(k)},code=e=>/^Shift/.test(e.code)?'Shift':e.code;let hw=0;tell();
new IntersectionObserver(E=>{hw=E[E.length-1].isIntersecting},{threshold:.25}).observe($('how'));
const typing=()=>/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName);
addEventListener('keydown',e=>{if(hw&&!W.f&&!typing()&&!e.ctrlKey&&!e.metaKey&&!e.altKey&&KD[code(e)])press(code(e),1)});addEventListener('keyup',e=>press(code(e),0));


/* ===== 換新版時，把寫到一半的字和走到一半的世界放回來 ===== */
const FS=['ptext','pname','pcat','pkind'];/* 換語言時頁面會重開：寫到一半的字先存著 */I18N.hold.push(()=>{let g=W.draft;try{g=W.snap?.()||g}catch{}sessionStorage.setItem('church-draft',JSON.stringify({...Object.fromEntries(FS.map(i=>[i,$(i).value])),game:g,...(W.f?{world:AISITE.place||''}:{})}))});
const boot=d=>{try{const q=JSON.parse(sessionStorage.getItem('church-draft')||'null');if(q){sessionStorage.removeItem('church-draft');d={...q,...d}}}catch{}for(const i of FS)if(typeof d?.[i]=='string'&&d[i])$(i).value=d[i];form();W.draft=d?.game||null;const m=/^#world(?:-([a-z]+))?$/.exec(location.hash);if(typeof d?.world=='string')enter(d.world,1);else if(m)enter(m[1]||'')};
draw();shown.add($('top'));if(location.hash&&!/^#world/.test(location.hash))goTo(location.hash,1);scroll();
try{const h=window.claude?.hot;h?.snapshot?.(()=>{let g=W.draft;try{g=W.snap?.()||g}catch{}return {...Object.fromEntries(FS.map(i=>[i,$(i).value])),game:g,...(W.f?{world:AISITE.place}:{})}});h?.ready?h.ready(boot):boot(h?.data)}catch{boot()}
}
