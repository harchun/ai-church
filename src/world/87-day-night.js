/* 日夜 */

/* 時辰：晨、晝、昏、夜。陣列都是線性色 */
const TOD={dawn:{n:'清晨',d:[-.7876,.4384,.4331],L:0,s:[1,.775,.50],si:3.7,hs:[.50,.60,.88],hg:[.46,.40,.26],hi:1.08,Z:[.075,.19,.46],M:[.30,.45,.68],H:[.88,.77,.62],G:[1.35,.86,.44],cs:[1.30,1.02,.74],ca:[.40,.48,.66],f:[.76,.70,.62],fs:[.62,.36,.13],b:.00050,m:.00115,ex:.60,sea:[.018,.085,.15]},
noon:{n:'白晝',d:[-.6806,.6299,.3743],L:1,s:[1,.93,.80],si:3.3,hs:[.46,.60,.94],hg:[.44,.42,.28],hi:1.05,Z:[.040,.145,.44],M:[.17,.38,.72],H:[.60,.74,.88],G:[1.0,.86,.62],cs:[1.18,1.10,.98],ca:[.40,.52,.74],f:[.58,.70,.84],fs:[.22,.17,.09],b:.00036,m:.00022,ex:.55,sea:[.012,.085,.17]},
dusk:{n:'黃昏',d:[-.9162,.1564,.3689],L:2,s:[1,.50,.22],si:3.9,hs:[.50,.46,.66],hg:[.50,.34,.22],hi:.98,Z:[.070,.125,.32],M:[.36,.31,.36],H:[1.18,.62,.29],G:[1.75,.66,.20],cs:[1.65,.76,.36],ca:[.38,.33,.42],f:[.84,.54,.36],fs:[.95,.38,.10],b:.00055,m:.00105,ex:.66,sea:[.03,.06,.13]},
night:{n:'夜晚',s:[.50,.62,1],si:.74,hs:[.26,.33,.62],hg:[.13,.14,.19],hi:.52,Z:[.0045,.0085,.030],M:[.013,.022,.060],H:[.048,.058,.105],G:[.10,.13,.20],cs:[.19,.23,.35],ca:[.024,.030,.055],f:[.040,.050,.092],fs:[.03,.04,.07],b:.00050,m:.0010,ex:1.02,sea:[.004,.010,.026]}};
let tod='dawn',nt=0,nk=-1,sunB=1.35,hemB=.3,shade=1,vis=0,kn2=0,hzB=0,hzM=0;
const mix=k=>{const a=TOD[tod=='night'?'noon':tod],b=TOD.night,n=(x,y)=>x+(y-x)*k,v=(q,c)=>c.setRGB(n(a[q][0],b[q][0]),n(a[q][1],b[q][1]),n(a[q][2],b[q][2])),l=(x,y)=>new T.Color(x).lerp(new T.Color(y),k).convertSRGBToLinear();
v('Z',SKU.Zc.value);v('M',SKU.Mc.value);v('H',SKU.Hc.value);v('G',SKU.Gc.value);v('cs',SKU.Cs.value);v('ca',SKU.Ca.value);SKU.nn.value=k;SKU.cL.value=a.L;v('f',sc.fog.color);v('fs',GU.uFs.value);hzB=n(a.b,b.b);hzM=n(a.m,b.m);
v('s',sun.color);sunB=n(a.si,b.si);v('hs',hemi.color);v('hg',hemi.groundColor);hemB=n(a.hi,b.hi);EX.d=n(a.ex,b.ex);EX.k=k;v('sea',WU.uSe.value);uSky.value.copy(SKU.Mc.value);uHor.value.copy(SKU.Hc.value);
lifeL.intensity=.35+k*1.5;for(const [m,b0] of envM)m.envMapIntensity=b0*(tod=="night"?1:1-.7*k);inL.intensity=.16-k*.10;inL2.intensity=.16-k*.10;fireL.intensity=.9+k*1.6;lakeL.intensity=k*1.4;founL.intensity=k*.5;gloC.L.forEach(l=>l.intensity=k*2.2);ARKW.m.color.setRGB(n(.075,2.3),n(.05,1.35),n(.03,.55));dm.color.copy(l('#fff6d8','#d8ff7a'));dm.size=.055+k*.075;GU.uWs.value.z=k*.42;rainM.forEach(m=>m.opacity=.34*(1-k*.85));uNt.value=k;NPL.forEach(l=>l.intensity=0);for(const [m,p,q] of GLS)m.color.setRGB(n(p,q[0]),n(p,q[1]),n(p,q[2]))};
/* 換時辰：太陽換位置，重算遠處的影子與環境反光 */
const ENV={};let envPM=null;const envOf=()=>{const key=tod;if(!ENV[key]){const s=new T.Scene(),m=sky.clone();m.material=sky.material;m.position.set(0,0,0);s.add(m);sky.material.uniforms.low.value=1;const pm=envPM||(envPM=new T.PMREMGenerator(rd));ENV[key]=pm.fromScene(s,.015,1,900).texture;sky.material.uniforms.low.value=0}sc.environment=ENV[key]};
const setSun=()=>{const d=TOD[tod=='night'?'noon':tod].d;SUN.set(...d).normalize();SKU.Sd.value.copy(SUN);GU.uFd.value.copy(SUN);sr.set(0,1,0).cross(SUN).normalize();su.copy(SUN).cross(sr);sun2.position.copy(sun2.target.position).addScaledVector(SUN,1000)};
let todBusy=0;const setTod=(t,quick)=>{if(!TOD[t]||t==tod&&!quick||todBusy)return;const f=()=>{tod=t;nt=t=='night'?1:0;document.documentElement.toggleAttribute('data-night',!!nt);setSun();nk=nt;mix(nt);envOf();bake()};if(quick){f();return}todBusy=1;$('veil').classList.add('on');setTimeout(()=>{f();setTimeout(()=>{$('veil').classList.remove('on');todBusy=0},160)},calm?60:620)};
$('nightBtn').onclick=()=>{UI.todM=1;const K=['dawn','noon','dusk','night'];setTod(K[(K.indexOf(tod)+1)%4])};
/* 一進來就是這台裝置所在時區此刻的時辰 */
{const q=I18N.tod();tod=q;nt=q=='night'?1:0;document.documentElement.toggleAttribute('data-night',!!nt)}

