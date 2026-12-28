/* 碰撞 */
const boxes=[],rounds=[[LAKE.x,LAKE.z,LAKE.r+.2],[FIRE.x,FIRE.z,1.6]];
const wall=(w,h,d,x,y,z,m=M.wall)=>{add(box(w,h,d),m,x,y,z);boxes.push([x-w/2,x+w/2,z-d/2,z+d/2])};

/* 大教堂：正門 z -55，內部 x ±14、z -58..-120，穹頂中心 z -98 */
const inst=(g,m,a,sh)=>{const I=new T.InstancedMesh(g,m,a.length),o=new T.Object3D();a.forEach((q,i)=>{o.position.set(q[0],q[1],q[2]);o.scale.set(q[3],q[4]||q[3],q[3]);o.rotation.y=q[0]*7;o.updateMatrix();I.setMatrixAt(i,o.matrix)});I.castShadow=!!sh;I.receiveShadow=true;I.frustumCulled=false;if(m.map==leafT)I.customDepthMaterial=leafDepth;sc.add(I)};
const sm=(h,o)=>mt(h,{flatShading:false,roughness:.6,...o}),trav=detail(sm('#d0bd98',{roughness:.92}),'block'),marble=detail(sm('#efe3cd',{roughness:.42}),'marble'),gilt=sm('#f3b844',{metalness:.80,roughness:.33,emissive:C('#3a2204')}),lead=detail(sm('#8b979f',{metalness:.30,roughness:.55}),'lead'),bronze=sm('#6b4426',{metalness:.3,roughness:.5});
const tex=(w,h,f,rx,ry)=>{const g=document.createElement('canvas');g.width=w;g.height=h;f(g.getContext('2d'));const t=new T.CanvasTexture(g);t.encoding=T.sRGBEncoding;t.anisotropy=4;if(rx){t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(rx,ry)}return t};
const cyl=new T.CylinderGeometry(.86,1,1,32,6),cap=new T.CylinderGeometry(1.35,.9,1,12),base=new T.CylinderGeometry(1.15,1.3,1,14);
const COLS=[];
const column=(x,z,r,h,y=0,gold,solid=true,ry=0)=>{COLS.push([x*CK,kz(z),r*CK,y*CK,(y+h)*CK,gold?(z<-57?'N':'P'):solid?'T':'D',ry]);if(solid)rounds.push([x,z,r*1.15])};
const statA=[],headA=[],statue=(x,y,z,s=1)=>{statA.push([x,y+1.1*s,z,s,2.2*s]);headA.push([x,y+2.45*s,z,.34*s])};
const ch0=sc.children.length,bx0=boxes.length,rd0=rounds.length;
/* 廣場與柱廊 */
const plaza=new T.Mesh(new T.CircleGeometry(23,64),new T.MeshStandardMaterial({roughness:.95,map:tex(1024,1024,c=>{c.fillStyle='#b99f76';c.fillRect(0,0,1024,1024);c.translate(512,512);c.strokeStyle='#d9c8a4';c.lineWidth=9;for(let i=0;i<16;i++){c.rotate(Math.PI/8);c.beginPath();c.moveTo(70,0);c.lineTo(512,0);c.stroke()}for(const r of [70,210,350,480]){c.beginPath();c.arc(0,0,r,0,7);c.stroke()}c.fillStyle='#c9553f';for(let i=0;i<16;i++){c.rotate(Math.PI/8);c.fillRect(272,-9,18,18)}c.fillStyle='#c9964a';c.beginPath();c.arc(0,0,40,0,7);c.fill()})}));detail(plaza.material,'pave');{const m=plaza.material,f=m.onBeforeCompile;m.map=null;m.color.copy(C('#b0a084'));m.onBeforeCompile=S=>{f(S);S.fragmentShader=S.fragmentShader.replace('vec4 nq=vec4(',`{vec2 pc=vW.xz-vec2(0.,-69.);float r=length(pc),w=length(vec2(length(dX.xz),length(dY.xz)))*.6+.004,sa=atan(pc.y,pc.x)*2.5464791,k=floor(sa+.5),fa=(sa-k)*.3926991*r,rr=min(min(abs(r-20.5),abs(r-31.)),min(abs(r-41.5),abs(r-52.)));vec3 tx_=clamp(tc/av,.55,1.5);
float sp=abs(fa),on=step(20.5,r),b0=max(1.-smoothstep(.36-w,.36+w,rr),(1.-smoothstep(.27-w,.27+w,sp))*on),b1=max(1.-smoothstep(.47-w,.47+w,rr),(1.-smoothstep(.37-w,.37+w,sp))*on);
float sec=mod(floor(sa)+floor((r-20.5)/10.5),2.);diffuseColor.rgb*=1.+(sec-.5)*.13*on;
diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.150,.140,.128)*tx_,b1*.82);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.660,.610,.520)*mix(vec3(1.),tx_,.45),b0);
float nr_=abs(r-31.)<abs(r-41.5)?31.:41.5,q=length(vec2(r-nr_,fa)),od=mod(k+(nr_>35.?1.:0.),2.);vec3 dk=mix(vec3(.170,.050,.044),vec3(.052,.112,.078),od);float gr=fract(sin(dot(floor(vW.xz*46.),vec2(12.99,78.23)))*43758.5);dk*=.86+.34*gr*smoothstep(.03,.006,w);
diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.660,.610,.520)*mix(vec3(1.),tx_,.45),1.-smoothstep(1.42-w,1.42+w,q));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.150,.140,.128),(1.-smoothstep(1.16-w,1.16+w,q)));diffuseColor.rgb=mix(diffuseColor.rgb,dk,1.-smoothstep(1.08-w,1.08+w,q));}
vec4 nq=vec4(`)};m.customProgramCacheKey=()=>'t-plz'}plaza.rotation.x=-Math.PI/2;plaza.position.set(0,.06,-36);plaza.receiveShadow=true;sc.add(plaza);
add(box(37,.08,6),trav,0,.05,-52.5,{cast:false});
for(const s of [-1,1]){for(let i=0;i<=12;i++){const a=(-38+i*8)*Math.PI/180;for(const r of [18.6,21.6])column(s*Math.cos(a)*r,-36+Math.sin(a)*r,.55,7.4,0,0,true,-s*a);if(i%2==0)statue(s*Math.cos(a)*20.1,9.0,-36+Math.sin(a)*18.8,.8)}
  trav.side=T.DoubleSide;
}
/* 廣場正中央的噴水池 */
const founL=new T.PointLight('#ffd9a0',0,60,1.3);founL.position.set(0,2.2,-29);sc.add(founL);
rounds.push([0,-36,6.4]);
