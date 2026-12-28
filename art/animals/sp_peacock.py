# 藍孔雀（公）：身體、頸、頭、收起的翅膀、腳；尾屏與羽冠在頁面裡用羽片排出來
import numpy as np
from core import *
from ung import J2,tagw,lids
CJ=dict(hips=(None,(0,.545,-.040)),neck1=('hips',(0,.600,.150)),neck2=('neck1',(0,.700,.212)),neck3=('neck2',(0,.830,.222)),head=('neck3',(0,.955,.222)),tail1=('hips',(0,.600,-.215)),
 femL=('hips',(.050,.455,-.005)),mtL=('femL',(.056,.312,-.050)),pawHL=('mtL',(.056,.022,.0)))
OPT=dict(h=.0024,tri=11000,res=1024,half=1,detail=[((0,.985,.250),.05,.14,2.4),((.056,.02,.02),.05,.12,1.5)],look=(0,.90,.21),lookd=1.15,eyequad=.030,cost=5,sig=.009,aomin=.45,be=.0006,aor=.10,nb=.005,ne=.002,pmax=.03)
def make():
    a=An('peacock')
    B=[(-.265,.612,.578,.545,.034),(-.190,.642,.560,.468,.072),(-.080,.652,.545,.418,.098),(.040,.645,.538,.405,.102),(.120,.632,.545,.425,.088),(.180,.612,.560,.478,.060)]
    a.loft([(0,cy,z,rx,t-cy,cy-b) for z,t,cy,b,rx in B],k=.02,w='hips',cd=-1,tag='body',m=10)
    a.loft([(0,.550,.110,.080,.080,.095),(0,.625,.180,.060,.062,.072),(0,.715,.218,.0425,.045,.049),(0,.815,.226,.0315,.0345,.0360),(0,.905,.218,.0262,.0285,.0295),(0,.962,.222,.0238,.0250,.0260)],k=.045,up=(0,0,1),w=[(0,'hips'),(1,'neck1'),(2.1,'neck2'),(3.3,'neck3'),(5,'head')],cd=-1,tag='neck',m=9)
    a.ell((0,.985,.236),(.0225,.0240,.0335),(6,0,0),k=.016,w='head',tag='head',cd=(0,.2,-1))
    a.loft([(0,.981,.262,.0110,.0110,.0098),(0,.9785,.281,.0074,.0080,.0062),(0,.9735,.2975,.0040,.0052,.0034),(0,.9665,.3080,.0012,.0016,.0012)],k=.006,w='head',cd=-1,tag='beak',m=7,cap=(.9,.8));a.cap((.0100,.9760,.2680),(.0015,.9690,.3040),.0004,.0004,k=.0012,op=1,mir=True);a.ell((.0060,.9835,.2790),(.0010,.0011,.0030),k=.0015,op=1,mir=True)
    # 收起的翅膀
    a.loft([(.074,.592,.128,.016,.040,.040),(.095,.578,.060,.0215,.066,.066),(.103,.570,-.030,.0215,.074,.072),(.094,.566,-.120,.0190,.062,.060),(.074,.572,-.200,.0140,.044,.042),(.050,.582,-.275,.0075,.024,.022)],k=.012,w='hips',mir=True,tag='wing',cd=1,m=8)
    a.loft([(.070,.545,-.080,.014,.020,.020),(.062,.560,-.180,.012,.020,.020),(.046,.572,-.280,.008,.015,.015),(.030,.576,-.350,.004,.009,.009)],k=.010,w='hips',mir=True,tag='wing',cd=1,m=6)
    # 腳
    a.loft([(.048,.475,-.015,.038,.054,.060),(.052,.420,-.016,.031,.040,.044),(.055,.365,-.032,.0200,.024,.026),(.056,.322,-.047,.0110,.0125,.0140)],k=.020,up=(0,.2,1),w=[(0,'hips'),(1,'femL'),(3,'femL')],mir=True,tag='thigh',m=7)
    a.loft([(.056,.326,-.047,.0092,.0098,.0105),(.056,.305,-.050,.0088,.0095,.0105),(.056,.240,-.038,.0064,.0068,.0074),(.056,.140,-.019,.0060,.0064,.0070),(.056,.050,-.003,.0066,.0072,.0078),(.056,.026,.001,.0078,.0082,.0088)],k=.005,up=(0,0,1),w=[(0,'femL'),(1,'mtL'),(4,'mtL'),(5,'pawHL')],mir=True,tag='shank',m=6)
    for x1,z1,r in ((.056,.088,1),(.0885,.066,.92),(.0265,.066,.92),(.050,-.048,.8)):
        p0=np.array([.056,.020,.003]);p3=np.array([x1,.0055,z1]);m1=p0*.62+p3*.38+np.array([0,.0010,0]);m2=p0*.22+p3*.78;n_=nrm((p3-p0)*np.array([1,0,1]));p4=p3+n_*.012+np.array([0,-.0028,0])
        a.loft([(*p0,.0066*r,.0066*r),(*m1,.0052*r,.0050*r),(*m2,.0048*r,.0046*r),(*p3,.0038*r,.0038*r)],k=.004,w='pawHL',mir=True,tag='toe',m=5);a.loft([(*p3,.0026*r,.0030*r),(*(p3*.5+p4*.5+np.array([0,.0006,0])),.0018*r,.0022*r),(*p4,.0005,.0006)],k=.0015,w='pawHL',mir=True,tag='claw',m=4)
    a.J=J2(CJ)
    for sd,lb in((1,'lidL'),(-1,'lidR')):
        q=np.array([.015*sd,.9905,.2475]);d=nrm(np.array([.95*sd,.05,.26]));t=np.linspace(-.015,.015,900);p=q+d*t[:,None];f=a.ev(p);i=np.nonzero(f<0)[0].max();r=.0058;c=p[i]-d*(r-.0014);lids(a,c,d,r,sd,hi=48,lo=44,tilt=0,th=.16,k=.0024,cd=(.2*sd,0,-1));a.eyes.append(dict(c=c,g=d,r=r,lidb=lb,iris=1.0,pupil=(.50,.50),col=((26,14,10),(98,56,30),(66,36,20)),sclera=(30,22,20),lid=(196,190,178)));a.J[lb]=('head',c)
    return a
def masks(c):c.hd=np.clip(tagw(c,'head','beak'),0,1);c.beak=tagw(c,'beak');c.wing=tagw(c,'wing');c.leg=np.clip(tagw(c,'shank','toe','claw'),0,1);c.claw=tagw(c,'claw');c.th=tagw(c,'thigh');c.nk=tagw(c,'neck')
def flowfix(c):masks(c)
def furlen(c):return np.zeros(len(c.P))
def feathers(P,C,N,s,asp=2.0):
    """羽片：沿毛流拉長的格子；回傳 (沿羽軸 0 根..1 尖, 橫向 -1..1, 亂數, 邊界)"""
    T=np.cross(N,C);u=(P*C).sum(1);
    # 以拉伸空間做 worley：把沿毛流方向壓縮
    Q=P-C*((P*C).sum(1,keepdims=True))*(1-1/asp);F1,F2,hv,cp=worley(Q,s);d=Q-cp;a=(d*C).sum(1)*s*1.0;b=(d*T).sum(1)*s;return np.clip(a*1.1+.5,0,1),np.clip(b*1.4,-1,1),hv,F2-F1
def paint(c):
    from build import ss,mix,rgb
    P,N=c.P,c.N;n=len(P);full=lambda *k:np.repeat(rgb(*k)[None],n,0);x,y,z=np.abs(P[:,0]),P[:,1],P[:,2];ny=c.Nb[:,1];n1=noise(P,14,4);n2=noise(P,70,3)
    def fe(p,s,asp):return feathers(p,c.C,c.N,s,asp)
    a1,b1,h1,e1=fe(P,92,1.7);a2,b2,h2,e2=fe(P,38,2.2)
    # 頸與胸：藍；背：銅綠鱗片；腹：墨綠黑
    blue=mix(full(6,38,124),full(18,96,196),ss(.15,.85,a1));blue=mix(blue,full(14,120,170),ss(.55,.95,h1)*.45);blue=mix(blue,full(4,20,60),(1-ss(0,.20,e1))*.55)
    back=mix(full(24,70,48),full(96,140,58),ss(.2,.8,a1));back=mix(back,full(170,150,70),ss(.62,.9,a1)*.55);back=mix(back,full(8,22,22),(1-ss(0,.22,e1))*.75)
    dark=mix(full(10,34,40),full(22,62,58),ss(.2,.9,a2)*.8);dark=mix(dark,full(6,14,18),(1-ss(0,.2,e2))*.6)
    t=ss(.060,-.030,z)*ss(.560,.610,y);col=mix(blue,back,t);col=mix(col,dark,ss(-.05,-.6,ny)*ss(.60,.52,y)*(1-ss(.10,.16,z))*.95);col=mix(col,dark,ss(.02,-.06,z)*ss(.60,.54,y)*.8)
    # 翅膀：米白底黑褐橫紋；初級飛羽赤褐
    w=ss(.35,.65,c.wing);bar=.5+.5*np.sin((P[:,2]*240+P[:,1]*70)+4.*noise(P,40,3)+h2*3.);wg=mix(full(204,186,150),full(52,42,36),ss(.42,.62,bar));wg=mix(wg,full(34,28,26),(1-ss(0,.16,e2))*.55);pr=ss(.560,.535,y+.10*(z+.10))*ss(.03,-.04,z);wg=mix(wg,mix(full(150,84,44),full(112,60,34),ss(.2,.9,a2)),pr);sc_=ss(.055,.11,z)*ss(.56,.60,y);wg=mix(wg,blue,sc_*.9);col=mix(col,wg,w)
    th=ss(.4,.7,c.th);col=mix(col,mix(full(120,92,62),full(166,136,96),n1),th*ss(.44,.40,y));col=mix(col,dark,th*ss(.42,.47,y)*.9)
    lg=mix(full(118,104,92),full(84,72,64),ss(.4,.6,.5+.5*np.sin(y*900+3*b2)));lg=mix(lg,full(52,45,40),ss(.4,.7,c.claw));col=mix(col,lg,ss(.4,.7,c.leg))
    # 頭：眼上眼下白斑、過眼黑線
    e=c.a.eyes[0]['c'];hd=ss(.35,.7,c.hd);f=mix(full(8,52,140),full(16,92,178),ss(.2,.8,a1));dx=z-e[2];dy=P[:,1]-e[1];f=mix(f,full(236,232,222),np.exp(-((dy-.0088-.10*dx)/.0032)**4)*ss(-.022,-.012,dx)*ss(.020,.010,dx)*ss(.006,.012,x));f=mix(f,full(238,234,226),np.exp(-((dy+.0105)/.0050)**4)*ss(-.018,-.008,dx)*ss(.022,.012,dx)*ss(.006,.011,x));f=mix(f,full(14,14,18),np.exp(-((dy+.0006-.18*np.minimum(dx,0))/.0036)**4)*ss(-.026,-.016,dx)*ss(.030,.020,dx)*ss(.004,.009,x)*.96);col=mix(col,f,hd)
    bk=ss(.4,.7,c.beak);col=mix(col,mix(full(150,138,120),full(206,196,176),ss(.262,.30,z)),bk);col=mix(col,full(40,34,32),bk*ss(.4,.1,c.ao)*.8)
    st=lic(P,c.C,c.N,1100,.006,8);st=(st-st.mean())/st.std();col=col*(1+np.clip(st,-2.4,2.4)*.10*(1-ss(.4,.7,c.leg))*(1-bk))[:,None]*(1+.10*(n2-.5))[:,None];c.col=np.clip(col,0,1);ir=np.clip((1-w)*(1-th)*(1-ss(.4,.7,c.leg))*(1-bk),0,1);c.rough=np.clip(.62-.22*ir-.16*bk,0,1)
    k=(1-ss(.4,.7,c.leg))*(1-bk)
    def H(p):
        a_,b_,h_,e_=fe(p,92,1.7);A,B_,H_,E_=fe(p,38,2.2);big=np.clip(w+ss(-.05,-.6,ny)*.5,0,1);return ((a_*.0011-(b_**2)*.0004)*(1-big)+(A*.0021-(B_**2)*.0008)*big+lic(p,c.C,c.N,1100,.006,7)*.0005)*k+(1-k)*.0007*np.abs(np.sin(p[:,1]*450))
    c.hgt=H
if __name__=='__main__':
    from pv import pv
    a=make();pv(a,'l_p.jpg',h=.0052,views=((90,4),(38,10),(0,4),(180,8),(60,45),(20,-20)));pv(a,'l2.jpg',h=.0016,views=((0,2),(40,6),(90,2)),at=(0,.94,.21),d=.62,lo=(-.2,.78,.12),W=620,H=600)
