import numpy as np,heads
from core import *
from felid import *
def mane(a,sd=3,nl=260):
    """鬃毛：底團塊 + 一綹一綹的毛"""
    R=np.random.RandomState(sd)
    # 中軸由臉後往肩：位置與半徑（左右、上、下）
    ax=[(0,1.03,.93,.265,.335,.39),(0,1.00,.80,.305,.345,.45),(0,.96,.64,.300,.285,.45),(0,.93,.42,.250,.190,.40),(0,.92,.24,.205,.150,.36),(0,.87,.02,.205,.172,.33)]
    a.loft([(0,1.02,1.02,.255,.32,.36)]+[(x,y,z,rx*.935,ru*.93,rd*.935) for x,y,z,rx,ru,rd in ax[:-2]]+[(0,.92,.24,.15,.12,.28)],k=.05,w=[(0,'head'),(.7,'head'),(1.6,'neck2'),(2.6,'neck1'),(4,'chest'),(5,'chest')],cd=1,tag='mane',m=8,cap=(.12,.9))
    C,t=spline(ax,20);n=len(C)
    def at(u,th,o=0):
        i=np.clip(u,0,.9999)*(n-1);j=int(i);f=i-j;q=C[j]*(1-f)+C[j+1]*f;s,c=np.sin(th),np.cos(th);r=(q[4] if c>0 else q[5]);return np.array([q[0]+s*(q[3]+o),q[1]+c*(r+o),q[2]])
    for i in range(nl):
        u0=((i+.5)*.7548776662)%1;u0=max(u0*.70-.04,0);th=((i*.5698402909)%1)*2*np.pi-np.pi
        L0=R.uniform(.20,.38)*(1.1-.35*u0);P=[];z=u0;tt=th;ph=R.uniform(0,6.28);amp=R.uniform(.10,.34);lay=R.uniform(-.014,.016)
        sg=np.sign(np.sin(th)) if abs(np.sin(th))>.12 else R.choice([-1,1])
        N=7;w0=R.uniform(.022,.042);Q=[];M=21
        for k in range(M+1):
            f=k/M;out=lay-.006+.030*np.sin(f*np.pi*.85)+.030*f*f;q=at(z,tt,out);q[1]-=.05*f*f*L0/.25;Q.append(q)
            dz=(L0/M)/.93*(.74 if np.cos(tt)>-.2 else .40)
            lim=.995-.42*np.clip((-.15-np.cos(tt))/.45,0,1)
            if z>lim or z+dz>.997:break
            z+=dz;tt+=(L0/M)/.32*(sg*.55*np.clip(np.cos(tt)+.75,0,1)+amp*np.sin(ph+f*5.5)*1.6)
        Q=np.array(Q);sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
        if sl[-1]<.09:continue
        w0*=min(1,(sl[-1]/L0)**.6+.1);t_=np.linspace(0,sl[-1],N+1);Q=np.stack([np.interp(t_,sl,Q[:,c]) for c in range(3)],1)
        for k in range(N+1):
            f=k/N;r=w0*(1-f)**.6*(.70+.55*np.sin(np.pi*min(1,f*1.5+.18)));r=max(r,.0035);P.append((*Q[k],r*1.2,r*.85))
        c0=at(u0,th,0);cen=at(u0,th,-.2);up=nrm(c0-cen)
        b='head' if u0<.10 else 'neck2' if u0<.28 else 'neck1' if u0<.48 else 'chest'
        a.loft(P,k=.009,up=up,w=b,cd=1,tag='lock',m=3)
def lion():
    a=An('lion');lion_body(a);G,o,h=heads.lion()
    mane(a)
    # 臉後面一圈接縫的毛
    a.scan(G,o,h,c=SC,sc=SS,k=.030,w='head',tag='head')
    a.ell((0,.255,-1.175),(.032,.070,.036),(20,0,0),k=.03,w='tail3',tag='tuft')
    R=np.random.RandomState(4)
    for i in range(16):
        t=i*2.4;r=.030;p=np.array([np.cos(t)*r,.30-R.uniform(0,.05),-1.155+np.sin(t)*r*.8]);q=p+np.array([np.cos(t)*.018,-.075,-.02+np.sin(t)*.012]);e=q+np.array([-np.cos(t)*.012,-R.uniform(.05,.09),-.025]);a.loft([(*p,.011,.011),(*q,.012,.011),(*e,.003,.003)],k=.008,up=(np.cos(t),.01,np.sin(t)),w='tail3',tag='tuft',m=3)
    return a
SC=np.array([0,.525,1.06]);SS=np.array([2.1,2.1,2.75])
def J2(J):
    o={}
    for b,(p,q) in J.items():
        o[b]=(p,np.array(q,float))
    for b,(p,q) in list(o.items()):
        if b.endswith('L'):o[b[:-1]+'R']=(p[:-1]+'R' if p and p.endswith('L') else p,q*np.array([-1,1,1]))
    # 父在前
    r={}
    def put(b):
        if b in r:return
        p=o[b][0]
        if p:put(p)
        r[b]=o[b]
    for b in o:put(b)
    return r
CATJ=dict(hips=(None,(0,.93,-.62)),spine=('hips',(0,.93,-.15)),chest=('spine',(0,.92,.25)),neck1=('chest',(0,.93,.55)),neck2=('neck1',(0,.98,.78)),head=('neck2',(0,1.06,.96)),tail1=('hips',(0,.965,-.80)),tail2=('tail1',(0,.76,-.985)),tail3=('tail2',(0,.50,-1.05)),scapL=('chest',(.10,.98,.33)),humL=('scapL',(.150,.74,.475)),radL=('humL',(.150,.60,.345)),mcL=('radL',(.141,.22,.405)),pawFL=('mcL',(.140,.075,.445)),femL=('hips',(.10,.92,-.615)),tibL=('femL',(.142,.59,-.43)),mtL=('tibL',(.133,.325,-.80)),pawHL=('mtL',(.134,.075,-.735)))
OPT=dict(h=.0055,tri=17000,res=2048,detail=[((0,1.10,1.16),.12,.36,2.3)],look=(0,1.05,1.0),lookd=2.9,eyequad=.34,cost=5)
def base(a):
    b=a.coarse(('lock','mane'),.034,2.6);b.close=(lambda x,y,z:(z>-.05)&(z<1.18)&(y>.36)&((np.abs(x)>.16)|(z<1.0)|(y<.90)|(y>1.28)),.028);return b
def make():
    a=lion();a.J=J2(dict(CATJ,lidL=('head',(0,0,0)),))
    # 眼睛
    for sd,lb in((1,'lidL'),(-1,'lidR')):
        x,y=(.0378 if sd>0 else -.0396),.2987;z=np.linspace(.02,.075,120);p=np.stack([np.full(120,x),np.full(120,y),z],1)*SS+SC;d=a.ev(p);i=np.nonzero(d<0)[0].max();s=p[i];r=.0205;g=nrm(np.array([.30*sd,.02,1.]));c=s-g*(r-.0012);a.ell(c,(r*1.03,)*3,k=.0015,op=1,tag='socket');a.eyes.append(dict(c=c,g=g,r=r,lidb=lb,iris=.98,pupil=(.30,.30),col=((60,36,16),(222,164,70),(172,112,42)),sclera=(74,54,42),lid=(132,104,74)));a.J[lb]=('head',c)
    return a
def loc(P):return (P-SC)/SS
def masks(c):
    q=loc(c.P);tags=[c.a.meta[i]['tag'] for i in c.U];w=c.w;g=lambda *t:w[:,[i for i,x in enumerate(tags) if x in t]].sum(1)
    c.q=q;c.mlock=g('lock','mane');c.mhead=g('head');c.tuft=g('tuft')
    # 臉（掃描座標）：鬃毛從臉緣外開始
    x,y,z=np.abs(q[:,0]),q[:,1],q[:,2];from build import ss
    e=np.sqrt((x/.066)**2+((y-.270)/np.where(y>.27,.092,.088))**2);e=e+.16*(noise(c.P,26,3)-.5);c.face=c.mhead*(1-ss(.86,1.16,e+(z<-.0)*1.0))*ss(-.008,.022,z);c.mane=np.clip(c.mlock+c.mhead-c.face,0,1)
def flowfix(c):
    masks(c);q=c.q;f=np.stack([q[:,0]*1.3,(q[:,1]-.262)*1.1,-(.115-q[:,2])*1.0-.02],1);f=nrm(f)
    c.flow=c.flow*(1-c.face[:,None])+f*c.face[:,None];k=np.nonzero((c.mhead>.05)&(c.face<.97))[0]
    if len(k)>50:
        from bake import ridge
        v,cf=ridge(c.a,c.P[k],c.Nb[k]);pr=nrm(np.stack([q[k,0]*2.2,(q[k,1]-.27)*1.0-.05,np.full(len(k),-.03)],1));s=np.sign((v*pr).sum(1));s[s==0]=1;v=v*s[:,None];h=(c.mhead[k]*(1-c.face[k]))[:,None];c.flow[k]=v*h+c.flow[k]*(1-h)
def furlen(c):
    from build import ss
    P=c.P;L=np.full(len(P),.013);L=L*(1-c.face)+.006*c.face;L=L*(1-c.mane)+.055*c.mane;L=np.where(c.tuft>.4,.045,L);L*=1-.6*ss(.16,.04,P[:,1]);q=c.q;L*=1-np.exp(-((np.abs(q[:,0])-.0385)**2+(q[:,1]-.2985)**2)/.011**2)*c.face;ns=(np.abs(q[:,0])<.032)&(q[:,1]>.236)&(q[:,1]<.266)&(q[:,2]>.083)&(c.face>.5);L[ns]=0;return L
def paint(c):
    from build import ss,mix,rgb
    P,N,q=c.P,c.N,c.q;n=len(P);x,y,z=np.abs(q[:,0]),q[:,1],q[:,2]
    full=lambda *k:np.repeat(rgb(*k)[None],n,0)
    # 身體：背深、腹淺
    ny=c.Nb[:,1];n1=noise(P,3.2,4);n2=noise(P,14,3)
    col=full(178,136,88);col=mix(col,full(142,102,62),ss(.15,.95,ny)*ss(.72,1.0,P[:,1])*.8);col=mix(col,full(214,190,152),ss(-.05,-.85,ny)*.9);inner=ss(.02,-.6,c.Nb[:,0]*np.sign(P[:,0]))*ss(.95,.6,P[:,1]);col=mix(col,full(208,182,142),inner*.7);col=mix(col,full(196,164,118),ss(.30,.05,P[:,1])*.5)
    # 鬃毛：臉邊金棕，往後往下變深
    dk=ss(.05,1.0,.55*(1-(P[:,1]-.45)/.95)+.75*ss(1.10,.55,P[:,2])+.5*(n1-.5));tone=np.zeros(n);R=np.random.RandomState(8);tl=[R.uniform(-1,1) if c.a.meta[i]['tag']=='lock' else 0 for i in c.U];tone=c.w@np.array(tl)
    m=mix(full(168,112,58),full(104,64,36),ss(0,.45,dk));m=mix(m,full(52,34,25),ss(.45,1,dk));m*=(1+.20*tone)[:,None];col=mix(col,m,ss(.25,.75,c.mane));col=mix(col,full(50,34,26),ss(.3,.7,c.tuft))
    # 臉
    f=full(184,138,88);f=mix(f,full(150,106,64),ss(.31,.37,y)*.7);f=mix(f,full(160,114,70),ss(.018,.004,x)*ss(.262,.30,y)*.5)
    f=mix(f,full(222,200,166),np.exp(-((x-.040)/.017)**2-((y-.283)/.010)**2)*.9);f=mix(f,full(218,196,162),ss(.252,.236,y)*ss(.030,.060,z)*.85);f=mix(f,full(214,194,164),ss(.216,.207,y)*.75);f=mix(f,full(206,176,134),ss(.045,.065,x)*.5)
    # 鬍鬚斑
    for r in range(4):
        for k in range(5):
            wx=.0165+.0056*k+.001*r;wy=.2405-.0050*r+.0011*k;f=mix(f,full(70,48,36),np.exp(-((x-wx)**2+(y-wy)**2)/(.00105**2))*ss(.05,.07,z)*.85)
    # 眼線、淚溝、嘴線、鼻
    de=np.sqrt(((x-.0385)/1.25)**2+(y-.2985)**2);f=mix(f,full(38,26,21),ss(.0103,.0088,de)*.9);ln=np.abs((x-.0282)+(y-.292)*-.35-.0016*np.sin((y-.27)*160));f=mix(f,full(92,62,42),ss(.0040,.0006,ln)*ss(.270,.284,y)*ss(.300,.294,y)*.62)
    my=.2236-.34*x;f=mix(f,full(44,30,27),ss(.0024,.0006,np.abs(y-my))*ss(.030,.045,z)*ss(.046,.040,x)*.92);f=mix(f,full(58,40,34),ss(.42,.15,c.ao)*ss(.225,.219,y)*ss(.20,.206,y)*ss(.02,.04,z)*.9);f=mix(f,full(60,42,36),ss(.0024,.0008,x)*ss(.222,.225,y)*ss(.247,.243,y)*.8)
    nz=ss(.0335,.0285,x*(1+.9*np.clip(.256-y,0,1)*18))*ss(.2355,.2395,y)*ss(.2655,.2615,y)*ss(.080,.086,z);nc=full(104,70,62);nc*=(1+.25*(noise(P,420,2)-.5))[:,None];nc=mix(nc,full(34,22,22),ss(.45,.15,c.ao)*.85);f=mix(f,nc,nz)
    col=mix(col,f,ss(.35,.8,c.face))
    # 毛的條紋：粗綹 + 細毛
    st=lic(P,c.C,c.N,330,.016,10)*.6+lic(P,c.C,c.N,95,.045,12)*.4;st=(st-st.mean())/st.std();amp=.085+.13*c.mane;amp*=1-nz;col=col*(1+np.clip(st,-2.6,2.6)*amp)[:,None]*(1+.10*(n1-.5)+.10*(n2-.5))[:,None]
    pads=ss(.012,.004,P[:,1]);col=mix(col,full(52,40,36),pads);claw=0
    c.col=np.clip(col,0,1);c.rough=np.clip(.80-.05*c.mane-.34*nz,0,1)
    A=.00055*(1-.75*c.face)+.0011*c.mane;A=A*(1-nz)
    def hg(p):return (lic(p,c.C,c.N,330,.016,8)*.55+lic(p,c.C,c.N,95,.045,10)*1.0)*A*3+nz*noise(p,520,2)*.0008
    c.hgt=hg
if __name__=='__main__':
    from pv import pv
    a=lion();pv(a,'l.jpg',h=.009,views=((90,4),(38,10),(0,4),(180,8),(270,25),(60,45)));pv(a,'l2.jpg',h=.006,views=((0,2),(40,6),(90,2)),at=(0,1.0,.9),d=3.4,lo=(-1,.4,.0),W=620,H=600)
