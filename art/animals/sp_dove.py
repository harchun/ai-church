# 白鴿：站著（翅膀收起）與飛行（只有身體與張開的尾，翅膀另外做）
import numpy as np
from core import *
from ung import J2,tagw,lids
from sp_peacock import feathers
KIND='sit'
OPT=dict(h=.00095,tri=3600,res=512,half=1,detail=[((0,.236,.125),.022,.06,2.2)],look=(0,.19,.06),lookd=.50,eyequad=.020,cost=5,sig=.0034,aomin=.55,be=.00025,aor=.035,nb=.0018,ne=.0008,pmax=.012,lod=(.34,.10))
def make():
    a=An('dove');fly=KIND=='fly'
    CJ=dict(hips=(None,(0,.135,0)),neck1=('hips',(0,.160,.066)),head=('neck1',(0,.222,.104)),mtL=('hips',(.018,.088,-.002)))
    B=[(-.092,.158,.143,.128,.018),(-.055,.175,.140,.104,.037),(-.005,.184,.136,.083,.0500),(.045,.182,.140,.086,.0480),(.082,.170,.150,.112,.032)]
    a.loft([(0,cy,z,rx,t-cy,cy-b) for z,t,cy,b,rx in B],k=.008,w='hips',cd=-1,tag='body',m=9)
    if not fly:
        a.loft([(0,.150,.052,.037,.036,.042),(0,.178,.082,.0285,.029,.031),(0,.205,.098,.0205,.0215,.0220),(0,.224,.106,.0172,.0185,.0190)],k=.018,up=(0,0,1),w=[(0,'hips'),(1.2,'neck1'),(3,'head')],cd=-1,tag='neck',m=8);H=np.zeros(3)
    else:
        H=np.array([0,-.052,.030]);a.loft([(0,.146,.055,.037,.034,.036),(0,.158,.092,.0275,.0275,.0285),(0,.170,.122,.0195,.0205,.0205),(0,.176,.136,.0172,.0185,.0185)],k=.018,w=[(0,'hips'),(1.2,'neck1'),(3,'head')],cd=-1,tag='neck',m=8)
    P=lambda x,y,z:(x,y+H[1],z+H[2])
    a.ell(P(0,.2360,.1130),(.0164,.0172,.0212),(8,0,0),k=.010,w='head',tag='head',cd=(0,.2,-1));a.ell(P(0,.2370,.1345),(.0056,.0042,.0054),k=.003,w='head',tag='cere')
    a.loft([(*P(0,.2335,.1310),.0058,.0050,.0050),(*P(0,.2318,.1430),.0036,.0034,.0032),(*P(0,.2285,.1515),.0020,.0024,.0017),(*P(0,.2250,.1555),.0006,.0008,.0006)],k=.003,w='head',cd=-1,tag='beak',m=6,cap=(.9,.8));a.cap(P(.0052,.2300,.1350),P(0,.2272,.1535),.00025,.00025,k=.0008,op=1,mir=True)
    if not fly:
        a.loft([(.036,.168,.058,.010,.021,.021),(.0485,.160,.015,.0110,.0330,.0310),(.0465,.154,-.040,.0095,.0280,.0255),(.0320,.153,-.095,.0060,.0150,.0135),(.0175,.150,-.150,.0026,.0058,.0050)],k=.005,w='hips',mir=True,tag='wing',cd=1,m=7)
        a.loft([(0,.151,-.075,.020,.010,.010),(0,.142,-.125,.0265,.0062,.0062),(0,.134,-.170,.0315,.0042,.0042),(0,.1300,-.192,.0290,.0024,.0024)],k=.010,w='hips',tag='tail',cd=1,m=6,cap=(.9,.4))
        a.loft([(.015,.108,.000,.015,.018,.020),(.018,.085,-.004,.0088,.0100,.0110),(.0190,.066,-.008,.0044,.0050,.0050)],k=.008,up=(0,.2,1),w=[(0,'hips'),(1,'mtL')],mir=True,tag='thigh',m=5)
        a.loft([(.0190,.070,-.008,.0036,.0038,.0038),(.0190,.040,-.005,.0029,.0031,.0032),(.0190,.010,.000,.0033,.0035,.0037)],k=.002,up=(0,0,1),w='mtL',mir=True,tag='shank',m=4)
        for x1,z1,r in ((.0190,.0300,1),(.0320,.0215,.92),(.0065,.0215,.92),(.0180,-.0170,.85)):a.loft([(.019,.0082,.001,.0030*r,.0030*r),((.019+x1)/2,.0052,z1*.5,.0025*r,.0024*r),(x1,.0032,z1,.0017*r,.0017*r),(x1+(x1-.019)*.18,.0020,z1*1.18,.0006,.0008)],k=.0016,w='mtL',mir=True,tag='toe',m=4)
    else:
        a.loft([(0,.146,-.075,.024,.010,.010),(0,.142,-.115,.0440,.0052,.0052),(0,.139,-.155,.0640,.0034,.0034),(0,.137,-.182,.0660,.0022,.0022)],k=.010,w='hips',tag='tail',cd=1,m=6,cap=(.9,.35))
        a.ell((.018,.100,-.030),(.011,.010,.026),(12,0,0),k=.010,w='hips',mir=True,tag='body',cd=(0,0,-1));a.loft([(.017,.098,-.050,.0030,.0030),(.016,.103,-.085,.0026,.0026),(.015,.106,-.100,.0034,.0024)],k=.002,w='hips',mir=True,tag='shank',m=4)
        a.ell((.034,.158,.022),(.016,.014,.040),k=.014,w='hips',mir=True,tag='body',cd=(1,0,-.4))
    a.J=J2({b:(p,(0,q[1]+(H[1] if b=='head' else H[1]*.3 if b=='neck1' else 0),q[2]+(H[2] if b=='head' else H[2]*.3 if b=='neck1' else 0)) if q[0]==0 else q) for b,(p,q) in CJ.items() if not(fly and b=='mtL')})
    for sd,lb in((1,'lidL'),(-1,'lidR')):
        q=np.array([.010*sd,.2395,.1175])+H;d=nrm(np.array([.96*sd,.04,.26]));t=np.linspace(-.01,.01,900);p=q+d*t[:,None];f=a.ev(p);i=np.nonzero(f<0)[0].max();r=.0041;c=p[i]-d*(r-.0010);a.ell(c,(r*1.05,)*3,k=.0006,op=1,tag='socket');a.eyes.append(dict(c=c,g=d,r=r,lidb=lb,iris=.98,pupil=(.44,.44),col=((60,20,10),(206,88,34),(170,60,26)),sclera=(196,170,160),lid=(214,196,188),blink=False))
    return a
def masks(c):c.beak=tagw(c,'beak');c.cere=tagw(c,'cere');c.leg=np.clip(tagw(c,'shank','toe'),0,1);c.wing=tagw(c,'wing');c.tl=tagw(c,'tail')
def flowfix(c):masks(c)
def furlen(c):return np.zeros(len(c.P))
def paint(c):
    from build import ss,mix,rgb
    P,N=c.P,c.N;n=len(P);full=lambda *k:np.repeat(rgb(*k)[None],n,0);y,z=P[:,1],P[:,2];x=np.abs(P[:,0]);big=np.clip(c.wing+c.tl,0,1)
    a1,b1,h1,e1=feathers(P,c.C,c.N,230,1.6);a2,b2,h2,e2=feathers(P,c.C,c.N,72,2.6)
    col=mix(full(232,229,224),full(250,249,246),ss(.1,.8,a1));col=mix(col,full(206,202,198),(1-ss(0,.22,e1))*.16*(1-big));wc=mix(full(222,219,215),full(251,250,248),ss(.1,.8,a2));wc=mix(wc,full(170,166,164),(1-ss(0,.16,e2))*.55);wc=mix(wc,full(200,196,193),np.exp(-(b2/.10)**2)*.35);col=mix(col,wc,big)
    col=mix(col,full(228,214,214),np.exp(-((z-.085)/.03)**2)*ss(.15,.19,y)*.35)
    lg=ss(.4,.7,c.leg);col=mix(col,mix(full(206,92,82),full(172,66,60),ss(.45,.6,.5+.5*np.sin(y*2600))),lg);col=mix(col,full(196,150,140),ss(.4,.7,c.beak));col=mix(col,full(244,240,236),ss(.45,.75,c.cere))
    e=c.a.eyes[0]['c'];d=np.sqrt((x-abs(e[0]))**2+(y-e[1])**2+(z-e[2])**2);col=mix(col,full(214,178,168),ss(.0068,.0050,d)*.9)
    c.col=np.clip(col,0,1);c.rough=np.clip(.78-.2*lg-.2*ss(.4,.7,c.beak),0,1);k=(1-lg)*(1-ss(.4,.7,c.beak))
    def H(p):
        a_,_,_,e_=feathers(p,c.C,c.N,230,1.6);A,B_,_,E_=feathers(p,c.C,c.N,72,2.6);f=ss(0,.45,e_);F=ss(0,.30,E_);return (a_*f*.00016*(1-big)+(A*.00060-(B_**2)*.00022)*F*big+lic(p,c.C,c.N,2600,.003,6)*.00010)*k+(1-k)*.0002*np.abs(np.sin(p[:,1]*1300))
    c.hgt=H
if __name__=='__main__':
    from pv import pv
    import sys
    KIND=sys.argv[1] if len(sys.argv)>1 else 'sit';a=make();pv(a,'l_v.jpg',h=.0019,views=((90,4),(38,14),(0,4),(180,8),(60,50),(20,-20)))
