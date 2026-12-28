/* ======== 大地 ======== */
const LN=840,MK=new Uint8Array(LN*LN),GDp=new Float32Array(LN*LN).fill(8),GDs=new Float32Array(LN*LN).fill(8),GDw=new Float32Array(LN*LN).fill(8),LY=new Float32Array(LN*LN),HG=new Float32Array(421*421);
const grd=(A,n,x,z)=>{x=Math.max(0,Math.min(n-1.001,x));z=Math.max(0,Math.min(n-1.001,z));const i=x|0,j=z|0,f=x-i,g=z-j,k=j*n+i;return (A[k]*(1-f)+A[k+1]*f)*(1-g)+(A[k+n]*(1-f)+A[k+n+1]*f)*g};
{const stamp=(A,x0,x1,z0,z1,f)=>{for(let j=Math.max(0,Math.ceil(z0)+570);j<=Math.min(LN-1,z1+570);j++)for(let i=Math.max(0,Math.ceil(x0)+420);i<=Math.min(LN-1,x1+420);i++){const d=f(i-420,j-570),k=j*LN+i;if(d<A[k])A[k]=d}};
for(const s of SG)stamp(GDp,Math.min(s[0],s[2])-10,Math.max(s[0],s[2])+10,Math.min(s[1],s[3])-10,Math.max(s[1],s[3])+10,(x,z)=>segD(x,z,s)-s[4]/2);
for(const [a,b,r,k,q] of BLB)stamp(GDs,a-r-14,a+r+14,b-r-14,b+r+14,(x,z)=>Math.hypot(x-a,z-b)-r-k*wob(Math.atan2(z-b,x-a),q));
for(const [a,b,r] of RV)stamp(GDw,a-r-10,a+r+10,b-r-10,b+r+10,(x,z)=>Math.hypot(x-a,z-b)-r);
stamp(GDw,LAKE.x-24,LAKE.x+24,LAKE.z-24,LAKE.z+24,(x,z)=>Math.hypot(x-LAKE.x,z-LAKE.z)-LAKE.r+.4-.6*wob(Math.atan2(z-LAKE.z,x-LAKE.x),2.4));
stamp(GDw,EDEN.x-24,EDEN.x+24,EDEN.z-24,EDEN.z+24,(x,z)=>{const d=Math.hypot(x-EDEN.x,z-EDEN.z);return Math.max(d-12.9,6.6-d)});
for(let j=0;j<LN;j++)for(let i=0;i<LN;i++)if(Math.hypot(i-420-EDEN.x,j-570-EDEN.z)<6.3)GDw[j*LN+i]=6.6-Math.hypot(i-420-EDEN.x,j-570-EDEN.z);
for(let q=0;q<3;q++){const A=GDw.slice();for(let j=1;j<LN-1;j++)for(let i=1;i<LN-1;i++){const k=j*LN+i;if(A[k]>4.5||A[k]<-4)continue;GDw[k]=A[k]*.25+(A[k-1]+A[k+1]+A[k-LN]+A[k+LN])*.125+(A[k-LN-1]+A[k-LN+1]+A[k+LN-1]+A[k+LN+1])*.0625}}
const sv=RV.splice(0),sg=SG.splice(0);
for(let j=0;j<LN;j++)for(let i=0;i<LN;i++){const x=i-420,z=j-570,k=j*LN+i,c=grassR(Math.atan2(z-ZC,x))-Math.hypot(x,z-ZC);GDs[k]=Math.min(GDs[k],c-2.6);MK[k]=c>.5&&GDw[k]>.5&&GDs[k]>-.5&&free(x,z,-.75)?1:0}
/* 起伏：離河、建築、場景越遠越高 */
const n=421,D=new Float32Array(n*n);for(let j=0;j<n;j++)for(let i=0;i<n;i++){const x=i*2-420,z=j*2-570,a=Math.min(LN-1,i*2),b=Math.min(LN-1,j*2);D[j*n+i]=GDw[b*LN+a]>1.5&&GDs[b*LN+a]>1&&free(x,z,1.5)&&!(Math.abs(x)<17&&z>-26&&z<96)&&Math.hypot(x-BAB.x,z-BAB.z)>56&&Math.hypot(x+158,z+352)>21&&Math.hypot(x+154,z+392)>17?1e5:0}
for(let j=1;j<n;j++)for(let i=1;i<n-1;i++){const k=j*n+i;D[k]=Math.min(D[k],D[k-1]+2,D[k-n]+2,D[k-n-1]+2.83,D[k-n+1]+2.83)}for(let j=n-2;j>=0;j--)for(let i=n-2;i>0;i--){const k=j*n+i;D[k]=Math.min(D[k],D[k+1]+2,D[k+n]+2,D[k+n+1]+2.83,D[k+n-1]+2.83)}
for(let j=0;j<n;j++)for(let i=0;i<n;i++){const x=i*2-420,z=j*2-570,k=j*n+i,h=vns(x/64+3,z/64+8,1)*.58+vns(x/31,z/31,2)*.29+vns(x/14,z/14,3)*.13;HG[k]=9.5*sst(3,40,D[k])*Math.pow(h,1.25)}
for(let q=0;q<3;q++){const A=HG.slice();for(let j=1;j<n-1;j++)for(let i=1;i<n-1;i++){const k=j*n+i;HG[k]=A[k]*.36+(A[k-1]+A[k+1]+A[k-n]+A[k+n])*.12+(A[k-n-1]+A[k-n+1]+A[k+n-1]+A[k+n+1])*.04}}
RV.push(...sv);SG.push(...sg);
for(let j=0;j<LN;j++)for(let i=0;i<LN;i++){const x=i-420,z=j-570,k=j*LN+i,c=GDs[k]<4?grassR(Math.atan2(z-ZC,x))-Math.hypot(x,z-ZC):9,w=GDw[k];let y=grd(HG,421,i/2,j/2)-.5*sst(2.2,-1.6,c);if(Math.hypot(x-EDEN.x,z-EDEN.z)<7)y+=.42*sst(6.6,3.2,Math.hypot(x-EDEN.x,z-EDEN.z));if(w<1.8)y=Math.min(y,-.52+.52*sst(-1.2,1.8,w)-.38*sst(-1.2,-3.4,w));LY[k]=y}}
HL=(x,z)=>grd(LY,LN,x+420,z+570);WDf=(x,z)=>grd(GDw,LN,x+420,z+570);
gyO=(x,z)=>{const c=grassR(Math.atan2(z-ZC,x))-Math.hypot(x,z-ZC);return c<.2?Math.min(Math.max(bchY(x,z),HL(x,z)),0):HL(x,z)};
/* 遮罩與高度貼圖，給地面、草葉與花共用 */
const LU={uMk:{value:null},uHt:{value:null},uCm:{value:new T.Vector2()},uPl:{value:new T.Vector3()}};
{const e=v=>Math.max(0,Math.min(255,Math.round((v/16+.5)*255))),A=new Uint8Array(LN*LN*4),hf=(()=>{const f=new Float32Array(1),u=new Uint32Array(f.buffer);return v=>{f[0]=v;const x=u[0],s=x>>16&0x8000,m=x>>12&0x7ff,E=x>>23&0xff;if(E<103)return s;if(E>142)return s|0x7c00;if(E<113)return s|((m|0x800)>>(114-E))+((m|0x800)>>(113-E)&1);return (s|(E-112)<<10|m>>1)+(m&1)}})(),H=new Uint16Array(LN*LN);
for(let k=0;k<LN*LN;k++){A[k*4]=MK[k]*255;A[k*4+1]=e(GDp[k]);A[k*4+2]=e(GDs[k]);A[k*4+3]=e(GDw[k]);H[k]=hf(LY[k])}
const t=new T.DataTexture(A,LN,LN,T.RGBAFormat);t.minFilter=t.magFilter=T.LinearFilter;t.needsUpdate=true;LU.uMk.value=t;const h=new T.DataTexture(H,LN,LN,T.RedFormat,T.HalfFloatType);h.minFilter=h.magFilter=T.LinearFilter;h.needsUpdate=true;LU.uHt.value=h}
const TURF=`vec3 L3(vec3 c){return c*c*(c*.305+.682)+c*.0125;}
vec3 turfm(vec3 t,vec3 a,vec3 b){vec3 c=vec3(.142,.205,.050)*mix(vec3(1.),clamp(t/vec3(.3371,.2315,.0755),0.,2.4),.78);float dry=smoothstep(.50,.80,a.g*.62+b.g*.38),lu=smoothstep(.55,.28,a.b);c=mix(c,c*vec3(1.58,1.15,.80),dry*.72);c=mix(c,c*vec3(.70,.90,.84),lu*.6);return c*(.80+.42*b.b);}
`;
M.grass=new T.MeshStandardMaterial({color:'#fff',roughness:1});M.grass.onBeforeCompile=S=>{Object.assign(S.uniforms,LU,{uT,tG:{value:tx('turf')},tGn:{value:tx('turf_n')},tP:{value:tx('path')},tPn:{value:tx('path_n')},tS:{value:tx('sand')},tSn:{value:tx('sand_n')}});
S.vertexShader='varying vec3 vW;varying vec3 vN;\n'+S.vertexShader.replace('#include <begin_vertex>',WP+'\nvN=mat3(modelMatrix)*objectNormal;');
S.fragmentShader='varying vec3 vW;varying vec3 vN;uniform float uT;uniform sampler2D tG,tGn,tP,tPn,tS,tSn,uMk;\n'+TURF+S.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
vec2 w=vW.xz;vec4 mk=texture2D(uMk,(w+vec2(420.5,570.5))/840.);vec3 mA1=texture2D(uMc,w*.0045).rgb,mA2=texture2D(uMc,w*.031+.3).rgb,mA3=texture2D(uMc,w*.19).rgb;
float nz=(mA3.g-.5)*1.5+(mA3.b-.5)*.9,pd=(mk.g-.5)*16.+nz*.62,sd=(mk.b-.5)*16.+nz*1.1,wd=(mk.a-.5)*16.;
vec3 g0=L3(texture2D(tG,w/3.2).rgb),g1=L3(texture2D(tG,w*.0531+.37).rgb),gc=turfm(mix(g0,g1,.45),mA1,mA2)*(.90+.22*mA3.b);{float gd=length(vViewPosition);gc*=mix(1.,mix(.74,1.,smoothstep(5.,24.,gd)),smoothstep(.35,.8,mk.r)*smoothstep(.0,.7,pd)*smoothstep(.3,1.2,sd));}
float fp=smoothstep(.34,-.30,pd),fs=max(smoothstep(.45,-.55,sd),smoothstep(1.5,.55,wd+nz*.7)),wt=smoothstep(.75,.0,wd+nz*.2);
vec3 pc=L3(texture2D(tP,w/3.).rgb)/vec3(.5415,.2668,.0978),pq=L3(texture2D(tP,w*.057+.4).rgb)/vec3(.5415,.2668,.0978);pc=vec3(.345,.245,.140)*mix(vec3(1.),clamp(mix(pc,pq,.35),0.,2.4),.85)*(.80+.4*mA2.b);pc*=mix(.72,1.,smoothstep(.1,-.9,pd));
vec3 zc=L3(texture2D(tS,w/3.4).rgb)/vec3(.4353,.3303,.1406);zc=vec3(.475,.385,.250)*mix(vec3(1.),clamp(zc,0.,2.2),.8)*(.86+.28*mA2.g);zc*=mix(1.,.46,wt);
/* 草與土交界：先露出枯草與泥土 */
gc=mix(gc,mix(gc,pc,.55),smoothstep(1.5,.1,pd)*.55);
diffuseColor.rgb=mix(mix(gc,zc,fs),pc,fp*(1.-fs));
vec3 gn=texture2D(tGn,w/3.2).rgb,pn=texture2D(tPn,w/3.).rgb,zn=texture2D(tSn,w/3.4).rgb,tn=mix(mix(gn,zn,fs),pn,fp*(1.-fs));`)
.replace('#include <roughnessmap_fragment>','float roughnessFactor=clamp(mix(.62+tn.b*.5,.34,wt*fs),.05,1.);')
.replace('#include <normal_fragment_maps>',`{vec3 wn=normalize(normalize(vN)+vec3(tn.x-.5,0.,tn.y-.5)*1.9*smoothstep(130.,14.,length(vViewPosition)));normal=normalize((viewMatrix*vec4(wn,0.)).xyz);}`)};M.grass.customProgramCacheKey=()=>'s-turf';
/* 地形網格：平地 4 公尺一格，水邊與岸線 1 公尺一格 */
{const P=[],N=[],ix=[],id=new Map(),nr=(x,z)=>{const e=1,a=HL(x-e,z)-HL(x+e,z),b=HL(x,z-e)-HL(x,z+e),l=Math.hypot(a,2*e,b);return [a/l,2*e/l,b/l]},cw=LN/4,Cz=new Uint8Array(cw*cw),cz=(a,b)=>a>=0&&b>=0&&a<cw&&b<cw&&Cz[b*cw+a],vt=(i,j)=>{const k=j*LN+i;let v=id.get(k);if(v==null){v=P.length/3;id.set(k,v);let y=LY[k];const a=i>>2,b=j>>2,e=i&3,f=j&3;if(!e&&f&&(cz(a,b)||cz(a-1,b)))y=LY[b*4*LN+i]*(1-f/4)+LY[(b*4+4)*LN+i]*f/4;else if(!f&&e&&(cz(a,b)||cz(a,b-1)))y=LY[j*LN+a*4]*(1-e/4)+LY[j*LN+a*4+4]*e/4;P.push(i-420,y,j-570);N.push(...nr(i-420,j-570))}return v},tq=(a,b,c,d)=>{if(Math.abs(P[a*3+1]-P[c*3+1])<Math.abs(P[b*3+1]-P[d*3+1]))ix.push(a,d,c,a,c,b);else ix.push(a,d,b,b,d,c)},Q=(i,j,s)=>tq(vt(i,j),vt(i+s,j),vt(i+s,j+s),vt(i,j+s)),
SB=new Uint8Array(LN*LN),cr=(a,b,c,d,t)=>b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a))),hs=(x,z)=>{const i=Math.floor(x),j=Math.floor(z),f=x-i,g=z-j,R=[];for(let q=-1;q<3;q++){const k=(j+q)*LN+i;R.push(cr(LY[k-1],LY[k],LY[k+1],LY[k+2],f))}return cr(...R,g)},id3=new Map(),
v3=(i,j,a,b)=>{if(a%3==0&&b%3==0)return vt(i+a/3,j+b/3);const X=i*3+a,Z=j*3+b,k=Z*4096+X;let v=id3.get(k);if(v!=null)return v;const x=X/3,z=Z/3;let y;const ln=(p,q,t)=>P[p*3+1]*(1-t)+P[q*3+1]*t;if(b%3==0&&!(SB[(j+(b?1:0))*LN+i]&&SB[(j+(b?1:0)-1)*LN+i]))y=ln(vt(i,j+b/3),vt(i+1,j+b/3),a/3);else if(a%3==0&&!(SB[j*LN+i+(a?1:0)]&&SB[j*LN+i+(a?1:0)-1]))y=ln(vt(i+a/3,j),vt(i+a/3,j+1),b/3);else y=hs(x,z);v=P.length/3;id3.set(k,v);P.push(x-420,y,z-570);N.push(...nr(x-420,z-570));return v},
Q1=(i,j)=>{if(!SB[j*LN+i])return Q(i,j,1);for(let b=0;b<3;b++)for(let a=0;a<3;a++)tq(v3(i,j,a,b),v3(i,j,a+1,b),v3(i,j,a+1,b+1),v3(i,j,a,b+1))};
const co=(i,j)=>grassR(Math.atan2(j-570-ZC,i-420))-Math.hypot(i-420,j-570-ZC);
const cel=[];for(let j=0;j<LN-4;j+=4)for(let i=0;i<LN-4;i+=4){const c=[co(i,j),co(i+4,j),co(i,j+4),co(i+4,j+4)],lo=Math.min(...c),hi=Math.max(...c);if(hi<-3)continue;let f=lo<4;if(!f)for(let b=0;b<=4&&!f;b+=2)for(let a=0;a<=4&&!f;a+=2)f=GDw[(j+b)*LN+i+a]<4.5;if(!f)Cz[(j>>2)*cw+(i>>2)]=1;cel.push([i,j,f,lo])}
for(const [i,j,f,lo] of cel)if(f)for(let b=0;b<4;b++)for(let a=0;a<4;a++)if(i>2&&j>2&&i<LN-8&&j<LN-8&&(lo>4||co(i+a,j+b)>-2.5)){const k=(j+b)*LN+i+a,h=[LY[k],LY[k+1],LY[k+LN],LY[k+LN+1]];if(Math.min(...h)<WL+.10&&Math.max(...h)>WL-.10&&GDw[k]<3)SB[k]=1}
for(const [i,j,f,lo] of cel){if(!f){Q(i,j,4);continue}for(let b=0;b<4;b++)for(let a=0;a<4;a++)if(lo>4||co(i+a,j+b)>-2.5)Q1(i+a,j+b)}
const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('normal',new T.Float32BufferAttribute(N,3));g.setIndex(ix);const e=new T.Mesh(g,M.grass);e.receiveShadow=true;sc.add(e);
/* 沙灘：環狀，河口順著往下切 */
const A=1440,B=[-5,-2.5,0],pb=[],ib=[],rows=22;for(let a=0;a<=A;a++){const t=a/A*TAU2,r0=grassR(t)-4,r1=sandR(t)+22;for(let k=0;k<=rows;k++){const r=r0+(r1-r0)*Math.pow(k/rows,1.1),x=Math.cos(t)*r,z=ZC+Math.sin(t)*r;let y=bchY(x,z);if(Math.abs(x)<420&&z>-570&&z<268){const w=WDf(x,z);if(w<1.2&&grassR(t)-r<6)y-=.30*sst(1.2,-1.4,w)}pb.push(x,y,z)}}
for(let a=0;a<A;a++)for(let k=0;k<rows;k++){const q=a*(rows+1)+k,w=q+rows+1;ib.push(q,w,q+1,w,w+1,q+1)}const h=new T.BufferGeometry();h.setAttribute('position',new T.Float32BufferAttribute(pb,3));h.setIndex(ib);h.computeVertexNormals();const m=new T.Mesh(h,shoreM);m.receiveShadow=true;sc.add(m)}

BBD[2]=br0;SG.length-=SGB.length;
const tr=[],a1=[],a2=[],a3=[],a4=[],fr=[[],[]],cyp=[],pt=[],pl=[],bu=[[],[],[]];for(const [k,q] of BUP)bu[k].push(q);
const VW=Object.values(spots).map(q=>q.at);for(let i=0;i<9000&&JC.length<44;i++){const kk=i%3?1:.5,x=(rnd()*2-1)*R*kk,z=ZC+(rnd()*2-1)*R*kk+(kk<1?100:0);if(!free(x,z,5)||rounds.some(r=>Math.hypot(x-r[0],z-r[1])<r[2]+12)||Math.hypot(x,z+69)<74||Math.hypot(x-LAKE.x,z-LAKE.z)<27||Math.hypot(x-FIRE.x,z-FIRE.z)<24||Math.hypot(x-GARDEN.x,z-GARDEN.z)<23||Math.abs(x-100)<36&&Math.abs(z+30)<46||Math.abs(x)<19&&z>-25&&z<100||VW.some(([a,b,q])=>{const f=(x-a)*Math.sin(q)+(z-b)*Math.cos(q),w=Math.abs((x-a)*Math.cos(q)-(z-b)*Math.sin(q));return Math.hypot(x-a,z-b)<15||f>0&&f<70&&w<16}))continue;JC.push([x,HL(x,z),z,.72+rnd()*.32]);rounds.push([x,z,.9,9])}
for(let i=0;i<14000&&TR.length+cyp.length+pt.length<860;i++){const kk=i%3?1:.42,x=(rnd()*2-1)*R*kk,z=ZC+(rnd()*2-1)*R*kk+(kk<1?110:0);if(!free(x,z,1.5)||rounds.some(r=>Math.hypot(x-r[0],z-r[1])<r[2]+(r[3]||3))||Math.abs(x)<15&&z>-25&&z<66||VW.some(([a,b,q])=>{const f=(x-a)*Math.sin(q)+(z-b)*Math.cos(q),w=Math.abs((x-a)*Math.cos(q)-(z-b)*Math.sin(q));return Math.hypot(x-a,z-b)<9||f>0&&f<42&&w<7}))continue;const s=.8+rnd()*.8,k=rnd(),D=Math.hypot(x,z-ZC),wet=RV.some(r=>Math.hypot(x-r[0],z-r[1])<9);rounds.push([x,z,.75,6]);
  const Y=HL(x,z)-.05;if(D>R-26&&k<.75||wet&&k<.3){const h=9*s;pt.push([x,h/2+Y,z,1.35*s,h]);for(let q=0;q<11;q++)pl.push([x,h+Y,z,2.0*s,q*.571+x,.2+(q%3)*.24])}
  else if(k>.9){cyp.push([x,5.9*s+Y,z,1.25*s,11*s]);tr.push([x,.4+Y,z,.8*s,.4])}
  else TR.push([x,z,rnd(),k<.28?0:k<.52?1:k<.74?2:3,0,Y])}
for(let i=0;i<1900;i++){const x=(rnd()*2-1)*R,z=ZC+(rnd()*2-1)*R;if(free(x,z,.3)&&Math.hypot(x,z-58)>10)bu[i%3].push([x,.35,z,.6+rnd()*.6,.5+rnd()*.35,HL(x,z)])}
BBD[2]=35;SG.push(...SGB);{const hit=(x,z)=>SGB.some(s=>segD(x,z,s)<s[4]/2+1.6)||Math.hypot(x+166,z+345)<15||Math.hypot(x+156,z+392)<13,un=(x,z)=>{const i=rounds.findIndex(r=>r[0]==x&&r[1]==z);if(i>=0)rounds.splice(i,1)};for(const [A,j] of [[TR,1],[cyp,2],[pt,2],[JC,2],[bu[0],2],[bu[1],2],[bu[2],2]])for(let i=A.length-1;i>=0;i--)if(hit(A[i][0],A[i][j])){un(A[i][0],A[i][j]);A.splice(i,1)}}
MTF();for(const q of MTB)q[0]=='b'?bu[q[1]].push(q[2]):q[0]=='c'?cyp.push(q[1]):TR.push(q[1]);
const kD=jget('ark'),kN=tx('ark_n',0,false);
const arkCov=(D,im,rd,kx)=>{
