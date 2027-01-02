/* ======== 大氣：遠近濃淡、貼地薄霧、逆光光暈；所有材質共用 ======== */
{const K=T.ShaderChunk;K.fog_pars_vertex='#ifdef USE_FOG\nvarying vec3 vFg;\n#endif';K.fog_vertex='#ifdef USE_FOG\nvFg=mvPosition.xyz;\n#endif';
K.fog_pars_fragment='#ifdef USE_FOG\nuniform vec3 fogColor;varying vec3 vFg;uniform float fogNear,fogFar;uniform vec3 uFs,uFd;\n#endif';
K.fog_fragment=`#ifdef USE_FOG
{float fD=length(vFg);vec3 fR=(vFg/max(fD,1e-3))*mat3(viewMatrix);float fk=.085*fR.y*fD;fk=abs(fk)<1e-3?1e-3:fk;
float hi=fogFar*exp(-.085*max(-dot(viewMatrix[1].xyz,viewMatrix[3].xyz),0.))*fD*clamp((1.-exp(-fk))/fk,0.,40.)*smoothstep(6.,60.,fD);
vec3 ex=exp(-(vec3(.70,1.,1.42)*fogNear*fD+hi));float fg=max(dot(fR,uFd),0.);
gl_FragColor.rgb=gl_FragColor.rgb*ex+(fogColor+uFs*(fg*fg*fg*fg*.55+pow(fg,24.)*.8))*(1.-ex);}
#endif`}
/* 天空：體積雲（離線算好的日光、天光、透光率）加上隨時辰改變的天色，水面倒影也用同一段 */
const SKU={cS:{value:null},cA:{value:null},Zc:{value:new T.Color()},Mc:{value:new T.Color()},Hc:{value:new T.Color()},Gc:{value:new T.Color()},Cs:{value:new T.Color()},Ca:{value:new T.Color()},Sd:{value:new T.Vector3(-.7876,.4384,.4331)},cL:{value:0},nn:{value:0},uD:{value:0}},
SKF=`uniform sampler2D cS,cA;uniform vec3 Zc,Mc,Hc,Gc,Cs,Ca,Sd;uniform float cL,nn,uD;
float sh3(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.x+p.y)*p.z);}
float vs3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(sh3(i),sh3(i+vec3(1,0,0)),f.x),mix(sh3(i+vec3(0,1,0)),sh3(i+vec3(1,1,0)),f.x),f.y),mix(mix(sh3(i+vec3(0,0,1)),sh3(i+vec3(1,0,1)),f.x),mix(sh3(i+vec3(0,1,1)),sh3(i+vec3(1)),f.x),f.y),f.z);}
vec3 skyc(vec3 d,float ds){float h=max(d.y,0.),g=max(dot(d,Sd),0.);vec3 k=mix(Hc,Mc,1.-exp(-h*6.5));k=mix(k,Zc,1.-exp(-h*1.75));
k+=Gc*(pow(g,3.)*.20*exp(-h*2.6)+pow(g,20.)*.22+pow(g,180.)*.55);
if(nn>.02&&ds>.5){vec3 q=d*150.,i=floor(q);float r=sh3(i),o=length(fract(q)-.5-(vec3(sh3(i+7.),sh3(i+13.),sh3(i+19.))-.5)*.5);float mw=exp(-pow(dot(d,normalize(vec3(.55,.42,-.72))),2.)*22.);float br=pow(sh3(i+3.),7.),st=step(.965-mw*.05,r)*smoothstep(.17+.20*br,.0,o)*(.10+2.2*br);k+=nn*(mix(vec3(.80,.90,1.2),vec3(1.2,.98,.78),sh3(i+5.))*st*2.6+vec3(.075,.080,.125)*mw*smoothstep(.22,.80,vs3(d*7.)*.6+vs3(d*19.+4.)*.4)*1.5);}
float el=asin(clamp(d.y,-1.,1.))*57.29578,v=pow(clamp((el+1.5)/91.5,0.,1.),.588235),u=fract(atan(d.x,d.z)*.1591549+.5+uD),r=clamp(1.-v,.0006,.9994);
float T=texture2D(cA,vec2(u,(1.+r)*.5)).r,A=texture2D(cA,vec2(u,r*.5)).r,S=texture2D(cS,vec2(u,(cL+r)/3.)).r;S*=S*2.4;
float hz=exp(-h*15.)*.62;vec3 c=Cs*S+Ca*A;c=mix(c,k*(1.-T),hz);k=k*T+c;
if(ds>.5){float dk=smoothstep(.99988,.99994,g);k+=mix(Gc*26.,vec3(1.35,1.4,1.5),nn)*mix(dk,smoothstep(.99955,.99962,g)*(.72+.4*sh3(floor(d*260.))*.3),nn)*T*T;}
return k;}
`;
const WU={uSe:{value:new T.Color()}};
WU.uLt={value:new T.Color()};WU.uSR={value:1};WU.px={value:.001};
let seed=7;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;
let ZN='';const add=(g,m,x,y,z,o={})=>{if(ZN&&ZN!='ak'&&m.inm)m=m.inm;const e=new T.Mesh(g,m);e.position.set(x,y,z);if(o.ry)e.rotation.y=o.ry;if(o.rz)e.rotation.z=o.rz;if(o.rx)e.rotation.x=o.rx;e.castShadow=o.cast!==false;e.receiveShadow=true;e.userData.s=!o.to;e.userData.z=ZN;(o.to||sc).add(e);return e};
const box=(w,h,d)=>new T.BoxGeometry(w,h,d);
