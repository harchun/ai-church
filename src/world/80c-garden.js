/* ======== 屋後的園子：九十六格地，翻土、播種、澆水，照真正的時間長大 ======== */
const HRS=3600e3,WETT=28*HRS,
/* 作物：k 模型、h 幾小時、y 一格收幾份、p 一份賣多少、s 一包種子（一格）多少、H 長成後多高 */
CRP=[{k:'lek',n:'韭菜',h:4,y:1,p:6,s:10,H:.5,re:1},{k:'cuk',n:'黃瓜',h:24,y:3,p:8,s:10,H:1.3},{k:'len',n:'紅豆',h:48,y:3,p:12,s:12,H:.42},{k:'bar',n:'大麥',h:72,y:2,p:24,s:14,H:.9},{k:'whe',n:'小麥',h:96,y:2,p:32,s:18,H:.95},{k:'mel',n:'西瓜',h:120,y:2,p:55,s:36,H:.32}],
/* 第 i 格在哪裡（世界座標）。四塊地各 6×4，中間留一公尺走道 */
gdP=i=>{const z=Math.floor(i/24),r=Math.floor(i%24/6),c=i%6;return [HOM.x+(z&1?-1.5:-8.5)+c+.5,HOM.z+(z<2?-11.5:-16.5)-r-.5]},
gdAt=(x,z)=>{x-=HOM.x;z-=HOM.z;const a=x>-8.5&&x<-2.5?0:x>-1.5&&x<4.5?1:-1,b=z<-11.5&&z>-15.5?0:z<-16.5&&z>-20.5?2:-1;if(a<0||b<0)return -1;return (a+b)*24+Math.floor(-z-(b?16.5:11.5))*6+Math.floor(x-(a?-1.5:-8.5))},
gdR=(i,k)=>{const s=Math.sin(i*127.1+k*311.7+7.3)*43758.5453;return s-Math.floor(s)},
/* 一開始荒著的樣子：0 雜草 1 蕁麻 2 石頭 3 樹根 4 雜草底下有韭菜 */
gdNew=()=>Array.from({length:96},(_,i)=>{const r=gdR(i,1),f={2:4,9:4,14:4,21:4,7:2,16:2,4:2,12:3}[i];const k=f!=null?f:i<24?(r<.34?1:0):r<.16?1:r<.24?2:r<.28?3:0;return {k,hp:[1,2,3,4,2][k]}});
/* 格子的狀態 k：上面 0~4，5 空地，6 翻過的土，7 種了東西（c 作物、g 長了多久、u 上次算到什麼時候、w 濕到什麼時候） */
const hmT0=()=>Date.now()+(HM.skip||0),gdG=(c,t)=>c.g+Math.max(0,Math.min(t,c.w||0)-c.u),gdF=(c,t)=>Math.min(1,gdG(c,t)/(CRP[c.c].h*HRS)),
/* ---- 材質 ---- */
gpT=[hTex('plant',1,'#5d7a35'),hTex('plant_n',0,'#8080cc')],gsT=[hTex('h_soil',1,'#bcbcbc'),hTex('h_soil_n',0,'#8080cc')],
/* 作物和雜草：風、走過時撥開、葉子透光。兩面都用同一個法線 */
gpM=(()=>{const m=new T.MeshStandardMaterial({map:gpT[0],normalMap:gpT[1],side:T.DoubleSide,roughness:1,alphaTest:.4});m.defines.LEAFY='.55';m.alphaToCoverage=true;m.onBeforeCompile=S=>{S.uniforms.uT=uT;S.uniforms.uPl=LU.uPl;S.vertexShader='attribute vec4 aC;varying vec4 vC;uniform float uT;uniform vec3 uPl;\n'+S.vertexShader.replace('#include <project_vertex>',`vC=aC;vec4 wq=vec4(transformed,1.);
#ifdef USE_INSTANCING
wq=instanceMatrix*wq;
#endif
wq=modelMatrix*wq;{float a=aC.a,p=wq.x*1.7+wq.z*2.3;wq.xz+=vec2(sin(uT*1.9+p)+.5*sin(uT*4.3+p*2.1),cos(uT*1.6+p*1.3)+.4*sin(uT*3.7+p*1.7))*.016*a;vec2 d=wq.xz-uPl.xz;float l=length(d);wq.xz+=d/max(l,.05)*smoothstep(.62,.12,l)*.26*a;wq.y-=smoothstep(.55,.1,l)*.10*a;}
vec4 mvPosition=viewMatrix*wq;gl_Position=projectionMatrix*mvPosition;`);
S.fragmentShader='varying vec4 vC;vec4 hN;\n'+S.fragmentShader.replace('#include <map_fragment>',`vec2 lx=dFdx(vUv*1536.),ly=dFdy(vUv*1536.);float lo=max(0.,.5*log2(max(dot(lx,lx),dot(ly,ly))));vec4 lt=texture2D(map,vUv);float la=lt.a*(1.+.12*lo);la=clamp((la-.47)/max(fwidth(la)*1.4,.30)+.5,0.,1.);if(la<.06)discard;hN=texture2D(normalMap,vUv);diffuseColor.rgb*=mapTexelToLinear(lt).rgb*vC.rgb*2.;diffuseColor.a=la;`).replace('#include <alphatest_fragment>','').replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\nnormal=normalize(vNormal);')
.replace('#include <normal_fragment_maps>','{vec3 mN=vec3(hN.xy*2.-1.,0.);mN.z=sqrt(max(.05,1.-dot(mN.xy,mN.xy)));normal=perturbNormal2Arb(-vViewPosition,normal,mN,faceDirection);}').replace('#include <roughnessmap_fragment>','float roughnessFactor=clamp(hN.b,.3,1.);')};m.customProgramCacheKey=()=>'s-hmp';return m})(),
gpD=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,map:gpT[0],alphaTest:.4,side:T.DoubleSide}),
/* 翻過的土：三道壟。iW：濕、北邊有沒有鄰格、南邊有沒有鄰格 */
gsM=(()=>{const m=new T.MeshStandardMaterial({map:gsT[0],normalMap:gsT[1],roughness:1});m.onBeforeCompile=S=>{S.vertexShader='attribute vec4 aC;attribute vec3 iW;varying vec4 vC;varying float vW_;varying vec3 vG;\n'+S.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
{float f=aC.a*(position.z<0.?1.-iW.y:1.-iW.z);transformed.y=mix(transformed.y,-.035,f*f*(3.-2.*f));}vC=aC;vW_=iW.x;vec4 wg=vec4(transformed,1.);
#ifdef USE_INSTANCING
wg=instanceMatrix*wg;
#endif
vG=(modelMatrix*wg).xyz;`);S.fragmentShader='varying vec4 vC;varying float vW_;varying vec3 vG;vec4 hN;\n'+S.fragmentShader.replace('#include <map_fragment>',`vec2 su=vG.xz/1.35;vec4 tc=mapTexelToLinear(texture2D(map,su));hN=texture2D(normalMap,su);float wn=texture2D(uMc,vG.xz*.9).g,eg=min(min(vUv.x,1.-vUv.x),min(vUv.y,1.-vUv.y)),wt=vW_*smoothstep(-.03,.07,eg+(wn-.5)*.20);diffuseColor.rgb*=tc.rgb*vC.rgb*vec3(.60,.385,.225)*mix(1.55,.52,wt);`).replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(clamp(hN.b,.6,1.),.42,wt);').replace('#include <normal_fragment_maps>','{vec3 mN=vec3((hN.xy*2.-1.)*1.3,0.);mN.z=sqrt(max(.05,1.-dot(mN.xy,mN.xy)));vec2 k0=vUv;normal=perturbNormal2Arb(-vViewPosition,normal,mN,faceDirection);}')};m.customProgramCacheKey=()=>'s-hmg';return m})(),
gdI={},gdO=new T.Object3D(),gdGr=new T.Group();gdGr.visible=false;sc.add(gdGr);
/* 先編好材質用的空模型：成批的 */
{const N=(m,d)=>{const e=new T.InstancedMesh(HM.tri,m,1);e.setMatrixAt(0,new T.Matrix4());e.castShadow=e.receiveShadow=true;if(d)e.customDepthMaterial=d;HM.warm.add(e);return e};N(gpM,gpD);N(HM.m.Ao);const g=HM.tri.clone();g.setAttribute('iW',new T.InstancedBufferAttribute(new Float32Array(3),3));const e=new T.InstancedMesh(g,gsM,1);e.setMatrixAt(0,new T.Matrix4());e.receiveShadow=true;HM.warm.add(e)}
const gdMk=(n,g,m,o={})=>{const e=new T.InstancedMesh(g,m,o.n||96);e.castShadow=o.cast!==0;e.receiveShadow=true;if(m==gpM)e.customDepthMaterial=gpD;e.count=0;e.visible=false;e.userData.mg=.4;gdI[n]=e;gdGr.add(e);return e},
gdInit=()=>{for(const k in HM.v)gdMk(k,HM.v[k],gpM,{n:/^tf/.test(k)?200:96});gdMk('ra',HM.p.rocka,HM.m.Ao);gdMk('rb',HM.p.rockb,HM.m.Ao);gdMk('st',HM.p.stump,HM.m.Ao);const s=HM.y.soil.G,e=gdMk('soil',s,gsM,{cast:0});e.geometry.setAttribute('iW',new T.InstancedBufferAttribute(new Float32Array(96*3),3));const m=HM.y.mnd.G;gdMk('mnd',m,gsM,{cast:0});m.setAttribute('iW',new T.InstancedBufferAttribute(new Float32Array(96*3),3));gdDraw();gdGr.visible=true;hook(gdGr)},
/* 把每一格現在的樣子寫進各批模型 */
gdDraw=()=>{if(!gdI.soil)return;const t=hmT0(),C=FRM.cells,cnt={},put=(k,x,y,z,ry,s,sy)=>{const e=gdI[k],n=cnt[k]||0;if(!e||n>=e.instanceMatrix.count)return -1;gdO.position.set(x,y,z);gdO.rotation.set(0,ry,0);gdO.scale.set(s,sy??s,s);gdO.updateMatrix();e.setMatrixAt(n,gdO.matrix);cnt[k]=n+1;return n},Y=HOM.y,W=(k,n,w,a,b)=>{const A=gdI[k].geometry.attributes.iW;A.setXYZ(n,w,a,b);A.needsUpdate=true},til=i=>C[i]&&C[i].k>=6;let wet=0,rip=0,dry=0,gro=0,emp=0,nx=9e15;
for(let i=0;i<96;i++){const c=C[i],[x,z]=gdP(i),q=Math.floor(gdR(i,3)*4)*Math.PI/2,own=i<FRM.zn*24,sh=c.sh||0;
if(c.k<=4){const r=q+gdR(i,4)*.6;if(!own){put('tf0',x+(gdR(i,5)-.5)*.5,Y,z+(gdR(i,6)-.5)*.5,r,1.25);put('tf1',x+(gdR(i,7)-.5)*.7,Y,z+(gdR(i,8)-.5)*.7,r+2,1.1);if(c.k==1||c.k==4)put('wd1',x,Y,z,r,1);else if(gdR(i,9)<.3)put('wd2',x,Y,z,r,1)}
else{if(c.k<2||c.k==4){put('tf0',x+(gdR(i,5)-.5)*.7,Y,z+(gdR(i,6)-.5)*.7,r,1.05);put('tf1',x+(gdR(i,7)-.5)*.7,Y,z+(gdR(i,8)-.5)*.7,r+2,.95)}if(c.k==1||c.k==4)put('wd1',x,Y,z,r,c.hp<2?.82:1,c.hp<2?.5:1);else if(c.k==0)put(gdR(i,9)<.6?'wd0':'wd2',x,Y,z,r,1);
if(c.k==2){put(gdR(i,2)<.55?'ra':'rb',x,Y-.02+(3-c.hp)*.015,z,r+(3-c.hp)*.25,(gdR(i,2)<.55?1.45:1.75));put('wd2',x,Y,z,r+1,.9)}if(c.k==3){put('st',x,Y-.02+(4-c.hp)*.02,z,r+(4-c.hp)*.12,1.0);put('tf0',x+.3,Y,z+.2,r,.9)}}}
else if(c.k>=6){const w=c.w>t?1:0,n=put('soil',x,Y+.040,z,0,1);if(n>=0)W('soil',n,w,i%24>=18?0:til(i+6)?1:0,i%24<6?0:til(i-6)?1:0);
if(c.k==7){const R=CRP[c.c],f=gdF(c,t);if(f>=1)rip++;else{gro++;if(w){wet++;nx=Math.min(nx,R.h*HRS*(1-f))}else dry++}if(f<.03){const m=put('mnd',x,Y+.040,z,q,1);if(m>=0)W('mnd',m,w,1,1)}else{const s=f<.25?0:f<.55?1:f<1?2:3,a=[.03,.25,.55,1][s],b=[.25,.55,1,2][s],k=(f-a)/(b-a);put(R.k+s,x,Y+.078,z,q,s==3?1:.74+.26*k,s==3?1:.66+.34*k)}}else emp++}}
for(const k in gdI){const e=gdI[k],n=cnt[k]||0;e.count=n;e.visible=n>0;if(n){e.instanceMatrix.needsUpdate=true;e.userData.cl=null}}
Object.assign(HM,{rip,dry,gro,emp,nx:wet?nx:0});rd.shadowMap.needsUpdate=true};
/* 看著哪一格：沿著視線往前走，碰到土、草、作物就停 */
const gdV=new T.Vector3(),gdPick=()=>{if(HM.d>34)return -1;cam.getWorldDirection(gdV);const p=cam.position,t=hmT0();for(let s=.35;s<3.5;s+=.07){const x=p.x+gdV.x*s,y=p.y+gdV.y*s-HOM.y,z=p.z+gdV.z*s;if(y>1.5)continue;const i=gdAt(x,z);if(i<0){if(y<-.05)return -1;continue}const c=FRM.cells[i],[cx,cz]=gdP(i),e=Math.max(Math.abs(x-cx),Math.abs(z-cz)),h=c.k<=1||c.k==4?(e<.34?.34:.1):c.k<=3?(e<.28?.30:.06):c.k==7&&e<.36?Math.max(.09,CRP[c.c].H*.86*Math.pow(gdF(c,t),.6)):.07;if(y<h)return Math.hypot(x-pos.x,z-pos.z)<2.75?i:-1}return -1};
/* 看著的那一格：一圈淡淡的金邊 */
const gdH=(()=>{const g=new T.PlaneGeometry(1,1);g.rotateX(-Math.PI/2);const e=new T.Mesh(g,new T.ShaderMaterial({uniforms:{uT,uA:{value:0}},transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-4,polygonOffsetUnits:-4,toneMapped:false,vertexShader:'varying vec2 v;void main(){v=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 v;uniform float uA,uT;void main(){vec2 q=abs(v)-.80;float d=length(max(q,0.))+min(max(q.x,q.y),0.)-.10;float l=exp(-pow(d/.022,2.))+.16*smoothstep(.0,-.5,d)*0.+.28*exp(-abs(d)*13.);float c=smoothstep(.34,.62,abs(v.x))*smoothstep(.34,.62,abs(v.y));l*=.30+.95*c;gl_FragColor=vec4(vec3(1.7,1.28,.58)*1.15,l*uA);}'}));e.visible=false;e.renderOrder=7;sc.add(e);return e})();
