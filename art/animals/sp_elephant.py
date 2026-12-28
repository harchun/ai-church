# 非洲象：肩高 3 公尺；身體、柱狀的腿、大耳、長牙、象鼻
import numpy as np
from core import *
from ung import J2,tagw,lids
CJ=dict(hips=(None,(0,2.18,-.95)),spine=('hips',(0,2.15,-.20)),chest=('spine',(0,2.20,.55)),neck1=('chest',(0,2.42,1.08)),neck2=('neck1',(0,2.50,1.30)),head=('neck2',(0,2.56,1.50)),tail1=('hips',(0,2.48,-1.45)),tail2=('tail1',(0,2.02,-1.60)),tail3=('tail2',(0,1.50,-1.64)),
 trunk1=('head',(0,2.34,2.06)),trunk2=('trunk1',(0,1.86,2.26)),trunk3=('trunk2',(0,1.32,2.26)),trunk4=('trunk3',(0,.80,2.22)),trunk5=('trunk4',(0,.44,2.26)),
 tuskL=('head',(.242,2.02,2.16)),earL=('head',(.40,2.58,1.46)),ear2L=('earL',(.60,2.40,1.06)),
 scapL=('chest',(.36,2.55,.78)),humL=('scapL',(.42,1.98,.98)),radL=('humL',(.42,1.36,.68)),mcL=('radL',(.41,.62,.735)),pawFL=('mcL',(.41,.24,.755)),
 femL=('hips',(.34,2.12,-.93)),tibL=('femL',(.39,1.17,-.72)),mtL=('tibL',(.38,.46,-.93)),pawHL=('mtL',(.38,.21,-.93)))
OPT=dict(h=.0125,tri=20000,res=1536,half=1,detail=[((0,2.40,1.95),.42,.9,1.7)],look=(0,2.25,1.55),lookd=6.2,eyequad=.16,cost=5,sig=.040,aomin=.40,be=.0045,aor=.6,nb=.03,ne=.010,pmax=.2,ws=3,soft=())
def outline():
    P=np.array([(-.16,.02),(.02,.13),(.20,.235),(.42,.275),(.64,.235),(.84,.11),(.97,-.10),(1.02,-.36),(.985,-.62),(.90,-.84),(.77,-1.03),(.62,-1.20),(.47,-1.35),(.36,-1.42),(.28,-1.38),(.22,-1.22),(.165,-1.02),(.10,-.84),(.0,-.70),(-.16,-.60)],float)
    # Catmull-Rom 平滑
    n=len(P);o=[]
    for i in range(n):
        p0,p1,p2,p3=P[(i-1)%n],P[i],P[(i+1)%n],P[(i+2)%n]
        for t in np.linspace(0,1,9)[:-1]:o.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    return np.array(o)
def earw(u,v):
    """耳面的起伏：前緣貼頭、後半微微外翻、邊緣波浪"""
    from numpy import sin,exp
    s=np.clip((u-.45)/.6,0,1);return .060*np.sin(np.clip(u,0,1.05)*np.pi)-.13*np.clip(u-.35,0,1)**2-.05*np.clip(-.55-v,0,1)+.030*s*sin(v*8.5+u*3.+.6)+.012*s*sin(v*19+1.3)-.06*np.clip(v-.02,0,.4)
def earG(h=.0125):
    O=outline();u=np.arange(-.24,1.12,h);v=np.arange(-1.54,.40,h);w=np.arange(-.34,.24,h);U,V=np.meshgrid(u,v,indexing='xy');Q=np.stack([U.ravel(),V.ravel()],1)
    A=O;B=np.roll(O,-1,0);d=np.full(len(Q),1e9);ins=np.zeros(len(Q),bool)
    for a,b in zip(A,B):
        e=b-a;t=np.clip(((Q-a)@e)/(e@e),0,1);d=np.minimum(d,np.linalg.norm(Q-a-t[:,None]*e,axis=1));c=((a[1]>Q[:,1])!=(b[1]>Q[:,1]))&(Q[:,0]<(b[0]-a[0])*(Q[:,1]-a[1])/(b[1]-a[1]+1e-12)+a[0]);ins^=c
    d2=np.where(ins,-d,d).reshape(U.shape);W0=earw(U,V);gy,gx=np.gradient(W0,h);sl=np.sqrt(1+gx**2+gy**2);th=.030-.016*np.clip((U-.1)/.8,0,1);th=np.maximum(th,.0145)+.05*np.clip(.06-U,0,.3)
    dz=(np.abs(w[:,None,None]-W0[None])/sl[None])-th[None]/1.0;D2=np.broadcast_to(d2[None],dz.shape);k=.030;q=np.maximum(k-np.abs(D2-dz),0)/k
    return (np.maximum(D2,dz)+q*q*k*.25).astype(np.float32),(u[0],v[0],w[0]),h
def make():
    a=An('elephant')
    B=[(-1.16,2.86,2.14,1.52,.56),(-.96,2.91,2.11,1.40,.655),(-.62,2.90,2.06,1.29,.755),(-.18,2.82,2.02,1.23,.80),(.28,2.83,2.02,1.21,.785),(.68,2.95,2.09,1.21,.70),(.98,2.97,2.18,1.30,.57),(1.20,2.90,2.28,1.58,.42)]
    a.loft([(0,cy,z,rx,t-cy,cy-b) for z,t,cy,b,rx in B],k=.12,w=[(0,'hips'),(1,'hips'),(3,'spine'),(5,'chest'),(7,'chest')],cd=-1,tag='body',m=10);a.ell((0,2.22,-1.12),(.47,.60,.40),(14,0,0),k=.22,w='hips',tag='body',cd=(0,-.6,-1))
    a.loft([(0,2.30,.72,.44,.52,.62),(0,2.42,1.15,.44,.54,.68),(0,2.54,1.42,.40,.48,.50),(0,2.62,1.58,.34,.38,.34)],k=.22,w=[(0,'chest'),(1,'neck1'),(2,'neck2'),(3,'head')],cd=-1,tag='neck',m=8)
    # 前腿
    a.loft([(.30,2.42,.76,.20,.34,.36),(.40,2.02,.90,.225,.30,.34),(.43,1.62,.84,.215,.25,.30),(.43,1.34,.71,.190,.205,.235),(.42,1.02,.70,.163,.168,.178),(.41,.68,.728,.150,.150,.156),(.41,.44,.745,.151,.151,.158),(.41,.24,.762,.172,.170,.178),(.41,.07,.780,.200,.196,.206)],k=.12,up=(0,0,1),w=[(0,'scapL'),(.8,'scapL'),(1.8,'humL'),(2.6,'humL'),(3.4,'radL'),(4.8,'radL'),(5.6,'mcL'),(6.4,'mcL'),(7.6,'pawFL'),(8,'pawFL')],mir=True,tag='legF',m=8,cap=(.9,.25))
    a.ell((.42,1.36,.50),(.10,.16,.10),(20,0,0),k=.10,w={'humL':.5,'radL':.5},mir=True,tag='legF',cd=(0,-1,0))
    # 後腿
    a.loft([(.26,2.34,-.98,.22,.36,.40),(.35,1.92,-.93,.275,.36,.44),(.395,1.50,-.82,.250,.27,.35),(.395,1.18,-.74,.198,.205,.235),(.385,.88,-.80,.158,.160,.185),(.38,.58,-.89,.138,.138,.155),(.38,.34,-.935,.146,.146,.160),(.38,.19,-.925,.160,.158,.180),(.38,.06,-.91,.178,.175,.205)],k=.13,up=(0,0,1),w=[(0,'hips'),(1.2,'femL'),(2.4,'femL'),(3.4,'tibL'),(4.6,'tibL'),(5.5,'mtL'),(6.2,'mtL'),(7.2,'pawHL'),(8,'pawHL')],mir=True,tag='legH',m=8,cap=(.9,.25))
    a.ell((.39,1.18,-.585),(.13,.15,.10),k=.10,w={'femL':.5,'tibL':.5},mir=True,tag='legH',cd=(0,-1,0))
    a.ell((.41,-3.0,.78),(3.0,)*3,k=.02,op=1,mir=True);a.ell((.38,-3.0,-.91),(3.0,)*3,k=.02,op=1,mir=True)
    for x,z,R,b,n in ((.41,.780,.196,'pawFL',(-58,-29,0,29,58)),(.38,-.905,.183,'pawHL',(-42,-14,14,42))):
        for q in n:
            t=np.radians(q);a.ell((x+np.sin(t)*R*.965,.074,z+np.cos(t)*R*.985),(.044,.052,.020),(-16,q,0),k=.010,w=b,mir=True,tag='nail',cd=(0,-1,0))
    a.ell((.80,1.80,-.45),(.12,.55,.30),(-10,0,0),k=.30,op=1,mir=True)
    # 頭
    a.ell((0,2.66,1.62),(.36,.42,.40),(-10,0,0),k=.16,w='head',tag='head',cd=(0,.2,-1));a.ell((0,2.70,1.80),(.27,.32,.27),(-15,0,0),k=.16,w='head',tag='head',cd=(0,.4,-1))
    a.ell((.20,2.36,1.72),(.20,.30,.30),(-10,0,0),k=.16,w='head',mir=True,tag='head',cd=(.3,-.2,-1));a.ell((.235,2.60,1.86),(.115,.085,.135),(20,-25,0),k=.10,w='head',mir=True,tag='head',cd=(.3,.2,-1))
    a.ell((.40,2.80,1.70),(.10,.13,.17),(0,0,0),k=.12,op=1,mir=True)
    a.loft([(0,2.12,1.60,.22,.20,.20),(0,1.99,1.82,.165,.130,.140),(0,1.90,1.98,.115,.090,.098),(0,1.855,2.075,.062,.052,.052)],k=.13,w='head',cd=-1,tag='jaw',m=7)
    a.loft([(.17,2.44,1.92,.13,.14,.14),(.205,2.20,2.06,.112,.112,.112),(.232,2.03,2.150,.092,.092,.092),(.242,1.97,2.185,.078,.078,.078)],k=.09,w='head',mir=True,tag='head',m=6,cap=(.9,.6))
    T=[(0,2.70,1.74,.25,.22,.22),(0,2.40,2.10,.245,.225,.225),(0,2.10,2.225,.205,.195,.195),(0,1.80,2.265,.172,.168,.168),(0,1.46,2.265,.146,.144,.144),(0,1.12,2.245,.122,.121,.121),(0,.80,2.225,.100,.099,.099),(0,.54,2.240,.081,.080,.080),(0,.34,2.305,.066,.064,.064),(0,.235,2.405,.056,.053,.053),(0,.225,2.485,.052,.044,.046)]
    a.loft(T,k=.12,up=(1,0,0),w=[(0,'head'),(1,{'head':.6,'trunk1':.4}),(2.4,'trunk1'),(3.9,'trunk2'),(5.3,'trunk3'),(6.6,'trunk4'),(8.4,'trunk5'),(10,'trunk5')],tag='trunk',m=9,cap=(.9,.5))
    a.cap((.019,.225,2.56),(.017,.232,2.44),.0150,.0130,k=.010,op=1,mir=True);a.ell((0,.268,2.515),(.024,.018,.034),(20,0,0),k=.02,w='trunk5',tag='trunk',cd=(0,0,1))
    # 牙
    a.loft([(.242,2.00,2.17,.054,.054,.054),(.262,1.86,2.235,.054,.054,.054),(.290,1.68,2.34,.050,.050,.050),(.305,1.55,2.50,.043,.043,.043),(.295,1.50,2.68,.033,.033,.033),(.268,1.525,2.84,.021,.021,.021),(.242,1.585,2.945,.0085,.0085,.0085)],k=.006,w='tuskL',mir=True,tag='tusk',m=8,cap=(.5,.9))
    # 耳
    G,o,h=earG();f=np.radians(43);t=np.radians(-7)
    U=np.array([np.sin(f),0,-np.cos(f)]);V=np.array([0,1.,0]);U=U*np.cos(t)+V*np.sin(t);V=np.cross(np.cross(U,V),U);V/=np.linalg.norm(V);V=nrm(V+np.array([.16,0,0]));V=nrm(V-U*(U@V));W=np.cross(U,V);W=W if W[0]>0 else -W
    u=o[0]+np.arange(G.shape[2])*h
    G1=np.maximum(G,(u-.50)[None,None]);G2=np.maximum(G,(.40-u)[None,None])
    for sd,lr in ((1,'L'),(-1,'R')):
        m=np.array([sd,1,1.]);R=np.stack([U*m,V*m,W*m],1);c=np.array([.385,2.72,1.50])*m
        a.scan(G1.astype(np.float32),o,h,c=c,R=R,k=.05,w='ear'+lr,tag='ear',cd=U*m);a.scan(G2.astype(np.float32),o,h,c=c,R=R,k=.004,w='ear2'+lr,tag='ear',cd=U*m)
    a.earR=(U,V,W,np.array([.385,2.72,1.50]))
    # 尾
    a.loft([(0,2.56,-1.36,.085,.085),(0,2.38,-1.50,.058,.058),(0,2.02,-1.595,.038,.038),(0,1.60,-1.635,.027,.027),(0,1.28,-1.65,.024,.022),(0,1.12,-1.655,.036,.022),(0,.92,-1.66,.026,.014),(0,.82,-1.66,.008,.006)],k=.10,up=(1,0,0),w=[(0,'hips'),(1,'tail1'),(2.6,'tail2'),(4,'tail3'),(7,'tail3')],tag='tail',m=7)
    a.J=J2(CJ)
    for sd,lb in((1,'lidL'),(-1,'lidR')):
        q=np.array([.30*sd,2.545,1.985]);d=nrm(np.array([.90*sd,-.04,.46]));t=np.linspace(-.12,.12,900);p=q+d*t[:,None];f_=a.ev(p);i=np.nonzero(f_<0)[0].max();r=.030;c=p[i]-d*(r-.010);lids(a,c,d,r,sd,hi=34,lo=26,tilt=-14,th=.30,k=.034,cd=(.2*sd,0,-1));a.eyes.append(dict(c=c,g=d,r=r,lidb=lb,iris=.62,pupil=(.24,.24),col=((52,32,18),(150,98,50),(110,70,36)),sclera=(70,54,46),lid=(98,86,78)));a.J[lb]=('head',c)
    return a
def furlen(c):return np.zeros(len(c.P))
def wr(P,s,j=.35):
    F1,F2,hv,_=worley(P,s);return F2-F1,hv
def ringd(c):
    """象鼻與腿上的橫紋：沿軸向的位置（公尺）"""
    P=c.P;y=P[:,1]+.05*(noise(P,6,3)-.5);z=P[:,2];d=np.sqrt((y-.235)**2+(z-2.40)**2)
    return np.where((y<.42)&(z>2.2),.42+ (y-.42)*.55-(z-2.30)*.75,y)
def paint(c):
    from build import ss,mix,rgb
    P,N=c.P,c.N;n=len(P);full=lambda *k:np.repeat(rgb(*k)[None],n,0);y,z=P[:,1],P[:,2];ax=np.abs(P[:,0]);tk=np.clip(tagw(c,'trunk'),0,1)*ss(1.75,1.95,z);tu=ss(.4,.6,tagw(c,'tusk'));nl=ss(.45,.7,tagw(c,'nail'));er=np.clip(tagw(c,'ear'),0,1);tl=tagw(c,'tail');lg=np.clip(tagw(c,'legF','legH'),0,1)
    n1=noise(P,1.6,4);n2=noise(P,6,4);n3=noise(P,30,3)
    def H(p,full_=False):
        q=c.__dict__;w1,h1=wr(p+(np.stack([noise(p,9,2),noise(p+5,9,2),noise(p+11,9,2)],1)-.5)*.05,21);w2,_=wr(p+(np.stack([noise(p,26,2),noise(p+5,26,2),noise(p+11,26,2)],1)-.5)*.018,46);w3,_=wr(p,118)
        g1=1-ss(.0,.22,w1);g2=1-ss(.0,.26,w2);g3=1-ss(0,.30,w3)
        # 大皺褶：側腹直向、腿彎橫向
        yy=p[:,1]+.06*(noise(p,5,3)-.5)*2;zz=p[:,2]+.10*(noise(p,3.2,3)-.5)*2
        fold=(1-ss(0,.34,np.abs(np.sin(zz*13.))))*ss(1.35,1.7,yy)*ss(2.9,2.5,yy)*(1-lg)*(1-tk)*(1-er)*ss(.35,.6,n2)
        kn=np.exp(-((yy-.72)/.22)**2)+np.exp(-((yy-1.30)/.22)**2)+.7*np.exp(-((yy-.36)/.12)**2);lr=(1-ss(0,.42,np.abs(np.sin(yy*52.+2.2*np.sin(p[:,2]*7)))))*kn*lg
        s=ringd(c) if p is P else None
        cc=Ctx_(p);s=ringd(cc);ph=s*(78-14*ss(1.2,2.2,p[:,1]))+1.2*noise(p,11,2);rg=1-ss(0,.52,np.abs(np.sin(ph)));fr=np.clip(ss(-.2,.5,-0+N[:,2])+.35,0,1)
        A=g1*.0032*(1-.75*tk)*(1-.7*er)+g2*.0021*(1-.3*er)+g3*.0008+fold*.0075+lr*.0060+rg*tk*.0085*fr
        return A,(g1,g2,g3,fold,lr,rg*tk*fr)
    A,(g1,g2,g3,fold,lr,rg)=H(P)
    col=mix(full(110,104,99),full(138,130,122),n1);dust=ss(-.1,.75,c.Nb[:,1])*(.45+.55*n1);col=mix(col,full(164,144,120),dust*.58);col=mix(col,full(146,124,102),ss(.9,.1,y)*.42*(.4+.6*n2));col=mix(col,full(86,78,74),ss(.55,.75,n2)*.30)
    pk=er*ss(.50,.74,n2)*ss(.0,.5,N[:,2])*.35+tk*ss(.56,.76,noise(P,13,3))*ss(.0,.6,N[:,2])*.42;col=mix(col,full(176,134,118),pk) # 耳與鼻上褪色的粉斑
    crk=np.clip(g1*.34+g2*.40+g3*.20+fold*.9+lr*.8+rg*.75,0,1);col=mix(col,full(62,54,50),crk*.55);col*=(1+.16*(n3-.5))[:,None]
    e=c.a.eyes[0]['c'];d=np.sqrt((ax-abs(e[0]))**2+(y-e[1])**2+(z-e[2])**2);col=mix(col,full(58,49,45),ss(.062,.040,d)*.75)
    # 顳腺的濕痕
    col=mix(col,full(58,48,42),np.exp(-((z-(1.80+(2.55-y)*.10))/.016)**2)*ss(2.56,2.50,y)*ss(2.24,2.36,y)*ss(.22,.30,ax)*(1-er)*.55)
    iv=mix(full(226,212,184),full(190,164,124),ss(.45,.75,noise(P*np.array([1,.25,.25]),30,3))*.55);iv=mix(iv,full(140,104,70),ss(2.30,2.16,z)*.65);iv=mix(iv,full(206,184,150),ss(2.80,2.93,z)*.6);crv=ss(.60,.72,noise(P*np.array([3,.5,.5]),60,2))*.35;iv=mix(iv,full(120,92,64),crv);col=mix(col,iv,tu)
    col=mix(col,mix(full(150,132,112),full(112,96,82),n2),nl);sole=ss(.022,.008,y);col=mix(col,full(84,74,66),sole);tf=ss(1.32,1.18,y)*ss(.4,.8,tl);st=lic(P,c.C,c.N,260,.05,10);st=(st-st.mean())/(st.std()+1e-6);col=mix(col,full(38,32,30)*(1+.35*np.clip(st,-2,2))[:,None],tf*.95)
    c.col=np.clip(col,0,1);c.rough=np.clip(.88-.46*tu-.22*nl-.10*er,0,1)
    k=(1-tu)*(1-nl*.8)*(1-tf)
    c.hgt=lambda p:-H(p)[0]*k+(tu*noise(p*np.array([1,.3,.3]),70,2)*.0010)+(1-tu)*noise(p,60,3)*.0022+tf*lic(p,c.C,c.N,260,.05,8)*.006
class Ctx_:
    def __init__(s,P):s.P=P
if __name__=='__main__':
    from pv import pv
    a=make();pv(a,'l_e.jpg',h=.026,views=((90,3),(38,8),(0,3),(180,6),(60,45),(20,-15)));pv(a,'l2.jpg',h=.014,views=((0,2),(40,6),(90,2)),at=(0,2.2,1.8),d=6.6,lo=(-1.6,.1,.6),W=620,H=600)
