/* ---------- 代禱資料 ---------- */
let db=null,uid=null,prayers=[],replies=[],amens=[],posts=[],mine=new Map();
const cards=new Map(), when=I18N.day;
const say=(e)=>toast(e&&e.code=='quota_exceeded'?'空間已滿，請通知管理者。':e&&e.code=='invalid_argument'?'你目前只有瀏覽權限，無法留言。請管理者把你設為可參與。':'沒有送出，請稍後再試一次。');
const guard=async(b,f)=>{if(!db){toast('留言需要登入 Claude 並連上線後才能使用。');return false}b.disabled=true;try{await f();return true}catch(e){say(e);return false}finally{b.disabled=false}};
/* 沒有人管理，所以送出前自動擋下個資與連結 */
const safe=t=>{const n=t.normalize('NFKC'),bad=/https?:|www\.|line\.me/i.test(n)?'連結':/[\w.+-]+@[\w-]+\.\w/.test(n)?'電子郵件':I18N.phone(n)?'電話號碼':/(^|[^A-Za-z0-9])[A-Za-z][1289]\d{8}(?!\d)/.test(n)?'身分證字號':'';if(bad)toast(_F('內容裡好像有{0}，請拿掉後再送出。',bad));return !bad};
const own=id=>uid?db.collection('data/users/'+uid).doc(id):null;
const note=async(id,v)=>{const o={...(mine.get(id)||{}),...v};if(uid)await own(id).set(o);mine.set(id,o)};
const twice=(b,label,f)=>{let t;b.textContent=label;b.onclick=()=>{if(b.dataset.s){clearTimeout(t);delete b.dataset.s;b.textContent=label;f()}else{b.dataset.s=1;b.textContent='再按一次確定刪除';t=setTimeout(()=>{delete b.dataset.s;b.textContent=label},4000)}}};

const makeCard=p=>{
  const c=el('div','card'),m=el('div','meta'),t=el('p','txt'),r=el('div','row'),am=el('button'),done=el('button'),del=el('button'),rep=el('div','rep'),f=el('div','send'),i=el('input'),s=el('button','','送出');
  i.maxLength=300;i.placeholder='留一句鼓勵';i.setAttribute('aria-label','回應這則代禱');f.append(i,s);r.append(am,done,del);c.append(m,t,r,rep,f);
  am.onclick=()=>guard(am,async()=>{const a=mine.get(p.id)?.amen;if(a){await db.doc('amens/'+a).delete();await note(p.id,{amen:null})}else{const d=db.collection('amens').doc();await d.set({pid:p.id});await note(p.id,{amen:d.id})}draw()});
  done.onclick=()=>guard(done,()=>db.doc('prayers/'+p.id).update({done:!prayers.find(x=>x.id==p.id)?.done}));
  twice(del,'刪除',()=>guard(del,async()=>{for(const x of replies.filter(x=>x.pid==p.id))await db.doc('replies/'+x.id).delete();for(const x of amens.filter(x=>x.pid==p.id))await db.doc('amens/'+x.id).delete();await db.doc('prayers/'+p.id).delete()}));
  s.onclick=async()=>{const x=i.value.trim();if(x&&safe(x)&&await guard(s,async()=>{const d=db.collection('replies').doc();await d.set({pid:p.id,text:x,at:Date.now()});await note(d.id,{own:true})}))i.value=''};
  i.onkeydown=e=>{if(e.key=='Enter'&&!e.isComposing){e.preventDefault();s.click()}};
  return {c,m,t,am,done,del,rep,i};
};
const draw=()=>{
  const list=$('plist'),f=$('pfilter').value;
  const vis=prayers.filter(p=>!f||(f=='done'?p.done:f=='open'?!p.done:mine.get(p.id)?.own));
  if(lit)vis.sort((a,b)=>(b.id==lit)-(a.id==lit));
  const ids=new Set(vis.map(p=>p.id));
  for(const [id,k] of cards)if(!ids.has(id)){k.c.remove();cards.delete(id)}
  vis.forEach((p,n)=>{
    let k=cards.get(p.id);if(!k){k=makeCard(p);cards.set(p.id,k)}
    if(list.children[n]!==k.c&&!k.c.contains(document.activeElement))list.insertBefore(k.c,list.children[n]||null);
    else if(!k.c.isConnected)list.append(k.c);
    k.c.classList.toggle('lit',p.id==lit);
    k.m.replaceChildren(el('b','',p.name||'一位弟兄姊妹'),el('span','',_T(p.cat||'其他')),el('span','',when(p.at)));if(p.done)k.m.append(el('span','ok','已蒙應允'));
    k.t.textContent=p.text||'';
    const my=mine.get(p.id)||{},cnt=amens.filter(a=>a.pid==p.id).length;
    k.am.textContent=(my.amen?'已為你禱告':'我為你禱告')+(cnt?' '+cnt:'');k.am.classList.toggle('on',!!my.amen);k.am.setAttribute('aria-pressed',!!my.amen);
    k.done.hidden=!my.own;k.done.textContent=p.done?'改回等候中':'標為已蒙應允';k.del.hidden=!my.own;
    k.rep.replaceChildren(...replies.filter(r=>r.pid==p.id).sort((a,b)=>a.at-b.at).map(r=>{const d=el('div');d.append(el('p','',r.text||''));const w=el('div','meta');w.append(el('span','',when(r.at)));if(mine.get(r.id)?.own){const b=el('button');twice(b,'刪除回應',()=>guard(b,()=>db.doc('replies/'+r.id).delete()));w.append(b)}d.append(w);return d}));
  });
  $('pcount').textContent=prayers.length?_F('湖邊有 {0} 盞燈',prayers.length):state;
  lanterns();lightCandles(prayers.length+amens.length);
};
let state='正在連線……';
$('pfilter').onchange=draw;
$('pform').onsubmit=async e=>{e.preventDefault();const text=$('ptext').value.trim();if(!text||!safe(text+' '+$('pname').value))return;let id;
  if(await guard($('psend'),async()=>{const d=db.collection('prayers').doc();id=d.id;await d.set({text,name:$('pname').value.trim(),cat:$('pcat').value,at:Date.now(),done:false});await note(id,{own:true})})){$('ptext').value='';$('pfilter').value='';lit=id;draw();toast('湖邊的燈、教堂的蠟燭和城裡的一扇窗，都為你點亮了')}};
const drawPosts=()=>{const L=$('slist');if(!posts.length){L.replaceChildren(el('p','','營火已經生好了，還沒有人開口。第一篇見證會出現在這裡。'));return}
  L.replaceChildren(...posts.map(p=>{const a=el('article');a.append(el('h3','',p.title||''),el('p','ref',when(p.at)));const t=el('p','txt',p.text||'');t.style.whiteSpace='pre-wrap';a.append(t);if(mine.get(p.id)?.own){const b=el('button','plain');b.style.marginTop='10px';twice(b,'刪除',()=>guard(b,()=>db.doc('posts/'+p.id).delete()));a.append(b)}return a}))};
$('sform').onsubmit=async e=>{e.preventDefault();const ti=$('stitle').value.trim(),tx=$('stext').value.trim();if(!ti||!tx||!safe(ti+' '+tx))return;if(await guard($('ssend'),async()=>{const d=db.collection('posts').doc();await d.set({title:ti,text:tx,at:Date.now()});await note(d.id,{own:true});drawPosts()})){$('sform').reset();toast('見證已分享')}};
const rows=s=>s.docs.map(d=>({...d.data(),id:d.id}));

