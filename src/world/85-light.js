/* ---- 光影：同一個太陽、室內外分開計算、HDR 合成 ---- */
const SUN=new T.Vector3(-.7876,.4384,.4331).normalize(),LG=`#define SL vec3(-.6810,.6299,.3745)
uniform sampler2D uWA,uMc;uniform vec3 uWs,uCl;
#ifndef USE_FOG
uniform vec3 uFd;
#endif

vec3 wtex(float c,vec2 uv,float l){uv=clamp(uv,.04,.96);vec3 k=textureLod(uWA,(vec2(mod(c,4.),2.-floor(c/4.))+uv)/vec2(4.,3.),l).rgb;k*=k;return max(mix(vec3(dot(k,vec3(.3,.6,.1))),k,1.35),0.);}
float arch(vec2 q,float w,float h,float s){float r=w*.5;float d=min(r-length(vec2(q.x,max(q.y-(h-r),0.))),q.y);return smoothstep(-s,s,d);}
float colm(float z){float d=min(min(min(abs(z+136.5),abs(z+151.5)),min(abs(z+166.5),abs(z+181.5))),min(abs(z+199.),min(abs(z+249.),abs(z+264.))));return smoothstep(2.1,2.75,d*.876);}
/* 方舟船艙 */
float arkr(vec3 p){if(p.y<4.7||p.y>12.02)return 0.;float u=p.x*.75181-(p.z+150.)*.65938,v=p.x*.65938+(p.z+150.)*.75181-${(R+24.5).toFixed(1)},t=u/67.5;if(abs(u)>39.)return 0.;t=t*t;t=t*t;float q=abs(u)/67.5,B=9.*t*q,h=clamp((p.y+3.-B)/(15.2-B+(u>0.?5.5:4.)*pow(q,2.6)),0.,1.);return abs(v)<11.5*(1.-pow(q,3.+1.5*h))*(1.-pow(1.-h,3.2-1.7*smoothstep(.65,1.,q)))+.05?3.:0.;}
vec3 aamb(vec3 p,vec3 n){float u=p.x*.75181-(p.z+150.)*.65938,v=p.x*.65938+(p.z+150.)*.75181-${(R+24.5).toFixed(1)};float d=length(vec3(u*.8,(p.y-7.2)*.8,v+10.4)),g=.95*exp(-d/4.5)*(.55-.45*dot(n,vec3(.65938,0.,.75181)))+.9*exp(-length(vec3((u-22.)*.7,p.y-12.,v+8.3))/3.2)*(.5+.5*n.y);return vec3(1.2,.96,.72)*(.085+.04*n.y)+vec3(1.,.97,.9)*g;}
/* 市集旁能走進去的店：門口亮、越往裡越暗，天花板下的油燈補上暖光。x 是還剩多少天光，yzw 是燈光 */
/* 堂區中心的裡面：靠窗亮、越往裡越暗，每間房各有吊燈。x 是還剩多少天光，yzw 是燈光 */
vec4 parA(vec3 p,vec3 n){vec3 q=p+n*.12;if(q.x<-133.55||q.x>-85.45||q.z<-293.55||q.z>-254.45||q.y<.1||q.y>9.25)return vec4(-1.);bool N=q.z<-283.2,S=q.z>-264.8,W=q.x<-123.2;if(!(N||S||W||q.x>-95.8))return vec4(-1.);
float up=step(4.8,q.y),k,a,b,f;vec3 l;if(N||S){a=N?q.z+293.5:-254.5-q.z;b=N?-283.4-q.z:q.z+264.6;f=N?-n.z:n.z;l.x=q.x<-110.?-121.8+7.7*clamp(floor((q.x+121.8)/7.7+.5),-1.,1.):q.x<-96.?-103.:-90.7;l.z=N?-288.45:-259.55;if(N&&up>.5&&q.x<-96.)l.xz=vec2(q.x<-112.?-118.1:-105.35,q.z<-288.5?-291.:-286.);}
else{a=W?q.x+133.5:-85.5-q.x;b=W?-123.4-q.x:q.x+95.6;f=W?-n.x:n.x;l.x=W?-128.45:-90.55;l.z=q.z<-274.?-278.5:-269.5;}
k=.98*exp(-max(a,0.)/4.0)*(.66+.44*f)+.72*exp(-max(b,0.)/3.3)*(.66-.44*f)+.27+.05*n.y;if(!N&&!S&&!W&&up<.5)k=min(1.15,k*1.35);l.y=up>.5?7.35:3.15;if(N&&q.x>-95.9)l.y=6.05;l-=p;float e=dot(l,l);return vec4(k,vec3(1.,.66,.36)*(max(dot(n,l)/sqrt(e)*.76+.24,0.)*11.5/(e+2.4)*(1.-.62*smoothstep(.4,1.,-n.y))+.16));}
float parS(vec3 p,vec3 n){if(n.y<.5||p.y<.1||p.y>9.25||p.x<-133.9||p.x>-85.1||p.z<-293.9||p.z>-254.1)return 1.;bool N=p.z<-283.1,S=p.z>-264.9,W=p.x<-123.1;if(!(N||S||W))return 1.;float d=N||S?min(min(N?p.z+293.5:-254.5-p.z,N?-283.4-p.z:p.z+264.6),min(min(p.x+133.5,-85.5-p.x),min(abs(p.x+110.),abs(p.x+96.))-.15)):min(min(p.x+133.5,-123.4-p.x),min(p.z+283.,-265.-p.z));return smoothstep(.20,.46,d);}
vec4 shpA(vec3 p,vec3 n){if(p.z<-253.)return parA(p,n);vec3 q=p+n*.12;if(q.x<-155.55||q.x>-142.5||q.z>39.9||q.z<-61.9||q.y>9.65||q.y<.1)return vec4(-1.);float d=-142.5-p.x,zc=33.625-12.75*floor((40.-q.z)/12.75),up=step(5.2,q.y);float k=mix(.92,.20,smoothstep(-1.,7.5,d))*(.72+.34*n.x)+.10*smoothstep(9.,13.,d)*max(-n.x,0.);if(up>.5)k=.30+.25*smoothstep(9.,0.,d);vec3 l=vec3(-148.6,up>.5?7.9:3.35,zc)-p;float e=dot(l,l);return vec4(k,vec3(1.,.66,.36)*(max(dot(n,l)/sqrt(e)*.78+.22,0.)*(up>.5?11.:9.)/(e+2.2)+.02));}
/* 店裡靠牆腳的地板：影子的取樣點會跑到牆外，把那一條漏光關掉 */
float shpS(vec3 p,vec3 n){if(p.z<-253.)return parS(p,n);if(n.y<.5||p.x<-155.9||p.x>-142.9||p.z>39.9||p.z<-61.9||p.y>9.65||p.y<.1)return 1.;return smoothstep(.24,.50,min(p.x+155.5,6.125-abs(mod(40.-p.z,12.75)-6.375)));}
vec3 lmpP(vec3 p,vec3 n){if(abs(p.x)>17.||p.z<-13.||p.z>59.||p.y>9.)return vec3(0.);float a=0.;for(int i=0;i<4;i++)for(int j=0;j<2;j++){vec3 l=vec3(j==0?2.75:-2.75,2.86,44.-14.*float(i))-p;float d=dot(l,l);a+=max(dot(n,l)/sqrt(d)*.80+.20,0.)*20./(d+.9);}return vec3(1.,.64,.31)*a;}
#ifndef OUTD
#define BPC vec2(${BPT.x.toFixed(1)},${BPT.z.toFixed(1)})
#define BPL vec3(.0070,1.,-.0045)
/* 洗禮堂：x 天窗直射的光，y 大門照進來的陽光 */
vec2 bapS(vec3 p){vec2 o=p.xz-BPC+BPL.xz*(17.4-p.y);float s=.05+.016*(17.4-p.y),a=(1.-smoothstep(1.46-s,1.46+s,length(o)))*step(p.y,17.4),t=(${(BPT.z+BPT.a).toFixed(1)}-p.z)/.3745;vec3 q=p+SL*max(t,0.);return vec2(a,step(abs(q.x-BPC.x),1.42)*step(q.y,5.1));}
/* 1=大教堂 2=圖書館 3=方舟 4=會幕 5=洗禮堂 0=戶外 */
float room(vec3 p){float ax=abs(p.x);
 if(p.z<-122.9&&p.z>-280.){if(ax<35.6&&p.y<35.6)return 1.;if(ax<21.5&&p.y<77.2)return 1.;vec2 d=vec2(p.x,p.z+224.);float r=length(d);if(r<21.8&&p.y<96.)return 1.;if(p.y>=96.&&length(vec3(d/22.6,(p.y-96.)/27.6))<1.)return 1.;}
 if(p.x>30.&&arkr(p)>.5)return 3.;
 if(p.x>${(TAB.x-13.75).toFixed(2)}&&p.x<${(TAB.x+.05).toFixed(2)}&&abs(p.z-(${TAB.z.toFixed(1)}))<2.27&&p.y<4.68)return 4.;
 {vec2 d=abs(p.xz-BPC);if(max(d.x,d.y)<9.4){if(max(max(d.x,d.y),(d.x+d.y)*.70711)<8.76&&p.y<9.7)return 5.;if(p.y>=9.7&&length(vec3(d,(p.y-9.62)*1.10))<8.95)return 5.;}}
 if(abs(p.x-100.)<15.&&abs(p.z+32.)<24.&&p.y<15.05+3.95*sqrt(max(0.,1.-pow((p.x-100.)/14.75,2.))))return 2.;
 return 0.;}
/* 太陽穿過彩繪玻璃後，落在 p 的光 */
vec3 winl(vec3 p,float rm,float lod){vec3 o=vec3(0.);if(rm>2.5)return o;
 if(rm<1.5){
  float t=(p.x+34.6)/.681;vec3 q=p+SL*t;float i=clamp(floor((-q.z-139.5)/16.25+.5),0.,8.),x=q.z+139.5+16.25*i;
  float b=1.;if(p.x>-21.5)b*=colm(p.z+(p.x+21.5)*.55);if(p.x>21.5)b*=colm(p.z+(p.x-21.5)*.55);
  float m=arch(vec2(x,q.y-6.),7.6,23.6,.12+t*.008);
  o+=wtex(i,vec2(.5-x/8.,(q.y-6.)/24.),lod+t*.012)*m*b;
  if(p.x>-20.1){t=(p.x+20.1)/.681;q=p+SL*t;b=1.;if(p.x>21.5){float y=p.y+(p.x-21.5)*.925;b=smoothstep(35.5,34.5,y)*colm(p.z+(p.x-21.5)*.55);}
   i=floor((-q.z-139.5)/16.25+.5);x=q.z+139.5+16.25*i;float ok=(i>-.5&&i<3.5)||(i>6.5&&i<8.5)?1.:0.;
   o+=wtex(i+1.,vec2(.5-x/6.5,.07+(q.y-41.5)/11.5*.59),lod+t*.012)*arch(vec2(x,q.y-41.5),6.2,11.2,.12+t*.008)*b*ok;
   float s=q.z>-224.?0.:1.;x=q.z+214.+20.*s;
   o+=wtex(1.+s,vec2(.5-x/10.,(q.y-43.75)/27.5),lod+t*.012)*arch(vec2(x,q.y-43.75),9.6,27.,.12+t*.008)*b;}
 }else{float t=(p.x-85.6)/.681;vec3 q=p+SL*t;float i=clamp(floor((-q.z-15.)/10.7+.5),0.,3.),x=q.z+15.+10.7*i;
  o+=wtex(5.+i,vec2(.5-x/3.,.07+(q.y-8.1)/6.4*.711),lod+t*.012)*arch(vec2(x,q.y-8.1),2.85,6.25,.05+t*.008);}
 return o*uWs.x;}
/* 從大門直接照進來的陽光 */
float doorl(vec3 p,float rm){if(rm>2.5)return 1.;float zd=rm<1.5?-119.:-8.,cx=rm<1.5?0.:100.,w=rm<1.5?6.:1.9,h=rm<1.5?26.:4.9;float t=(zd-p.z)/.3745;vec3 q=p+SL*max(t,0.);return step(abs(q.x-cx),w)*step(q.y,h);}
/* 室內能看到多少天空，加上地板與牆的反彈光 */
vec3 amb(vec3 p,vec3 n,float rm){if(rm>4.5){vec3 l=vec3(BPC.x,17.2,BPC.y)-p;float d=dot(l,l),e=max(dot(n,l)/sqrt(d)*.86+.14,0.)*46./(d+26.);/* 水面與地板反射上去的光，大門進來的天光 */vec3 b=vec3(BPC.x,1.3,BPC.y)-p;float f=max(dot(n,b)/length(b)*.7+.3,0.)*15./(dot(b,b)+34.);float g=.42*exp(-max(${(BPT.z+BPT.a).toFixed(1)}-p.z,0.)/3.4)*exp(-max(p.y-3.,0.)/2.6)*exp(-pow((p.x-BPC.x)/3.2,2.))*(.3+.7*max(n.z,0.));return vec3(1.02,1.,.95)*(.085+.40*e+g)+vec3(.86,1.,.90)*f*.62+vec3(1.1,.9,.6)*.05*max(-n.y,0.);}if(rm>3.5)return vec3(1.25,.95,.62)*(.05+.02*n.y)+vec3(1.,.95,.85)*.30*exp((p.x-(${(TAB.x+.1).toFixed(1)}))/1.9)*(.5+.5*n.x);if(rm>2.5)return aamb(p,n);float big=rm<1.5?1.:0.,zd=rm<1.5?-119.:-8.;vec3 c=vec3(p.x-(rm<1.5?0.:100.),p.y,zd-p.z);
 float W=rm<1.5?34.:14.5,dw=(W-abs(c.x))/(rm<1.5?10.:4.);
 float side=.5+.5*n.x*sign(c.x);
 float a=.092+.10*exp(-max(dw,0.))*(.35+.65*side)+.045*max(n.y,0.);
 if(big>.5)a+=.07*exp(-dot(vec2(p.x,p.z+224.),vec2(p.x,p.z+224.))/900.)*(.6+.4*n.y);
 float dg=rm<1.5?16.:6.;a+=.55*exp(-max(c.z,0.)/dg)*exp(-c.x*c.x/(dg*dg*.35))*exp(-c.y/dg)*(.35+.65*max(n.z,0.));
 vec3 t=mix(vec3(1.10,1.,.90),vec3(1.26,1.,.78),max(-n.y,0.));return a*t*(1.+.35*max(-n.y,0.));}
vec3 cLp(vec3 p,vec3 n,vec3 l,float I,float s){l-=p;float d=dot(l,l);return vec3(1.,.615,.315)*(max(dot(n,l)/sqrt(d)*.84+.16,0.)*I/(d+s));}
/* 夜裡的投光燈：大教堂正面、兩側、穹頂與廣場柱廊由下往上照亮 */
vec3 flo(vec3 p,vec3 n){float ax=abs(p.x),f=0.;
if(p.z<-112.&&p.z>-300.&&ax<56.){float fz=smoothstep(-146.,-119.,p.z);f+=fz*(.34+.86*max(n.z,0.))*mix(1.45,.70,smoothstep(3.,60.,p.y));f+=(1.-fz)*(.25+.75*max(abs(n.x),-n.z))*mix(.62,.20,smoothstep(2.,46.,p.y));
float r=length(vec2(p.x,p.z+224.));f+=smoothstep(54.,62.,p.y)*smoothstep(34.,27.,r)*mix(1.10,.55,smoothstep(64.,150.,p.y))*(.80-.35*n.y);}
else if(p.z>-112.&&p.z<4.&&ax<72.){float r=length(p.xz-vec2(0.,-55.));f+=smoothstep(33.,37.,r)*(.62*exp(-max(p.y,0.)*.11)+.10)*(.75-.45*n.y);}
/* 洗禮堂 */else if(abs(p.x-BPC.x)<12.&&abs(p.z-BPC.y)<12.)f+=mix(.85,.34,smoothstep(1.,20.,p.y))*(.72-.38*n.y);
return vec3(1.,.72,.42)*f;}
vec3 cndl(vec3 p,vec3 n,float rm){if(rm>4.5){vec3 a=vec3(0.),q=vec3(abs(p.x-BPC.x),p.y,abs(p.z-BPC.y)),m=vec3(p.x<BPC.x?-n.x:n.x,n.y,p.z<BPC.y?-n.z:n.z);a+=cLp(q,m,vec3(0.,4.75,2.62),7.5,3.2)+cLp(q,m,vec3(2.62,4.75,0.),7.5,3.2)+cLp(q,m,vec3(1.85,4.75,1.85),11.5,3.2);/* 白大理石的牆把燈光反射回來 */return a+vec3(1.,.74,.50)*(.27-.05*n.y)*smoothstep(13.,5.,p.y)+vec3(1.,.70,.46)*.07;}vec3 a=vec3(0.),q=vec3(abs(p.x),p.yz),m=vec3(p.x<0.?-n.x:n.x,n.yz);
if(rm<.5){if(p.z<-104.&&p.z>-121.&&q.x<33.&&p.y<38.)for(int i=0;i<4;i++)a+=cLp(q,m,vec3(i==0?3.3:i==1?10.7:i==2?18.1:25.4,1.3,-112.9),34.,3.);return a+flo(p,n);}
if(rm<1.5){for(int i=0;i<5;i++){float z=-138.-14.*float(i);a+=cLp(q,m,vec3(8.,20.2,z),34.,14.)+cLp(q,m,vec3(-8.,20.2,z),34.,14.);}a*=mix(1.,.40,smoothstep(20.5,25.,q.x));a+=cLp(q,m,vec3(0.,31.,-224.),110.,22.)+cLp(q,m,vec3(14.5,2.1,-206.4),4.2,.8)+cLp(q,m,vec3(5.4,3.1,-256.),3.2,.6)+cLp(q,m,vec3(1.4,4.1,-262.9),3.4,.7);/* 修和室與聖體小堂的燈 */if(q.x>24.)a+=cLp(q,m,vec3(31.3,2.9,-155.75),3.0,1.1);return a+vec3(1.,.70,.46)*(.070-.02*n.y);}
for(int i=0;i<3;i++)a+=cLp(p,n,vec3(100.,11.5,-48.+14.*float(i)),19.,5.);return a+vec3(1.,.70,.46)*(.11-.03*n.y);}
#endif
`;

{const K=T.ShaderChunk;K.lights_physical_pars_fragment+='\n'+LG+'\n';
const a=K.lights_fragment_begin,i=a.indexOf('#if ( NUM_DIR_LIGHTS > 0 )'),j=a.indexOf('#if ( NUM_RECT_AREA_LIGHTS > 0 )');
K.shadowmap_pars_fragment=(()=>{const q=K.shadowmap_pars_fragment,i0=q.indexOf('shadow = ('),i1=q.indexOf(') * ( 1.0 / 17.0 );',i0);if(i0<0||i1<0){console.error('shadow patch');return q}const T=(x,y)=>'texture2DCompare( shadowMap, shadowCoord.xy + vec2( '+x+', '+y+' ), shadowCoord.z )',c=[T('dx0','dy0'),T('dx1','dy0'),T('dx0','dy1'),T('dx1','dy1'),'texture2DCompare( shadowMap, shadowCoord.xy, shadowCoord.z )'],o=[['0.0','dy0'],['dx2','dy2'],['0.0','dy2'],['dx3','dy2'],['dx0','0.0'],['dx2','0.0'],['dx3','0.0'],['dx1','0.0'],['dx2','dy3'],['0.0','dy3'],['dx3','dy3'],['0.0','dy1']].map(v=>T(...v));return q.slice(0,i0)+'float s5 = '+c.join(' + ')+';\nif ( s5 < .5 ) shadow = 0.0; else if ( s5 > 4.5 ) shadow = 1.0; else { vec2 ps = shadowCoord.xy * shadowMapSize - .5, ib = floor( ps ), fr = ps - ib; float so = 0.0; for ( int j = 0; j < 4; j ++ ) { float wy = j == 0 ? 1.0 - fr.y : ( j == 3 ? fr.y : 1.0 ); for ( int i = 0; i < 4; i ++ ) { float wx = i == 0 ? 1.0 - fr.x : ( i == 3 ? fr.x : 1.0 ); so += wx * wy * texture2DCompare( shadowMap, ( ib + vec2( float( i ) - .5, float( j ) - .5 ) ) * texelSize, shadowCoord.z ); } } shadow = so / 9.0; }'+q.slice(i1+') * ( 1.0 / 17.0 );'.length)})();
K.lights_fragment_begin=a.slice(0,i).replace('RE_Direct( directLight, geometry, material, reflectedLight );','if ( directLight.visible ) { RE_Direct( directLight, geometry, material, reflectedLight ); }')+`
vec3 wP=cameraPosition+(-vViewPosition)*mat3(viewMatrix),wN=geometry.normal*mat3(viewMatrix);
#ifdef OUTD
float rm=arkr(wP+wN*.12);
#else
float rm=room(wP+wN*.12);
#endif

#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
{getDirectionalDirectLightIrradiance(directionalLights[0],geometry,directLight);vec3 sc0=directLight.color;float sh=1.;
#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 1
if(receiveShadow){vec2 e=abs(vDirectionalShadowCoord[0].xy-.5);float k=smoothstep(.40,.48,max(e.x,e.y));
float s0=1.,s1=1.;if(k<1.)s0=getShadow(directionalShadowMap[0],directionalLightShadows[0].shadowMapSize,directionalLightShadows[0].shadowBias,directionalLightShadows[0].shadowRadius,vDirectionalShadowCoord[0]);
if(k>0.)s1=getShadow(directionalShadowMap[1],directionalLightShadows[1].shadowMapSize,directionalLightShadows[1].shadowBias,directionalLightShadows[1].shadowRadius,vDirectionalShadowCoord[1]);sh=mix(s0,s1,k);}
#endif

#ifndef OUTD
if(rm>4.5){vec2 o=bapS(wP);directLight.direction=normalize((viewMatrix*vec4(o.x>.01?BPL:SL,0.)).xyz);sh=max(o.x*mix(.95,.30,uWs.z),o.y*.62);directLight.color=sc0*sh;}else if(rm>.5){directLight.direction=normalize((viewMatrix*vec4(SL,0.)).xyz);sh*=doorl(wP,rm);directLight.color=sc0*(vec3(sh)+winl(wP,rm,2.));}else
#endif
#ifdef OUTD
if(sh>0.)sh*=shpS(wP,wN);
#endif
if(rm<.5)sh*=mix(1.,mix(.34,1.,smoothstep(.33,.60,texture2D(uMc,(wP.xz+SL.xz*-1.2*wP.y)*.00135+uCl.xy).r)),uCl.z);
directLight.color=sc0*sh;
#ifdef CROWN
{float a0=.05+.62*length(crV),vs=smoothstep(-.02,.92,clamp(a0+dot(crV,uFd),0.,1.));directLight.color*=vs;float nl=dot(geometry.normal,directLight.direction),vl=max(dot(-geometry.viewDir,directLight.direction),0.);reflectedLight.directDiffuse+=directLight.color*diffuseColor.rgb*(vec3(.30+.86*max(nl,0.))+vec3(1.15,1.12,.40)*(.34*max(-nl,0.)+1.0*vl*vl*vl*CROWN));reflectedLight.directSpecular+=directLight.color*.045*crG*pow(max(dot(geometry.normal,normalize(directLight.direction+geometry.viewDir)),0.),20.);}
#else
#ifdef HUM
{float nl=dot(geometry.normal,directLight.direction);reflectedLight.directDiffuse+=directLight.color*diffuseColor.rgb*(hSk*vec3(.36,.13,.07)*smoothstep(-.45,.15,nl)*(1.-smoothstep(.05,.6,nl))+hCl*.17*max(-nl,0.));}
#endif
#ifdef FURY
{float nl=dot(geometry.normal,directLight.direction),vl=max(dot(-geometry.viewDir,directLight.direction),0.),rmf=pow(1.-max(dot(geometry.normal,geometry.viewDir),0.),3.);reflectedLight.directDiffuse+=directLight.color*diffuseColor.rgb*(.20*smoothstep(-.55,.15,nl)*(1.-smoothstep(.05,.55,nl))+rmf*(.30*max(nl+.45,0.)+1.25*pow(vl,3.)));}
#endif
#ifdef LEAFY
{float vl=max(dot(-geometry.viewDir,directLight.direction),0.);reflectedLight.directDiffuse+=directLight.color*diffuseColor.rgb*vec3(1.12,1.10,.42)*(.30*max(dot(-geometry.normal,directLight.direction),0.)+1.15*pow(vl,3.)*LEAFY);}
#endif
if(sh>0.&&dot(geometry.normal,directLight.direction)>0.)RE_Direct(directLight,geometry,material,reflectedLight);
#endif
if(rm>.5)reflectedLight.directSpecular=min(reflectedLight.directSpecular,vec3(.13));}
#endif
`+a.slice(j);
K.lights_fragment_maps+=`
#if defined( RE_IndirectDiffuse ) && defined( CROWN )
{float k=mix(.20,1.42,clamp(.1+1.24*length(crV),0.,1.))*mix(.55,1.,crG);irradiance*=k;iblIrradiance*=k;
#if defined( RE_IndirectSpecular )
radiance*=k*.45;
#endif
}
#endif
#if defined( RE_IndirectDiffuse ) && defined( CROWNW )
irradiance*=mix(.5,1.,crG);
#endif
#if defined( RE_IndirectDiffuse ) && !defined( OWNE )
if(rm>.5){
#ifdef OUTD
vec3 A=aamb(wP,wN);
#else
vec3 A=amb(wP,wN,rm);
#endif
irradiance*=A;
#ifndef OUTD
if(rm>4.5)irradiance+=cndl(wP,wN,rm)*(uWs.z*2.2+.16);else if(rm<2.5){if(uWs.z>.001)irradiance+=cndl(wP,wN,rm)*uWs.z*2.38;}else
#endif
irradiance+=vec3(1.,.70,.42)*uWs.z*(.55+.45*wN.y*-.4+.25*smoothstep(40.,0.,wP.y));
iblIrradiance*=A;
#if defined( RE_IndirectSpecular )
#ifndef OUTD
if(rm>4.5)radiance*=vec3(1.10,.88,.58);
#endif
radiance*=A*1.4;
#endif
}else{
#ifdef OUTD
vec4 sA=shpA(wP,wN);if(sA.x>=0.){irradiance*=sA.x;iblIrradiance*=sA.x;irradiance+=sA.yzw*(1.35+uWs.z*.9);
#if defined( RE_IndirectSpecular )
radiance*=sA.x;
#endif
}
#endif
if(uWs.z>.001){
#ifndef OUTD
irradiance+=cndl(wP,wN,0.)*uWs.z*2.38;
#endif
irradiance+=lmpP(wP,wN)*uWs.z*2.38;}}
#endif
`}
/* 每個受光材質都接上同一組光源參數 */
const hook=o=>o.traverse(e=>{for(const m of Array.isArray(e.material)?e.material:[e.material])if(m&&m.isMeshStandardMaterial&&!m.userData.lg){m.userData.lg=1;const f=m.onBeforeCompile,k=m.customProgramCacheKey(),od=/^(s-|lv|w-|z-|t-(turf|sand|rock|bark)$)/.test(k);if(od&&k!='s-fm')m.defines.OUTD=1;m.onBeforeCompile=(S,r)=>{f.call(m,S,r);Object.assign(S.uniforms,GU)};m.customProgramCacheKey=()=>'L'+k;m.needsUpdate=true}});
const sun2=new T.DirectionalLight('#000',0);sun2.castShadow=true;sc.add(sun2,sun2.target);sun2.target.position.set(0,0,ZC);sun2.position.copy(sun2.target.position).addScaledVector(SUN,1200);sun2.shadow.mapSize.set(4096,4096);Object.assign(sun2.shadow.camera,{left:-R-40,right:R+40,top:R+40,bottom:-R-40,near:100,far:2400});sun2.shadow.bias=-.0004;sun2.shadow.normalBias=.35;sun2.shadow.radius=1.1;sun2.shadow.autoUpdate=false;
const bake=()=>{const L=[];sc.traverse(e=>{if(e.isSkinnedMesh&&e.castShadow){L.push(e);e.castShadow=false}});sun2.shadow.needsUpdate=true;rd.shadowMap.needsUpdate=true;frame();for(const e of L)e.castShadow=true;rd.shadowMap.needsUpdate=true};
/* 影子對齊到貼圖格點，走路時邊緣不會爬動 */
const sr=new T.Vector3(0,1,0).cross(SUN).normalize(),su=SUN.clone().cross(sr),aim=(x,y,z)=>{if(z==null)return;const q=140/4096,p=new T.Vector3(x,y,z),a=p.dot(sr),b=p.dot(su);p.addScaledVector(sr,Math.round(a/q)*q-a).addScaledVector(su,Math.round(b/q)*q-b);sun.target.position.copy(p);sun.position.copy(p).addScaledVector(SUN,400)};
/* 彩窗圖集：當作陽光的濾色片 */
const atlas=()=>{const g=document.createElement('canvas');g.width=1024;g.height=1536;const c=g.getContext('2d');gt.forEach((t,i)=>{if(t.image)c.drawImage(t.image,i%4*256,Math.floor(i/4)*512,256,512)});const t=new T.CanvasTexture(g);t.encoding=T.LinearEncoding;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.wrapS=t.wrapT=T.ClampToEdgeWrapping;GU.uWA.value=t};
