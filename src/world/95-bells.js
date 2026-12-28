/* ---------- 鐘聲 ---------- */
$('bell').onclick=()=>{sound();fx('bell',.55,{r:1,rv:1})};

let lastH=new Date().getHours();setInterval(()=>{const h=new Date().getHours();if(h!=lastH){lastH=h;if(S.ctx&&S.on&&S.ctx.state=='running'){const n=h%12||12;for(let i=0;i<Math.min(n,12);i++)setTimeout(()=>$('bell').onclick(),i*2600);toast(_F('整點鐘聲，{0} 點',h))}}},5000);

I18N.sos?.();I18N.credit?.($('bcr'));
SITE?.hello?.();
