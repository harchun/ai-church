// 徽章上的字：每種語言畫一張 1400×1400 的遮罩
const {chromium}=require('/home/claude/t/node_modules/playwright');const fs=require('fs');
const L={
'zh-Hans':['900','"Noto Serif SC"',[['走进',1],['教会',1]],.02],
ja:['800','"Shippori Mincho"',[['教会に',1],['入る',1.28]],.06],
ko:['900','"Noto Serif KR"',[['교회로',1],['들어가기',.86]],.08],
en:['900','Cinzel',[['ENTER',1],['THE',.5],['CHURCH',1]],.10],
es:['900','Cinzel',[['ENTRAR',1],['EN LA',.52],['IGLESIA',1]],.10],
pt:['900','Cinzel',[['ENTRAR',1],['NA',.52],['IGREJA',1.04]],.10],
fr:['900','Cinzel',[['ENTRER',1],['DANS',.5],['L’ÉGLISE',.94]],.10],
de:['900','Cinzel',[['TRITT',1],['EIN',1.24]],.10],
it:['900','Cinzel',[['ENTRA',1],['NELLA',.52],['CHIESA',1]],.10],
fil:['900','Cinzel',[['PUMASOK',1],['SA',.56],['SIMBAHAN',.96]],.10],
ru:['900','"Playfair Display SC"',[['ВОЙТИ',1],['В',.58],['ЦЕРКОВЬ',.90]],.10],
vi:['900','"Playfair Display SC"',[['VÀO',1.18],['NHÀ THỜ',.90]],.14],
th:['900','"Noto Serif Thai"',[['เข้าสู่',1.1],['โบสถ์',1.2]],.03]};
const FAM={'Noto Serif SC':900,'Shippori Mincho':800,'Noto Serif KR':900,Cinzel:900,'Playfair Display SC':900,'Noto Serif Thai':900};
(async()=>{const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'}),p=await (await b.newContext()).newPage();
await require('/home/claude/t/fr.js')(p,8097);await p.goto('http://localhost:8097/i18n.js');
await p.setContent('<link rel=stylesheet href="https://fonts.googleapis.com/css2?'+Object.entries(FAM).map(([n,w])=>'family='+n.replace(/ /g,'+')+':wght@'+w).join('&')+'">',{waitUntil:'load'});
for(const l of process.argv.slice(2).length?process.argv.slice(2):Object.keys(L)){const u=await p.evaluate(async([w,f,T,gap])=>{const N=1400,R=N/2-8,all=T.map(t=>t[0]).join('');await document.fonts.load(w+' 100px '+f,all);const c=document.createElement('canvas');c.width=c.height=N;const g=c.getContext('2d');
 const ms=T.map(([t,k])=>{g.font=w+' 400px '+f;const m=g.measureText(t);return{t,k,l:m.actualBoundingBoxLeft/400,r:m.actualBoundingBoxRight/400,a:m.actualBoundingBoxAscent/400,d:m.actualBoundingBoxDescent/400}});
 const lay=s=>{let h=ms.reduce((a,m)=>a+(m.a+m.d)*m.k*s,0)+gap*s*(ms.length-1)*1.6,y=-h/2,ok=true;const o=[];for(const m of ms){const H=(m.a+m.d)*m.k*s,W=(m.l+m.r)*m.k*s;for(const yy of [y,y+H])if(Math.hypot(W/2,yy)>.632*R)ok=false;o.push([m,y+m.a*m.k*s,W]);y+=H+gap*s*1.6}return{ok,o}};
 let s=20;while(lay(s+2).ok)s+=2;const q=lay(s);g.fillStyle='#000';for(const [m,y,W] of q.o){g.font=w+' '+m.k*s+'px '+f;g.fillText(m.t,N/2-W/2+m.l*m.k*s,N/2+y)}
 return{s,u:c.toDataURL('image/png')}},L[l]);fs.writeFileSync('/home/claude/cg/ml/'+l+'.png',Buffer.from(u.u.split(',')[1],'base64'));console.log(l,u.s)}
await b.close()})()
