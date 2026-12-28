import numpy as np,heads
from ung import *
H=1.36
CJ=dict(hips=(None,(0,.84,-.40)),spine=('hips',(0,.83,-.10)),chest=('spine',(0,.83,.20)),neck1=('chest',(0,.82,.42)),neck2=('neck1',(0,.90,.60)),head=('neck2',(0,.99,.765)),tail1=('hips',(0,.94,-.605)),tail2=('tail1',(0,.72,-.665)),tail3=('tail2',(0,.44,-.668)),
 scapL=('chest',(.075,.90,.30)),humL=('scapL',(.125,.60,.47)),radL=('humL',(.118,.495,.345)),mcL=('radL',(.112,.290,.350)),pawFL=('mcL',(.110,.090,.342)),
 femL=('hips',(.11,.80,-.40)),tibL=('femL',(.150,.515,-.255)),mtL=('tibL',(.128,.330,-.515)),pawHL=('mtL',(.124,.095,-.485)))
SC=np.array([0,.690,1.135]);SS=np.array([2.10,2.15,2.20])
P0=lambda x,y,z:np.array([x,y,z])*SS+SC
CJ['earL']=('head',tuple(P0(.078,.300,-.066)/H));CJ['hornL']=('head',tuple(P0(.060,.330,-.060)/H))
OPT=dict(h=.0062,tri=15000,res=1024,half=1,detail=[(tuple(P0(0,.28,.03)),.18,.52,2.0)],look=(0,1.18,1.05),lookd=3.6,eyequad=.18,cost=5,sig=.018,aomin=.42,be=.0014,aor=.32)
def make():
    a=An('ox');h=H
    B=[(-.655,.925,.84,.755,.062),(-.575,.990,.81,.640,.135),(-.40,1.000,.745,.500,.192),(-.12,.960,.70,.418,.228),(.12,.968,.69,.405,.220),(.29,1.020,.71,.420,.190),(.43,1.025,.735,.455,.150),(.56,.975,.765,.545,.105)]
    trunk(a,H,B,k=.05,w=[(0,'hips'),(2.4,'hips'),(3.4,'spine'),(4.6,'chest'),(7,'chest')])
    a.loft([(0,.795*h,.36*h,.150*h,.205*h,.29*h),(0,.835*h,.52*h,.115*h,.160*h,.245*h),(0,.890*h,.66*h,.098*h,.125*h,.190*h),(0,.955*h,.765*h,.084*h,.095*h,.130*h)],k=.14*h,w=[(0,'chest'),(1,'neck1'),(2.3,'neck2'),(3,'head')],cd=-1,tag='neck',m=10)
    # 垂肉
    a.loft([(0,.735*h,.735*h,.024*h,.060*h,.030*h),(0,.625*h,.695*h,.022*h,.100*h,.045*h),(0,.535*h,.615*h,.024*h,.130*h,.050*h),(0,.470*h,.510*h,.028*h,.120*h,.040*h),(0,.440*h,.400*h,.030*h,.080*h,.030*h)],k=.12*h,w=[(0,'neck2'),(1.3,'neck1'),(2.8,'chest'),(4,'chest')],cd=-1,tag='neck',m=8)
    legF(a,H,.118,.47,.60,.495,.290,.090,.345,.350,.342,t=1.14,sh=1.25,xs=.140,x2=.110,hs=1.12,kb=1.12)
    legH(a,H,.140,-.40,.80,-.255,.515,-.515,.330,-.485,.095,t=1.14,th=1.30,zb=-.59,yb=.865,xt=.135,hs=1.12)
    a.ell((.105*h,.925*h,-.40*h),(.060*h,.045*h,.085*h),(0,0,10),k=.14*h,w='hips',mir=True,tag='body',cd=(0,-.2,-1)) # 髖骨
    a.ell((.255*h,.80*h,-.30*h),(.055*h,.11*h,.085*h),(-15,0,0),k=.16*h,op=1,mir=True) # 腰窩
    a.loft([(0,.955*h,-.585*h,.036*h,.030*h),(0,.900*h,-.660*h,.024*h,.024*h),(0,.72*h,-.678*h,.0155*h,.0155*h),(0,.55*h,-.680*h,.0130*h,.0130*h),(0,.42*h,-.682*h,.0125*h,.0125*h)],k=.04*h,up=(0,0,-1),w=[(0,'hips'),(1,'tail1'),(2.4,'tail2'),(4,'tail3')],tag='tail',m=6)
    a.loft([(0,.44*h,-.682*h,.016*h,.016*h),(0,.37*h,-.684*h,.032*h,.030*h),(0,.28*h,-.684*h,.026*h,.024*h),(0,.215*h,-.682*h,.007*h,.007*h)],k=.02*h,up=(0,0,-1),w='tail3',tag='tuft',m=6)
    G,o,q=heads.bull('full');a.scan(G,o,q,c=SC,sc=SS,k=.10,w='head',tag='head')
    a.J=joints(H,CJ)
    eyes(a,P0(.060,.2912,-.003),(.90,.06,.42),.0225,.0040,iris=1.25,pupil=(.62,.28),col=((26,16,10),(86,54,30),(58,36,20)),sclera=(36,26,20),lid=(96,62,42))
    return a
def base(a):return a.coarse((),0,1.2)
def masks(c):
    q=(c.P-SC)/SS;c.q=q;ax=np.abs(q[:,0]);hh=tagw(c,'head');from build import ss
    # 角：從頭側伸出、往上；耳在角下面
    c.horn=hh*ss(.062,.078,ax)*np.where(q[:,1]>.317,1,0)*ss(-.10,-.07,q[:,2]+.03);c.earm=hh*ss(.076,.088,ax)*(q[:,1]<.319)*ss(.262,.272,q[:,1])*(q[:,2]<-.02);c.hd=np.clip(hh,0,1);c.hoof=tagw(c,'hoof');c.leg=np.clip(tagw(c,'legF','legH','hoof'),0,1);c.tuft=tagw(c,'tuft')
def flowfix(c):
    masks(c);q=c.q;f=np.stack([np.sign(q[:,0])*np.abs(q[:,0])*1.2,(q[:,1]-.22)*.9,q[:,2]-.115],1);h=(c.hd*(1-c.horn))[:,None];e=np.stack([np.sign(q[:,0]),np.zeros(len(q)),np.zeros(len(q))],1);f=nrm(f)*(1-c.earm[:,None])+e*c.earm[:,None];ho=np.stack([np.sign(q[:,0])*np.where(q[:,1]<.35,1,-.25),np.where(q[:,1]<.345,.2,1.),np.full(len(q),.25)],1);c.flow=c.flow*(1-c.hd[:,None])+f*h+nrm(ho)*c.horn[:,None]
def furlen(c):
    q=c.q;L=.009*(1-c.hd)+.006*c.hd;L=L*(1-.4*c.leg);L=np.where(c.tuft>.4,.030,L);L*=(1-c.hoof)*(1-np.clip(c.horn*2,0,1));L[(q[:,2]>.080)&(q[:,1]<.250)&(c.hd>.5)]=0;cr=np.exp(-(q[:,0]/.035)**2-((q[:,1]-.355)/.03)**2)*(c.hd>.4)*(1-c.horn);L+=.016*cr;L*=1-np.exp(-((q[:,1]-.291)**2+(q[:,2]+.003)**2)/.014**2)*(c.hd>.5);return L
def paint(c):
    from build import ss,mix,rgb
    P,N=c.P,c.N;n=len(P);full=lambda *k:np.repeat(rgb(*k)[None],n,0);y=P[:,1]/H;z=P[:,2]/H;q=c.q;x_,y_,z_=np.abs(q[:,0]),q[:,1],q[:,2];n1=noise(P,3.2,4);n2=noise(P,22,3);ny=c.Nb[:,1]
    col=mix(full(138,84,54),full(112,64,42),ss(.35,.8,n1)*.6+ss(.4,.95,ny)*.25);col=mix(col,full(82,48,34),ss(.30,.62,z)*ss(.45,.85,n1+.25)*.75);col=mix(col,full(176,130,94),ss(-.2,-.85,ny)*(1-c.leg)*.8);lg=mix(full(120,74,50),full(70,46,36),ss(.34,.18,y));col=mix(col,lg,c.leg*.7)
    f=mix(full(112,66,44),full(76,46,34),ss(.25,.8,n1)*.8);f=mix(f,full(150,104,74),ss(.250,.226,y_)*ss(.045,.075,z_)*.0);f=mix(f,full(140,96,66),np.exp(-((y_-.291)**2+(z_+.003)**2)/.021**2)*.55)
    ring=ss(.055,.070,z_)*ss(.262,.248,y_);f=mix(f,full(196,164,132),ring*.75);nz=ss(.078,.088,z_)*ss(.2440,.2370,y_)*ss(.1985,.2045,y_)*ss(.047,.041,x_);f=mix(f,full(66,48,46),nz*.96);f=mix(f,full(20,14,14),ss(1.2,.7,np.sqrt(((x_-.024)/.012)**2+((y_-.2285)/.0085)**2))*ss(.085,.097,z_)*.9)
    f=mix(f,full(180,150,120),ss(.198,.188,y_)*ss(.03,.06,z_)*.6);f=mix(f,full(40,28,26),ss(.0017,.0005,np.abs(y_-(.1990-.02*np.clip(.05-z_,0,1))))*ss(.015,.035,z_)*.8)
    de=np.sqrt((y_-.2912)**2+((z_+.003)/1.3)**2);f=mix(f,full(34,24,20),ss(.0135,.0100,de)*.92)
    cr=np.exp(-(q[:,0]/.040)**2-((y_-.350)/.035)**2);f=mix(f,full(92,54,36),cr*.6)
    hd=ss(.35,.75,c.hd);col=mix(col,f,hd);e=ss(.3,.7,c.earm);inr=ss(.1,.6,N[:,2]);col=mix(col,mix(full(104,62,42),full(190,150,122),inr),e)
    ho=ss(.35,.7,c.horn);t=ss(.35,.42,y_);rg=.5+.5*np.sin((x_*1.0+y_*.4)*900);hc=mix(full(196,176,140),full(58,46,40),t);hc=mix(full(120,100,80),hc,ss(.075,.105,x_));hc*=(1-.10*rg*(1-t))[:,None]*(.9+.2*noise(P,60,3))[:,None];col=mix(col,hc,ho)
    col=mix(col,full(44,36,33),ss(.35,.75,c.hoof));col=mix(col,full(54,36,28),ss(.3,.7,c.tuft))
    st=lic(P,c.C,c.N,330,.014,10)*.65+lic(P,c.C,c.N,95,.036,10)*.35;st=(st-st.mean())/st.std();fu=(1-c.hoof)*(1-nz*hd)*(1-ho);col=col*(1+np.clip(st,-2.5,2.5)*.075*fu)[:,None]*(1+.10*(n2-.5))[:,None]
    nzh=nz*hd;c.col=np.clip(col,0,1);c.rough=np.clip(.80-.48*nzh-.25*ss(.4,.8,c.hoof)-.30*ho,0,1);hm=ss(.35,.75,c.hoof)
    c.hgt=lambda p:fu*(lic(p,c.C,c.N,330,.014,8)*.6+lic(p,c.C,c.N,95,.036,8))*.0012+nzh*np.maximum(noise(p,330,2),.4)*.0016+hm*noise(p*np.array([1,6,1]),60,2)*.0014+ho*noise(p*np.array([2.4,1,1]),90,3)*.0018
if __name__=='__main__':
    from pv import pv
    a=make();pv(a,'l.jpg',h=.012,views=((90,4),(38,10),(0,4),(180,8),(60,45),(20,-20)));pv(a,'l2.jpg',h=.006,views=((0,2),(40,6),(90,2)),at=(0,1.18,1.05),d=3.3,lo=(-1,.40,.45),W=620,H=600)

def weights(c,W,names):
    """角與耳朵各自的骨頭"""
    from build import ss
    W=W.copy();h=names.index('head')
    for nm,m in (('hornL',ss(.25,.6,c.horn)),('earL',ss(.2,.7,c.earm)*(1-ss(.25,.6,c.horn)))):
        k=(c.P[:,0]>0)*m;i=names.index(nm);W[:,i]+=W[:,h]*k;W[:,h]*=1-k
        j=names.index(nm[:-1]+'R');k=(c.P[:,0]<0)*m;W[:,j]+=W[:,h]*k;W[:,h]*=1-k
    return W
