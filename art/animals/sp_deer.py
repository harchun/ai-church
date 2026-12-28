import numpy as np,heads
from ung import *
H=.98
CJ=dict(hips=(None,(0,.86,-.32)),spine=('hips',(0,.86,-.06)),chest=('spine',(0,.86,.20)),neck1=('chest',(0,.86,.33)),neck2=('neck1',(0,1.07,.475)),head=('neck2',(0,1.32,.585)),tail1=('hips',(0,.92,-.545)),tail2=('tail1',(0,.86,-.585)),tail3=('tail2',(0,.80,-.605)),
 scapL=('chest',(.05,.90,.25)),humL=('scapL',(.080,.66,.395)),radL=('humL',(.085,.555,.280)),mcL=('radL',(.085,.325,.285)),pawFL=('mcL',(.085,.095,.275)),
 femL=('hips',(.075,.82,-.32)),tibL=('femL',(.100,.585,-.200)),mtL=('tibL',(.096,.36,-.455)),pawHL=('mtL',(.096,.100,-.415)))
SC=np.array([0,.698,.440]);SS=np.array([1.66,1.78,1.92])
P0=lambda x,y,z:np.array([x,y,z])*SS+SC
EB=P0(.0235,.381,.097)
CJ['earL']=('head',tuple(EB/H))
OPT=dict(h=.0040,tri=14000,res=1024,half=1,detail=[(tuple(P0(0,.33,.15)),.10,.30,2.1)],look=(0,1.18,.55),lookd=2.0,eyequad=.12,cost=5,sig=.012,aomin=.45,be=.0010,ws=2)
def make():
    a=An('deer');h=H
    B=[(-.565,.925,.855,.775,.050),(-.47,.985,.835,.675,.112),(-.31,.995,.80,.605,.146),(-.08,.965,.780,.565,.168),(.12,.968,.765,.540,.168),(.28,.997,.77,.540,.142),(.40,.985,.79,.585,.108),(.50,.95,.805,.665,.080)]
    trunk(a,H,B,k=.05,w=[(0,'hips'),(2.4,'hips'),(3.4,'spine'),(4.6,'chest'),(7,'chest')])
    a.loft([(0,.80*h,.28*h,.100*h,.150*h,.200*h),(0,.925*h,.405*h,.076*h,.100*h,.142*h),(0,1.075*h,.490*h,.059*h,.072*h,.095*h),(0,1.20*h,.548*h,.051*h,.060*h,.074*h),(0,1.31*h,.585*h,.046*h,.050*h,.058*h)],k=.10*h,w=[(0,'chest'),(1,'neck1'),(2.4,'neck2'),(4,'head')],cd=-1,tag='neck',m=9)
    legF(a,H,.085,.40,.66,.555,.325,.095,.280,.285,.275,t=.74,sh=.88,xs=.092,hs=1.05)
    legH(a,H,.100,-.32,.82,-.200,.585,-.455,.360,-.415,.100,t=.74,th=.98,zb=-.50,yb=.875,xt=.098,hs=1.05)
    # 尾
    a.loft([(0,.945*h,-.525*h,.030*h,.022*h),(0,.90*h,-.575*h,.034*h,.018*h),(0,.835*h,-.605*h,.028*h,.014*h),(0,.785*h,-.615*h,.010*h,.008*h)],k=.04*h,up=(0,0,-1),w=[(0,'hips'),(1,'tail1'),(2,'tail2'),(3,'tail3')],tag='tail',m=5)
    G,o,q=heads.deer();a.scan(G,o,q,c=SC,sc=SS,k=.075,w='head',tag='head')
    a.ell(P0(0,.372,.100),(.046,.034,.050),k=.05,w='head',tag='head',cd=(0,.2,-1))
    ear(a,EB,EB+np.array([.112,.118,-.030]),(.42,-.10,1),.0335,.0062,[(0,'head'),(1.2,'earL'),(5,'earL')],k=.016,bend=(.004,.020,-.004))
    a.J=joints(H,CJ)
    eyes(a,P0(.0362,.3478,.1385),(.93,.12,.34),.0160,.0030,iris=1.25,pupil=(.62,.30),col=((20,13,9),(64,40,24),(44,27,16)),sclera=(26,18,14),lid=(120,84,56))
    return a
def masks(c):
    c.hd=np.clip(tagw(c,'head','ear'),0,1);c.earm=tagw(c,'ear');c.hoof=tagw(c,'hoof');c.leg=np.clip(tagw(c,'legF','legH','hoof'),0,1);c.tl=tagw(c,'tail');c.q=(c.P-SC)/SS
def flowfix(c):
    masks(c);q=c.q;f=np.stack([np.sign(q[:,0])*np.abs(q[:,0])*1.1,(q[:,1]-.30)*.9,q[:,2]-.222],1);h=tagw(c,'head')[:,None];c.flow=c.flow*(1-h)+nrm(f)*h
def furlen(c):
    from build import ss
    q=c.q;L=.011*(1-c.hd)+.006*c.hd;L=L*(1-.45*c.leg);L=np.where(c.tl>.4,.022,L);L*=1-c.hoof;L[(q[:,2]>.190)&(q[:,1]<.326)&(c.hd>.5)]*=.2;L*=1-np.exp(-((q[:,1]-.348)**2+(q[:,2]-.1385)**2)/.0095**2)*(c.hd>.5);return L
def paint(c):
    from build import ss,mix,rgb
    P,N=c.P,c.N;n=len(P);full=lambda *k:np.repeat(rgb(*k)[None],n,0);y=P[:,1]/H;z=P[:,2]/H;q=c.q;x_,y_,z_=np.abs(q[:,0]),q[:,1],q[:,2];n1=noise(P,5,4);n2=noise(P,34,3);ny=c.Nb[:,1]
    col=mix(full(158,110,72),full(122,82,54),ss(.35,.95,ny)*.7+ss(.4,.8,n1)*.25);col=mix(col,full(188,150,110),ss(.80,.62,y)*ss(.4,-.3,ny)*.7)
    # 白斑：一排排
    d=(np.stack([noise(P+3,16,2),noise(P+9,16,2),noise(P+21,16,2)],1)-.5)*.020;F1,F2,hv,_=worley(P+d,15.5);u=ss(.31,.20,F1)*(hv>.10);reg=ss(.70,.78,y)*ss(.42,.30,z)*ss(-.56,-.48,z)*(1-ss(.6,.9,ny)*.4);col=mix(col,full(232,214,186),u*reg*.92)
    ds=ss(.018,.007,np.abs(P[:,0]))*ss(.5,.9,ny)*ss(.40,.25,z);col=mix(col,full(58,36,26),ds*.75)
    col=mix(col,full(226,210,186),ss(-.35,-.85,ny)*(1-c.leg)*(1-c.hd)*.92);inner=ss(-.05,-.6,c.Nb[:,0]*np.sign(P[:,0]))*ss(.75,.5,y);col=mix(col,full(216,194,162),inner*.75)
    lg=mix(full(176,130,88),full(150,104,66),ss(.3,.7,n1));col=mix(col,lg,c.leg*.75);col=mix(col,full(214,196,168),c.leg*inner*.6)
    # 臀
    rp=ss(-.50,-.56,z)*ss(.70,.76,y)*ss(1.0,.92,y)*ss(.4,.0,ny);col=mix(col,full(236,224,204),rp*.95);eg=np.exp(-((z+.505)/.016)**2)*ss(.72,.78,y)*ss(.98,.90,y);col=mix(col,full(52,32,24),eg*.55)
    tl=ss(.35,.7,c.tl);col=mix(col,mix(full(66,40,28),full(238,228,210),ss(.25,-.25,c.Nb[:,2]*-1.0+0*z)),tl)
    # 臉
    f=mix(full(150,104,68),full(120,82,54),ss(.25,.75,n1));f=mix(f,full(98,66,46),ss(.016,.004,x_)*ss(.33,.36,y_)*.55);f=mix(f,full(206,180,146),np.exp(-((y_-.347)**2+(z_-.1385)**2)/.0150**2)*.75);f=mix(f,full(206,182,150),ss(.298,.283,y_)*.8);f=mix(f,full(196,168,134),ss(.318,.306,y_)*ss(.165,.188,z_)*.6)
    nz=ss(.1885,.1965,z_)*ss(.3275,.3215,y_)*ss(.2935,.3005,y_)*ss(.0205,.0165,x_);f=mix(f,full(34,26,25),nz*.97);f=mix(f,full(228,212,188),ss(.176,.186,z_)*ss(.2990,.2945,y_)*ss(.284,.290,y_)*.75)
    de=np.sqrt((y_-.3478)**2+((z_-.1385)/1.25)**2);f=mix(f,full(30,20,17),ss(.0088,.0066,de)*.95);f=mix(f,full(44,30,24),np.exp(-((z_-.1385-(.348-y_)*1.9)/.0025)**2)*ss(.348,.342,y_)*ss(.326,.336,y_)*.7)
    f=mix(f,full(46,32,27),ss(.0011,.0003,np.abs(y_-(.2872-.04*np.clip(.195-z_,0,1))))*ss(.150,.165,z_)*.75)
    hd=ss(.35,.75,c.hd);col=mix(col,f,hd*(1-ss(.4,.7,c.earm)));e=ss(.3,.65,c.earm);inr=ss(.1,.5,c.N[:,2]+.3*c.N[:,0]*np.sign(P[:,0]));col=mix(col,mix(full(134,94,62),full(198,172,146),inr*(1-.45*np.exp(-(noise(P,60,2)-.5)**2/.02))),e)
    col=mix(col,full(34,28,26),ss(.35,.75,c.hoof))
    st=lic(P,c.C,c.N,420,.012,10)*.65+lic(P,c.C,c.N,120,.030,10)*.35;st=(st-st.mean())/st.std();col=col*(1+np.clip(st,-2.5,2.5)*.085*(1-c.hoof)*(1-nz*hd))[:,None]*(1+.10*(n2-.5))[:,None]
    c.col=np.clip(col,0,1);nzh=nz*hd;c.rough=np.clip(.80-.42*nzh-.25*ss(.4,.8,c.hoof),0,1);hm=ss(.35,.75,c.hoof)
    c.hgt=lambda p:(1-hm)*(1-nzh)*(lic(p,c.C,c.N,420,.012,8)*.6+lic(p,c.C,c.N,120,.030,8))*.0011+nzh*noise(p,700,2)*.0007+hm*noise(p*np.array([1,6,1]),70,2)*.0010
if __name__=='__main__':
    from pv import pv
    a=make();pv(a,'l.jpg',h=.0085,views=((90,4),(38,10),(0,4),(180,8),(60,45),(20,-20)));pv(a,'l2.jpg',h=.0035,views=((0,2),(40,6),(90,2)),at=(0,1.17,.58),d=1.7,lo=(-1,.80,.20),W=620,H=600)
