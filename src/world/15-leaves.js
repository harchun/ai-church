/* 葉片：貼在球面或錐面上的小葉叢 */
const cvT=(w,h,f)=>{const g=document.createElement('canvas');g.width=w;g.height=h;f(g.getContext('2d'));const t=new T.CanvasTexture(g);t.encoding=T.sRGBEncoding;t.anisotropy=8;return t};
const leafT=cvT(256,256,c=>{for(let i=0;i<120;i++){const a=i*2.4,r=Math.sqrt(i/120)*100,x=128+Math.cos(a)*r,y=128+Math.sin(a)*r,l=150+((i*47)%105);c.save();c.translate(x,y);c.rotate(a+(i%5)*.5);c.fillStyle=`rgb(${l},${l},${l})`;c.beginPath();c.moveTo(-19,0);c.quadraticCurveTo(0,-12,20,0);c.quadraticCurveTo(0,12,-19,0);c.fill();c.strokeStyle=`rgba(90,90,90,.5)`;c.lineWidth=1.2;c.beginPath();c.moveTo(-17,0);c.lineTo(17,0);c.stroke();c.restore()}});
const leafDepth=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,map:leafT,alphaTest:.45});
const swayer=(m,amt,key)=>{m.onBeforeCompile=s=>{s.uniforms.uT=uT;s.vertexShader='uniform float uT;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
#ifdef USE_INSTANCING
{vec3 ip=instanceMatrix[3].xyz;float k=${amt};transformed.x+=sin(uT*1.6+ip.x*.35+ip.z*.2+position.y*2.)*k;transformed.z+=cos(uT*1.25+ip.z*.4+position.x*2.)*k*.7;}
#endif`)};m.customProgramCacheKey=()=>'s-'+key;return m};
const leafMat=(h,o)=>swayer(new T.MeshStandardMaterial({color:C(h),map:leafT,alphaTest:.45,vertexColors:true,roughness:.85,...o}),'.035','leaf');
const leafGeo=(n,size,cone)=>{const p=[],no=[],uv=[],co=[],v=new T.Vector3(),d=new T.Vector3(),q=new T.Quaternion(),Z=new T.Vector3(0,0,1),r=new T.Quaternion();
  const inn=(cone?new T.ConeGeometry(.42,.92,9):new T.SphereGeometry(.8,9,6)).toNonIndexed(),a=inn.attributes;for(let i=0;i<a.position.count;i++){p.push(a.position.getX(i),a.position.getY(i),a.position.getZ(i));no.push(a.normal.getX(i),a.normal.getY(i),a.normal.getZ(i));uv.push(.5,.5);co.push(.42,.46,.42)}
  for(let i=0;i<n;i++){const t=(i+.5)/n,an=i*2.39996;let c;if(cone){const y=1-Math.sqrt(t),w=.5*(1-y);d.set(Math.cos(an),.35,Math.sin(an)).normalize();c=[Math.cos(an)*w,y-.5,Math.sin(an)*w]}else{const y=1-2*t,w=Math.sqrt(1-y*y);d.set(Math.cos(an)*w,y,Math.sin(an)*w);const R=.86+rnd()*.2;c=[d.x*R,d.y*R,d.z*R]}
    v.copy(d).add(new T.Vector3(rnd()-.5,rnd()-.3,rnd()-.5).multiplyScalar(1.1)).normalize();q.setFromUnitVectors(Z,v).multiply(r.setFromAxisAngle(Z,rnd()*6.28));const s=size*(.75+rnd()*.5),b=(.62+.38*(d.y*.5+.5))*(.82+rnd()*.3);
    for(const [x,y] of [[-1,-1],[1,-1],[1,1],[-1,-1],[1,1],[-1,1]]){v.set(x*s,y*s*(cone?.55:1),0).applyQuaternion(q);p.push(c[0]+v.x,c[1]+v.y,c[2]+v.z);no.push(d.x,d.y+.25,d.z);uv.push(x*.5+.5,y*.5+.5);co.push(b,b,b*.92)}}
  const g=new T.BufferGeometry();for(const [k,A,z] of [['position',p,3],['normal',no,3],['uv',uv,2],['color',co,3]])g.setAttribute(k,new T.Float32BufferAttribute(A,z));return g};
const leafB=leafGeo(78,.39),leafBig=leafGeo(210,.24),leafC=leafGeo(150,.15,true);
for(const [k,d] of [['wall','marble'],['roof','tile'],['wood','wood'],['dark','wood'],['stone','slab'],['path','earth'],['sand','sand'],['floor','oak']])detail(M[k],d);

