/* 伊甸園：生命樹下的泉源分為四道河 */
const wm=new T.MeshStandardMaterial({color:C('#5fa6e8'),roughness:.18,metalness:.15}),flow=tex(64,256,c=>{c.fillStyle='#cfe8ff';c.fillRect(0,0,64,256);for(let i=0;i<46;i++){c.fillStyle=['#ffffff','#9fcdf5','#e8f5ff'][i%3];c.fillRect((i*23)%64,(i*61)%256,3+(i%4)*2,30+(i*17)%60)}},2,8);
for(const pts of [[[-80,-60],[-130,-72],[-172,-52],[-206,-62],[-300,-92],[-430,-110]],[[-80,-60],[-88,-112],[-64,-160],[-80,-216],[-78,-240],[-98,-310],[-86,-430],[-104,-570]],[[-80,-60],[-106,-14],[-98,48],[-132,104],[-126,146],[-176,236],[-190,300]],[[-80,-60],[-58,-18],[-54,34],[-16,77],[46,86],[98,58],[150,74],[206,60],[310,6],[430,-34]]]){
  const cv3=new T.CatmullRomCurve3(pts.map(q=>new T.Vector3(q[0],0,q[1]))),n=230,v=[],u=[],ix=[];let len=0,o=null;for(let i=0;i<=n;i++){const p=cv3.getPoint(i/n),a=Math.atan2(p.z-ZC,p.x),d=Math.hypot(p.x,p.z-ZC)-sandR(a);if(d>9)break;if(i)ix.push(i*4-4,i*4-3,i*4,i*4-3,i*4+1,i*4,i*4-3,i*4-2,i*4+1,i*4-2,i*4+2,i*4+1,i*4-2,i*4-1,i*4+2,i*4-1,i*4+3,i*4+2);const t=cv3.getTangent(i/n),w=2.7+Math.sin(i*.31)*.5+i/n*1.2;if(d<.5)RV.push([p.x,p.z,w]);len+=o?Math.hypot(p.x-o.x,p.z-o.z):0;o=p;for(const s of [1,.34,-.34,-1]){const e=(w+(d>-7?.5:2.4))*s;v.push(p.x+t.z*e,d<-7?WL:Math.max(-1.16,WL+bchY(p.x,p.z)+.12-.05*sst(-7,-2,d)),p.z-t.x*e);u.push(e,len)}}
const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setAttribute('uv',new T.Float32BufferAttribute(u,2));g.setIndex(ix);g.computeVertexNormals();const q=wm.clone();q.userData.wk=3;q.side=T.DoubleSide;const e=new T.Mesh(g,q);rivM.push(q);e.receiveShadow=true;sc.add(e)}
{const q=wm.clone();rivM.push(q);beach(EDEN.x,.045,EDEN.z,15.1,1.4,3.1);add(blob(15.4,.5,5.2),q,EDEN.x,WL,EDEN.z,{rx:-Math.PI/2,cast:false})}

/* 生命樹 */
const BT=[],TR=[],JC=[];const bigTree=(x,z,k,s,m,n,f,y)=>{BT.push({x,y,z,k,s,r:1.1,m,n,f});rounds.push([x,z,1.55])};
bigTree(EDEN.x,EDEN.z,'jac',1.46,sm('#f0a820',{roughness:.28,metalness:.25,emissive:C('#8a4c08')}),90,.25,.30);
bigTree(KNOW.x,KNOW.z,'oak',3.9,sm('#c4242c',{roughness:.35,emissive:C('#2a0406')}),46,.19,-.12);
const lifeL=new T.PointLight('#ffe08a',.5,44,1.4);lifeL.position.set(EDEN.x,10,EDEN.z);sc.add(lifeL);
/* 名場面的沙地與小徑（先鋪好，花草樹木會自動讓開） */
beach(TAB.x,.03,TAB.z,32,2.2,8.1);beach(BAB.x,.028,BAB.z,51,2.4,6.4);beach(HAN.x-30,.03,HAN.z,49,2.4,2.9);beach(-194,.029,HAN.z,15,2,1.3);beach(SEA.o[0]+2,.03,SEA.o[1]-13,17,1.8,5.7);
strip(-96,-80,-150,-108,2.6);strip(-150,-108,-190,-170,2.6);strip(-190,-170,-198,-188,2.8);strip(-193,-178,-158,-270,2.6);strip(-158,-270,-163,-352,2.8);strip(-96,-46,-150,-18,2.6);strip(-150,-18,-189,26.6,3);
strip(0,92,-14,150,2.8);strip(-14,150,-36,205,2.8);strip(-36,205,-50,220,2.8);
strip(0,-13,-36,-21,2.6);strip(-36,-21,-64,-46,2.6);strip(0,48,0,92,3.6);
{const P=[[0,90],[6,103],[30,112],[52,103],[70,92],[118,106],[176,122],fromArk(-14,108),fromArk(0,130),fromArk(0,149)].map(q=>new T.Vector3(q[0],0,q[1])),c=new T.CatmullRomCurve3(P),n=90;let a=c.getPoint(0);for(let i=1;i<=n;i++){const b=c.getPoint(i/n);strip(a.x,a.z,b.x,b.z,2.8);a=b}}strip(35,-11,96,4,2.6);strip(19,4,60,40,2.4);
/* 石拱橋：拱圈一塊塊楔石，欄牆順著橋面起伏 */
const bridge=z0=>{const st=detail(mt('#c9b696',{roughness:.95}),'pave'),vs=detail(mt('#d3c3a4',{roughness:.92}),'block'),L=8.2,y=z=>.06+1.02*Math.pow(Math.max(0,Math.cos(z/L*Math.PI/2)),1.4),N=34,W=2.35,rib=(xa,xb,lo,hi,z1,z2,n)=>{const p=[],ix=[],q=(a,b,c,d)=>{const k=p.length/3;p.push(...a,...b,...c,...d);ix.push(k,k+1,k+2,k,k+2,k+3)};for(let i=0;i<n;i++){const a=z1+(z2-z1)*i/n,b=z1+(z2-z1)*(i+1)/n,A=lo(a),B=lo(b),Cc=hi(a),D=hi(b);q([xb,A,a],[xb,Cc,a],[xb,D,b],[xb,B,b]);q([xa,A,a],[xa,B,b],[xa,D,b],[xa,Cc,a]);q([xa,Cc,a],[xa,D,b],[xb,D,b],[xb,Cc,a]);q([xa,A,a],[xb,A,a],[xb,B,b],[xa,B,b])}q([xa,lo(z1),z1],[xa,hi(z1),z1],[xb,hi(z1),z1],[xb,lo(z1),z1]);q([xa,lo(z2),z2],[xb,lo(z2),z2],[xb,hi(z2),z2],[xa,hi(z2),z2]);const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);g.computeVertexNormals();return g},
/* 拱腹 */Rr=3.6,und=z=>Math.abs(z)<Rr?-1.1+1.62*Math.sqrt(Math.max(0,1-z*z/(Rr*Rr))):-1.2;st.side=vs.side=T.DoubleSide;
add(rib(-W,W,und,z=>y(z)-.02,-L,L,64),st,0,0,z0);for(const s of [-1,1]){const a=s*(W-.02),b=s*(W+.34),lo=Math.min(a,b),hi=Math.max(a,b);add(rib(lo,hi,z=>und(z)<-1?-.6:und(z)-.02,z=>y(z)+.78,-L,L,64),st,0,0,z0);add(rib(lo-.05,hi+.05,z=>y(z)+.78,z=>y(z)+.93,-L-.05,L+.05,64),st,0,0,z0);
/* 楔石：順著拱腹的法線切開，每塊倒角、深淺略有不同 */
{const X0=s*(W+.20),V=[],tri=(...q)=>{for(const k of q)V.push(...k)},quad=(a,b,c,d)=>tri(a,b,c,a,c,d),A0=Rr,B0=1.62,Y0=-1.1,pt=(t,d)=>{const c=Math.cos(t),q=Math.sin(t),nx=c/A0,ny=q/B0,l=Math.hypot(nx,ny);return [A0*c+nx/l*d,Y0+B0*q+ny/l*d]},
stone=(P,x1,bv)=>{const c=[P.reduce((a,q)=>a+q[0],0)/P.length,P.reduce((a,q)=>a+q[1],0)/P.length],I=P.map(q=>{const dx=c[0]-q[0],dy=c[1]-q[1],l=Math.hypot(dx,dy);return [q[0]+dx/l*bv*1.35,q[1]+dy/l*bv*1.35]}),n=P.length,f=(q,x)=>[X0+s*x,q[1],q[0]];for(let i=0;i<n;i++){const j=(i+1)%n;quad(f(P[i],0),f(P[j],0),f(P[j],x1-bv),f(P[i],x1-bv));quad(f(P[i],x1-bv),f(P[j],x1-bv),f(I[j],x1),f(I[i],x1))}for(let i=1;i<n-1;i++)tri(f(I[0],x1),f(I[i],x1),f(I[i+1],x1))};
const n=19;for(let i=0;i<n;i++){const k=i==(n-1)/2,g=.0055,t0=i/n*Math.PI+g,t1=(i+1)/n*Math.PI-g,d=k?.66:i%2?.52:.44,x1=k?.36:.235+((i*7)%5)*.007,I=k?-.06:-.012;stone([pt(t0,I),pt((t0+t1)/2,I),pt(t1,I),pt(t1,d),pt(t0,d)],x1,k?.035:.022)}
/* 橋面下的一道線腳 */for(let i=0;i<26;i++){const z1=-L+(i+.5)/26*2*L-L/26+.006,z2=z1+2*L/26-.012,h=z=>y(z)-.10;stone([[z1,h(z1)-.13],[z2,h(z2)-.13],[z2,h(z2)],[z1,h(z1)]],.245,.022)}
/* 拱腳的墩石與分水尖 */for(const e of [-1,1]){for(let j=0;j<2;j++){const w=.92-j*.10,h=.36,z=e*(Rr+.34);stone([[z-w/2,-1.24+j*h],[z+w/2,-1.24+j*h],[z+w/2,-1.24+j*h+h-.02],[z-w/2,-1.24+j*h+h-.02]],.44-j*.07,.03)}}
const G=new T.BufferGeometry();G.setAttribute('position',new T.Float32BufferAttribute(V,3));G.computeVertexNormals();add(G,vs,0,0,z0)}
for(const e of [-1,1]){add(box(.62,1.5,.62),st,s*(W+.16),.52,z0+e*(L+.15));add(box(.78,.14,.78),st,s*(W+.16),1.33,z0+e*(L+.15));add(new T.SphereGeometry(.24,20,14),st,s*(W+.16),1.6,z0+e*(L+.15))}
boxes.push([s*(W+.15)-.3,s*(W+.15)+.3,z0-L-.4,z0+L+.4])}};
/* 河上的橋 */
{const q=RV.filter(p=>Math.abs(p[0])<4);const z=q.reduce((a,p)=>a+p[1],0)/q.length;BR.z=z;bridge(z)}
/* 山上的瀑布 */
{const v=[],uv=[],ix=[],n=120;for(let i=0;i<=n;i++){const d=24+i/n*127,a=Math.PI*1.02+Math.sin(i*.16)*.05,x=MX+Math.cos(a)*d,z=MC-Math.sin(a)*d*-1*.25+8;for(const s of [-1,1]){const zz=z+s*(1.6+i/n*1.4);v.push(x,Math.max(.1,Math.max(hm(x,z-1.5),hm(x,z+1.5),hm(x,z))+.7),zz);uv.push((s+1)/2,i/10)}if(i<n){const k=i*2;ix.push(k,k+1,k+2,k+1,k+3,k+2)}}
const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(ix);sc.add(new T.Mesh(g,new T.MeshBasicMaterial({map:flow,side:T.DoubleSide})));flow.repeat.set(1,1);const X=v[n*6],Z=v[n*6+2]+3;beach(X-4,.04,Z,9.8,1.2,1.9);const q=wm.clone();rivM.push(q);add(blob(9.6,.4,4.4),q,X-4,WL,Z,{rx:-Math.PI/2,cast:false});RV.push([X-4,Z,8]);for(let i=0;i<9;i++)add(new T.IcosahedronGeometry(.8+(i%3)*.4,2),M.stone,X-4+Math.cos(i*.7)*8.3,.3,Z+Math.sin(i*.7)*8.3)}
