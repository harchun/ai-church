import numpy as np
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter,map_coordinates
h=.0016
X=np.arange(-.172,.172,h,np.float32);Y=np.arange(-.215,.180,h,np.float32);Z=np.arange(-.006,.425,h,np.float32)
x,y,z=np.meshgrid(X,Y,Z,indexing='ij',sparse=True)
x=x.astype(np.float32);y=y.astype(np.float32);z=z.astype(np.float32);ax=np.sqrt(x*x+1e-6)
rng=np.random.default_rng(5)
N=gaussian_filter(rng.standard_normal((40,40,40)).astype(np.float32),1.4,mode='wrap');N/=np.abs(N).max()
def noise(a,b,c,s):
    sh=np.broadcast(a,b,c).shape
    q=[np.broadcast_to(np.mod(v*s,40),sh).ravel() for v in (a,b,c)]
    return map_coordinates(N,q,order=1,mode='grid-wrap').reshape(sh).astype(np.float32)
def smin(a,b,k):
    t=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-t)+a*t-k*t*(1-t)
def cone(p,q,r0,r1,px=None,sy=1.):
    px=x if px is None else px
    p=np.array(p,np.float32);q=np.array(q,np.float32);d=q-p;L=float(d@d)
    t=np.clip(((px-p[0])*d[0]+(y-p[1])*d[1]+(z-p[2])*d[2])/L,0,1)
    return np.sqrt((px-p[0]-t*d[0])**2+((y-p[1]-t*d[1])/sy)**2+(z-p[2]-t*d[2])**2)-(r0+(r1-r0)*t)
def ell(c,r):
    k=np.sqrt(((x-c[0])/r[0])**2+((y-c[1])/r[1])**2+((z-c[2])/r[2])**2);return (k-1)*min(r)
def ridge(v): # 圓背、深谷的布褶
    return np.abs(np.sin(v))**.75
th=np.arctan2(x,y+.02)
n0=noise(x+2,y+2,z*0+2,18)
# ---- 下身：跪坐，袍子鋪開 ----
leg=smin(cone((.042,-.075,.085),(.060,.085,.045),.050,.043,ax),cone((.060,.080,.036),(.046,-.135,.026),.036,.024,ax),.02)
lap=cone((0,-.06,.095),(0,.05,.062),.066,.05)
low=smin(leg,lap,.035)
hemr=1+.045*np.sin(th*7+1.2)+.02*np.sin(th*16+n0*3)
pool=np.sqrt((x/(.128*hemr))**2+((y+.022)/(.152*hemr))**2)-1
pool=np.maximum(pool*.12,z-(.012+.005*np.sin(th*16+n0*3)))
low=smin(low,pool,.045)
n1=noise(x+3,y+3,z*.35+3,26)
f=np.clip(1-z/.13,0,1)
low=low-(.0070*ridge(th*8.5+n1*3.2+z*9)*(.35+.65*f)+.0030*ridge(th*19+n1*5))*np.clip(1.25-z/.12,0,1)*np.clip((np.sqrt(x*x+(y+.02)**2)-.03)/.05,0,1)
# 大腿上的橫向拉褶
n2=noise(x+5,y*.6+3,z+3,30)
low=low-.0035*ridge((y*1.0+ax*.9)*62+n2*4)*np.clip((z-.05)/.03,0,1)*np.clip((y+.05)/.04,0,1)
# ---- 上身 ----
tor=smin(cone((0,-.070,.115),(0,-.052,.185),.060,.052,None,.80),cone((0,-.050,.185),(0,-.028,.262),.050,.062,None,.72),.03)
sho=cone((0,-.028,.280),(.056,-.028,.270),.027,.0215,ax)
tor=smin(tor,sho,.03)
n3=noise(x+7,y+7,z+7,22)
v=(z+ax*.85)  # V 形領褶
tor=tor-.0038*ridge(v*58+n3*2.6)*np.clip((z-.175)/.03,0,1)*np.clip((y+.05)/.03,0,1)
tor=tor-.0032*ridge(x*75+n3*3+np.sin(z*30)*.5)*np.clip((-.045-y)/.02,0,1)
tor=tor-.0040*ridge(th*13+n3*3)*np.clip((.172-z)/.02,0,1)
d=smin(low,tor,.018)
# 腰帶：三道編紋
wz=z-(.168+.10*(y+.055));wr=np.sqrt((x/.0555)**2+((y+.056)/.0465)**2)
belt=np.maximum((wr-1)*.047-.0045-.0016*np.abs(np.sin(wz*np.pi/.0075)),np.abs(wz)-.0112)
d=np.minimum(d,belt)
sash=cone((.012,.000,.165),(.020,.040,.108),.0075,.010,x)-.0012*ridge(x*420);sash2=cone((-.004,.000,.165),(-.010,.048,.100),.0075,.011,x)-.0012*ridge(x*420)
d=smin(d,np.minimum(sash,sash2),.004)
# ---- 手臂：寬袖，雙手合攏 ----
el=(.082,.002,.196);ha=(.013,.072,.262)
up=cone((.062,-.027,.268),el,.0225,.0225,ax);fo=cone(el,(.030,.056,.244),.0225,.0215,ax)
n4=noise(ax+9,y+9,z+9,34)
t1=(z+.4*y);sl=smin(up,fo,.018)
sl=sl-.0046*ridge(t1*105+n4*5+ax*30)-.0016*ridge(t1*230+n4*8)
# 垂下的袖口
dr=cone((.036,.050,.236),(.062,.030,.150),.014,.021,ax,.62)-.0042*ridge(ax*210+y*60+n4*3)
sl=smin(sl,dr,.02)
cut=((ax-.024)*-.62+(y-.063)*.55+(z-.252)*.42) # 袖口開口
sl=np.maximum(sl,cut)
d=smin(d,sl,.010)
wr1=cone((.036,.050,.242),(.012,.071,.264),.0125,.0095,ax)
d=np.minimum(d,wr1)
# 手：合掌，指頭分開
hu=np.array([-.10,.42,.90]);hu/=np.linalg.norm(hu)
hand=cone((.0085,.072,.264),(.0062,.083,.292),.0098,.0085,ax)
for i in range(4):
    o=(i-1.5)*.0058;p=(.0056,.0835+o*.90,.291-o*.42);l=[.026,.031,.030,.023][i]
    hand=smin(hand,cone(p,(.0040,p[1]+l*.40,p[2]+l*.90),.0042,.0031,ax),.0025)
hand=smin(hand,cone((.0085,.066,.268),(.0045,.064,.292),.0048,.0034,ax),.003)
d=smin(d,hand,.003)
# ---- 領口與披在背後的長髮 ----
col=np.sqrt(np.maximum((np.sqrt((x/1.12)**2+(y+.020)**2)-.040),0)**2+(z-.297+.32*(y+.02))**2)
# 胸牌領：貼著身體鼓起來的一圈
ra=np.sqrt((x/1.08)**2+(y+.016)**2+((z-.312)*.9)**2);an=np.arctan2(x,y+.016)
sm=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
bd=sm(.0655,.0635,ra)*sm(.215,.225,z);d=d-bd*(.0030+.0010*np.cos(an*44)*sm(.0560,.0575,ra)*1.6-.0016*np.exp(-((ra-.0545)/.0011)**2)+.0010*np.cos(an*30)*sm(.0535,.052,ra))
n5=noise(x+11,y+11,z*.5+11,40)
hr=smin(cone((0,-.036,.372),(0,-.062,.310),.030,.027,None,.62),cone((0,-.062,.310),(0,-.092,.200),.032,.023,None,.45),.02)
for k in (-1,1):
    hr=smin(hr,cone((k*.029,-.022,.372),(k*.036,-.026,.322),.0105,.0120),.012)
    hr=smin(hr,cone((k*.036,-.026,.322),(k*.046,.012,.236),.0115,.0060),.010)
wa=np.sin(z*88+x*30)*.0042;hr=hr-.0036*ridge((x+wa)*205+n5*2.0)-.0014*ridge((x+wa)*520+y*200)
hr=np.maximum(hr,.196-z+.006*np.sin(x*210))
# 束髮的金帶
fz=(z-.3835)+.16*(y-.004);fr=np.sqrt((x/.0365)**2+((y-.006)/.0475)**2)
fil=np.maximum(np.abs((fr-1)*.040)-.0028-.0010*np.cos(np.arctan2(x,y-.006)*26),np.abs(fz)-.0042)
hr=np.minimum(hr,fil)
d=smin(d,hr,.0025)
d=np.maximum(d,-(z+.004))
print(d.shape,d.min())
V,F,_,_=marching_cubes(gaussian_filter(d,.55),0,spacing=(h,h,h));V+=np.array([X[0],Y[0],Z[0]])
np.savez('body.npz',v=V.astype(np.float32),f=F.astype(np.int32));print(len(F),V.min(0),V.max(0))
