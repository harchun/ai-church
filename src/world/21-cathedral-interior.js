/* ======== 教堂室內：磨亮的大理石地板、金箔、地毯 ======== */
const SSRF=`vec4 ssr(vec3 o,vec3 r,float n0){float t=.10+n0*.16,dt=.22,pt=0.;for(int i=0;i<30;i++){vec4 k=uPV*vec4(o+r*t,1.);if(k.w<.1)break;vec2 u=k.xy/k.w*.5+.5;if(u.x<0.||u.x>1.||u.y<0.||u.y>1.)break;float z=texture2D(pT,u).a;
if(k.w>z&&k.w-z<max(.6,dt*2.4)&&cameraPosition.y+(o.y+r.y*t-cameraPosition.y)*(z/k.w)>o.y+.05){float a=pt,b=t;for(int j=0;j<5;j++){float c=(a+b)*.5;vec4 q=uPV*vec4(o+r*c,1.);if(q.w>texture2D(pT,q.xy/q.w*.5+.5).a)b=c;else a=c;}vec4 q=uPV*vec4(o+r*b,1.);vec2 e=q.xy/q.w*.5+.5,f=smoothstep(0.,.12,e)*smoothstep(1.,.90,e);vec2 h1=(.9+t*.05)/vec2(textureSize(pT,0));vec3 c4=(texture2D(pT,e+h1*vec2(.4,1.)).rgb+texture2D(pT,e+h1*vec2(-1.,.4)).rgb+texture2D(pT,e+h1*vec2(-.4,-1.)).rgb+texture2D(pT,e+h1*vec2(1.,-.4)).rgb)*.25;return vec4(c4,f.x*f.y);}
pt=t;t+=dt;dt*=1.2;}return vec4(0.);}
`,mflM=(o={})=>{const m=new T.MeshStandardMaterial({map:o.t||tx(o.n||'mfl',1),roughness:o.r||.22,envMapIntensity:0});m.map.anisotropy=16;m.onBeforeCompile=S=>{Object.assign(S.uniforms,{uSR:WU.uSR,uPV:PV,pT:{value:pvT.texture},uNt});S.vertexShader='varying vec3 vW;\n'+S.vertexShader.replace('#include <begin_vertex>',WP+'\nvUv=vec2('+(o.c?'(vW.x-('+o.c[0].toFixed(2)+'))':'vW.x')+'/'+(o.s||8).toFixed(2)+'+.5,-'+(o.c?'(vW.z-('+o.c[1].toFixed(2)+'))':'vW.z')+'/'+(o.s||8).toFixed(2)+');');
S.fragmentShader='varying vec3 vW;uniform float uSR,uNt;uniform mat4 uPV;uniform sampler2D pT;\n'+SSRF+S.fragmentShader.replace('#include <tonemapping_fragment>',`{vec3 VV=normalize(cameraPosition-vW);vec2 sl=floor((vW.xz+4.)/1.333);vec2 tl=(fract(sin(vec2(dot(sl,vec2(127.1,311.7)),dot(sl,vec2(269.5,183.3))))*43758.5)-.5)*.0075;tl+=(texture2D(map,vUv*7.3).rg-.5)*.006;vec3 wN=normalize(vec3(tl.x,1.,tl.y));float nv=max(dot(wN,VV),0.),F=.045+.955*pow(1.-nv,5.);float n0=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
vec3 rr=reflect(-VV,wN);rr.y=max(rr.y,.01);rr=normalize(rr+vec3(n0-.5,0.,fract(n0*7.31)-.5)*.010);vec4 hh=uSR>.5?ssr(vW+vec3(0.,.03,0.),rr,n0):vec4(0.);vec3 fb=mix(vec3(.150,.125,.095),vec3(.060,.040,.024),uNt);gl_FragColor.rgb=gl_FragColor.rgb*(1.-F*${o.n?'.35':'.6'})+mix(fb,hh.rgb,hh.a)*${o.n?'min(F*.62+.012,.42)':'min(F*1.3+.025,.85)'};}
#include <tonemapping_fragment>`)};m.customProgramCacheKey=()=>'t-mfl'+(o.n||'');return m},
/* 殿裡的金：映出暗的石牆、兩側透亮的彩窗和燭光 */
naveEnv=()=>{const e=document.createElement('canvas');e.width=1024;e.height=512;const c=e.getContext('2d'),G=c.createLinearGradient(0,0,0,512);[[0,'#6e5526'],[.18,'#4a3a22'],[.34,'#3a3026'],[.50,'#4c4236'],[.56,'#2e241c'],[.70,'#5a4636'],[1,'#6a5442']].forEach(q=>G.addColorStop(...q));c.fillStyle=G;c.fillRect(0,0,1024,512);
for(let i=0;i<26;i++){c.fillStyle=i%2?'rgba(255,205,110,.35)':'rgba(20,12,6,.55)';c.fillRect(0,i*5,1024,2.4)}
const W=['#fff0cf','#cfe0ff','#ffd9b0','#e8f4ff','#ffe9b8','#d8ffe8'];for(const [u,a] of [[512,1],[0,.72],[1024,.72]])for(let i=-4;i<=4;i++){const x=u+Math.sin(i*.33)*190,w=30*Math.cos(i*.30);c.globalAlpha=a;c.fillStyle=W[(i+4)%6];c.fillRect(x-w/2,118,w,46);c.fillRect(x-w/2,176,w,78);c.fillStyle='rgba(20,12,8,.7)';c.fillRect(x-1.5,118,3,140);for(let k=0;k<5;k++)c.fillRect(x-w/2,186+k*14,w,2)}c.globalAlpha=1;
const gl=(x,y,r,a,k='255,236,196')=>{const q=c.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,`rgba(${k},${a})`);q.addColorStop(.45,`rgba(${k},${a*.5})`);q.addColorStop(1,`rgba(${k},0)`);c.fillStyle=q;c.fillRect(x-r,y-r,2*r,2*r)};gl(256,196,34,1,'255,226,240');gl(768,232,26,.8);for(let i=0;i<22;i++)gl((i*97+40)%1024,150+(i*53)%60,7,1,'255,220,150');for(let i=0;i<6;i++)gl(256+(i-2.5)*16,262,6,1,'255,200,110');
const et=new T.CanvasTexture(e);et.encoding=T.sRGBEncoding;et.mapping=T.EquirectangularReflectionMapping;const pm=new T.PMREMGenerator(rd),env=pm.fromEquirectangular(et).texture;pm.dispose();return env},
giltI=new T.MeshStandardMaterial({color:new T.Color(1.0,.66,.235),metalness:1,roughness:.27,envMap:naveEnv()});giltI.defines.OWNE=1;giltI.customProgramCacheKey=()=>'gI';gilt.inm=giltI;
/* 地毯：深紅底暗花，兩側金線與藍邊 */
const rugT=(()=>{const t=tex(512,1024,c=>{c.fillStyle='#6d0f1d';c.fillRect(0,0,512,1024);const q=(x,y,r,k,a)=>{c.save();c.translate(x,y);c.rotate(a);c.fillStyle=k;for(let i=0;i<4;i++){c.rotate(Math.PI/2);c.beginPath();c.ellipse(r*.62,0,r*.42,r*.20,0,0,7);c.fill()}c.beginPath();c.arc(0,0,r*.16,0,7);c.fill();c.restore()};
for(let j=0;j<9;j++)for(let i=0;i<4;i++){const x=128+i*85.3,y=j*128;q(x+(j%2?42.6:0),y,46,'#7f1626',0);q(x+(j%2?42.6:0),y,22,'#5a0a16',Math.PI/4)}for(let j=0;j<8;j++)for(let i=0;i<5;i++)q(86+i*85.3+(j%2?0:42.6),j*128+64,13,'#a8742c',Math.PI/4);
for(const s of [0,1]){c.save();if(s){c.translate(512,0);c.scale(-1,1)}c.fillStyle='#b98630';c.fillRect(0,0,14,1024);c.fillStyle='#4d0913';c.fillRect(14,0,8,1024);c.fillStyle='#17224e';c.fillRect(22,0,44,1024);c.fillStyle='#b98630';c.fillRect(66,0,6,1024);c.fillStyle='#4d0913';c.fillRect(72,0,5,1024);for(let j=0;j<16;j++){const y=32+j*64;q(44,y,21,'#c4923a',Math.PI/4);c.fillStyle='#8c1a2a';c.beginPath();c.arc(44,y+32,5,0,7);c.fill()}c.restore()}
for(let i=0;i<9000;i++){c.fillStyle=i%2?'rgba(255,220,190,.05)':'rgba(0,0,0,.09)';c.fillRect((i*97)%512,(i*61)%1024,1.5,5)}},1,14);t.anisotropy=16;return t})();
/* 外牆 */
wall(1,14,62,-14.5,7,-89,marble);wall(1,14,62,14.5,7,-89,marble);wall(30,14,1,0,7,-120.4,marble);
for(const s of [-1,1]){add(box(1,15,62),marble,s*8.6,23.5,-89);add(box(1.5,2,62),marble,s*8.6,15,-89);add(box(6.6,.6,62.6),marble,s*11.9,14.2,-89);}
add(box(18,17,1),marble,0,22.5,-120.4);add(box(18.2,8,1),marble,0,27.4,-57.6);
const rp=new T.Shape();rp.moveTo(-10,0);rp.lineTo(10,0);rp.lineTo(0,5);rp.closePath();for(const [z,l] of [[-88.5,31.5],[-121,13]])add(new T.ExtrudeGeometry(rp,{depth:l,bevelEnabled:false}),lead,0,30.9,z);
/* 拱頂：金框藻井 */
const coffer=(a,b)=>tex(256,256,c=>{c.fillStyle='#d99f35';c.fillRect(0,0,256,256);c.fillStyle='#fff2d2';c.fillRect(14,14,228,228);c.fillStyle='#c98a28';c.fillRect(34,34,188,188);c.fillStyle='#3553b8';c.fillRect(46,46,164,164);c.translate(128,128);c.fillStyle='#ffd65c';for(let i=0;i<8;i++){c.rotate(Math.PI/4);c.beginPath();c.ellipse(38,0,26,11,0,0,7);c.fill()}c.fillStyle='#fff6da';c.beginPath();c.arc(0,0,15,0,7);c.fill()},a,b);
const ar=new T.Shape();ar.moveTo(8.4,0);ar.lineTo(9,0);ar.lineTo(9,9);ar.lineTo(-9,9);ar.lineTo(-9,0);ar.lineTo(-8.4,0);ar.absarc(0,0,8.4,Math.PI,0,true);
for(const z of [-88.4,-108.2])add(new T.ExtrudeGeometry(ar,{depth:.6,bevelEnabled:false,curveSegments:32}),marble,0,22,z);
for(const z of [-58.6,-68,-78,-87.8,-108.6,-119]){const t=add(new T.TorusGeometry(8.3,.28,8,40,Math.PI),gilt,0,22,z,{cast:false})}
/* 大穹頂 */
const DZ=-98,ce=new T.Shape();ce.moveTo(-9,-10);ce.lineTo(9,-10);ce.lineTo(9,10);ce.lineTo(-9,10);ce.closePath();const ho=new T.Path();ho.absarc(0,0,8.2,0,Math.PI*2,true);ce.holes.push(ho);
{const e=new T.Mesh(new T.ExtrudeGeometry(ce,{depth:.6,bevelEnabled:false,curveSegments:40}),marble);e.rotation.x=-Math.PI/2;e.position.set(0,30.8,DZ);e.castShadow=true;sc.add(e)}
add(new T.TorusGeometry(8.2,.35,8,48),gilt,0,30.8,DZ,{rx:Math.PI/2,cast:false});add(new T.TorusGeometry(8.2,.3,8,48),gilt,0,38,DZ,{rx:Math.PI/2,cast:false});
{const i=new T.Mesh(new T.CylinderGeometry(8.2,8.2,7.4,48,1,true),sm('#e8d8b8',{side:T.BackSide,emissive:C('#1c150a')}));i.position.set(0,34.6,DZ);sc.add(i)}
add(box(23,2,23),trav,0,31.8,DZ).visible=false;add(new T.CylinderGeometry(10,10.6,7.6,40,1,true),trav,0,34.6,DZ);add(new T.CylinderGeometry(12,12,1,40,1,true),trav,0,31.2,DZ);add(new T.TorusGeometry(10.6,.5,8,48),trav,0,38.5,DZ,{rx:Math.PI/2});
for(let i=0;i<20;i++){const a=i/20*6.283;column(Math.cos(a)*11,DZ+Math.sin(a)*11,.42,6.6,31.6,false,false)}
{const g=new T.SphereGeometry(8.2,48,24,0,Math.PI*2,0,Math.PI/2),i=new T.Mesh(g,new T.MeshStandardMaterial({side:T.BackSide,roughness:.8,emissive:C('#1a1a30'),map:tex(2048,512,c=>{const G=c.createLinearGradient(0,0,0,512);G.addColorStop(0,'#ffe9a8');G.addColorStop(.22,'#6f8ee8');G.addColorStop(1,'#2440a0');c.fillStyle=G;c.fillRect(0,0,2048,512);let q=5;const R=()=>(q=q*16807%2147483647)/2147483647;c.fillStyle='#ffe28a';for(let k=0;k<420;k++){const x=R()*2048,y=90+R()*420,s=2+R()*4;c.beginPath();for(let j=0;j<8;j++){const a=j*Math.PI/4,r=j%2?s*.4:s*1.5;c.lineTo(x+Math.cos(a)*r,y+Math.sin(a)*r)}c.fill()}c.fillStyle='#e0a537';for(let k=0;k<16;k++)c.fillRect(k*128,0,22,512);c.fillRect(0,480,2048,32)})}));i.scale.y=1.2;i.position.set(0,38.2,DZ);sc.add(i)}
const od=add(new T.SphereGeometry(10,48,24,0,Math.PI*2,0,Math.PI/2),lead,0,38.8,DZ);od.scale.y=1.22;
add(new T.SphereGeometry(.75,16,12),gilt,0,58.9,DZ);
const cross=(x,y,z,s,m)=>{add(box(.28*s,3*s,.28*s),m,x,y,z);add(box(1.8*s,.28*s,.28*s),m,x,y+.5*s,z)};cross(0,61.4,DZ,1.3,gilt);
/* 兩座小穹頂 */
for(const s of [-1,1]){add(new T.CylinderGeometry(3.4,3.6,4.6,20),trav,s*12.2,17.2,-68);const d=add(new T.SphereGeometry(3.6,24,12,0,Math.PI*2,0,Math.PI/2),lead,s*12.2,19.6,-68);d.scale.y=1.15;add(new T.CylinderGeometry(.6,.7,1.4,10),trav,s*12.2,24.2,-68);cross(s*12.2,26.2,-68,.55,gilt);for(let i=0;i<10;i++){const a=i*.628;column(s*12.2+Math.cos(a)*3.7,-68+Math.sin(a)*3.7,.26,4,15,false,false)}}
/* 正立面 */
for(const s of [-1,1])boxes.push([s*10.25-7.75,s*10.25+7.75,-58,-55]);add(box(5.1,14,3),trav,0,17,-56.5);
for(const x of [4,8.2,12.4,16.8])for(const s of [-1,1])column(s*x,-53.9,1,17.2,0,true);
for(let i=0;i<9;i++)if(i!=4)statue(-16.8+i*4.2,24.4,-56,1.15);cross(0,27.6,-55.4,1.2,gilt);
{const e=new T.Mesh(new T.PlaneGeometry(9.6,1.03),new T.MeshStandardMaterial({transparent:true,map:inkT(1024,110,c=>{c.fillStyle='#8a5310';const N=_T('AI教堂');if(!ZH&&L_!='ja'){fitT(c,N,512,58,980,100,96,{n:1});return}c.font='900 92px '+FSer;c.textBaseline='middle';c.textAlign='left';const L=[['A',20],['I',100],[N[2],92],[N[3],0]];let x=512-L.reduce((a,[h,g])=>a+c.measureText(h).width+g,0)/2;for(const [h,g] of L){c.fillText(h,x,58);x+=c.measureText(h).width+g}},_T('AI教堂'))}));e.position.set(0,18.8,-52.56);sc.add(e)}
for(const s of [-1,1]){for(const x of [6.1,14.6]){add(box(2.7,7,.3),bronze,s*x,3.5,-54.97);}}
/* 彩繪玻璃：六種主題 */
const pal=['#c23a4a','#f0b834','#2f62cf','#3f8a52','#7a4fb0','#e08a3a'],glass=[];let gi=0;const gN=k=>I18N.src?'g'+k:'n'+k;
if(!I18N.src)for(let k=0;k<13;k++)INSC['n'+k]=async i=>{const g=document.createElement('canvas');g.width=i.naturalWidth;g.height=i.naturalHeight;const c=g.getContext('2d');c.drawImage(i,0,0);await I18N.plate(c,k,...k==12?[640,1424,1090,74,52]:[384,2198,600,74,50]);return g};
const gt=Array.from({length:12},(_,k)=>tx(gN(k),1));
const pane=(w,h,x,y,z,ry,tt)=>{const s=new T.Shape();s.moveTo(-w/2,0);s.lineTo(w/2,0);s.lineTo(w/2,h-w/2);s.absarc(0,h-w/2,w/2,0,Math.PI);const G=new T.ShapeGeometry(s,16),u=G.attributes.uv,p=G.attributes.position;for(let i=0;i<u.count;i++){const q=h/w/3,vs=tt||q>.88?1:q,v0=vs==1?0:vs>.78?.02:vs>.65?0:.07;u.setXY(i,p.getX(i)/w+.5,v0+p.getY(i)/h*vs)};const m=new T.MeshBasicMaterial({map:tt||gt[gi++%12],side:T.DoubleSide});glass.push(m);const e=new T.Mesh(G,m);e.position.set(x,y,z);e.rotation.y=ry;sc.add(e)};
for(let i=0;i<9;i++)for(const s of [-1,1]){const z=-64.2-i*6.5;gi=(i+(s>0?6:0))%12;pane(3.2,9.6,s*13.94,2.4,z,-s*Math.PI/2);gi=(i+(s>0?6:0))%12;pane(3.2,9.6,s*15.06,2.4,z,s*Math.PI/2);if(z>-88||z<-108){pane(2.6,4.6,s*8.05,16.6,z,-s*Math.PI/2);pane(2.6,4.6,s*9.15,16.6,z,s*Math.PI/2)}}
for(const s of [-1,1]){gi=s+2;pane(4,11,s*8.05,17.5,-94,-s*Math.PI/2);pane(4,11,s*8.05,17.5,-102,-s*Math.PI/2);for(const [x,i] of s<0?[[10.3,4],[14.6,3],[6.1,5]]:[[10.3,8],[14.6,2],[6.1,6]]){gi=i;pane(2.4,6.5,s*x,9.4,-54.96,0)}gi=s<0?6:8;pane(3,9.6,s*11.4,2.4,-119.85,0)}
for(let i=0;i<12;i++){const a=i/12*6.283;pane(1.9,4.6,Math.cos(a)*8.05,32,DZ+Math.sin(a)*8.05,-a-Math.PI/2);pane(1.5,4.6,Math.cos(a+.157)*10.5,32.6,DZ+Math.sin(a+.157)*10.5,-a-.157+Math.PI/2)}
for(const [x,i] of [[-4.6,9],[0,10],[4.6,11]]){gi=i;pane(3,8.4,x,3.4,-119.85,0)}gi=0;pane(5,6,0,11.27,-54.95,0,tx(gN(12),1));
const rose=tx('rose',1);
for(const [z,r] of [[-119.8,0],[-120.98,Math.PI]]){const m=new T.MeshBasicMaterial({map:rose});glass.push(m);const e=new T.Mesh(new T.CircleGeometry(6.4,48),m);e.position.set(0,20.6,z);e.rotation.y=r;sc.add(e)}add(new T.TorusGeometry(6.5,.35,8,56),gilt,0,20.6,-119.7,{cast:false});
/* 內部 */
{const f=new T.Mesh(new T.PlaneGeometry(28,62),1?mflM():new T.MeshStandardMaterial({roughness:.35,map:tex(256,256,c=>{c.fillStyle='#f3e6cf';c.fillRect(0,0,256,256);c.fillStyle='#b9604a';c.beginPath();c.moveTo(128,8);c.lineTo(248,128);c.lineTo(128,248);c.lineTo(8,128);c.fill();c.fillStyle='#fff7e6';c.beginPath();c.arc(128,128,62,0,7);c.fill();c.fillStyle='#3f5fb8';c.beginPath();c.arc(128,128,40,0,7);c.fill();c.fillStyle='#d9a441';for(const [x,y] of [[0,0],[256,0],[0,256],[256,256]]){c.beginPath();c.arc(x,y,40,0,7);c.fill()}},22,50)}));f.rotation.x=-Math.PI/2;f.position.set(0,.07,-89);f.receiveShadow=true;sc.add(f)}

for(const z of [-63,-69,-75,-81,-88,-108,-114])for(const s of [-1,1])column(s*8.6,z,.95,14,0,true);
/* 祭壇與華蓋 */
for(const x of [-3,3])for(const z of [-111.6,-116.4]){rounds.push([x,z,.6])}
cross(0,13.55,-114,.5,gilt);
/* 吊燈與燭光 */
/* 斜射的彩光 */
/* 鍍金窗框、柱環、藻井、環繞中殿的經文 */
for(const s of [-1,1]){
const t=s<0?'聖哉　聖哉　聖哉　主神是昔在今在以後永在的全能者':'神愛世人　甚至將他的獨生子賜給他們　叫一切信他的　不至滅亡　反得永生';const b=new T.Mesh(new T.PlaneGeometry(61.6,1.45),new T.MeshStandardMaterial({roughness:.5,metalness:.2,emissive:C('#1a1204'),map:inkT(4096,96,c=>{c.fillStyle='#1d3a86';c.fillRect(0,0,4096,96);c.fillStyle='#f3c65a';c.fillRect(0,0,4096,5);c.fillRect(0,91,4096,5);c.font='900 70px '+FSer;c.textAlign='center';c.textBaseline='middle';const q=_T(t);if(!ZH){let p=70;while(c.measureText(q).width>3900)c.font='900 '+(p*=.97)+'px '+FSer;if('letterSpacing' in c&&L_!='th')c.letterSpacing=Math.min(p*.9,Math.max(0,(3700-c.measureText(q).width)/q.length))+'px';c.fillText(q,2048,50);c.letterSpacing='0px';return}const a=[...q];a.forEach((h,i)=>c.fillText(h,(i+.5)*4096/a.length,50))},_T(t))}));b.rotation.y=-s*Math.PI/2;b.position.set(s*7.8,15.2,-89);sc.add(b)}
for(let i=0;i<5;i++)for(const s of [-1,1]){const z=-66-i*6;const e=add(new T.PlaneGeometry(1.1,5,4,10),new T.MeshStandardMaterial({side:T.DoubleSide,roughness:.8,map:tex(128,512,c=>{c.fillStyle=i%2?'#7a1524':'#1f3a86';c.fillRect(0,0,128,512);c.strokeStyle='#e8b94a';c.lineWidth=8;c.strokeRect(6,6,116,500);c.fillStyle='#f3cf70';c.fillRect(58,150,12,150);c.fillRect(30,190,68,12);for(let k=0;k<6;k++)c.fillRect(14+k*18,470,10,36)})}),s*7.5,10.4,z,{ry:s*Math.PI/2*0,cast:false})}

const inL=new T.PointLight('#ffd9a0',.9,46,1.3);inL.position.set(0,15,-74);sc.add(inL);const inL2=new T.PointLight('#ffe2b0',1,46,1.3);inL2.position.set(0,20,-104);sc.add(inL2);

/* 放大到真實規模：穹頂約 155 公尺 */
{const TM=new T.Matrix4().makeTranslation(0,0,-14).multiply(new T.Matrix4().makeScale(CK,CK,CK)).multiply(new T.Matrix4().makeTranslation(0,0,14));for(const e of sc.children.slice(ch0))e.applyMatrix4(TM);for(const b of boxes.slice(bx0)){b[0]*=CK;b[1]*=CK;b[2]=kz(b[2]);b[3]=kz(b[3])}for(const q of rounds.slice(rd0)){q[0]*=CK;q[1]=kz(q[1]);q[2]*=CK}inL.distance=inL2.distance=130}
/* 以下都是真人尺寸 */
const tvs=detail(sm('#d5c4a1',{roughness:.82}),'trv');/* ---- 古典建築構件：線腳、柱式、欄杆、藻井，全部是真的立體 ---- */
const V3=(x,y,z)=>new T.Vector3(x,y,z),TAU=Math.PI*2;
const rawG=(p,n)=>{const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.Float32BufferAttribute(n,3));return g};
const put0=(g,m,o={})=>add(g,m,0,0,0,o);
