/* 草木 */
const segD=(x,z,[a,b,c,d])=>{const u=c-a,v=d-b,t=Math.max(0,Math.min(1,((x-a)*u+(z-b)*v)/(u*u+v*v)));return Math.hypot(x-a-u*t,z-b-v*t)};
/* 空地：p 是植物的大小。先看不用算三角函數的，最後才比岸線 */
const free=(x,z,p)=>{const D=Math.hypot(x,z-ZC);if(D>R+28)return false;const cd=ctyD(x,z);if(cd<9+p*3){if(cd>-6||!inYard(x,z,-1-p))return false;
if(Math.abs(x)<49+p&&z<-108&&z>-290||Math.hypot(x,z+69)<=58+p*2||Math.abs(x-100)<19+p&&z<4+p&&z>-58-p||Math.hypot(x-FIRE.x,z-FIRE.z)<=(p>0?13:6)||Math.abs(x-WALLP.x)<4+p&&Math.abs(z-WALLP.z)<5+p||p>0&&(Math.hypot(x-GARDEN.x,z-GARDEN.z)<8||Math.abs(x)<9&&z>-20&&z<60))return false}
else{if(Math.hypot(x-EDEN.x,z-EDEN.z)<=14+p*5||Math.hypot(x-KNOW.x,z-KNOW.z)<=3+p*5||Math.hypot(x-MX,z-MC)<=MR+3+p*3||p>0&&(toArk(x,z)[1]>98&&Math.abs(toArk(x,z)[0])<30||Math.hypot(x-MX,z-MC-162)<19||Math.abs(x)<30&&z<STZ+26&&z>200||Math.hypot(x-EDEN.x-37,z-EDEN.z-24)<13+p*2))return false}
return SG.every(s=>segD(x,z,s)>s[4]/2+.5+p)&&RV.every(r=>Math.hypot(x-r[0],z-r[1])>r[2]+1+p)&&BLB.every(b=>Math.hypot(x-b[0],z-b[1])>b[2]+b[3]*wob(Math.atan2(z-b[1],x-b[0]),b[4])+.4+p)&&(D<R-60||D<grassR(Math.atan2(z-ZC,x))-1-p)};
const SGB=[],BBD=BLB.find(b=>b[0]==BAB.x&&b[1]==BAB.z),br0=BBD[2];{const p=(a,r)=>[BAB.x+Math.cos(a)*r,BAB.z+Math.sin(a)*r];for(let i=0;i<24;i++){const a=i/24*Math.PI*2,b=(i+1)/24*Math.PI*2;SGB.push([...p(a,44.5),...p(b,44.5),10+2.4*Math.sin(i*2.1)])}SGB.push(...[[41,0,58,11,13],[58,11,63,18,8],[43,23,59,27,11],[51,32,43,24,9],[45,-16,63,-22,11],[65,-26,59,-28,9]].map(q=>[BAB.x+q[0],BAB.z+q[1],BAB.x+q[2],BAB.z+q[3],q[4]]))}BBD[2]=35;SG.push(...SGB);
