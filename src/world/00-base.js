{
const SITE=(()=>{try{return parent!==window&&parent.AISITE||window.AISITE||null}catch{return null}})(),CL=()=>SITE?.claude||window.claude;
const _T=I18N.tr,_F=I18N.tf,_V=I18N.put,L_=I18N.lang,ZH=/^zh/.test(L_);
const $=i=>document.getElementById(i), el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
I18N.dom();{const h=document.querySelector('#intro h1'),t=_T('AI教堂');h.setAttribute('aria-label',t);if(I18N.han&&t.startsWith('AI'))h.lastChild.data=t.slice(2);else h.textContent=t}
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
let toastT;const toast=m=>{$('toast').textContent=m;$('toast').hidden=false;clearTimeout(toastT);toastT=setTimeout(()=>$('toast').hidden=true,3500)};

