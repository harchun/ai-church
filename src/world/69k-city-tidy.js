/* ======== 收拾：草木不長在房子裡，也不長在步道中間 ========
   各處的樹、灌木是照園子與街道的範圍種的；種完以後在這裡統一檢查一次，壓到房子或步道的就拿掉（屋頂花園的不算） */
inBld.R.push(...BLT);
{const un=(x,z)=>{for(let i=rounds.length;i--;)if(rounds[i][0]===x&&rounds[i][1]===z)rounds.splice(i,1)},
lane=(x,z,p)=>PTH.some(q=>x>q[0]+p&&x<q[1]-p&&z>q[2]+p&&z<q[3]-p),city=(x,z)=>Math.abs(x)<316&&Math.abs(z-CTY.z)<316,
sweep=(A,at)=>{for(let i=A.length;i--;){const [x,z,y]=at(A[i]);if(y<2.5&&city(x,z)&&(inBld(x,z,.1)||lane(x,z,.2))){A.splice(i,1);un(x,z)}}};
for(const A of bu)sweep(A,q=>[q[0],q[2],q[5]||0]);sweep(TR,q=>[q[0],q[1],q[4]||q[5]||0]);sweep(JC,q=>[q[0],q[2],q[1]]);sweep(pt,q=>[q[0],q[2],q[1]-q[4]/2]);sweep(cyp,q=>[q[0],q[2],q[1]-q[4]*.536])}
