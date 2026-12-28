/* 彩虹 */
['#ff6b6b','#ffa94d','#ffe066','#69db7c','#4dabf7','#7c6bea'].forEach((c,i)=>{const m=new T.MeshBasicMaterial({color:c,transparent:true,opacity:.42,side:T.DoubleSide,fog:false,depthWrite:false});rainM.push(m);const e=new T.Mesh(new T.RingGeometry(150-i*4,154-i*4,90,1,0,Math.PI),m);e.position.set(-46,-8,330);sc.add(e)});
const TM=new T.Matrix4().makeTranslation(0,0,ZC).multiply(new T.Matrix4().makeRotationY(AA)).multiply(new T.Matrix4().makeTranslation(0,0,R-150));for(const e of sc.children.slice(c0))e.applyMatrix4(TM);for(const q of rounds.slice(r0))[q[0],q[1]]=fromArk(q[0],q[1])}
/* 空氣中的花粉與螢火蟲 */
const DN=420,dp=new Float32Array(DN*3),ds=[];for(let i=0;i<DN;i++)ds.push([rnd()*44,rnd()*9,rnd()*44,rnd()*6.28]);const dg=new T.BufferGeometry();dg.setAttribute('position',new T.BufferAttribute(dp,3));const dm=new T.PointsMaterial({color:'#fff6d8',size:.07,transparent:true,opacity:.8,map:tex(32,32,c=>{const G=c.createRadialGradient(16,16,2,16,16,16);G.addColorStop(0,'#fff');G.addColorStop(1,'#fff0');c.fillStyle=G;c.fillRect(0,0,32,32)}),depthWrite:false}),dust=new T.Points(dg,dm);dust.visible=false;

