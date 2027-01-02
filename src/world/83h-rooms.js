/* ======== 坐下、跪下 ======== 慢慢移到位置上，頭還是可以自由轉動；按方向鍵或「起身」就站起來 */
const SIT={q:null,k:0,y:0,t:0,up:0},
/* q：x z 位置、h 眼睛離地多高、at 要看向哪裡 [x,y,z]、out 起身後站哪裡、v 經文 [句子,出處]、f 坐定以後做什麼 */
sitAt=q=>{if(SIT.q||UI.dlg||UI.cine)return;const fy=footY(q.x,q.z,pos.y),dx=q.at[0]-q.x,dz=q.at[2]-q.z;SIT.q={...q,a:pos.x,b:pos.z,w:yaw,p:pitch,W:yaw+Math.atan2(Math.sin(Math.atan2(-dx,-dz)-yaw),Math.cos(Math.atan2(-dx,-dz)-yaw)),P:Math.atan2(fy+q.h-q.at[1],Math.hypot(dx,dz)),y:q.h-1.68};Object.assign(SIT,{k:0,t:0,up:0,on:0});mvx=mvz=spd=0;fx('wood',.16,{r:.7});near()},
sitUp=()=>{const q=SIT.q;if(!q||SIT.up)return;SIT.up=1;q.a=q.out?q.out[0]:q.a;q.b=q.out?q.out[1]:q.b;fx('wood',.12,{r:.8});near()},
sitStep=dt=>{const q=SIT.q;if(!q)return;SIT.t+=dt;SIT.k=Math.max(0,Math.min(1,SIT.k+(SIT.up?-1:1)*dt/1.15));const s=SIT.k*SIT.k*(3-2*SIT.k);pos.x=q.a+(q.x-q.a)*s;pos.z=q.b+(q.z-q.b)*s;mvx=mvz=spd=0;SIT.y=q.y*s;if(!SIT.up&&SIT.k<1){yaw=q.w+(q.W-q.w)*s;pitch=q.p+(q.P-q.p)*s}
if(!SIT.on&&SIT.k==1){SIT.on=1;if(q.v)capt(q.v[0],q.v[1],11000);if(q.f)q.f();else{ting(523,.035,3.2);setTimeout(()=>ting(784,.022,3.4),420)}near()}if(SIT.up&&SIT.k==0){SIT.q=null;SIT.y=0;near()}},
/* 從一排位置裡挑最近的 */nrst=L=>L.reduce((a,q)=>{const d=Math.hypot(q.x-pos.x,q.z-pos.z);return d<a[0]?[d,q]:a},[1e9,null])[1];

/* ======== 大教堂裡的各處 ======== */
{const Y0=.175;
/* 讀經台：翻開的是約翰福音 */SPT.push({x:CHR.amS[0],z:CHR.amS[1],r:1.25,t:()=>'在讀經台讀經',k:'verse',bk:42});
/* 修和室：走進側間跪下。這裡只有安靜，不記下任何東西 */const C=[];for(const z of CHR.cf)for(const s of [-1,1])C.push({x:-34.46+.63,z:z-s*1.17,h:1.53,at:[-34.46+.66,Y0+1.50,z-s*.70],out:[-31.9,z-s*1.10],v:['我們若認自己的罪，神是信實的，是公義的，必要赦免我們的罪，洗淨我們一切的不義。','約翰一書 1:9'],f:()=>{boom(140,2.4,.05,'lowpass',.8)}});
for(const z of CHR.cf)SPT.push({x:-32.2,z,r:1.7,t:()=>'進去跪下',f:()=>sitAt(nrst(C))});
/* 聖體小堂：挑一張空的跪凳 */const K=[];for(const x of [28.05,29.75])for(const u of [-3.05,-1.45,1.45,3.05]){if(x<29&&u==1.45)continue;K.push({x:x-.24,z:CHR.z+u,h:1.16,at:[34,Y0+2.0,CHR.z],out:[x-.85,CHR.z+u],v:['你們要休息，要知道我是神！','詩篇 46:10']})}SPT.push({x:28.9,z:CHR.z,r:3.9,t:()=>pos.x>26.7&&Math.abs(pos.z-CHR.z)<6.6?'跪下來，安靜一會':null,f:()=>sitAt(nrst(K))});
/* 側門：裡外走 */const go=(x,w)=>()=>{fx('wood',.5,{r:.55,rv:1});boom(300,.6,.06,'bandpass',8);fade(()=>{at_(x,CHR.dr,w);near()})};SPT.push({x:-33.6,z:CHR.dr,r:1.9,t:()=>'從側門出去',f:go(-40.6,Math.PI/2)},{x:-39.6,z:CHR.dr,r:2.1,t:()=>'從側門進大教堂',f:go(-33.2,-Math.PI/2)})}
/* 殿裡分成幾個地方 */
const chNm=()=>{const x=pos.x,z=pos.z;if(Math.abs(z-CHR.z)<6.9){if(x>26.3)return '聖體小堂';if(x<-27.2)return '修和室'}return z<-253.3&&z>-273&&Math.abs(x)<11.6?'祭台區':'大教堂裡'};

/* ======== 堂區中心的各處 ======== */
const parNm=()=>{const x=pos.x,z=pos.z,P=PAR;if(x<P.x0||x>P.x1||z<P.z0||z>P.z1)return null;if(pos.y>4){if(z<P.b0&&x<-96)return '神父宿舍';if(x>P.a1)return z<P.b0?'堂區中心':'二樓的客廳';return '二樓的迴廊'}if(z<P.b0)return x<-110?'交誼廳':x<-96?'廚房':'堂區中心';if(z>P.b1)return x<-110?'幼兒班教室':x<-96?'辦公室':'堂區中心';return x<P.a0?'道理班教室':x>P.a1?'堂區中心':'迴廊庭院'};
{const f=PAR.f,Y=PAR.y2,G=5,S=(x,z,r,t,g,o={})=>SPT.push({x,z,r,t:()=>t,f:g,...(o.up?{y:4}:{yt:4}),...o}),one=(x,z,r,t,L,o)=>S(x,z,r,t,()=>sitAt(nrst(L)),o);
/* 交誼廳：爐火旁、長桌邊 */one(-129.4,-288.4,2.6,'坐到爐火旁',[[-128.3,-289.5,-126.9,-289.9],[-128.3,-287.6,-126.9,-287.2],[-130.9,-286.1,-129.5,-286.8]].map(([x,z,a,b])=>({x,z,h:1.28,at:[-133.3,f+.75,-288.55],out:[a,b],v:['看哪，弟兄和睦同居，是何等的善，何等的美！','詩篇 133:1']})));
one(-118.0,-288.6,3.0,'坐下來一起吃飯',[-119.2,-117.9,-116.9].map(x=>({x,z:-289.56,h:1.20,at:[x,f+.78,-290.6],out:[x,-288.4],v:['他們天天同心合意恒切的在殿裏，且在家中擘餅，存着歡喜、誠實的心用飯。','使徒行傳 2:46']})));
/* 廚房 */S(-98.4,-287.3,1.7,'聞一聞鍋裡的湯',()=>{capt('耶穌說：「你們來吃早飯。」','約翰福音 21:12',9000);boom(240,2.2,.06,'bandpass',2);ting(587,.035,2.6)});
/* 教室 */one(-127.2,-274.1,2.5,'坐下來上課',[[-126.5,CTYL.PC.CRW[1]+.66],[-130.9,CTYL.PC.CRW[2]+.66]].map(([x,z])=>({x,z,h:1.20,at:[-128.45,f+2.0,-283],out:[x<-128?-128.9:-128.0,z+.75],v:['起初神創造天地。','創世記 1:1']})));
S(-128.45,-267.0,2.2,'看聖地的地圖',()=>capt('但聖靈降臨在你們身上，你們就必得着能力，並要在耶路撒冷、猶太全地，和撒瑪利亞，直到地極，作我的見證。','使徒行傳 1:8',12500));
{const a=.55+4*.56,x=-128.2+Math.cos(a)*1.95,z=-259.6+Math.sin(a)*1.95;one(-127.2,-258.2,3.0,'坐下來聽故事',[{x,z,h:.92,at:[-128.1,f+1.15,-261.6],out:[x-.2,z+1.0],v:['耶穌說：「讓小孩子到我這裏來，不要禁止他們；因為在天國的，正是這樣的人。」','馬太福音 19:14']}])}
/* 辦公室：登記簿就是名冊 */S(-103.2,-259.5,1.9,'翻開名冊',()=>{fx('page',.5);hubShow('rank')});
/* 庭院 */S(-109.5,-274,2.9,'掬一捧水',()=>{fx('water',.5,{r:.9});capt('人若喝我所賜的水就永遠不渴。我所賜的水要在他裏頭成為泉源，直湧到永生。','約翰福音 4:14',11000)});one(-110.9,-266.6,1.9,'在迴廊坐一會',[[-111.6,-265.5],[-110.2,-265.5]].map(([x,z])=>({x,z:z+.18,h:1.22,at:[-109.5,1.0,-274],out:[x,-266.6],v:['耶和華是我的牧者，我必不至缺乏。他使我躺臥在青草地上，領我在可安歇的水邊。','詩篇 23:1–2']})));
/* 二樓 */one(-88.6,-272.6,2.1,'坐到窗邊',[{x:-87.3,z:-272.4,h:1.28,at:[-38,Y+9,-262],out:[-88.9,-272.7],v:['人對我說：我們往耶和華的殿去，我就歡喜。','詩篇 122:1']}],{up:1});
SPT.push({x:-115.7,z:-285.7,r:1.7,y:4,t:()=>'看看桌上攤開的書',k:'verse',bk:54},{x:-108.4,z:-285.7,r:1.7,y:4,t:()=>'看看桌上攤開的書',k:'verse',bk:18})}
names.parish='堂區中心';spots.parish={x:-109.5,z:-274,at:[-76.5,-274,Math.PI*1.5,.04],d:'交誼廳、廚房、教室、辦公室，二樓是神父宿舍，中間一個迴廊庭院',c:1};
