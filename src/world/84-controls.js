/* 操作 */
const typing=()=>/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName||'');
addEventListener('keydown',e=>{if(e.key=='Escape'&&open){hide();e.stopImmediatePropagation();return}if(open||UI.hub||UI.cine||typing()||e.ctrlKey||e.metaKey||e.altKey)return;const k=e.code;if((UI.ph?/^(Arrow|Key[WASDQE])/:/^(Arrow|Key[WASDC])/).test(k)){keys[k]=1;e.preventDefault();intro(false)}if(e.key=='Shift')keys.run=1;if(!e.repeat){if(k=='KeyV'&&!UI.ph)setView(!fp);if(k=='KeyN')$('nightBtn').click();if(e.shiftKey&&/^Key[OLU]$/.test(k))UI.prof?.(k);if(k=='KeyP'&&e.shiftKey){if(GQ.on){toast('顯示卡 ms　'+Object.entries(GQ.r).map(([k,v])=>k+' '+v.toFixed(1)).join('　')+'　@'+hdr.width+'　CPU '+(UI.cj||0).toFixed(1)+'　'+(UI.ql||[]).slice(-4).join('　'));return}GQ.on=1;const R=performance.getEntriesByType('resource').filter(q=>q.name.includes('/a/')&&q.startTime<(UI.t1||1e9)),md=a=>{a=a.slice().sort((x,y)=>x-y);return a.length?Math.round(a[a.length>>1]):0};toast(String((()=>{try{const g=rd.getContext(),e=g.getExtension('WEBGL_debug_renderer_info');return e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):''}catch{return ''}})()).replace(/ANGLE|Direct3D11.*|[()]/g,'').slice(0,60)+' 檔 '+R.length+' '+(R[0]||{}).nextHopProtocol+' 首位元組 '+md(R.map(q=>q.responseStart-q.requestStart))+'ms 排隊 '+md(R.map(q=>q.requestStart-q.startTime))+'ms 全長 '+md(R.map(q=>q.duration))+'ms 起 '+Math.round(Math.min(...R.map(q=>q.startTime)))+' 訖 '+Math.round(Math.max(...R.map(q=>q.responseEnd)))+' 大小 '+(R.reduce((s,q)=>s+(q.transferSize||q.encodedBodySize||0),0)/1e6).toFixed(1)+'MB 佈景 '+Math.round(UI.t0||0)+'→'+Math.round(LD.tw||0)+' 就緒 '+Math.round(LD.t0||0)+'｜'+(UI.ql||[]).join('　'))}else if(k=='KeyP')toast('fps '+Math.round(1000/slowT)+'  '+hdr.width+'×'+hdr.height+'，載入 '+Math.round((UI.t1||0)/1000)+' 秒'+(LD.t3?'（佈置 '+Math.round(LD.t1/1000)+'、光影 '+Math.round((LD.t2-LD.t1)/1000)+'、暖身 '+Math.round((LD.t3-LD.t2)/1000)+'）':''))}if(k=='KeyE'&&!UI.ph&&!$('act').hidden){e.preventDefault();$('act').click()}});
addEventListener('keyup',e=>{delete keys[e.code];if(e.key=='Shift')delete keys.run});addEventListener('blur',()=>keys={});
const look=v=>fp?Math.max(-1.35,Math.min(1.2,v)):Math.max(-.75,Math.min(.9,v));
cv.addEventListener('click',()=>{if(document.pointerLockElement!=cv&&$('intro').hidden&&!UI.cine&&!UI.ph&&!UI.hub)lock()});
/* 滑鼠看四周。
   一般的滑鼠鎖定，瀏覽器每隔一段就要把看不見的游標從視窗邊緣拉回中央，這時常漏出一次半個視窗那麼大的位移，下一格再跳回來，畫面就猛抖一下。
   所以先要求「直接讀滑鼠」，不經過游標；做不到的瀏覽器才用一般方式，並把這種一來一回的大跳扣掉 */
const MLK={t:0,m:0,p:null,raw:0,no:0,z:0,zt:0,n:0,sx:0,sy:0,L:[],k:[]},
turn=(x,y,k)=>{k*=.0022*SET.sens;yaw-=x*k;pitch=look(pitch+y*k*(SET.inv?-1:1))};
lock=()=>{if(!fp||!matchMedia('(pointer:fine)').matches)return;const go=o=>{let p;MLK.raw=0;try{p=o?cv.requestPointerLock(o):cv.requestPointerLock()}catch{return}
if(p&&p.then)p.then(()=>{MLK.raw=o&&/Chrome\//.test(navigator.userAgent)?1:0},e=>{MLK.e=e&&e.name;if(o){if(MLK.e=='NotSupportedError')MLK.no=1;go()}})};go(MLK.no?null:{unadjustedMovement:true})};
document.addEventListener('mousemove',e=>{idle=0;if(document.pointerLockElement!=cv)return;const n=performance.now();let x=e.movementX,y=e.movementY,a=Math.hypot(x,y);
/* 除錯用（Shift+L）：鎖定後頭幾次與最近幾次的位移 */{const s=Math.round(n-(UI.lkt||n))+':'+x+','+y;MLK.n++;MLK.sx+=x;MLK.sy+=y;if(MLK.k.length<10&&a)MLK.k.push(s);if(a>25){MLK.L.push(s);if(MLK.L.length>12)MLK.L.shift()}}
if(!UI.lkt||n-UI.lkt<180||++UI.lkn<4)return;
if(MLK.raw){/* 遠端桌面、虛擬機的滑鼠沒有位移可讀，游標一到邊就不動了：換回一般方式 */if(!a){if(!MLK.z++)MLK.zt=n;if(MLK.z>120&&n-MLK.zt<4000){MLK.z=0;MLK.no=1;lock()}else if(MLK.z>120)MLK.z=0;return}MLK.z=0;turn(x,y,Math.min(1,900/a)/Math.max(1,devicePixelRatio||1));return}
if(!a)return;if(n-MLK.t>90)MLK.m=0;MLK.t=n;const P=MLK.p;
if(P){const A=Math.hypot(P.x,P.y),X=P.x+x,Y=P.y+y,s=Math.hypot(X,Y);
if(n-P.t>140)MLK.p=null;/* 等不到下一次，當作沒發生 */
else if(s<A*.35){MLK.p=null;x=X;y=Y;a=s}/* 一來一回，互相抵銷 */
else if(a<A*.3){if(++P.n>2)MLK.p=null}/* 只跳一次：先照走小的，等它跳回來 */
else{MLK.p=null;if(P.x*x+P.y*y>0){x=X;y=Y;a=s}else return}/* 連著同方向：真的在甩 */}
else if(a>Math.max(90,MLK.m*3+40)){MLK.p={x,y,t:n,n:0};return}
MLK.m+=(a-MLK.m)*.35;if(a)turn(x,y,Math.min(1,320/a))});
const setView=v=>{fp=v;pitch=v?0:.12;snap=true;$('viewBtn').textContent=v?'第三人稱':'第一人稱';document.body.classList.toggle('fp',v);if(!v)unlock()};$('viewBtn').onclick=()=>setView(!fp);document.body.classList.add('fp');
$('sndBtn').onclick=()=>hush(!S.on);$('fullBtn').onclick=()=>{try{(document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen())?.catch(()=>toast('這裡無法全螢幕，請在獨立分頁開啟。'))}catch{toast('這裡無法全螢幕，請在獨立分頁開啟。')}};
let drag=null;cv.addEventListener('pointerdown',e=>{if(document.pointerLockElement==cv)return;drag=[e.clientX,e.clientY,e.pointerId];cv.setPointerCapture(e.pointerId)});cv.addEventListener('pointermove',e=>{if(!drag||drag[2]!=e.pointerId)return;{const q=UI.ph?.45*cam.fov/60:1;yaw-=(e.clientX-drag[0])*.005*q;pitch=look(pitch+(e.clientY-drag[1])*.004*q)}drag[0]=e.clientX;drag[1]=e.clientY});
for(const t of ['pointerup','pointercancel'])cv.addEventListener(t,()=>drag=null);
let jx=0,jy=0;const st=$('stick'),kn=st.firstElementChild,jm=e=>{const b=st.getBoundingClientRect();let x=(e.clientX-b.left-58)/42,y=(e.clientY-b.top-58)/42;const l=Math.hypot(x,y);if(l>1){x/=l;y/=l}jx=x;jy=y;kn.style.transform=`translate(${x*36}px,${y*36}px)`};
st.addEventListener('pointerdown',e=>{st.setPointerCapture(e.pointerId);jm(e)});st.addEventListener('pointermove',e=>{if(st.hasPointerCapture(e.pointerId))jm(e)});for(const t of ['pointerup','pointercancel'])st.addEventListener(t,()=>{jx=jy=0;kn.style.transform=''});

