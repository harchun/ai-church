/* ======== 東門外的住所：材質、模型、整理前後的樣子 ======== 模型在 a/farm.json（製作程式在 art/home），進到島上以後才載，材質先編好 */
const HMU={/* 天光：0 屋頂破著、1 修好 */uHl:{value:0},/* 爐火 */uHf:{value:0},/* 吊燈和蠟燭 */uHb:{value:0}},HM={g:{},y:{},p:{},v:{},on:0,T:[],far:null},
hTex=(n,srgb,c)=>{const q=document.createElement('canvas');q.width=q.height=1;const x=q.getContext('2d');x.fillStyle=c;x.fillRect(0,0,1,1);const t=new T.Texture(q);t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=8;if(srgb)t.encoding=T.sRGBEncoding;t.needsUpdate=true;HM.T.push([n,t]);return t},
HMVS='attribute vec4 aC;attribute vec3 aL;varying vec4 vC;varying vec3 vL;varying vec3 vP;\n',
/* 共用的材質：貼圖的藍色是粗糙度；aC 是顏色（乘 2）加金屬（或灰泥的比例）；BK＝光已經烘在頂點 aL（破屋頂的天光、修好的天光、爐火） */
hmMat=(a,an,{key,bk=0,pl=0,uK=null,...o})=>{const m=new T.MeshStandardMaterial({map:a,normalMap:an,roughness:1,metalness:0,...o});if(bk)m.defines.HBK=1;if(pl)m.defines.HPL=1;m.onBeforeCompile=S=>{Object.assign(S.uniforms,HMU);S.uniforms.uK=uK||{value:1};if(pl){S.uniforms.tB={value:pl[0]};S.uniforms.tBn={value:pl[1]}}
S.vertexShader=HMVS+S.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvC=aC;vL=aL;vP=(modelMatrix*vec4(position,1.)).xyz-vec3('+HOM.x+'.,'+HOM.y+','+HOM.z+'.);');
S.fragmentShader=/* vP：在屋子裡的位置。屋頂底下的椽子和牆頂貼著瓦片，影子算不準，二公尺半以上、照不到天光的地方就不吃直射光 */'varying vec4 vC;varying vec3 vL;varying vec3 vP;uniform float uHl,uHf,uHb,uK;\n#ifdef HPL\nuniform sampler2D tB,tBn;\n#endif\nvec4 hN;float hM;\n'+S.fragmentShader.replace('#include <map_fragment>',`vec4 tc=mapTexelToLinear(texture2D(map,vUv));hN=texture2D(normalMap,vUv);hM=vC.a;
#ifdef HPL
{float nz=texture2D(uMc,vUv*.83).g*.6+texture2D(uMc,vUv*3.1+.37).b*.4,q=vC.a+(nz-.5)*1.2,m=smoothstep(.46,.54,q),ed=smoothstep(.28,.47,q)*(1.-m);
float z2=smoothstep(.44,.56,texture2D(uMc,vUv*.37+.13).g);vec2 u2=vec2(-vUv.y,vUv.x)*.83+.37;vec4 pA=mix(texture2D(tB,vUv),texture2D(tB,u2),z2),pN=texture2D(tBn,vUv),pM=texture2D(tBn,u2);pN=mix(pN,vec4(pM.y,1.-pM.x,pM.zw),z2);
tc.rgb=mix(tc.rgb*(1.-.5*ed),mapTexelToLinear(pA).rgb*vec3(1.46,1.27,.98)*(1.-.28*smoothstep(.64,.54,q)),m);hN=mix(hN,pN,m);hM=0.;}
#endif
diffuseColor.rgb*=tc.rgb*max(vC.rgb,0.)*2.;`).replace('#include <roughnessmap_fragment>','float roughnessFactor=clamp(hN.b*roughness,.06,1.);').replace('#include <metalnessmap_fragment>','float metalnessFactor=hM;')
.replace('#include <normal_fragment_maps>','{vec3 mN=vec3((hN.xy*2.-1.)*normalScale,0.);mN.z=sqrt(max(.05,1.-dot(mN.xy,mN.xy)));normal=perturbNormal2Arb(-vViewPosition,normal,mN,faceDirection);}')
.replace('#include <lights_fragment_begin>',bk?T.ShaderChunk.lights_fragment_begin.replace('#if ( NUM_POINT_LIGHTS > 0 )','#if ( 0 > 0 )')+'\n{float sM=mix(1.,smoothstep(.20,.36,mix(vL.x,vL.y,uHl)),smoothstep(2.2,2.35,vP.y));reflectedLight.directDiffuse*=sM;reflectedLight.directSpecular*=sM;}\n':'#include <lights_fragment_begin>')
.replace('#include <lights_fragment_maps>',`#include <lights_fragment_maps>
#if defined( RE_IndirectDiffuse )
{
#ifdef HBK
float k=1.2*pow(max(mix(vL.x,vL.y,uHl),0.)+.034,.7);irradiance*=mix(vec3(1.16,1.,.80),vec3(1.),smoothstep(.25,.85,k));
#else
float k=uK;
#endif
irradiance*=k;iblIrradiance*=k;
#ifdef HBK
irradiance+=vec3(1.,.40,.115)*(pow(max(vL.z,0.)+1e-5,1.3)*uHf);
if(uHb>0.&&abs(vP.x)<3.7&&abs(vP.z)<2.8){vec3 d=vec3(-.62,2.12,.35)-vP,e=vec3(.64,1.10,1.20)-vP;float a=dot(d,d),b=dot(e,e);irradiance+=vec3(1.,.47,.16)*uHb*(max(dot(geometry.normal,(viewMatrix*vec4(d,0.)).xyz),0.)/(sqrt(a)*(a+.10))+.55*max(dot(geometry.normal,(viewMatrix*vec4(e,0.)).xyz),0.)/(sqrt(b)*(b+.06)));}
#endif
#if defined( RE_IndirectSpecular )
radiance*=k;
#endif
}
#endif`)};m.customProgramCacheKey=()=>'s-hm'+(bk?'b':'o')+(pl?'p':'');return m};
{const t=(n,c,nc='#8080cc')=>[hTex(n,1,c),hTex(n+'_n',0,nc)],st=t('h_stone','#b39a72'),pl=t('h_plas','#bcbcbc'),fl=t('h_floor','#bcbcbc'),wo=t('h_wood','#bcbcbc'),fa=t('farm','#8a7a62');HM.tx={st,pl,fl,wo,fa};HM.k={value:1};
HM.m={S:hmMat(...st,{key:'S',bk:1,pl}),F:hmMat(...fl,{bk:1}),W:hmMat(...wo,{bk:1}),A:hmMat(...fa,{bk:1}),/* 沒有烘光的：院子裡、手上的 */Wo:hmMat(...wo,{}),Ao:hmMat(...fa,{}),Ah:hmMat(...fa,{uK:HM.k})}}
/* 一份模型 */
const hmG=d=>{const g=new T.BufferGeometry(),n=d.n,P=un(d.P,Uint16Array),a=new Float32Array(n*3),[x,y,z,s]=d.p,k=s/65535,U=un(d.U,Uint16Array),b=new Float32Array(n*2),[u,v,w]=d.u,j=w/65535,N=un(d.N,Int8Array),c=new Int8Array(n*4),L=new Uint8Array(n*4);for(let i=0;i<n;i++){a[i*3]=x+P[i*3]*k;a[i*3+1]=y+P[i*3+1]*k;a[i*3+2]=z+P[i*3+2]*k;b[i*2]=u+U[i*2]*j;b[i*2+1]=v+U[i*2+1]*j;c[i*4]=N[i*3];c[i*4+1]=N[i*3+1];c[i*4+2]=N[i*3+2]}
if(d.L){const q=un(d.L,Uint8Array);for(let i=0;i<n;i++){L[i*4]=q[i*3];L[i*4+1]=q[i*3+1];L[i*4+2]=q[i*3+2]}}else for(let i=0;i<n;i++)L[i*4]=L[i*4+1]=223;
g.setAttribute('position',new T.BufferAttribute(a,3));g.setAttribute('normal',new T.BufferAttribute(c,4,true));g.setAttribute('uv',new T.BufferAttribute(b,2));g.setAttribute('aC',new T.BufferAttribute(un(d.C,Uint8Array),4,true));g.setAttribute('aL',new T.BufferAttribute(L,4,true));g.setIndex(new T.BufferAttribute(un(d.I,n<65536?Uint16Array:Uint32Array),1));g.computeBoundingSphere();g.computeBoundingBox();return g},
hmMesh=(g,m,o={})=>{const e=new T.Mesh(g,m);e.castShadow=o.cast!==0;e.receiveShadow=true;return e};
/* 一組一組的東西：root 是整間屋子，原點在屋子中間的地面 */
const HMR=new T.Group(),HMI=new T.Group();HMR.position.set(HOM.x,HOM.y,HOM.z);HMR.add(HMI);HMR.visible=false;sc.add(HMR);
/* 空的三角形：讓材質先編好，真的模型載進來時畫面不會頓 */
{const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array([0,0,0,.001,0,0,0,.001,0]),3));g.setAttribute('normal',new T.BufferAttribute(new Int8Array([0,0,127,0,0,0,127,0,0,0,127,0]),4,true));g.setAttribute('uv',new T.BufferAttribute(new Float32Array(6),2));g.setAttribute('aC',new T.BufferAttribute(new Uint8Array(12),4,true));g.setAttribute('aL',new T.BufferAttribute(new Uint8Array(12),4,true));HM.tri=g;HM.warm=new T.Group();HM.warm.position.set(HOM.x,HOM.y-3,HOM.z);for(const k in HM.m)HM.warm.add(hmMesh(g,HM.m[k]));sc.add(HM.warm)}
let hmTick=()=>{};
const homNm=()=>{const x=pos.x-HOM.x,z=pos.z-HOM.z;if(Math.abs(x)>24||z>18||z<-26)return null;const o=FRM.st>=4;if(x>HOM.G[0]-HOM.x-.5&&x<HOM.G[1]-HOM.x+.5&&z<HOM.G[3]-HOM.z+.5&&z>HOM.G[2]-HOM.z)return o?'你的園子':'荒廢的園子';return Math.hypot(x,z)<15?(o?'你的住所':'空著的小屋'):null};
/* ---- 載入：進島幾秒以後，一格做一點 ---- */
const hmImg=(n,t)=>fetch('a/'+n+'.webp').then(r=>r.ok?r.blob():Promise.reject(n+' '+r.status)).then(b=>createImageBitmap(b,{imageOrientation:'flipY',premultiplyAlpha:'none',colorSpaceConversion:'none'})).then(i=>()=>{t.image=i;t.flipY=false;t.needsUpdate=true;rd.initTexture(t);i.close?.();t.image={width:1,height:1}}),
hmLoad=async()=>{if(HM.ld)return HM.ld;return HM.ld=(async()=>{const J=await BIN('farm'),Q=[],wait=()=>new Promise(r=>setTimeout(r,12));HM.r=J.r;HM.rv=J.rv;HM.x=J.x;
for(const [n,t] of HM.T)hmImg(n,t).then(f=>Q.push(f)).catch(e=>{console.error('home',e);Q.push(()=>{})});
for(const n in J.h){HM.g[n]={};for(const k in J.h[n])Q.unshift(()=>HM.g[n][k]=hmG(J.h[n][k]))}for(const n in J.y){HM.y[n]={};for(const k in J.y[n])Q.unshift(()=>HM.y[n][k]=hmG(J.y[n][k]))}for(const n in J.p)Q.unshift(()=>HM.p[n]=hmG(J.p[n]));for(const n in J.v)Q.unshift(()=>HM.v[n]=hmG(J.v[n]));
const all=Q.length+HM.T.length;let d=0;while(d<all){const a=performance.now();while(Q.length&&performance.now()-a<4){Q.shift()();d++}await wait()}
hmBuild();gdInit();vmInit();wdMk();skMk();drtMk();if(FRM.ch[4])hmFire(1);hmLook();HM.on=1;fmHud();HMR.visible=true;hook(HMR);cullOn();rd.shadowMap.needsUpdate=true})().catch(e=>{console.error('home',e);HM.ld=null})};
/* ---- 組起來 ---- */
const HMO={},hmAdd=(n,src,par,mt)=>{const G=new T.Group();for(const k in src)G.add(hmMesh(src[k],mt[k]));HMO[n]=G;par.add(G);return G},
hmBuild=()=>{const B={S:HM.m.S,F:HM.m.F,W:HM.m.W,A:HM.m.A},O={W:HM.m.Wo,A:HM.m.Ao},H=HM.g,IN=/^(j\d|f\d|hc|hl|tb|th)$/,LOC=/^(df|dg|dk|sh|sn|dp|f2l)$/;
for(const n in H)if(!LOC.test(n))hmAdd(n,H[n],IN.test(n)?HMI:HMR,B);
for(const n of ['fn','bn','pl','br','ld'])hmAdd(n,HM.y[n],HMR,O);
/* 擋光的牆和屋頂：只畫進影子裡 */const SM=new T.MeshBasicMaterial({side:T.DoubleSide});for(const n of ['sx','sy']){const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(HM.x[n],3));g.computeBoundingSphere();const e=new T.Mesh(g,SM);e.castShadow=true;e.userData.so=3;HMO[n]=e;HMR.add(e)}for(const n of ['wo','wi','wr','tl','tn','fl','ru','rv'])HMO[n]?.traverse(e=>e.castShadow=false);
/* 井 */{const G=new T.Group();G.position.set(1.6,0,-8.2);G.add(hmMesh(HM.p.well,HM.m.Ao),hmMesh(HM.p.welli,HM.m.Ao));for(const k in HM.y.wf)G.add(hmMesh(HM.y.wf[k],O[k]));const b=hmMesh(HM.p.bucket,HM.m.Ao);b.position.set(0,.66,0);G.add(b);const r=hmMesh(HM.p.rope,HM.m.Ao);r.scale.set(1,-.10,1);r.position.set(0,1.18,0);G.add(r);HMO.we=G;HMO.bk=b;HMO.rp=r;HMR.add(G)}
/* 寄賣箱 */{const G=new T.Group();G.position.set(-3.6,0,-10.15);for(const k in HM.y.bx)G.add(hmMesh(HM.y.bx[k],O[k]));const l=new T.Group();l.position.set(0,.665,-.33);for(const k in HM.y.bl)l.add(hmMesh(HM.y.bl[k],O[k]));G.add(l);HMO.bx=G;HMO.bl=l;HMR.add(G)}
/* 門：[鉸鏈 x, z, 方向] */const door=(n,x,z,f)=>{const G=new T.Group();G.position.set(x,.14,z);G.rotation.order='YXZ';for(const q of f){const e=new T.Group();for(const k in H[q])e.add(hmMesh(H[q][k],B[k]));e.name=q;G.add(e)}HMO[n]=G;HMR.add(G);return G};
door('Df',-2.113,2.735,['df','dg','dp']);HMO.Df.children[2].position.set(.515,0,0);door('Db',-1.087,-2.735,['dk']);HMO.Db.rotation.y=Math.PI;
/* 窗板：南、西、東各一對，鉸鏈在窗洞兩邊的外牆面上 */HMO.sh=[];for(const [a0,a1,y,h,sd] of [[1.30,2.10,1.05,.9,'S'],[-.70,.10,1.15,.8,'W'],[.50,1.30,1.10,.85,'E']])for(const s of [0,1]){const G=new T.Group(),a=s?a1:a0;G.rotation.order='YXZ';if(sd=='S')G.position.set(a,y,2.925);else G.position.set(sd=='W'?-3.825:3.825,y,a);G.scale.set(1,h/.9,1);for(const k in H.sh)G.add(hmMesh(H.sh[k],B[k]));G.userData.w=[sd,s,y];HMO.sh.push(G);HMR.add(G)}
/* 箱子的蓋子 */{const G=new T.Group();G.position.set(2.62,.14+.424,.52-.255);const e=hmMesh(H.f2l.A,B.A);e.position.set(0,-.424,.255);G.add(e);HMO.f2l=G;HMI.add(G)}
/* 遠看的樣子 */HM.far=hmMesh(HM.y.far.A,HM.m.Ao);HM.far.position.copy(HMR.position);HM.far.visible=false;sc.add(HM.far);hmLook()};
/* ---- 整理到哪裡 ---- FRM.ch：0 清雜物 1 掃地 2 補屋頂 3 修門窗 4 生爐火；FRM.jk 還剩哪幾堆 */
const FRM={st:0,ch:[0,0,0,0,0],jk:[1,1,1,1,1,1],lock:1,fur:0,tb:1,th:1,zn:1,cells:null};
const hmLook=()=>{if(!HMO.wo)return;const v=(n,q)=>{if(HMO[n])HMO[n].visible=!!q},[,,rf,dr,fi]=FRM.ch;v('rb',!rf);v('rn',rf);v('tn',rf);v('rv',rf);v('sy',rf);for(let i=0;i<6;i++)v('j'+i,FRM.jk[i]);v('hc',!fi);v('hl',fi);for(let i=0;i<7;i++)v('f'+i,FRM.fur||i==5&&0);v('f2l',FRM.fur);v('tb',FRM.tb);v('th',FRM.th);
const D=HMO.Df;D.children[0].visible=false;D.children[1].visible=true;D.children[2].visible=!!dr;
/* 窗板 */for(const G of HMO.sh){const [sd,s,y]=G.userData.w,b=sd=='S'?0:sd=='W'?-Math.PI/2:Math.PI/2;/* 靠牆打開 */let o=dr?2.98:{S0:2.1,S1:0,W0:.06,W1:2.6,E0:.02,E1:.03}[sd+s],rz=0;G.visible=true;if(sd=='S')G.rotation.set(0,s?Math.PI-(-o):-o,0);else if(sd=='W')G.rotation.set(0,s?Math.PI/2+o:-Math.PI/2-o,0);else G.rotation.set(0,s?Math.PI/2-o:-Math.PI/2+o,0);if(sd=='S')G.rotation.y=s?Math.PI+o:-o;if(!dr&&sd+s=='S0')G.rotation.z=-.22;if(!dr&&sd+s=='S1'){/* 掉在地上的那一片 */G.position.set(2.35,.02,3.55);G.rotation.set(-1.18,2.6,0)}else if(sd=='S')G.position.set(s?2.10:1.30,y,2.925)}
HMU.uHl.value=rf?1:dr?.35:0};
/* ---- 走路：屋裡用自己的牆（身體半徑 28 公分），家具和院子裡的東西也在這裡 ---- */
Object.assign(HM,{in:0,sp:1,door:[0,0],bx:0,lid:0});
const HWL=[[-3.8,-2.125,2.4,2.9],[-1.075,3.8,2.4,2.9],[-3.8,-2.125,-2.9,-2.4],[-1.075,3.8,-2.9,-2.4],[-3.8,-3.3,-2.9,2.9],[3.3,3.8,-2.9,2.9],[.42,2.18,-2.4,-1.92]],/* 家具 */HWF=[[2.26,3.3,-2.3,-.2],[-.17,1.27,1.02,1.70],[2.12,3.15,.24,.80]],/* 院子 */HWY=[[-9.28,-2.56,-10.88,-10.72],[-1.44,5.28,-10.88,-10.72],[-9.28,5.28,-21.28,-21.12],[-9.28,-9.12,-21.2,-10.8],[5.12,5.28,-21.2,-10.8],[-1.62,-1.46,-11.95,-10.8],[-4.16,-3.04,-10.48,-9.82],[.92,2.48,3.08,3.46],[3.8,4.85,-1.65,-.15],[-3.25,-2.72,3.5,4.45]],HWR=[[1.6,-8.2,.66],[4.35,2.55,.40]];
homY=(x,z)=>{x-=HOM.x;z-=HOM.z;if(x<-3.8||x>3.8||z<-3.5||z>3.5)return null;if(Math.abs(z)<2.92)return Math.abs(x)<3.3&&Math.abs(z)<2.4||Math.abs(x+1.6)<.62?HOM.y+.14:null;return Math.abs(x+1.6)<.80&&Math.abs(z)<3.4?HOM.y+.06:null};
const homWalk=(px0,pz0)=>{const ox=pos.x-HOM.x,oz=pos.z-HOM.z;if(ox<-11||ox>7||oz<-23||oz>7)return;const q=.27,hit=(a,b,c,d)=>{const x=pos.x-HOM.x,z=pos.z-HOM.z;if(x>a-q&&x<b+q&&z>c-q&&z<d+q){const e=[x-a+q,b+q-x,z-c+q,d+q-z],i=e.indexOf(Math.min(...e));if(i==0)pos.x=HOM.x+a-q;else if(i==1)pos.x=HOM.x+b+q;else if(i==2)pos.z=HOM.z+c-q;else pos.z=HOM.z+d+q}};
for(let k=0;k<2;k++){for(const w of HWL)hit(...w);if(HM.door[0]<.35)hit(-2.125,-1.075,2.62,2.86);if(HM.door[1]<.35)hit(-2.125,-1.075,-2.86,-2.62);if(FRM.fur)for(const w of HWF)hit(...w);for(const w of HWY)hit(...w)}
for(const [a,b,r] of HWR){const x=pos.x-HOM.x-a,z=pos.z-HOM.z-b,d=Math.hypot(x,z)||.01;if(d<r+q){pos.x=HOM.x+a+x/d*(r+q);pos.z=HOM.z+b+z/d*(r+q)}}};
/* 屋裡的爐火：一盞會閃的燈 */
const hmFL=new T.PointLight('#ff9440',0,7,1.3);hmFL.position.set(HOM.x+1.3,HOM.y+.62,HOM.z-1.72);hmFL.userData.fl=.9;sc.add(hmFL);
const hmFire=on=>{const s=on?[.50,.40,.36]:[0,0,0];for(let i=0;i<3;i++)FI.a.array[(HFI[0]+i)*4+3]=s[i];FI.a.needsUpdate=true;for(let i=0;i<SMK.n;i++)SMK.a.array[(HFI[1]*SMK.n+i)*4+3]=on?.95:0;SMK.a.needsUpdate=true;hmFL.intensity=on?1.5:0};
/* 從破屋頂照進來的光柱 */
const hmRay=(()=>{const n=9,P=[],U=[],I=[];for(let i=0;i<n;i++){const v=i/(n-1),k=P.length/3;for(const [u,t] of [[0,0],[1,0],[1,1],[0,1]]){P.push(u,t,v);U.push(u,t,v)}I.push(k,k+1,k+2,k,k+2,k+3)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setIndex(I);
const m=addM({uS:{value:new T.Vector3()},uL:{value:8},uLt:WU.uLt,uA:{value:1}},`uniform vec3 uS;uniform float uL;varying vec3 q;varying vec3 w;void main(){q=position;vec3 a=vec3(mix(-2.90,-1.37,q.x),0.,mix(.84,2.24,q.z));a.y=4.27-.53*a.z;vec3 p=a-uS*q.y*uL;w=p;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}`,`varying vec3 q;varying vec3 w;uniform vec3 uLt;uniform float uT,uA;void main(){if(w.y<.15||w.z<-2.38||w.x>3.28||w.x<-3.28)discard;float e=smoothstep(0.,.10,q.x)*smoothstep(1.,.90,q.x);float n=fn(w.xy*2.3+vec2(uT*.05,-uT*.03)+q.z*3.)*.6+fn(w.zy*5.1-vec2(uT*.04,uT*.06))*.4;gl_FragColor=vec4(uLt*e*(.45+.9*n)*.011*uA*smoothstep(0.,.12,q.y),1.);}`);const e=new T.Mesh(g,m);e.frustumCulled=false;e.renderOrder=6;e.visible=false;HMR.add(e);return e})();
let hmN=0;hmTick=(dt,t)=>{/* 材質先編好、進島三秒以後開始載 */if(!HM.ld&&UI.t1&&(FRM.st>3||performance.now()-UI.t1>3000&&$('intro').hidden))hmLoad();
const x=pos.x-HOM.x,z=pos.z-HOM.z,D=Math.hypot(x,z),inn=Math.abs(x)<3.55&&Math.abs(z)<2.65&&D<6;HM.d=D;HM.in+=((inn?1:0)-HM.in)*Math.min(1,dt*2.6);{const g=x>HOM.G[0]-HOM.x&&x<HOM.G[1]-HOM.x&&z>HOM.G[2]-HOM.z&&z<HOM.G[3]-HOM.z,v=inn||Math.abs(x+1.6)<.9&&Math.abs(z)<3.6?.36:g?.50:D<8?.72:1;HM.sp+=(v-HM.sp)*Math.min(1,dt*6)}
if(!HM.on)return;const C=cam.position,c=Math.hypot(C.x-HOM.x,C.z-HOM.z);if(hmN++%10==0){const nr=c<190;HMR.visible=gdGr.visible=nr;HM.far.visible=!nr;HMI.visible=c<46;hmRay.visible=nr&&c<30&&!FRM.ch[2]&&nk<.5}
if(c>60)return;
/* 手上和屋裡東西的環境光 */HM.k.value+=((HM.in>.5?.42+.25*HMU.uHl.value*0:1)-HM.k.value)*Math.min(1,dt*3);
/* 爐火一明一暗 */{const f=FRM.ch[4]?1:0,w=.86+.09*Math.sin(t*9.1)+.07*Math.sin(t*15.7+1)+.05*Math.sin(t*23.3+2);HM.fv=(HM.fv||0)+(f-(HM.fv||0))*Math.min(1,dt*1.2);HMU.uHf.value=HM.fv*w*(3.2+5.2*Math.max(0,nk));/* 天暗了，吊燈和蠟燭點起來 */const l=FRM.fur&&(nk>.25||tod=='dusk'||tod=='dawn')?1:0;if(l!=HM.lp){HM.lp=l;FI.a.array[(HFI[0]+3)*4+3]=l*.066;FI.a.array[(HFI[0]+4)*4+3]=l*.066;FI.a.needsUpdate=true}HMU.uHb.value=l*(.8+.35*Math.max(0,nk))*(.95+.05*Math.sin(t*6.3)*Math.sin(t*2.1))}
/* 門：修好以後，走近就開、走遠就關 */{const D1=Math.hypot(x+1.6,z-2.75),D2=Math.hypot(x+1.6,z+2.75),o0=FRM.lock?0:!FRM.ch[3]?.62:D1<1.9||inn&&z>1.2&&Math.abs(x+1.6)<1?1:0,o1=FRM.jk[3]?0:D2<1.9?1:0;for(const [i,o] of [[0,o0],[1,o1]]){const p=HM.door[i];HM.door[i]+=(o-p)*Math.min(1,dt*(o>p?3.2:2));if(o==1&&p<.03||o==0&&p>.97){/* 咿呀 */boom(320+Math.random()*60,.55,.05,'bandpass',9);fx('wood',.16,{r:.55})}}
const e0=HM.door[0],s=v=>v*v*(3-2*v);HMO.Df.rotation.y=1.78*s(Math.min(1,e0));HMO.Df.rotation.z=!FRM.lock&&!FRM.ch[3]?-.085:0;HMO.Db.rotation.y=Math.PI+1.72*s(Math.min(1,HM.door[1]))}
if(hmRay.visible){const u=hmRay.material.uniforms;u.uS.value.copy(SUN);u.uL.value=Math.min(9,4.2/Math.max(.12,SUN.y));u.uA.value=(1-Math.max(0,nk))*(.35+.65*HM.in)}};
