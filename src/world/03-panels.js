/* ---------- 面板 ---------- */
const names={pray:'禱告湖',verse:'聖經圖書館',chapel:'大教堂',fire:'見證營火',garden:'靈修花園',eden:'生命樹',ark:'諾亞方舟',law:'十戒山',sea:'過紅海',tent:'會幕與約櫃',babel:'巴別塔',hang:'巴比倫空中花園',gate:'聖城南門',ave:'生命河大道',mkt:'市集',upper:'擺設整齊的大樓',bell:'鐘樓',wall:'城牆步道',pool:'畢士大池',odeon:'露天講堂',vine:'葡萄園',places:'要去哪裡？'};
let open=null,lastFocus=null;
const show=k=>{if(!open)lastFocus=document.activeElement;open=k;for(const n in names){const q=$('p-'+n);if(q)q.hidden=n!=k}$('ptitle').textContent=k=='pray'?'禱告牆':names[k];$('panel').hidden=false;$('body').scrollTop=0;$('close').focus({preventScroll:true});keys={};if(k=='pray')wall1('',1);if(k=='verse')fx('page',.45);if(k=='verse'&&!BB&&!bp)setTimeout(()=>{if(!BB&&!bp)chap()});intro(false);sound();unlock()};
const hide=()=>{open=null;$('panel').hidden=true;lit=null;(lastFocus&&lastFocus.isConnected&&!lastFocus.hidden?lastFocus:$('world')).focus({preventScroll:true})};
const intro=on=>{$('intro').hidden=!on;document.body.classList.toggle('in',!on)};
$('close').onclick=hide;
document.addEventListener('click',e=>{const b=e.target.closest('[data-open]');if(b)show(b.dataset.open)});
let keys={},lit=null,lock=()=>{};

