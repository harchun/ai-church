/* ======== 聖城的造型工具：一棟房子的所有零件寫進同一份頂點，用同一個材質畫 ========
   aM = [材質, 窗號, 遮蔽, 收平]　材質：0 牆 1 飾石 2 金 3 窗 4 木 5 瓦 6 布 7 葉 8 暗處 9 水　10–17 是遠看用的整層立面　20 碧玉牆 21 根基的寶石 22 珍珠 23 門額的名字 24 內牆 25 珍珠燈 26 廳堂的石板地 27 彩繪木天花 28 麥稈
   收平：1 表示這個點屬於正面的凹凸，走遠時慢慢收回牆面，換成簡單的模型時看不出來；100＋x 是轉角房子在 x 那一側的牆 */
const mbN=()=>({p:[],n:[],m:[],u:[],b:[],i:[]}),
mbV=(B,P,N,m,w=0,o=1,z=0,u=0,v=0,b=null)=>{const k=B.p.length/3;B.p.push(P[0],P[1],P[2]);B.n.push(N[0],N[1],N[2]);B.m.push(m,w,o,z);B.u.push(u,v);b?B.b.push(b[0],b[1],b[2],b[3]):B.b.push(0,0,0,0);return k},
/* 四邊形，a b c d 逆時針；o 可以是一個數或四個角各自的遮蔽 */
mbQ=(B,a,b,c,d,m,o=1,w=0,z=0,U=null,bb=null)=>{const x=b[0]-a[0],y=b[1]-a[1],q=b[2]-a[2],e=d[0]-a[0],f=d[1]-a[1],g=d[2]-a[2];let N=[y*g-q*f,q*e-x*g,x*f-y*e];const l=Math.hypot(...N)||1;N=N.map(v=>v/l);const O=Array.isArray(o)?o:[o,o,o,o],k=mbV(B,a,N,m,w,O[0],z,U?U[0][0]:0,U?U[0][1]:0,bb);[b,c,d].forEach((P,i)=>mbV(B,P,N,m,w,O[i+1],z,U?U[i+1][0]:0,U?U[i+1][1]:0,bb));B.i.push(k,k+1,k+2,k,k+2,k+3)},
/* 方塊；s 列出不要的面：f 前 b 後 l 左 r 右 t 上 u 下 */
mbB=(B,x0,x1,y0,y1,z0,z1,m,s='',o=1,z=0)=>{const P=(x,y,q)=>[x,y,q];if(!s.includes('f'))mbQ(B,P(x0,y0,z1),P(x1,y0,z1),P(x1,y1,z1),P(x0,y1,z1),m,o,0,z);if(!s.includes('b'))mbQ(B,P(x1,y0,z0),P(x0,y0,z0),P(x0,y1,z0),P(x1,y1,z0),m,o,0,z);if(!s.includes('l'))mbQ(B,P(x0,y0,z0),P(x0,y0,z1),P(x0,y1,z1),P(x0,y1,z0),m,o,0,z);if(!s.includes('r'))mbQ(B,P(x1,y0,z1),P(x1,y0,z0),P(x1,y1,z0),P(x1,y1,z1),m,o,0,z);if(!s.includes('t'))mbQ(B,P(x0,y1,z1),P(x1,y1,z1),P(x1,y1,z0),P(x0,y1,z0),m,o,0,z);if(!s.includes('u'))mbQ(B,P(x0,y0,z0),P(x1,y0,z0),P(x1,y0,z1),P(x0,y0,z1),m,o*.6,0,z)},
/* 線腳：用教堂同一套 sweep，每六個頂點併回一個四邊形 */
mbS=(B,pts,cl,prof,map,m,o=1,z=0)=>{const R={p:[],n:[]};sweep(pts,cl,prof,map,R);const p=R.p,n=R.n,g=k=>[p[k*3],p[k*3+1],p[k*3+2]],h=k=>[n[k*3],n[k*3+1],n[k*3+2]];for(let q=0;q<p.length/3;q+=6){const A=p[(q+4)*3]===p[(q+2)*3]&&p[(q+4)*3+1]===p[(q+2)*3+1]&&p[(q+4)*3+2]===p[(q+2)*3+2],k=mbV(B,g(q),h(q),m,0,o,z);mbV(B,g(q+1),h(q+1),m,0,o,z);mbV(B,g(q+2),h(q+2),m,0,o,z);if(A){mbV(B,g(q+5),h(q+5),m,0,o,z);B.i.push(k,k+1,k+2,k,k+2,k+3)}else{mbV(B,g(q+4),h(q+4),m,0,o,z);B.i.push(k,k+1,k+2,k,k+3,k+1)}}},
/* 旋轉體；F(x,y,z,d) 把局部座標轉到牆上，d=1 時轉方向 */
mbL=(B,F,pr,seg,m,o=1,z=0,a0=0,a1=TAU2,fl=0)=>{const N=[];for(let j=0;j<pr.length-1;j++){const x=pr[j+1][0]-pr[j][0],y=pr[j+1][1]-pr[j][1],l=Math.hypot(x,y)||1;N.push([y/l,-x/l])}const nr=(j,e)=>{const a=N[j],b=N[j+(e?1:-1)];if(!b||a[0]*b[0]+a[1]*b[1]<.55)return a;const x=a[0]+b[0],y=a[1]+b[1],l=Math.hypot(x,y)||1;return [x/l,y/l]};
for(let j=0;j<pr.length-1;j++){const n0=nr(j,0),n1=nr(j,1),k=B.p.length/3;for(let i=0;i<=seg;i++){const a=a0+(a1-a0)*i/seg,c=Math.cos(a),s=Math.sin(a),q=fl?a0+(a1-a0)*(Math.min(i,seg-1)+.5)/seg:a;for(const [P,w] of [[pr[j],n0],[pr[j+1],n1]])mbV(B,F(P[0]*c,P[1],P[0]*s),F(w[0]*Math.cos(q),w[1],w[0]*Math.sin(q),1),m,0,o,z)}for(let i=0;i<seg;i++){const q=k+i*2;B.i.push(q,q+1,q+3,q,q+3,q+2)}}},
/* 平面多邊形（可以有洞）貼在 F 上 */
mbP=(B,F,co,holes,d,m,o=1,z=0,w=0)=>{const f=T.ShapeUtils.triangulateShape(co.map(q=>new T.Vector2(q[0],q[1])),holes.map(h=>h.map(q=>new T.Vector2(q[0],q[1])))),A=co.concat(...holes),n=F(0,0,1,1),k=B.p.length/3;for(const q of A)mbV(B,F(q[0],q[1],d),n,m,w,typeof o=='function'?o(q):o,z,q[0],q[1]);for(const [a,b,c] of f){const x=(A[b][0]-A[a][0])*(A[c][1]-A[a][1])-(A[b][1]-A[a][1])*(A[c][0]-A[a][0]);x>0?B.i.push(k+a,k+b,k+c):B.i.push(k+a,k+c,k+b)}},
/* 洞的側壁：沿著 P（逆時針）從深度 d0 到 d1 */
mbR=(B,F,P,cl,d0,d1,m,o0=1,o1=.5,z=0)=>{const n=P.length;for(let i=0;i<(cl?n:n-1);i++){const a=P[i],b=P[(i+1)%n];mbQ(B,F(a[0],a[1],d0),F(b[0],b[1],d0),F(b[0],b[1],d1),F(a[0],a[1],d1),m,[o0,o0,o1,o1],0,z)}},
/* 牆面座標：x 沿牆、y 向上、z 離牆。ax 0 朝 +z，1 朝 +x（從 x=e 那面牆） */
mbF=(e=0,ax=0)=>ax?(x,y,z,d)=>d?[z,y,-x]:[e+z,y,-x]:(x,y,z,d)=>d?[x,y,z]:[x,y,e+z],
/* sweep 用的對應：(u,v,h,d) */mbM=F=>(u,v,h,d)=>F(u,v,h,d),
mbG=B=>{const g=new T.BufferGeometry(),n=new Int8Array(B.n.length/3*4);for(let i=0,j=0;i<B.n.length;i+=3,j+=4){n[j]=Math.round(B.n[i]*127);n[j+1]=Math.round(B.n[i+1]*127);n[j+2]=Math.round(B.n[i+2]*127)}
g.setAttribute('position',new T.Float32BufferAttribute(B.p,3));{const b=new T.InterleavedBuffer(n,4);g.setAttribute('normal',new T.InterleavedBufferAttribute(b,3,0,true))}g.setAttribute('aM',new T.Float32BufferAttribute(B.m,4));g.setAttribute('aU',new T.Float32BufferAttribute(B.u,2));g.setAttribute('aB',new T.Float32BufferAttribute(B.b,4));g.setIndex(B.p.length/3>65535?new T.Uint32BufferAttribute(B.i,1):new T.Uint16BufferAttribute(B.i,1));g.computeBoundingSphere();return g};

/* ---- 窗的明暗：每一扇窗一個格子，代禱點亮 ---- */
const WNW=256,wnA=new Uint8Array(WNW*WNW*4),wnT=new T.DataTexture(wnA,WNW,WNW,T.RGBAFormat);wnT.minFilter=wnT.magFilter=T.NearestFilter;wnT.needsUpdate=true;const wnU={value:wnT},uCy={value:0};
/* ---- 十二座門的名字：以西結書 48:31-34，由北邊起順時針 ---- */
const CNM=['流便','猶大','利未','約瑟','便雅憫','但','西緬','以薩迦','西布倫','迦得','亞設','拿弗他利'],CNMT=inkT(2048,384,c=>{c.clearRect(0,0,2048,384);c.fillStyle='#fff';c.textAlign='center';c.textBaseline='middle';CNM.forEach((s,i)=>{const x=i%4*512+256,y=(i>>2)*128+64;if(!ZH){fitT(c,_T(s),x,y,440,104,84,{n:1,w:700});return}const k=[...s],g=k.length<3?200:k.length<4?150:116;c.font='900 92px '+FSer;k.forEach((h,j)=>c.fillText(h,x+(j-(k.length-1)/2)*g,y+6))})},CNM.join(''));
/* ---- 城裡共用的材質 ---- */
const CTINT=['.660,.585,.465','.640,.520,.355','.620,.455,.275','.590,.420,.320','.560,.560,.440','.680,.625,.530'],CROOF=['.045,.105,.270','.420,.235,.105','.760,.480,.150','.360,.140,.080','.050,.185,.150','.300,.165,.100'],
/* 啟示錄 21:19-20 的十二樣寶石，由下往上 */CGEM=['.10,.30,.16','.03,.09,.42','.30,.52,.46','.02,.34,.12','.42,.14,.07','.52,.02,.04','.66,.52,.08','.12,.46,.50','.70,.25,.12','.20,.52,.22','.34,.10,.36','.24,.07,.50'];
const ctyM=(inst,key,o={})=>{const m=new T.MeshStandardMaterial({color:'#fff',roughness:.8,...o});m.onBeforeCompile=S=>{Object.assign(S.uniforms,{uT,uHor,uWn:wnU,uNt,uSg:uCy,tA:{value:tx('trav')},tN:{value:tx('trav_n')},tR:{value:tx('slate_n')},tNm:{value:CNMT}});
S.vertexShader=`attribute vec4 aM,aB;attribute vec2 aU;${inst?'attribute vec4 iB;':''}varying vec3 vW,vN;varying vec2 vU;flat varying vec4 vM,vB,vI;varying float vO;
`+S.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
${inst?`{float k=1.-smoothstep(38.,50.,distance(instanceMatrix[3].xyz,cameraPosition));k=mix(.06,1.,k);if(aM.x<9.5){if(aM.w>.5&&aM.w<1.5)transformed.z*=k;else if(aM.w>1.5)transformed.x=mix(aM.w-100.,transformed.x,k);}}`:''}
{vec4 q=vec4(transformed,1.);vec3 n=objectNormal;
#ifdef USE_INSTANCING
q=instanceMatrix*q;n=mat3(instanceMatrix)*n;
#endif
vW=(modelMatrix*q).xyz;vN=mat3(modelMatrix)*n;vU=aU;vM=aM;vB=aB;vO=aM.z;vI=${inst?'iB':'vec4(0.,1.,0.,.5)'};}`);
S.fragmentShader=`varying vec3 vW,vN;varying vec2 vU;flat varying vec4 vM,vB,vI;varying float vO;uniform vec3 uHor;uniform float uT,uNt,uSg;uniform sampler2D uWn,tA,tN,tR;
const vec3 TI[6]=vec3[6](${CTINT.map(q=>'vec3('+q+')').join(',')});const vec3 RI[6]=vec3[6](${CROOF.map(q=>'vec3('+q+')').join(',')});const vec3 GI[12]=vec3[12](${CGEM.map(q=>'vec3('+q+')').join(',')});uniform sampler2D tNm;
vec3 L3(vec3 c){return c*c*(c*.305+.682)+c*.0125;}float hs2(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
float gRg,gMt;vec3 gEm,gNr;
/* 窗裡面：把玻璃後面當成一個小房間來算，走動時看得到深度。lt 是這扇窗的燈 */
vec3 pane(vec3 n,vec2 q,vec2 sz,float id,vec4 lt,float far){vec3 V=normalize(vW-cameraPosition),tn=vec3(n.z,0.,-n.x);vec3 d=vec3(dot(V,tn),V.y,-dot(V,n));d.z=max(d.z,.05);
vec3 p=vec3(q,0.),R=vec3(max(sz.x*.5,1.2)+.5,1.6,3.2);vec3 t=vec3(((d.x>0.?R.x:-R.x)-p.x)/(abs(d.x)<1e-3?1e-3:d.x),((d.y>0.?R.y:-R.y)-(p.y-.2))/(abs(d.y)<1e-3?1e-3:d.y),R.z/d.z);float tm=min(t.x,min(t.y,t.z));vec3 h=p+d*tm;
float w=hs2(vec2(id,3.7));vec3 wc=mix(vec3(.62,.50,.36),mix(vec3(.50,.36,.26),vec3(.40,.44,.36),w),.5);float ao=.45+.55*smoothstep(0.,1.2,min(min(R.x-abs(h.x),R.y-abs(h.y-.2)),R.z-h.z+.5));
if(tm==t.y)wc=d.y>0.?wc*.8:vec3(.23,.13,.07);else if(tm==t.z){float sh=step(abs(h.x-.2),.55)*step(abs(h.y-.35),.55);wc=mix(wc,vec3(.34,.16,.11)+.2*step(.5,fract(h.x*3.)),sh*.7);}
vec3 c=wc*ao*(.070+.55*lt.r);
/* 桌上的燈 */vec3 lp=vec3((w-.5)*.8,-.55,1.5);vec3 u=lp-p;float a=dot(u,d);float e=length(u-d*a);c+=lt.r*vec3(1.,.62,.27)*(exp(-e*e*120.)*3.2+exp(-e*3.4)*.42);
return c;}
void glassy(vec3 n,vec2 q,vec2 sz,float id,float far,inout vec3 col){ivec2 I=ivec2(int(mod(id,256.)),int(id/256.));vec4 lt=texelFetch(uWn,I,0);lt.r*=1.+.05*sin(uT*2.3+id);
/* 玻璃：上半是彩色的小格子 */float jw=hs2(vec2(floor(vI.x),1.3));vec3 jc=jw<.25?vec3(.05,.16,.55):jw<.5?vec3(.05,.40,.24):jw<.72?vec3(.62,.12,.10):vec3(.72,.42,.08);
vec2 g=q/vec2(.30,.42);float ld=1.-min(smoothstep(.0,.07+far*.4,abs(fract(g.x)-.5)*-1.+.5),smoothstep(.0,.06+far*.3,.5-abs(fract(g.y)-.5)));ld*=1.-smoothstep(.0,.5,far);
float up=smoothstep(sz.y*.5-sz.x*.62,sz.y*.5-sz.x*.52,q.y);vec3 r=pane(n,q,sz,id,lt,far);/* 有的窗掛著布簾 */if(hs2(vec2(id,9.1))<.42){float cu=smoothstep(0.,.03+far*.2,abs(q.x)-sz.x*(.31-.15*hs2(vec2(id,5.))));r=mix(r,vec3(.60,.55,.46)*(.13+.5*lt.r)*(.78+.22*sin(q.x*44.)*(1.-far)),cu*.92);}vec3 gl=r*mix(vec3(.92,.98,.94),jc*2.6,up*.85);
gEm+=gl*(1.+.9*uNt)*(1.-ld)*mix(1.,1.9,lt.r)+jc*up*lt.r*.35*(1.-ld);col=mix(vec3(.018,.022,.026)+jc*.05*up,vec3(.05,.045,.04),ld);gRg=mix(.07,.5,ld);gMt=0.;{float nv=max(dot(n,normalize(cameraPosition-vW)),0.),F=.05+.95*pow(1.-nv,5.);gEm+=uHor*(F*.55+.012)*(1.-ld)*(.75+.5*hs2(vec2(id,2.2)));}}
`+S.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
{vec3 n=normalize(vN);int mt=int(vM.x+.5);float dV=length(vViewPosition),o=vO;gRg=.8;gMt=0.;gEm=vec3(0.);gNr=vec3(0.);vec3 an=abs(n);vec2 w=an.y>.62?vW.xz:an.x>an.z?vec2(vW.z,vW.y):vec2(vW.x,vW.y);vec2 dw=fwidth(w);float fw=max(dw.x,dw.y);
vec3 t0=L3(texture2D(tA,w/3.1).rgb),t1=L3(texture2D(tA,w*.071+.31).rgb);float tl=dot(t0,vec3(.3,.5,.2))/.485,tb=dot(t1,vec3(.3,.5,.2))/.485;vec3 tn=texture2D(tN,w/3.1).rgb;vec3 ti=TI[int(vI.y+.5)],c=vec3(.7);float nb=smoothstep(60.,8.,dV);
if(mt>=10&&mt<20){/* 遠看的整層立面：窗、拱、門都用算的 */int kd=mt-10;float bw=vB.x,bi=floor(vU.x/bw),f=(fract(vU.x/bw)-.5)*bw,ww=vB.y,wh=vB.z,y=vU.y-vB.w;bool mid=kd==4&&abs(bi-floor(vM.w*.5))<.5;float ob=9.,sd=0.;if(mid){ww*=1.45;wh=vB.w+wh+.25;y=vU.y;}if(kd==2){float R0=ww*.5;ob=max(max(abs(f)-R0,-y),length(vec2(f,max(y-(wh-R0),0.)))-R0);sd=step(0.,f)+bi;f=abs(f)-ww*.25;wh=wh-ww*.5+.12;ww*=.415;}
float r=ww*.5,d=bi<-.5||bi>vM.w-.5?9.:kd==6?length(vec2(f,y-r))-r:kd==7?max(abs(f)-r,max(-y,y-wh)):max(max(abs(f)-r,-y),length(vec2(f,max(y-(wh-r),0.)))-r);float a=clamp(.5-d/max(fw,.01),0.,1.),fr=clamp(.5-(d-.20)/max(fw,.01),0.,1.)-a;
vec2 bk=w/vec2(1.32,.60);bk.x+=.5*mod(floor(bk.y),2.);float id=hs2(floor(bk)),jt=1.-smoothstep(.0,.10,min(.5-abs(fract(bk.x)-.5),(.5-abs(fract(bk.y)-.5))*.45)-fw*.4);c=ti*(.80+.26*tl*nb+.20*(tb-.7))*(1.+(id-.5)*.12)*(1.-jt*.24*smoothstep(.16,.03,fw));
c=mix(c,vec3(.74,.70,.62)*(.86+.2*tb),max(fr*.85,kd==2?clamp(.5-(ob-.28)/max(fw,.01),0.,1.)*.9:0.));if(kd==3||kd==5||mid){vec3 V=normalize(vW-cameraPosition),tv=vec3(n.z,0.,-n.x);vec3 d3=vec3(dot(V,tv),V.y,max(-dot(V,n),.06));float zb=2.1,tb2=zb/d3.z,ty=d3.y<0.?-y/d3.y:(wh+.3-y)/max(d3.y,1e-3),t2=min(tb2,max(ty,0.));vec3 h=vec3(f,y,0.)+d3*t2;float hx=mod(h.x+bw*.5,bw)-bw*.5;
vec3 dk;if(t2<tb2)dk=d3.y<0.?vec3(.42,.385,.32)*mix(.95,.36,h.z/zb):vec3(.20,.18,.145);else{float wd=kd==3&&mod(bi,3.)<.5?.62:.48,hh=kd==3&&mod(bi,3.)<.5?2.3:2.35,lo=kd==3&&mod(bi,3.)<.5?0.:1.05,q2=max(abs(hx)-wd,max(lo-h.y,h.y-hh)),in2=clamp(.5-q2/max(fw,.02),0.,1.);dk=ti*(.40+.22*smoothstep(1.5,.0,abs(h.y-1.2)));dk=mix(dk,lo<.5?vec3(.085,.042,.020):vec3(.030,.034,.038),in2);dk=mix(dk,vec3(.42,.39,.33),clamp(.5-(q2-.16)/max(fw,.02),0.,1.)*(1.-in2));}
dk*=.62+.38*smoothstep(wh,wh*.35,h.y);c=mix(c,dk,a);gRg=mix(.8,.9,a);if(mid)c=mix(c,vec3(.13,.06,.028),a*.9);}
else{vec3 g=vec3(0.);float R0=gRg;glassy(n,vec2(f,y-wh*.5),vec2(ww,wh),vI.x+vM.y+bi+sd,min(fw*3.,1.),g);gEm*=a;c=mix(c,g,a);gRg=mix(R0,.10,a);float sh=smoothstep(-.34,-.02,d)*a;c*=1.-.4*sh;}
o*=1.-.22*smoothstep(.55,.0,vU.y)*step(vW.y,1.2);}
else if(mt==0){vec2 bk=w/vec2(1.32,.60);bk.x+=.5*mod(floor(bk.y),2.);float id=hs2(floor(bk)),e=min(.5-abs(fract(bk.x)-.5),(.5-abs(fract(bk.y)-.5))*.45),jt=an.y>.62?0.:1.-smoothstep(.004,.022,e-fw*.25);c=ti*(.70+.34*mix(1.,tl,.4+.6*nb)+.20*(tb-.9))*(1.+(id-.5)*.13)*(1.-jt*.34*smoothstep(.16,.03,fw));gNr=vec3((tn.xy-.5)*1.1*nb,0.);gRg=.70+tn.b*.25;}
else if(mt==1){c=vec3(.765,.715,.625)*(.80+.24*mix(1.,tl,.35+.4*nb)+.10*(tb-.8));gNr=vec3((tn.xy-.5)*.5*nb,0.);gRg=.44;}
else if(mt==2){c=vec3(.95,.62,.24)*(.92+.20*(tb-.5)+.10*(tl-1.)*nb);gRg=.30+.12*tl*nb;gMt=.80;gEm+=vec3(.050,.027,.006);gNr=vec3((tn.xy-.5)*.35*nb,0.);}
else if(mt==3){glassy(n,vU,vB.xy,vI.x+vM.y,min(fw*3.,1.),c);}
else if(mt==4){float g=texture2D(tA,vec2(w.x*1.7,w.y*.10)).g;float pl=floor(w.x/.24),e=abs(fract(w.x/.24)-.5);c=mix(vec3(.115,.052,.022),vec3(.205,.100,.046),g)*(.8+.4*hs2(vec2(pl,2.)))*(1.-.55*smoothstep(.44,.5,e)*smoothstep(.05,.01,fw));gRg=.52;}
else if(mt==5){/* 釉瓦：一片壓一片 */vec2 q=vU/vec2(.42,.36);q.x+=.5*mod(floor(q.y),2.);vec2 f=fract(q)-vec2(.5,0.);float e=length(vec2(f.x*1.05,max(0.,.52-f.y)))-.52,s=smoothstep(.10,.02,fw);float s2=smoothstep(.42,.12,fw),rw=smoothstep(1.5,.35,fw);c=RI[int(vI.z+.5)]*mix(1.,.72+.55*hs2(floor(q)),s2)*(1.+rw*(1.-s2)*.10*sin(q.y*6.2832))*(.90+.22*tb)*mix(1.,.62+.48*smoothstep(0.,.35,f.y)*smoothstep(.06,-.06,e),s);gRg=vI.z>1.5&&vI.z<2.5?.32:.26;gMt=vI.z>1.5&&vI.z<2.5?.9:.05;gNr=vec3(f.x*.55*s,(f.y-.5)*.35*s,0.);}
else if(mt==6){float st=step(.5,fract(vU.x/.62));c=mix(vec3(.72,.66,.54),RI[int(mod(vI.w*17.,2.))*3]*1.5+.02,st)*(.86+.28*fract(vU.y*9.));c*=.8+.2*tl;gRg=.92;}
else if(mt==7){vec3 q=vW*2.2;float g=hs2(floor(q.xz+q.y*.7)),g2=texture2D(tA,q.xy*.33+q.z*.21).g,g3=texture2D(tA,q.zx*.9+q.y*.4).g;c=mix(vec3(.018,.048,.010),vec3(.120,.190,.045),clamp(g*.35+g2*.5+(g3-.45)*1.3,0.,1.))*(.55+.45*smoothstep(.2,.55,g3+g2*.4));if(vU.x>.5&&g>.72)c=mix(vec3(.72,.18,.22),vec3(.85,.75,.70),hs2(floor(vW.xz*3.)));gRg=.8;}
else if(mt==8)c=ti*.10;
else if(mt==20){/* 碧玉：深淺的綠，帶鐵紅的紋，石縫嵌金 */vec2 bk=w/vec2(2.6,1.3);bk.x+=.5*mod(floor(bk.y),2.);float id=hs2(floor(bk));vec2 fb=abs(fract(bk)-.5);float jt=1.-smoothstep(.006,.022,min(.5-fb.x,(.5-fb.y)*.5)-fw*.2);vec2 q=w+id*vec2(31.,17.);float a=texture2D(tA,q/5.3).g,b=texture2D(tA,q.yx/1.7+a*.35).g,v=texture2D(tA,q/vec2(9.,2.6)+b*.12).r;c=mix(vec3(.012,.055,.028),vec3(.085,.205,.115),smoothstep(.30,.80,a*.55+b*.5+(id-.5)*.30));c=mix(c,vec3(.26,.36,.22),smoothstep(.66,.92,v)*.45);c=mix(c,vec3(.17,.040,.020),smoothstep(.40,.22,v)*smoothstep(.45,.65,b)*.7);gRg=.20+.12*b;gEm+=c*.035;jt*=smoothstep(.30,.05,fw);c=mix(c,vec3(.80,.50,.17),jt);gMt=.85*jt;gNr=vec3((tn.xy-.5)*.10*nb,0.);}
else if(mt==21){/* 根基：一層一樣寶石，鑲在金座裡 */float rw=clamp(floor(vU.y/.55),0.,11.);vec2 g=vec2(vU.x/1.5+.5*mod(rw,2.),vU.y/.55);vec2 f=(fract(g)-.5)*vec2(1.5,.55);float cs=hs2(vec2(floor(g.x),rw));vec2 h=abs(f)-vec2(.36+.10*cs,.045);float d=length(max(h,0.))+min(max(h.x,h.y),0.)-.135,aa=max(fw,.004);c=vec3(.70,.655,.56)*(.80+.24*mix(1.,tl,nb)+.10*(tb-.8));gRg=.5;float rm=smoothstep(.075+aa,.075-aa,d),gm=smoothstep(.02+aa,.02-aa,d);
c=mix(c,vec3(.92,.60,.22),rm);gMt=.9*rm*(1.-gm);gRg=mix(gRg,.28,rm);vec3 gc=GI[int(rw)]*(.75+.5*cs);vec3 V=normalize(cameraPosition-vW);vec2 fc=vec2(sign(f.x)*smoothstep(.10,.42,abs(f.x)),sign(f.y)*smoothstep(.02,.15,abs(f.y)));float tw=pow(max(0.,fract(sin(dot(floor(vec2(f.x*9.+V.x*7.,f.y*16.+V.y*7.)),vec2(41.3,17.9)))*917.3)),6.);c=mix(c,gc*(.55+.9*tw+.6*smoothstep(.1,-.1,f.y+f.x*.2)),gm);gRg=mix(gRg,.08,gm);gNr=mix(gNr,vec3(fc*.55,0.),gm*smoothstep(.12,.02,fw));gEm+=gc*gm*(.05+.20*tw+uNt*.42);}
else if(mt==22){/* 珍珠：看的角度不同，光澤就不同 */vec3 V=normalize(cameraPosition-vW);float nv=max(dot(n,V),0.),k=nv*2.2+vW.y*.05+tb*.5;vec3 ir=.5+.5*cos(6.283*(k+vec3(0.,.33,.67)));c=vec3(.80,.755,.725)*mix(vec3(1.),.80+.40*ir,.34)*(.92+.10*tl*nb);c+=vec3(.16,.13,.14)*pow(1.-nv,2.5);gRg=.17;gEm+=c*(.05+uNt*.30)+vec3(.05,.04,.045)*pow(1.-nv,3.);}
else if(mt==25){/* 珍珠燈 */c=vec3(.86,.83,.77);gRg=.2;gEm+=vec3(1.,.70,.38)*(uNt*2.6+.10);}
else if(mt==23){vec4 t=texture2D(tNm,(vec2(mod(vI.x,4.),2.-floor(vI.x/4.))+clamp(vU,.01,.99))/vec2(4.,3.));c=mix(vec3(.028,.050,.150),vec3(.95,.63,.24),t.a);gMt=.85*t.a;gRg=mix(.22,.30,t.a);gEm+=vec3(.9,.55,.2)*t.a*uNt*.5;}
else if(mt==24){vec2 bk=w/vec2(1.9,.80);bk.x+=.5*mod(floor(bk.y),2.);float id=hs2(floor(bk)),e=min(.5-abs(fract(bk.x)-.5),(.5-abs(fract(bk.y)-.5))*.45),jt=1.-smoothstep(.004,.020,e-fw*.25);c=vec3(.640,.565,.440)*(.70+.34*mix(1.,tl,.4+.6*nb)+.20*(tb-.9))*(1.+(id-.5)*.12)*(1.-jt*.34*smoothstep(.16,.03,fw));gNr=vec3((tn.xy-.5)*1.1*nb,0.);gRg=.75;}
else if(mt==26){vec2 q=w/1.16,ic=floor(q),e=.5-abs(fract(q)-.5);float id=hs2(ic),ck=mod(ic.x+ic.y,2.),em=min(e.x,e.y),nf=smoothstep(.5,.06,fw/1.16);c=mix(vec3(.715,.670,.585),vec3(.565,.490,.385),ck*.62*nf)*(.80+.24*mix(1.,tl,.35+.4*nb)+.10*(tb-.8))*(1.+(id-.5)*.10*nf);c*=1.-.45*smoothstep(.014+fw*.5,.003,em)*smoothstep(.14,.02,fw);float dm=smoothstep(.135+fw,.135-fw,e.x+e.y);c=mix(c,vec3(.030,.075,.235),dm*nf);gRg=mix(.33,.18,dm);gNr=vec3((tn.xy-.5)*.18*nb,0.);}
else if(mt==27){vec2 q=w/2.18,e=.5-abs(fract(q)-.5);float em=min(e.x,e.y),bm=smoothstep(.095+fw*.5,.095-fw*.5,em),gl=smoothstep(.022+fw*.5,.0,abs(em-.125)),g=texture2D(tA,e.x<e.y?vec2(w.x*1.7,w.y*.12):vec2(w.y*1.7,w.x*.12)).g;c=mix(vec3(.030,.066,.170)*(.8+.4*tb),vec3(.235,.125,.058)*(.7+.6*g),bm);c=mix(c,vec3(.78,.50,.18),gl*(1.-bm));vec2 st=(fract(q)-.5);float ro=length(st),an2=atan(st.y,st.x),sr=smoothstep(.02+fw,.0,ro-.10-.045*cos(an2*8.));c=mix(c,vec3(.80,.52,.19),sr);c*=mix(1.,.72,smoothstep(.15,.10,em)*(1.-bm));gEm+=c*.10;gRg=.55;}
else if(mt==28){/* 麥稈 */float a=atan(vN.x,vN.z)*9.+vW.y*2.;c=vec3(.56,.40,.145)*(.62+.55*hs2(vec2(floor(a*3.),floor(vW.y*7.+a))))*(.8+.4*tl);gRg=.9;}
else{c=vec3(.05,.16,.17);gRg=.08;}
c*=mix(.30,1.,clamp(o,0.,1.));diffuseColor.rgb=c;
/* 夜裡街上的燈往上照著牆腳 */gEm+=diffuseColor.rgb*vec3(1.,.62,.30)*uNt*(1.-gMt*.6)*(.055+.36*exp(-max(vW.y-.4,0.)*.26))*clamp(.4+o*.6,0.,1.)*(.55+.45*clamp(1.-n.y,0.,1.));}`)
.replace('#include <roughnessmap_fragment>','float roughnessFactor=clamp(gRg,.05,1.);').replace('#include <metalnessmap_fragment>','float metalnessFactor=gMt;')
.replace('#include <normal_fragment_maps>',`{vec3 wn=normalize(vN),an=abs(wn);vec3 q=an.y>.62?vec3(gNr.x,0.,gNr.y):an.x>an.z?vec3(0.,gNr.y,gNr.x):vec3(gNr.x,gNr.y,0.);wn=normalize(wn+q);normal=normalize((viewMatrix*vec4(wn,0.)).xyz);}`)
.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance+=gEm;')};m.customProgramCacheKey=()=>'s-cty'+key;return m};
