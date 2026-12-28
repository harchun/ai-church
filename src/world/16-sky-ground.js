/* 天空與光 */
tx('macro',0);const GU={uWA:{value:null},uMc:{value:tx('macro',0)},uCl:{value:new T.Vector3()},uFs:{value:new T.Color()},uFd:{value:new T.Vector3(0,1,0)},uWs:{value:new T.Vector3(3.6,1,1)}};
SKU.cS.value=tx('cloud_s',0,false);SKU.cA.value=tx('cloud_a',0,false);for(const k of ['cS','cA']){const t=SKU[k].value;t.format=T.LuminanceFormat;t.minFilter=t.magFilter=T.LinearFilter;t.generateMipmaps=false;t.wrapT=T.ClampToEdgeWrapping;t.anisotropy=1}
const sky=new T.Mesh(new T.SphereGeometry(400,32,20),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:{...SKU,low:{value:0}},vertexShader:'varying vec3 p;void main(){p=position;gl_Position=(projectionMatrix*modelViewMatrix*vec4(position,1.)).xyww;}',fragmentShader:SKF+'uniform float low;varying vec3 p;void main(){vec3 d=normalize(p),c=skyc(d,1.-low);if(low>.5&&d.y<0.)c=mix(Hc*.55,vec3(.10,.115,.05)*(Hc+Mc)*1.1,smoothstep(0.,-.12,d.y));gl_FragColor=vec4(c,1.);\n#include <encodings_fragment>\n}'}));sky.renderOrder=50;sky.frustumCulled=false;sc.add(sky);
sc.fog=new T.Fog('#ffc9b0',.0005,.001);
const hemi=new T.HemisphereLight('#cfdcff','#c9a98a',.75),sun=new T.DirectionalLight('#ffe0b8',1.5);sc.add(hemi,sun,sun.target);
sun.castShadow=true;sun.shadow.mapSize.set(4096,4096);Object.assign(sun.shadow.camera,{left:-70,right:70,top:70,bottom:-70,near:1,far:800});sun.shadow.bias=-.0004;sun.shadow.normalBias=.06;sun.shadow.radius=1.6;

/* 島 */
const sea=(()=>{const p=[],ix=[],A=600,Rr=[R-74];for(let r=R-62;r<2700;r*=r<R+80?1.0055:r<R+330?1.013:1.055)Rr.push(r);Rr.push(3100);for(const r of Rr)for(let i=0;i<=A;i++){const a=i/A*Math.PI*2;p.push(Math.cos(a)*r,0,ZC+Math.sin(a)*r)}for(let j=0;j<Rr.length-1;j++)for(let i=0;i<A;i++){const a=j*(A+1)+i,b=a+A+1;ix.push(a,a+1,b,b,a+1,b+1)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.Float32BufferAttribute(p.map((_,i)=>i%3==1?1:0),3));g.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(p.length/3*2),2));g.setIndex(ix);const e=new T.Mesh(g,new T.MeshStandardMaterial({color:'#fff'}));e.position.y=-1.1;e.receiveShadow=true;e.frustumCulled=false;sc.add(e);return e})();
/* 不規則的岸線：草地、沙灘、水面各有自己的起伏 */
const wob=(a,s,m=1)=>.45*Math.sin(2*m*a+s)+.3*Math.sin(3*m*a+s*2.1)+.22*Math.sin(5*m*a+s*3.3)+.13*Math.sin(9*m*a+s*1.7),BLB=[],RS=[];
/* 海岬與海灣：方舟、紅海與山腳那幾段維持原來的弧度 */
const CPG=(a,c,s)=>1-Math.exp(-Math.pow((a-c)/s,2)),cape=a=>44*(.55*Math.sin(3*a+.6)+.45*Math.sin(5*a+2.4))*CPG(a,.851,.20)*CPG(a,1.731,.15)*CPG(a,-.729,.33);
/* 岸線會被問上百萬次，先算成一圈的表 */const ringT=f=>{const n=14400,A=new Float64Array(n+2);for(let i=0;i<=n+1;i++)A[i]=f(-Math.PI+i/n*2*Math.PI);return a=>{let u=(a+Math.PI)/(2*Math.PI);u=(u-Math.floor(u))*n;const i=u|0;return A[i]+(A[i+1]-A[i])*(u-i)}},grassR=ringT(a=>{const r=R-6.5+6*wob(a,1.3,7);return r+(R-r)*Math.exp(-Math.pow((a-.851)*R/24,2))+cape(a)}),sandR=ringT(a=>R+9+6*wob(a,4.2,7)+cape(a));
const coast=(f,h,d)=>{const g=new T.CylinderGeometry(1,1,h,720),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),r=f(Math.atan2(z,x))+(p.getY(i)<0?d:0);p.setX(i,x*r);p.setZ(i,z*r)}g.computeVertexNormals();return g};
const blob=(r,k,s)=>{const g=new T.CircleGeometry(1,128),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),q=r+k*wob(Math.atan2(-y,x),s);p.setXY(i,x*q,y*q)}return g};
/* 地面：不再一塊一塊鋪，草地、沙、土徑、河岸都由同一塊起伏的地形畫出來 */
const beach=(x,y,z,r,k,s)=>{BLB.push([x,z,r,k,s])};
const FI=[],SMK=[],NPL=[],VINE=[],ROSEB=[],BUP=[];
/* 沙灘：越靠近水越濕，浪退下去還留著反光 */
const TAU2=Math.PI*2,WL=-.10,SWG=`float cpg(float a,float c,float s){a=(a-c)/s;return 1.-exp(-a*a);}
float wobG(float a){return .45*sin(14.*a+4.2)+.3*sin(21.*a+8.82)+.22*sin(35.*a+13.86)+.13*sin(63.*a+7.14)+7.3333*(.55*sin(3.*a+.6)+.45*sin(5.*a+2.4))*cpg(a,.851,.20)*cpg(a,1.731,.15)*cpg(a,-.729,.33);}
float swsh(float a,float t){return .5+.5*sin(t*.52+1.7*sin(a*11.)+a*5.);}
`;
const vns=(x,z,s)=>{const X=Math.floor(x),Z=Math.floor(z),h=(a,b)=>{let q=Math.imul(a*374761393+b*668265263+s*1274126177,1);q=Math.imul(q^q>>>13,1274126177);return ((q^q>>>16)>>>0)/4294967296},f=x-X,g=z-Z,u=f*f*(3-2*f),v=g*g*(3-2*g);return (h(X,Z)*(1-u)+h(X+1,Z)*u)*(1-v)+(h(X,Z+1)*(1-u)+h(X+1,Z+1)*u)*v};
const sst=(a,b,v)=>{v=Math.max(0,Math.min(1,(v-a)/(b-a)));return v*v*(3-2*v)};
/* 沙灘剖面：r 是離草地邊緣外的距離 */
const bchY=(x,z)=>{const a=Math.atan2(z-ZC,x),d=Math.hypot(x,z-ZC)-sandR(a);return d<-7?-.12:d<4.4?-.12-.98*Math.pow(sst(-7,4.4,d),1.15):-1.1-.16*(d-4.4)};
const shoreM=new T.MeshStandardMaterial({color:'#fff',roughness:.95});shoreM.onBeforeCompile=S=>{Object.assign(S.uniforms,{uT,tS:{value:tx('sand')},tSn:{value:tx('sand_n')}});S.vertexShader='varying vec3 vW;varying vec3 vN;\n'+S.vertexShader.replace('#include <begin_vertex>',WP+'\nvN=mat3(modelMatrix)*objectNormal;');
S.fragmentShader='varying vec3 vW;varying vec3 vN;uniform float uT;uniform sampler2D tS,tSn;\n'+SWG+'vec3 L3(vec3 c){return c*c*(c*.305+.682)+c*.0125;}\n'+S.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
vec2 w=vW.xz;vec3 mA2=texture2D(uMc,w*.031+.3).rgb,mA3=texture2D(uMc,w*.19).rgb;float an=atan(w.y+150.,w.x),lv=-1.1+.26*swsh(an,uT)+.05,lt=-1.1+.26*max(swsh(an,uT),max(swsh(an,uT-2.),swsh(an,uT-4.)*.9));
float wt=max(smoothstep(lt+.16,lt-.02,vW.y+(mA3.g-.5)*.10),0.);vec3 zc=L3(texture2D(tS,w/3.4).rgb)/vec3(.4353,.3303,.1406);zc=vec3(.475,.385,.250)*mix(vec3(1.),clamp(zc,0.,2.2),.8)*(.84+.32*mA2.g);diffuseColor.rgb=zc*mix(1.,.44,wt);vec3 tn=texture2D(tSn,w/3.4).rgb;`)
.replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(.6+tn.b*.5,.16,wt);')
.replace('#include <normal_fragment_maps>','{vec3 wn=normalize(normalize(vN)+vec3(tn.x-.5,0.,tn.y-.5)*mix(1.7,.35,wt)*smoothstep(130.,14.,length(vViewPosition)));normal=normalize((viewMatrix*vec4(wn,0.)).xyz);}')};shoreM.customProgramCacheKey=()=>'s-shore';

/* 遠方的群山：稜線、林線與雪頂，由空氣透視推遠 */
{const rg=(x,z,f,s)=>{const n=1-Math.abs(2*vns(x*f+s*3.1,z*f-s*1.7,s)-1);return n*n},P=[],No=[],Cl=[],I=[],gA=C('#5f7440'),k1=C('#8a7d6c'),k2=C('#6d6459'),sn=C('#eef1f5'),c=new T.Color();
for(const [X,Z,s,H] of [[-900,-800,300,250],[-1130,-240,230,150],[1060,-760,320,270],[1190,60,210,130],[-300,-1500,420,360],[-1050,520,250,170],[1040,640,260,190],[-560,1250,300,210],[620,-1420,300,210]].map(q=>{const k=1+340/Math.hypot(q[0],q[1]-ZC);return [q[0]*k,ZC+(q[1]-ZC)*k,q[2]*1.2,q[3]*1.2]})){const n=84,b=P.length/3,h0=[];for(let j=0;j<=n;j++)for(let i=0;i<=n;i++){const x=(i/n*2-1)*1.3*s,z=(j/n*2-1)*1.3*s,d=Math.hypot(x,z*1.12)/s,wx=x+s*.2*(vns(x/s*2+X,z/s*2,41)-.5),wz=z+s*.2*(vns(x/s*2,z/s*2+Z,42)-.5),u=Math.max(0,1-Math.pow(d,1.35)),A=rg(wx+X,wz+Z,1/(s*.62),43),B=rg(wx+X,wz+Z,1/(s*.27),44),D=rg(wx,wz,1/(s*.12),45);h0.push(d>1.28?-14:-6+H*Math.pow(u,1.25)*(.40+.62*A+.26*B+.10*D)+u*H*.05*(D-.4))}
for(let j=0;j<=n;j++)for(let i=0;i<=n;i++){const k=j*(n+1)+i,e=2.6*s/n,y=h0[k],a=h0[j*(n+1)+Math.max(0,i-1)]-h0[j*(n+1)+Math.min(n,i+1)],q=h0[Math.max(0,j-1)*(n+1)+i]-h0[Math.min(n,j+1)*(n+1)+i],l=Math.hypot(a,2*e,q),ny=2*e/l,m=vns(i*.4+X,j*.4+Z,46);P.push(X+(i/n*2-1)*1.3*s,y,Z+(j/n*2-1)*1.3*s);No.push(a/l,ny,q/l);c.copy(k1).lerp(k2,m);c.lerp(gA,sst(.42,.66,ny+(m-.5)*.2)*(1-sst(H*.30,H*.55,y+m*H*.16)));c.lerp(sn,sst(H*.60,H*.74,y+(m-.5)*H*.16)*sst(.34,.60,ny)*(H>200?1:0));Cl.push(c.r,c.g,c.b)}
for(let j=0;j<n;j++)for(let i=0;i<n;i++){const k=b+j*(n+1)+i,w=k+n+1;I.push(k,w,k+1,k+1,w,w+1)}}
const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('normal',new T.Float32BufferAttribute(No,3));g.setAttribute('color',new T.Float32BufferAttribute(Cl,3));g.setIndex(I);const m=new T.Mesh(g,detail(new T.MeshStandardMaterial({vertexColors:true,roughness:1}),'rock'));m.frustumCulled=false;sc.add(m)}
const water=add(blob(LAKE.r+2.2,.6,2.4),new T.MeshStandardMaterial({color:C('#7fb0ee'),roughness:.2,metalness:.15}),LAKE.x,WL,LAKE.z,{rx:-Math.PI/2,cast:false});
beach(LAKE.x,.03,LAKE.z,LAKE.r+1.9,1.3,.6);
const strip=(x1,z1,x2,z2,w)=>{SG.push([x1,z1,x2,z2,w])};
strip(0,50,0,-15,3.6);strip(0,4,-11,3,2.4);strip(0,4,19,4,2.4);strip(0,-10,35,-11,2.4);

