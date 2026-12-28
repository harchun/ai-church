/* ---------------- 一、過紅海 ---------------- */
const seaU={uS:SEA.U,uT},wallG=(()=>{const A=230,B=46,p=[],ix=[];for(let i=0;i<=A;i++)for(let j=0;j<=B;j++)p.push(i/A*SEA.L,j/B,0);for(let i=0;i<A;i++)for(let j=0;j<B;j++){const a=i*(B+1)+j,b=a+B+1;ix.push(a,b,a+1,b,b+1,a+1)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);return g})(),
/* 海分開的剖面：s 0–.6 是朝路的水牆，.6–.72 捲起的浪頭，之後往外落回海面 */
SG0=`const float L=250.,W=11.;float opn(float l,float s){float v=clamp((s*1.3-l/L)*5.,0.,1.);return v*v*(3.-2.*v);}
float flr(float l){return l<16.?-.05:l>L-26.?.12:-.05-11.5*pow(max(sin(3.14159*(l-16.)/(L-42.)),0.),.75);}
float env1(float l){return smoothstep(-1.,25.,l)*(1.-smoothstep(L-58.,L-27.,l));}
float topY(float l,float o,float e,float t){return -1.15+(14.2*e+.5)*o+(sin(l*.13+t*.55)*.85+sin(l*.31-t*.9)*.5+sin(l*.83+t*1.7)*.22)*o*e;}
vec2 prof(float l,float s,float o,float e,float t){float f=flr(l),tp=topY(l,o,e,t),w,y;
if(s<.6){float k=s/.6;y=mix(f-.6,tp,k);w=W+(sin(k*3.1416)*1.5-pow(k,5.)*2.7-pow(1.-k,5.)*1.5+(sin(l*.23+y*.24-t*.7)*.55+sin(l*.61-y*.5+t*1.2)*.26+sin(l*1.45+y*1.1-t*2.1)*.10)*sin(k*2.9))*max(e,.12);}
else if(s<.72){float k=(s-.6)/.12,a=k*3.0;y=tp+sin(a)*.95*e;w=W+(-2.7+(1.-cos(a))*1.55)*max(e,.12);}
else{float k=(s-.72)/.28;y=mix(-1.3,tp+.13*e,pow(1.-k,2.5))+(sin(l*.35+k*9.-t*1.1)*.35+sin(l*.9-k*17.+t*1.6)*.14)*e*sin(k*3.1416);w=W+.4*e+k*50.;}
return vec2(w*o,y);}
`,wallM=(sd,bk)=>{const m=new T.ShaderMaterial({side:T.DoubleSide,transparent:!bk,depthWrite:!!bk,fog:true,uniforms:{...T.UniformsUtils.clone(T.UniformsLib.fog),...seaU,...SKU,...WU,uFs:GU.uFs,uFd:GU.uFd,tW:{value:tx('water_n')},sd:{value:sd},bk:{value:bk}},vertexShader:SG0+`uniform float uS,uT,sd,bk;varying vec3 vW,vN;varying float vs,vl,vo,vy,vt,vw;
#include <fog_pars_vertex>
vec3 P(float l,float s){float o=opn(l,uS),e=env1(l);vec2 q=prof(l,s,o,e,uT);if(bk>.5&&bk<1.5){q.y=min(q.y,mix(-1.3,topY(l,o,e,uT),.50)-.7);q.x=(W+11.)*o;}return vec3(q.x*sd,q.y,l);}
void main(){float l=position.x,s=position.y;vec3 a=P(l,s),b=P(l+.4,s)-P(l-.4,s),c=P(l,min(1.,s+.01))-P(l,max(0.,s-.01));vec3 n=normalize(cross(b,c)+vec3(0.,1e-5,0.));vs=s;vl=l;vo=opn(l,uS);vw=abs(a.x);vy=a.y-flr(l);vt=topY(l,vo,env1(l),uT);
vec2 D=vec2(-.1593,.9872),N=vec2(.9872,.1593),q=vec2(${SEA.o.map(v=>v.toFixed(2))})+D*a.z+N*a.x;vN=vec3(n.x*N.x+n.z*D.x,n.y,n.x*N.y+n.z*D.y);vW=vec3(q.x,a.y,q.y);vec4 mvPosition=viewMatrix*vec4(vW,1.);gl_Position=projectionMatrix*mvPosition;
#include <fog_vertex>
}`,fragmentShader:SKF+`uniform float uT,bk,sd;uniform vec3 uSe,uLt;uniform sampler2D tW;varying vec3 vW,vN;varying float vs,vl,vo,vy,vt,vw;
#include <fog_pars_fragment>
void main(){if(vo<.01||(bk>.5&&bk<1.5&&vs>.6)||(bk>1.5&&vs<.655)||(bk<.5&&vs>.70))discard;vec3 V=normalize(cameraPosition-vW),n0=normalize(vN);float under=0.;if(n0.y<0.&&vs>.6)n0=-n0;if(dot(n0,V)<0.){if(vs>.6)under=1.;n0=-n0;}float dV=length(cameraPosition-vW),fa=1./(1.+dV*.012),hy=max(vt-vW.y,0.);vec3 Tn=vec3(-.1593,0.,.9872),Bn=normalize(cross(n0,Tn));if(Bn.y<0.)Bn=-Bn;
vec2 q=vec2(vl,vW.y);float fr=vo*(1.-vo)*4.;
/* 牆面：水往下瀉，底下又往上湧 */
vec2 a1=texture2D(tW,q/vec2(9.,14.)+vec2(.010,.075)*uT).rg-.5,a2=texture2D(tW,q.yx/vec2(7.,3.1)+vec2(.21,-.013)*uT).rg-.5,a3=texture2D(tW,q/vec2(31.,37.)-vec2(.006,.021)*uT).rg-.5;
float w1=texture2D(tW,vec2(vl/3.3,vW.y/21.+uT*.105)).b,w2=texture2D(tW,vec2(vl/7.9+.3,vW.y/43.+uT*.062)).b,w3=texture2D(tW,q/5.3+vec2(.02,.05)*uT).b,nz=texture2D(tW,q/67.+uT*.004).g;
vec3 L=uLt*.55+Ca*.55,Lr=uLt;
if(bk<1.5){
vec2 sl=(a1*.75+a2.yx*.42)*fa+a3*.95;vec3 n=normalize(n0+Tn*sl.x+Bn*sl.y);float nv=max(dot(n,V),0.);
vec2 pv=vec2(dot(V,Tn),dot(V,Bn))/max(dot(V,n0),.28);vec2 q2=q-pv*2.6+sl*1.5,q3=q-pv*6.5+sl*3.;
/* 光從浪頭透下來：越深越暗越青 */
float pth=1.2+hy*.62+(nz-.5)*7.+(bk>.5?7.:0.);vec3 tr=exp(-vec3(.42,.105,.080)*max(pth,.4));
float ray=texture2D(tW,vec2((vl+hy*.5)/29.+uT*.003,.13+uT*.004)).b*.6+texture2D(tW,vec2((vl+hy*.42)/11.-uT*.005,.6)).b*.4;
vec3 c=L*tr*(.42+1.5*ray*ray*exp(-hy*.05));
float ca=min(texture2D(tW,q2/6.1+uT*.021).b,texture2D(tW,q2.yx/4.7-uT*.018).b),cb=min(texture2D(tW,q3/9.7-uT*.012).b,texture2D(tW,q3.yx/8.3+uT*.014).b);
c+=L*vec3(.30,.86,.82)*(ca*1.05+cb*.8)*exp(-hy*.115)*(.35+ray);
/* 上緣薄，日光穿透 */
c+=Lr*vec3(.20,.62,.55)*exp(-hy*.55)*(.35+.65*pow(max(dot(-V,Sd),0.),2.))*.8;
if(bk>.5){c=L*exp(-vec3(.42,.105,.080)*(4.4+hy*.60))*(.40+1.5*ray);gl_FragColor=vec4(c,1.);
#include <fog_fragment>
return;}
vec3 r=reflect(-V,n);vec2 Nw=vec2(.9872,.1593);float hb=vW.y+r.y/max(abs(dot(r.xz,Nw)),.12)*20.;vec3 opp=L*exp(-vec3(.42,.105,.080)*(3.+max(vt-hb,0.)*.62))*.5,rf=mix(opp,skyc(normalize(vec3(r.x,max(r.y,.02),r.z)),0.),smoothstep(vt-3.,vt+2.,hb));
float F=.02+.98*pow(1.-nv,5.);c=mix(c,rf,min(F,.75));vec3 H=normalize(Sd+V);c+=Lr*pow(max(dot(n,H),0.),220.)*3.5*smoothstep(12.,1.,hy);
/* 浪花：浪頭、往下瀉的水簾、牆腳 */
float veil=smoothstep(.36,.78,w1*.62+w2*.55)*exp(-hy*.17),cr=smoothstep(2.2+2.6*w2,.1,hy+(1.-w1)*1.2),ft=smoothstep(1.5+2.2*w2,.05,vy+(1.-w1)*.7);
float fo=clamp(veil*.62+cr*.9+ft*.85+fr*smoothstep(.2,.65,w3)*.8,0.,1.)*(.55+.45*w3);
c=mix(c,L*vec3(.92,1.,1.02)*(.62+.38*w3),fo*.92);
float al=mix(.74,.93,smoothstep(.2,.95,F+hy*.012));al=max(al,fo);al*=smoothstep(.02,.22,vo);gl_FragColor=vec4(c,al);
}else if(under>.5){vec3 c=L*exp(-vec3(.42,.105,.080)*(1.2+max(vw-11.5,0.)*.40+hy*.34))*(.50+1.1*w3);gl_FragColor=vec4(c,1.);}else{
/* 背海的一面：還是海水，只有浪頭附近有白沫 */
vec2 w=vW.xz,n1=texture2D(tW,w/9.+vec2(.030,.018)*uT).rg-.5,n2=texture2D(tW,w.yx/3.7-vec2(.026,.034)*uT).rg-.5,n3=texture2D(tW,w/47.+vec2(-.004,.006)*uT).rg-.5;vec2 s2=(n1*.30+n2*.17)*fa+n3*.30;vec3 n=normalize(n0+vec3(-s2.x,0.,-s2.y));float nv=max(dot(n,V),0.),ds=max(vw-W1,0.);
float thin=exp(-ds*.30)*exp(-max(vt-vW.y,0.)*.5);vec3 c=uSe*1.15+L*vec3(.004,.030,.040)+L*vec3(.03,.20,.20)*thin+Lr*vec3(.10,.42,.38)*thin*pow(max(dot(-V,Sd),0.),2.);
vec3 r=reflect(-V,n);r.y=max(r.y,.02);float F=(.02+.98*pow(1.-nv,5.));c=mix(c,skyc(normalize(r),0.),min(F,.82));c+=Lr*pow(max(dot(n,normalize(Sd+V)),0.),260.)*2.2;
float f1=texture2D(tW,vec2(vl/8.3,(ds-uT*1.5)/25.)).b,f2=texture2D(tW,vec2(vl/3.1+.4,(ds-uT*2.3)/13.)).b;float fo=smoothstep(.40,.80,f1*.6+f2*.5+exp(-ds*.55)*.75)*exp(-ds*.13)*.95;fo=max(fo,fr*smoothstep(.3,.7,f2)*.7);
c=mix(c,L*(.62+.38*f2),clamp(fo,0.,1.)*.92);if(vo<.1)discard;gl_FragColor=vec4(c,1.);}
#include <fog_fragment>
}`.replace('W1','(11.+.5)')});return m},
seaG=new T.Group();seaG.visible=false;sc.add(seaG);
for(const s of [-1,1])for(const b of [1,2,0]){const e=new T.Mesh(wallG,wallM(s,b));e.frustumCulled=false;e.renderOrder=b?0:3;seaG.add(e)}
/* 浪頭的水霧、牆腳的霧氣、飛落的水珠 */
SCL.push(()=>{const N=300,M=130,n=N+M,A=new Float32Array(n*4);for(let i=0;i<n;i++){A[i*4]=i<N?6+(i*.61803%1)*222:16+(i*.75488%1)*206;A[i*4+1]=i%2?1:-1;A[i*4+2]=(i*.41421)%1;A[i*4+3]=i<N?0:1}
const e=new T.Mesh(QG(n,[['iA',A,4]]),new T.ShaderMaterial({transparent:true,depthWrite:false,fog:true,uniforms:{...T.UniformsUtils.clone(T.UniformsLib.fog),...seaU,uLt:WU.uLt,Ca:SKU.Ca,uFs:GU.uFs,uFd:GU.uFd},vertexShader:SG0+`attribute vec4 iA;varying vec2 q;varying float k,sd2;uniform float uS,uT;
#include <fog_pars_vertex>
void main(){float h1=fract(sin(iA.x*91.7)*437.5),ty=iA.w,L1=fract(uT*(ty>.5?.05:.13+h1*.10)+iA.z),l=iA.x+(h1-.5)*3.+L1*2.,o=opn(l,uS),e=env1(l),f1=o*(1.-o)*4.;sd2=iA.z*31.;q=vec2(position.x,position.y-1.);
vec2 pr=prof(l,ty>.5?.02:.66,o,e,uT);float s=ty>.5?3.2+3.2*L1:(1.1+2.4*h1)*(.6+1.5*L1);pr.y+=ty>.5?.7+L1*1.4:L1*(3.2+2.4*h1)-L1*L1*3.4+.2;pr.x+=ty>.5?-1.2-L1*2.2:(h1-.35)*3.6*L1;k=smoothstep(0.,.16,L1)*pow(1.-L1,1.3)*o*max(e,.1)*(ty>.5?.14:.42+.6*f1);
vec2 D=vec2(-.1593,.9872),N=vec2(.9872,.1593),p2=vec2(${SEA.o.map(v=>v.toFixed(2))})+D*l+N*pr.x*iA.y;vec4 mvPosition=viewMatrix*vec4(p2.x,pr.y,p2.y,1.);mvPosition.xy+=q*s;k*=smoothstep(1.5,7.,-mvPosition.z);gl_Position=projectionMatrix*mvPosition;
#include <fog_vertex>
}`,fragmentShader:FNZ+`varying vec2 q;varying float k,sd2;uniform float uT;uniform vec3 uLt,Ca;
#include <fog_pars_fragment>
void main(){float r=length(q);if(r>1.||k<.004)discard;float n=fn(q*2.3+vec2(sd2,uT*.5))*.6+fn(q*5.3+vec2(sd2*2.,uT*.9))*.4;float a=smoothstep(1.,.1,r+(n-.5)*1.1)*smoothstep(1.,.55,r)*k;gl_FragColor=vec4(uLt*.50+Ca*.5,a);
#include <fog_fragment>
}`}));e.frustumCulled=false;e.renderOrder=5;seaG.add(e);
const Q=1500,B=new Float32Array(Q*4);for(let i=0;i<Q;i++)B.set([8+(i*.61803%1)*218,i%2?1:-1,(i*.41421)%1,(i*.75488)%1],i*4);const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(new Float32Array(Q*3),3));g.setAttribute('iA',new T.Float32BufferAttribute(B,4));
const d=new T.Points(g,new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{...seaU,uLt:WU.uLt,px:WU.px},vertexShader:SG0+`attribute vec4 iA;varying float k;uniform float uS,uT,px;void main(){float t=1.9+iA.w*.8,L1=fract(uT/t+iA.z)*t,l=iA.x+sin(iA.z*40.)*2.,o=opn(l,uS),e=env1(l);vec2 pr=prof(l,.60,o,e,uT);pr.x-=(.6+2.2*iA.w)*L1;pr.y+=(1.2+iA.z*2.)*L1-4.9*L1*L1;k=o*e*step(flr(l),pr.y)*.75;
vec2 p2=vec2(${SEA.o.map(v=>v.toFixed(2))})+vec2(-.1593,.9872)*l+vec2(.9872,.1593)*pr.x*iA.y;vec4 m=viewMatrix*vec4(p2.x,pr.y,p2.y,1.);gl_Position=projectionMatrix*m;gl_PointSize=clamp((.03+.05*iA.w)/max(-m.z*px,1e-4),1.,14.);k*=smoothstep(130.,30.,-m.z);}`,fragmentShader:`varying float k;uniform vec3 uLt;void main(){vec2 q=gl_PointCoord*2.-1.;float r=dot(q,q);if(r>1.||k<.01)discard;gl_FragColor=vec4(uLt*(.55+.5*(1.-r)),k*(1.-r*.6));}`}));d.frustumCulled=false;d.renderOrder=6;seaG.add(d)});
/* 海床：沙紋、礁石、海草、貝殼、一只長了珊瑚的古車輪 */
{const A=130,B=26,p=[],ix=[],hw=25;for(let i=0;i<=A;i++)for(let j=0;j<=B;j++){const l=3+i/A*(SEA.L-6),w=(j/B*2-1)*hw,[x,z]=seaP(l,w),m=cl01((l-14)/20)*cl01((SEA.L-30-l)/20);p.push(x,seaY(l)-.03+(Math.sin(l*2.1+Math.sin(w*.8)*1.6)*.05+Math.sin(w*.9+l*.13)*.1-.06)*m+Math.max(0,Math.abs(w)-10)*.12*m,z)}for(let i=0;i<A;i++)for(let j=0;j<B;j++){const a=i*(B+1)+j,b=a+B+1;ix.push(a,a+1,b,b,a+1,b+1)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);g.computeVertexNormals();{const q=g.attributes.position,c=new Float32Array(q.count*3);for(let i=0;i<q.count;i++){const w=Math.abs(sea2(q.getX(i),q.getZ(i))[1]),l=sea2(q.getX(i),q.getZ(i))[0],k=cl01((w-4.5)/6.5)*cl01((l-10)/20)*cl01((SEA.L-28-l)/20),v=1-.52*k;c.set([v,v*(1-.02*k),v*(1+.03*k)],i*3)}g.setAttribute('color',new T.BufferAttribute(c,3))}const e=new T.Mesh(g,detail(mt('#a08358',{side:T.DoubleSide,roughness:.46,vertexColors:true}),'sand'));e.receiveShadow=true;seaG.add(e);
const I=(g,m,L0,sh)=>{const o=new T.Object3D(),K={};for(const q of L0){const k=Math.floor(q[0]/34);(K[k]=K[k]||[]).push(q)}for(const k in K){const L=K[k],e=new T.InstancedMesh(g,m,L.length);L.forEach((q,i)=>{const [x,z]=seaP(q[0],q[1]);o.position.set(x,seaY(q[0])+q[2],z);o.scale.set(q[3],q[4],q[5]);o.rotation.set(q[7]||0,q[6],q[8]||0);o.updateMatrix();e.setMatrixAt(i,o.matrix)});e.receiveShadow=true;e.frustumCulled=false;seaG.add(e);const [x,z]=seaP((+k+.5)*34,0);(SEA.rf=SEA.rf||[]).push([e,x,z,sh])}};
const edge=(n,f)=>Array.from({length:n},(_,i)=>{const l=26+R2()*(SEA.L-70),w=(R2()<.5?-1:1)*(5.5+R2()*5.5);return f(l,w,i)});
{const g=new T.SphereGeometry(1,14,10),q=g.attributes.position;for(let i=0;i<q.count;i++){const k=1+.22*Math.sin(q.getX(i)*4+q.getZ(i)*3)+.13*Math.sin(q.getY(i)*7+q.getX(i)*5);q.setXYZ(i,q.getX(i)*k,q.getY(i)*k*.7,q.getZ(i)*k)}g.computeVertexNormals();I(g,detail(mt('#6d6a5e'),'slab'),edge(95,(l,w,i)=>{const s=.18+Math.pow(R2(),3)*1.3;return [l,w,0,s*1.2,s,s,i*2.1]}),1)}
for(let i=0;i<436;i++)R2();
/* 海床上的珊瑚、海綿、海草、海星、貝殼 */
{const cr=(a,b,c)=>a.map((v,i)=>v+(b[i]-v)*c),RG=(()=>{let s=71;return()=>(s=(s*16807)%2147483647)/2147483647})(),
TB=()=>({p:[],n:[],c:[],i:[]}),FIN=B=>{const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(B.p,3));g.setAttribute('normal',new T.Float32BufferAttribute(B.n,3));g.setAttribute('color',new T.Float32BufferAttribute(B.c,3));g.setIndex(B.i);return g},
/* 一段彎曲的枝：P 控制點，r 粗細，色由底到頂 */
limb=(B,P,r0_,r1_,S,c0,c1,k0,k1,flat=1,bump=0)=>{const N=P.length,o=B.p.length/3;let u=null;for(let i=0;i<N;i++){const a=P[Math.max(0,i-1)],b=P[Math.min(N-1,i+1)],d=V3(b[0]-a[0],b[1]-a[1],b[2]-a[2]).normalize();if(!u){u=Math.abs(d.y)>.9?V3(1,0,0):V3(0,1,0)}u=u.clone().addScaledVector(d,-u.dot(d)).normalize();const v=d.clone().cross(u),t=i/(N-1),R=(r0_+(r1_-r0_)*t),C_=cr(c0,c1,k0+(k1-k0)*t);for(let j=0;j<S;j++){const q=j/S*TAU,x=Math.cos(q),y=Math.sin(q)*flat,w=R*(1+bump*(((i*7+j*5)%4)/3-.5)),n=u.clone().multiplyScalar(x).addScaledVector(v,y/flat*(flat<1?1.6:1)).normalize();B.p.push(P[i][0]+(u.x*x+v.x*y)*w,P[i][1]+(u.y*x+v.y*y)*w,P[i][2]+(u.z*x+v.z*y)*w);B.n.push(n.x,n.y,n.z);const s=.86+.28*(((i*13+j*11)%7)/6);B.c.push(C_[0]*s,C_[1]*s,C_[2]*s)}}
for(let i=0;i<N-1;i++)for(let j=0;j<S;j++){const a=o+i*S+j,b=o+i*S+(j+1)%S;B.i.push(a,b,a+S,b,b+S,a+S)}const e=P[N-1],pv=P[N-2],d=V3(e[0]-pv[0],e[1]-pv[1],e[2]-pv[2]).normalize(),k=B.p.length/3;B.p.push(e[0]+d.x*r1_*.9,e[1]+d.y*r1_*.9,e[2]+d.z*r1_*.9);B.n.push(d.x,d.y,d.z);const q=cr(c0,c1,k1);B.c.push(q[0]*1.1,q[1]*1.1,q[2]*1.1);for(let j=0;j<S;j++)B.i.push(o+(N-1)*S+j,o+(N-1)*S+(j+1)%S,k)},
L=h=>{const q=C(h);return [q.r,q.g,q.b]},
/* 鹿角珊瑚：一再分叉 */
stag=(c0,c1,sp,lv)=>{const B=TB(),A=L(c0),Z=L(c1),go=(p,d,r,l,k)=>{const P=[p];let q=p.slice(),v=d.clone();for(let i=0;i<3;i++){v.add(V3((RG()-.5)*.4,.18,(RG()-.5)*.4)).normalize();q=[q[0]+v.x*l/3,q[1]+v.y*l/3,q[2]+v.z*l/3];P.push(q)}limb(B,P,r,r*.66,k>1?6:5,A,Z,1-k/lv,1-(k-1)/lv,1,.10);if(k<=1)return;const n=2+(RG()<.55?1:0),a0=RG()*TAU;for(let i=0;i<n;i++){const a=a0+i*TAU/n,w=v.clone().add(V3(Math.cos(a)*sp,.12,Math.sin(a)*sp)).normalize();go(q,w,r*.68,l*(.66+RG()*.22),k-1)}};for(let i=0;i<4;i++){const a=i*TAU/4+RG(),s=.35+RG()*.35;go([Math.cos(a)*.05,-.04,Math.sin(a)*.05],V3(Math.cos(a)*s,1,Math.sin(a)*s).normalize(),.034,.26,lv)}return FIN(B)},
/* 海扇：長在一個平面上 */
fan=()=>{const B=TB(),A=L('#5a2350'),Z=L('#b45a96'),go=(p,a,r,l,k)=>{const P=[p];let q=p.slice(),t=a;for(let i=0;i<2;i++){t+=(RG()-.5)*.36;q=[q[0]+Math.sin(t)*l/2,q[1]+Math.cos(t)*l/2,q[2]+(RG()-.5)*.012];P.push(q)}limb(B,P,r,r*.72,3,A,Z,1-k/6,1-(k-1)/6);if(k<=1)return;const n=k>4?3:2;for(let i=0;i<n;i++)go(q,t+(i/(n-1)-.5)*(1.05-.07*(6-k)),r*.72,l*(.78+RG()*.16),k-1)};go([0,-.03,0],0,.022,.17,6);return FIN(B)},
/* 腦珊瑚：彎彎曲曲的溝 */
brain=()=>{const g=new T.IcosahedronGeometry(1,12),p=g.attributes.position,c=new Float32Array(p.count*3),A=L('#5b5a2c'),Z=L('#b9ad68');for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),w=Math.sin(x*3.1+z*2.3)*1.4+Math.sin(y*3.7-x*1.7)*1.3,h=.5+.5*Math.sin((x*13+w*2.4)+Math.sin(z*7+y*5)*1.9),k=1+.055*(Math.pow(h,.6)-.5)+.05*Math.sin(x*2+1)*Math.cos(z*2.3);p.setXYZ(i,x*k,Math.max(-.25,y*k*.72),z*k);c.set(cr(A,Z,Math.pow(h,.8)),i*3)}g.setAttribute('color',new T.BufferAttribute(c,3));g.deleteAttribute('uv');const q=mergeV(g);q.computeVertexNormals();return q},
mergeV=g=>{const p=g.attributes.position,c=g.attributes.color,M_=new Map(),P=[],K=[],I=[];for(let i=0;i<p.count;i++){const k=[p.getX(i),p.getY(i),p.getZ(i)].map(v=>Math.round(v*4e3)).join();let j=M_.get(k);if(j==null){j=P.length/3;M_.set(k,j);P.push(p.getX(i),p.getY(i),p.getZ(i));K.push(c.getX(i),c.getY(i),c.getZ(i))}I.push(j)}const q=new T.BufferGeometry();q.setAttribute('position',new T.Float32BufferAttribute(P,3));q.setAttribute('color',new T.Float32BufferAttribute(K,3));q.setIndex(I);return q},
/* 管狀海綿 */
sponge=()=>{const B=TB(),A=L('#8a5a1e'),Z=L('#e0a54a');for(let i=0;i<7;i++){const a=i*2.4,r=.05+RG()*.09,h=.22+RG()*.3,x=Math.cos(a)*r,z=Math.sin(a)*r,w=.035+RG()*.02,P=[];for(let k=0;k<=6;k++){const t=k/6;P.push([x*(1+t*1.1),-.03+h*t,z*(1+t*1.1)])}limb(B,P,w*.8,w*1.12,11,A,Z,0,1,1,.07);const e=P[6];limb(B,[[e[0],e[1]+w*.2,e[2]],[e[0],e[1]-.03,e[2]],[e[0],e[1]-.09,e[2]]],w*.86,w*.5,11,Z.map(v=>v*.5),Z.map(v=>v*.06),0,1)}return FIN(B)},
/* 海草：沒了水，軟軟地垂在沙上 */
weed=()=>{const B=TB(),A=L('#1f3314'),Z=L('#6d8a35');for(let i=0;i<22;i++){const a=RG()*TAU,l=.35+RG()*.55,w=.009+RG()*.008,r=RG()*.07,u=.35+RG()*.5,o=B.p.length/3,N=9,sd=a+Math.PI/2;for(let k=0;k<=N;k++){const t=k/N,d=r+l*(t*.35+t*t*.6),y=Math.max(.008+i*.0009,l*u*(t*1.6-t*t*1.9)),wv=Math.sin(t*7+i)*.02,ww=w*(1-t*t*.85),x=Math.cos(a)*d+Math.cos(sd)*wv,z=Math.sin(a)*d+Math.sin(sd)*wv,c=cr(A,Z,t*.8+RG()*.2);for(const s of [-1,1]){B.p.push(x+Math.cos(sd)*ww*s,y+Math.sin(t*9+i)*.004*s,z+Math.sin(sd)*ww*s);B.n.push(Math.cos(sd)*s*.35,1,Math.sin(sd)*s*.35);B.c.push(...c)}if(k<N){const q=o+k*2;B.i.push(q,q+1,q+2,q+1,q+3,q+2)}}}return FIN(B)},
/* 海星：五條圓鼓鼓的腕，背上有顆粒 */
star=()=>{const B=TB(),n=80,m=9,A=L('#a83c1c'),Z=L('#e8955a');for(let j=0;j<=m;j++)for(let i=0;i<n;i++){const a=i/n*TAU,t=j/m,k=Math.pow(.5+.5*Math.cos(a*5),2.2),R=(.034+.105*k)*Math.sin(t*Math.PI/2),h=.030*(.55+.45*(1-k*.5))*Math.cos(t*Math.PI/2)*(1-.35*t)+.003*Math.sin(i*1.7+j*2.1);B.p.push(Math.cos(a)*R,h,Math.sin(a)*R);B.n.push(0,1,0);B.c.push(...cr(A,Z,.3+.5*((i*7+j*3)%5)/4*(1-t*.3)))}for(let j=0;j<m;j++)for(let i=0;i<n;i++){const a=j*n+i,b=j*n+(i+1)%n;B.i.push(a,b,a+n,b,b+n,a+n)}const g=FIN(B);g.computeVertexNormals();return g},
/* 扇貝：放射的肋 */
scal=()=>{const B=TB(),n=44,m=10,A=L('#b88f78'),Z=L('#f2e2d0');for(let j=0;j<=m;j++)for(let i=0;i<=n;i++){const u=i/n*2-1,t=j/m,a=u*1.18,rb=Math.cos(u*21),R=.085*t*(1+.02*rb),h=.030*Math.sin(Math.min(1,t*1.04)*Math.PI*.86+.25)*(1-u*u*.55)+.0030*rb*t;B.p.push(Math.sin(a)*R,Math.max(0,h),Math.cos(a)*R-.04);B.n.push(0,1,0);B.c.push(...cr(A,Z,.35+.4*(rb*.5+.5)+.25*Math.sin(t*19)*.5))}for(let j=0;j<m;j++)for(let i=0;i<n;i++){const a=j*(n+1)+i,b=a+n+1;B.i.push(a,b,a+1,a+1,b,b+1)}const g=FIN(B);g.computeVertexNormals();return g},
/* 螺：一圈圈繞上去 */
conch=()=>{const B=TB(),P=[],A=L('#9a6a48'),Z=L('#efd9bd'),N=70;for(let i=0;i<=N;i++){const t=i/N,a=t*TAU*4.2,r=.034*Math.pow(1-t,1.25);P.push([Math.cos(a)*r,.012+.10*t,Math.sin(a)*r])}const S=9,o=0;for(let i=0;i<=N;i++){const t=i/N,R=.030*Math.pow(1-t,1.15)+.0015,a=t*TAU*4.2,d=V3(-Math.sin(a),.12,Math.cos(a)).normalize(),u=V3(Math.cos(a),0,Math.sin(a)),v=d.clone().cross(u);for(let j=0;j<S;j++){const q=j/S*TAU,x=Math.cos(q),y=Math.sin(q),n=u.clone().multiplyScalar(x).addScaledVector(v,y);B.p.push(P[i][0]+n.x*R,P[i][1]+n.y*R*1.25,P[i][2]+n.z*R);B.n.push(n.x,n.y,n.z);B.c.push(...cr(A,Z,.5+.5*Math.sin(j*1.4+i*.35)))}}for(let i=0;i<N;i++)for(let j=0;j<S;j++){const a=o+i*S+j,b=o+i*S+(j+1)%S;B.i.push(a,b,a+S,b,b+S,a+S)}return FIN(B)},
W=(o,wet)=>{const m=new T.MeshStandardMaterial({color:'#fff',vertexColors:true,roughness:wet,side:T.DoubleSide,...o});return m},cm=W({},.42),wm2=W({},.34),
e2=(n,f,a=5.2,b=5.8)=>edge(n,(l,w,i)=>{const s=Math.sign(w);return f(l,s*(a+RG()*b),i)}),sc3=(l,w,y,s,ry,rx=0,rz=0)=>[l,w,y,s,s,s,ry,rx,rz];
const gS=[stag('#7a2f22','#f0b89a',.62,4),stag('#8a6a24','#f2dc9a',.45,4),stag('#4a3568','#c9b4e6',.8,3)];
gS.forEach((g,k)=>I(g,cm,e2(k==2?22:26,(l,w,i)=>sc3(l,w,0,(.75+RG()*1.1)*(k==2?1.25:1),i*1.7+k)),1));
I(fan(),cm,e2(30,(l,w,i)=>sc3(l,w,0,.8+RG()*.9,i*1.3,(RG()-.5)*.3,(RG()-.5)*.35)),1);
I(brain(),cm,e2(34,(l,w,i)=>sc3(l,w,-.02,.16+Math.pow(RG(),2)*.42,i*2.2)),1);
I(sponge(),cm,e2(22,(l,w,i)=>sc3(l,w,0,.8+RG()*1.1,i*1.9)),1);
I(weed(),wm2,edge(230,(l,w,i)=>sc3(l,w*(.75+RG()*.45),.004,.7+RG()*.8,i*2.3)));
I(star(),cm,edge(46,(l,w,i)=>sc3(l,w*(.3+RG()*.75),.004,.8+RG()*.9,i*1.1)));
I(scal(),W({},.3),edge(90,(l,w,i)=>sc3(l,w*(.12+RG()),.004,.6+RG()*.8,i*2,RG()<.4?Math.PI:0)));
I(conch(),W({},.3),edge(60,(l,w,i)=>sc3(l,w*(.12+RG()),.012,.8+RG()*1.1,i*2,1.25,RG()*.5)))}
{const l=128,w=-7.2,[x,z]=seaP(l,w),y=seaY(l),G=new T.Group();G.position.set(x,y+.45,z);G.rotation.set(1.12,.6,.2);seaG.add(G);const m=mt('#6b5638',{roughness:.8});G.add(new T.Mesh(new T.TorusGeometry(.72,.065,8,30),m));for(let k=0;k<3;k++){const e=new T.Mesh(new T.CylinderGeometry(.035,.035,1.42,7),m);e.rotation.z=k*Math.PI/3;G.add(e)}const h=new T.Mesh(new T.CylinderGeometry(.13,.13,.34,12),m);h.rotation.x=Math.PI/2;G.add(h)}}
/* 牆裡的魚群，和一頭慢慢游過的大魚 */
const fishG=(()=>{const g=new T.SphereGeometry(1,12,8);const p=g.attributes.position;for(let i=0;i<p.count;i++){const z=p.getZ(i);p.setXYZ(i,p.getX(i)*.24*(z<0?1+z*.55:1),p.getY(i)*.42*(z<0?1+z*.72:1),z)}g.computeVertexNormals();const t=new T.ConeGeometry(.42,.6,4);return join([g,mv(t,0,0,-1.15,.12,1,1,Math.PI/2),mv(new T.ConeGeometry(.2,.4,4),0,.42,.05,.12,1,1,-.7)])})(),NF=110,FL=Array.from({length:NF},(_,i)=>({l:24+R2()*200,s:i%2?1:-1,w:1.6+R2()*7,h:.12+R2()*.72,v:(R2()<.5?-1:1)*(.8+R2()*1.6),z:.26+R2()*R2()*.7,o:R2()*9})),fishI=new T.InstancedMesh(fishG,sm('#dfe9e2',{roughness:.35,metalness:.2,emissive:C('#2c4a50')}),NF),whale=new T.Mesh(fishG,sm('#6d8a96',{roughness:.5,emissive:C('#1a3540')}));fishI.frustumCulled=false;whale.scale.set(5.5,5,6.5);whale.frustumCulled=false;seaG.add(fishI,whale);
/* 對岸小島：棕樹、鼓 */
{const [x,z]=seaP(SEA.L,0);add(new T.CylinderGeometry(26,36,3.4,72),M.sand,x,-1.64,z,{cast:false});for(let i=0;i<9;i++){const a=i*2.4+.6,r=12+i%4*2.6,X=x+Math.cos(a)*r,Z=z+Math.sin(a)*r,s=.9+R2()*.5,h=8.4*s;pt.push([X,h/2,Z,1.3*s,h]);for(let q=0;q<8;q++)pl.push([X,h,Z,1.95*s,q*.785+X,.35+(q%2)*.3]);rounds.push([X,Z,.5])}
for(let i=0;i<14;i++){const a=i*1.9,r=20+i%3*2;bu[i%3].push([x+Math.cos(a)*r,.35,z+Math.sin(a)*r,.7+R2()*.5,.5])}
const [dx,dz]=seaP(SEA.L+1,2.4);lt([[0,.06],[.3,.06],[.34,0],[.36,.1],[.36,.26],[.33,.28],[0,.27]],linen,dx,.5,dz);for(let k=0;k<8;k++)add(new T.CylinderGeometry(.045,.045,.02,10),gilt,dx+Math.cos(k*.785)*.365,.63,dz+Math.sin(k*.785)*.365,{rz:Math.PI/2,ry:-k*.785,cast:false});add(new T.IcosahedronGeometry(.62,2),M.stone,dx,.05,dz);
SEA.drum=[dx,dz]}
/* 岸邊：立著杖的磐石 */
const [sx0,sz0]=seaP(-4,3.2);for(const [l,w,q,h,k] of [[-4,3.2,1,.7,'bld'],[-6,4.6,1.5,1.1,'mos'],[-3,5,.8,.5,'bld'],[-5,-5.2,1.3,.9,'bld'],[-7,-6.4,.9,.6,'bld'],[-2.2,5.9,.5,.4,'bld'],[-4.2,-6.6,.55,.4,'bld']]){const [x,z]=seaP(l,w);RKL[k].push([x,h*.28-.42*q,z,l*1.7,.08*Math.sin(l*3),q*1.02,.86]);rounds.push([x,z,q*.95])}
const staffG=(()=>{const P=[];for(let i=0;i<=12;i++)P.push(V3(Math.sin(i*.9)*.012,i*.145,Math.cos(i*1.3)*.01));for(let i=1;i<=9;i++){const a=Math.PI-i*.42;P.push(V3(.13+Math.cos(a)*.13,1.74+Math.sin(a)*.15,0))}return new T.TubeGeometry(new T.CatmullRomCurve3(P),60,.024,8)})(),staffM=mt('#6a4526',{roughness:.7}),staff=loose(staffG,staffM,sx0,.62,sz0,{cast:1}),hand=new T.Mesh(staffG,staffM);staff.rotation.z=.1;hand.visible=false;hand.frustumCulled=false;sc.add(hand);let hu=0;
/* 雲柱火柱 */
const pil0=spr(cloudT,{opacity:.55,color:'#ffffff'}),pilS=[];{const [x,z]=seaP(-14,-15);for(let i=0;i<0;i++){const s=new T.Sprite(pil0);s.userData={i,x,z};sc.add(s);pilS.push(s)}}
/* 過海的百姓與羊群 */
const crowd=[],bw=[];SCL.push(()=>{let q9=.37;const rP=()=>q9=(q9*9301.7+.49297)%1,CK=['pilgrim4','pilgrim3','pilgrim2','pilgrim','pilgrim5','pilgrim3','pilgrim4','pilgrim3','pilgrim5'];for(let i=0;i<31;i++)R2();for(let i=0;i<27;i++){const k=CK[i%9],g=person(k,{a:PTC.un[Math.floor(rP()*9)],b:PTC.ma[Math.floor(rP()*9)],s:.84+rP()*.24,o:rP()*9});crowd.push({g,w:(i%3-1)*2.5+rP()*1.5-.7,o:Math.floor(i/3)*3.5+rP()*2.3,s:1});g.scale.setScalar(k=='pilgrim5'?.84+rP()*.2:.95+rP()*.09)}for(let i=0;i<5;i++){rnd();rnd();rnd();const a=animal('sheep',.95);a.h={v:0,st:0};crowd.push({a,g:a.e,w:4+R2()*2.5-(i%2)*10,o:4+i*6})}
for(let i=0;i<14;i++){const g=person(['pilgrim4','pilgrim4','pilgrim5','pilgrim4','pilgrim2','pilgrim4','pilgrim'][i%7],{a:PTC.un[i*4%9],b:PTC.ma[i*5%9],s:.82+i*37%23*.01,o:i*1.7});g.scale.setScalar(.95+i*29%11*.009);bw.push({g,f:.15+i*.40,d:i%3==2?-1:1,s:.8+(i<9?R2():i*.618%1)*.4})}});
let march=-1;const place=(dt)=>{for(const c of crowd){const go1=march>=0,l=go1?-9-c.o+march*1.35:-9-c.o*.42,w=go1?c.w:c.w*2.3+(l<-14?3:0),L=Math.min(l,SEA.L-3-c.o*.25),[x,z]=seaP(L,L>SEA.L-20?c.w*2.2:w);if(go1&&l>=SEA.L-3-c.o*.25&&!c.d)c.d=1;const mv1=go1&&l<L+.01;c.g.position.set(x,0,z);c.g.rotation.y=Math.atan2(SEA.d[0],SEA.d[1])+(mv1?0:Math.sin(c.o)*.6);const y=L>4?seaY(L):0;if(c.a){c.a.h.v=mv1?1.35:0;c.g.position.y=y}else{step(c.g,mv1?1.35:0,dt);c.g.position.y+=y}}};
const inSea=()=>{const [l,w]=sea2(pos.x,pos.z);return l>1&&l<SEA.L-22&&Math.abs(w)<30};
const part1=()=>{SEA.g=1;musShot('sea');hu=.001;SCF.wx=1;SCF.wind=.5;boom(70,6,.7);capt('摩西向海伸杖，耶和華便用大東風，使海水一夜退去，水便分開，海就成了乾地。','出埃及記 14:21',11000);later(SEA.o[0],SEA.o[1],270,()=>{if(SEA.g)capt('以色列人下海中走乾地，水在他們的左右作了牆垣。','出埃及記 14:22',12000)},13000)},close1=()=>{SEA.g=0;muShotEnd('sea');SCF.wind=.35;boom(60,6,.8);march=-1;for(const c of crowd)c.d=0};
SPT.push({x:sx0,z:sz0,r:6.8,t:()=>SEA.g?(SEA.u>.98?'放下杖，讓海水復原':null):SEA.u<.02?'舉起摩西的杖':null,f:()=>{if(!SEA.g)part1();else{close1();capt('耶和華必為你們爭戰；你們只管靜默，不要作聲。','出埃及記 14:14')}}},{x:SEA.drum[0],z:SEA.drum[1],r:3.6,t:()=>'拿起米利暗的鼓',f:()=>{for(let i=0;i<8;i++)setTimeout(()=>{boom(i%2?190:120,.35,.5,'bandpass',2);ting(2100+i%3*300,.03,.5)},i*330);capt('米利暗應聲說：你們要歌頌耶和華，因他大大戰勝，將馬和騎馬的投在海中。','出埃及記 15:21',9000)}});
