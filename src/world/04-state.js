/* ---------- 介面狀態、設定、載入畫面 ---------- */
const SV=(k,v)=>{try{if(v===undefined)return localStorage.getItem('church-'+k);localStorage.setItem('church-'+k,v)}catch{}return null},UI={hub:0,ph:0,ex:1,cine:0,ul:0},SET=Object.assign({q:'auto',res:0,fov:70,sens:1,inv:0,sway:0,vol:.9,mus:.75,sfx:.9,auto:0},(()=>{try{return JSON.parse(SV('set')||'{}')}catch{return {}}})());
let LDw=()=>{},relTick=()=>{},REL_={},STA_={},PEW_={},hubShow=()=>{},hubHide=()=>{},startWalk=()=>{},musicQ=()=>{};
const unlock=()=>{if(document.pointerLockElement){UI.ul=1;document.exitPointerLock()}};
const LVS=[['起初神創造天地。','創世記 1:1'],['光照在黑暗裏，黑暗卻不接受光。','約翰福音 1:5'],['你們要休息，要知道我是神！','詩篇 46:10'],['看哪，我要作一件新事；如今要發現，你們豈不知道嗎？','以賽亞書 43:19'],['我要向山舉目；我的幫助從何而來？','詩篇 121:1']];
let lvn=-1;const nextLV=()=>{const b=$('ldv');b.classList.add('sw');setTimeout(()=>{lvn=(lvn+1)%LVS.length;_V(b.children[0],LVS[lvn][0]);b.children[1].textContent=_T(LVS[lvn][1]);b.classList.remove('sw')},lvn<0?0:700)};nextLV();setInterval(()=>{if(!$('intro').hidden)nextLV()},8500);
const prog=(s,p)=>{const r=[[0,46],[46,84],[84,100]][s],q=r[0]+(r[1]-r[0])*Math.max(0,Math.min(100,p))/100;$('bar').firstElementChild.style.width=q+'%';$('ldt').textContent=['正在佈置島嶼','正在準備光影','正在點亮光線'][s]+'　'+Math.round(q)+'%'},
loaded=()=>{if(!$('enter').disabled)return;$('enter').disabled=false;$('prog').hidden=true;$('menu').classList.remove('wait');$('art').classList.add('off');$('enter').focus({preventScroll:true});setTimeout(()=>preA(),300)};

