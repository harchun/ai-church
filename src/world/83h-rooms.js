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
/* 殿裡分成幾個地方 */const chNm=()=>{const x=pos.x,z=pos.z;if(Math.abs(z-CHR.z)<6.9){if(x>26.3)return '聖體小堂';if(x<-27.2)return '修和室'}return z<-253.3&&z>-273&&Math.abs(x)<11.6?'祭台區':'大教堂裡'};
