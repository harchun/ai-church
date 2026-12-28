/* 人物 */
const PK=['pilgrim2','pilgrim3','pilgrim4'];AN.pilgrim={A:.42,K:.9,g:[0,0],sp:1,f:30};for(const k of PK)AN[k]=AN.pilgrim;
/* 人物：衣服由布料解算披在身上，各有兩級面數；同一個人物可以換衣服的顏色 */
const PPL={},PTC={un:['#d3cab6','#b7a588','#96604a','#a88a58','#87866c','#71798a','#786152','#dcd4c4','#835347'],ma:['#36465f','#74403a','#4b5b4c','#665039','#857a62','#544a5a','#aca595','#47665c','#7c5a3c'],B1:{pilgrim:'#d9cfb8',pilgrim2:'#c9bda2',pilgrim3:'#a9b7b0',pilgrim4:'#a8855c',pilgrim5:'#b9906a'},B2:{pilgrim:'#36465f',pilgrim2:'#6e4a32',pilgrim3:'#47665c'}};
const pGeo=d=>{const g=geo(d);g.setAttribute('aP',new T.BufferAttribute(un(d.a,Uint8Array),1));g.setAttribute('aC',new T.BufferAttribute(un(d.c,Uint8Array),1,true));g.setAttribute('skinIndex',new T.BufferAttribute(un(d.s,Uint8Array),4));g.setAttribute('skinWeight',new T.BufferAttribute(un(d.w4,Uint8Array),4,true));g.boundingSphere=new T.Sphere(new T.Vector3(0,.92,0),1.45);return g};
const pMat=(k,o)=>{const m=new T.MeshStandardMaterial({map:tx(k,1,false),normalMap:tx(k+'_n',0,false),skinning:true,roughness:.92,side:T.DoubleSide,alphaTest:.02});m.alphaToCoverage=true;m.normalScale.set(1,-1);const v=c=>{const q=C(c);return new T.Vector3(q.r,q.g,q.b)},U={uB1:{value:v(PTC.B1[k])},uB2:{value:v(PTC.B2[k]||'#888')},uK1:{value:v(o.a||PTC.B1[k])},uK2:{value:v(o.b||PTC.B2[k]||'#888')},uMx:{value:new T.Vector3(o.a?1:0,o.b?1:0,o.s||1)}};
m.defines.HUM=1;m.onBeforeCompile=S=>{Object.assign(S.uniforms,U);S.vertexShader='attribute float aP,aC;varying float vP,vC;\n'+S.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvP=aP;vC=aC;');
S.fragmentShader='varying float vP,vC;uniform vec3 uB1,uB2,uK1,uK2,uMx;float hSk=0.,hCl=0.;\nvec3 rcl(vec3 c,vec3 b,vec3 t){float l=dot(c,vec3(.3,.59,.11))/dot(b,vec3(.3,.59,.11));float k=smoothstep(.12,.34,distance(normalize(c+1e-4),normalize(b)));return mix(t*l,c,k);}\n'+S.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
int pt=int(vP+.5);diffuseColor.rgb*=vC;
if(pt==1){hCl=1.;if(uMx.x>.5)diffuseColor.rgb=rcl(diffuseColor.rgb,uB1,uK1);}else if(pt==2){hCl=1.;if(uMx.y>.5)diffuseColor.rgb=rcl(diffuseColor.rgb,uB2,uK2);}else if(pt==3||pt==7)hCl=1.;else if(pt==0){hSk=1.;diffuseColor.rgb*=uMx.z;}
/* 織紋 */
vec2 wq=vUv*4200.,wf=fwidth(wq);float wk=hCl*(1.-smoothstep(.10,.27,max(wf.x,wf.y))),wA=sin(wq.x*6.283),wB=sin(wq.y*6.283),wH=0.;if(wk>.01){float ck=step(.5,fract(floor(wq.x)*.5+floor(wq.y)*.5));wH=mix(abs(wB),abs(wA),ck);diffuseColor.rgb*=mix(1.,.80+.34*wH,wk);}
{float n1=sin(wq.x*.334+sin(wq.y*.0115)*3.),n2=sin(wq.y*.29+sin(wq.x*.0104)*3.);diffuseColor.rgb*=1.+hCl*.045*(n1+n2)*(1.-smoothstep(1.,3.,max(wf.x,wf.y)));}`)
.replace('#include <alphatest_fragment>',`if(pt==6){float al=diffuseColor.a;diffuseColor.a=clamp((al-.42)/max(fwidth(al),.02)+.5,0.,1.);}else diffuseColor.a=1.;
#include <alphatest_fragment>`)
.replace('#include <roughnessmap_fragment>','float roughnessFactor=pt==0?.56:pt==4?.09:pt==5?.58:pt==6?.60:.95;')
.replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\nif(pt==6&&!gl_FrontFacing)normal=-normal;')};
const ky=(o.in?'ppl':'z-ppl');m.customProgramCacheKey=()=>ky;m.userData.U=U;return m};
const pLoad=jget('people');
/* o：a 內衣、b 披巾或外袍、s 膚色深淺、in 會走進室內 */
const MECUT=1.47,person=(c,o={})=>{const g=new T.Group(),k=c||'pilgrim',z={e:g,k,s:1,w:0,o:o.o||0};g.userData={ph:o.o||0,z};sc.add(g);if(!o.me&&!o.peer)PPS.push(g);pLoad.then(D=>{if(!D)return;const d=D[k],G=PPL[k]||(PPL[k]=d.l.map(pGeo)),m=pMat(k,o),bs=d.b.map(b=>{const q=new T.Bone(),p=b.k<0?[0,0,0]:d.b[b.k].p;q.position.set(b.p[0]-p[0],b.p[1]-p[1],b.p[2]-p[2]);return q});d.b.forEach((b,i)=>{if(b.k>=0)bs[b.k].add(bs[i])});bs[0].updateMatrixWorld(true);const sk=new T.Skeleton(bs),I=new T.Matrix4(),L=G.map(q=>{const e=new T.SkinnedMesh(q,m);e.bind(sk,I);e.castShadow=e.receiveShadow=true;return e});
let fb=null;if(o.me){const q=G[0],P=q.attributes.position,A=q.attributes.aP,ix=q.index,K=[];for(let i=0;i<ix.count;i+=3){let y=-9,h=0;for(let j=0;j<3;j++){const v=ix.getX(i+j),a=A.getX(v);y=Math.max(y,P.getY(v));if(a>3&&a<7)h=1}if(y<MECUT&&!h)K.push(ix.getX(i),ix.getX(i+1),ix.getX(i+2))}
const h=new T.BufferGeometry();for(const n in q.attributes)h.setAttribute(n,q.attributes[n]);h.setIndex(K);h.boundingSphere=q.boundingSphere;fb=new T.SkinnedMesh(h,m);fb.bind(sk,I);fb.receiveShadow=true;fb.visible=false;const ms=pMat(k,o);ms.colorWrite=ms.depthWrite=false;Object.assign(z,{fb,m0:m,ms})}
const R=new T.Group();R.add(bs[0],...L);if(fb)R.add(fb);L[1].visible=false;g.add(R);try{if(fb){L[0].material=z.ms;hook(R);L[0].material=m}hook(R)}catch{}z.r={e:R,L,b:bs,m:d.m,y0:bs[0].position.y,hy:d.b[8].p[1],kn:d.b[9].p[1]}});return g};

const step=(g,sp,dt)=>{const u=g.userData,z=u.z,r=z.r;g.position.y=0;if(!r)return;const B=r.b,m=r.m,H=r.hy*g.scale.y,t=uT.value,w=z.w+=((sp>.15?1:0)-z.w)*Math.min(1,dt*6);z.A=(z.A||.3)+(Math.min(.60,.20+.115*sp)-(z.A||.3))*Math.min(1,dt*5);const A=z.A;u.ph+=sp*dt*1.5708/(H*Math.sin(A));
const s=Math.sin(u.ph)*w,c=Math.cos(u.ph)*w,kf=.62+.13*sp,kL=Math.pow(Math.max(0,-c),1.3)*kf,kR=Math.pow(Math.max(0,c),1.3)*kf,ar=Math.min(1.25,.55+.17*sp),br=Math.sin(t*1.5+z.o)*.012*(1-w);
B[m.BLu].rotation.x=s*A-kL*.40;B[m.BRu].rotation.x=-s*A-kR*.40;B[m.BLl].rotation.x=kL+.05*w;B[m.BRl].rotation.x=kR+.05*w;
B[m.FLu].rotation.x=-s*.42*ar-.04+br;B[m.FRu].rotation.x=s*.42*ar-.04+br;B[m.FLl].rotation.x=-.10-Math.max(0,s)*.42*ar;B[m.FRl].rotation.x=-.10-Math.max(0,-s)*.42*ar;
B[0].rotation.set(g===me&&fp?0:w*Math.min(.16,.012+.022*sp),s*.055,c*.018);B[0].position.y=r.y0-r.hy*(1-Math.cos(A*s))+br*.12;const lk=Math.sin(t*.4+z.o)*Math.sin(t*.23+z.o*2.1);B[m.neck].rotation.set(-B[0].rotation.x*.7+br,-s*.05+lk*.22*(1-w),0);B[m.head].rotation.set(lk*.05*(1-w),lk*.28*(1-w),0);
if(r.L){const d=g===me?0:Math.hypot(g.position.x-cam.position.x,g.position.z-cam.position.z),f=d>(z.f?12:14);if(f!=z.f){z.f=f;r.L[0].visible=!f;r.L[1].visible=f}/* 遠處的人不進近的影子圖 */const s=d<(z.sh?46:43);if(s!=z.sh){z.sh=s;r.L[1].castShadow=s}}};
