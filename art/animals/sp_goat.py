import numpy as np,heads
from ung import *
H=.70
CJ=dict(hips=(None,(0,.86,-.38)),spine=('hips',(0,.85,-.08)),chest=('spine',(0,.85,.22)),neck1=('chest',(0,.86,.40)),neck2=('neck1',(0,1.03,.545)),head=('neck2',(0,1.23,.665)),tail1=('hips',(0,.94,-.575)),tail2=('tail1',(0,.99,-.625)),tail3=('tail2',(0,1.04,-.655)),
 scapL=('chest',(.06,.90,.30)),humL=('scapL',(.100,.62,.445)),radL=('humL',(.100,.515,.325)),mcL=('radL',(.100,.300,.330)),pawFL=('mcL',(.100,.092,.322)),
 femL=('hips',(.09,.81,-.38)),tibL=('femL',(.120,.545,-.250)),mtL=('tibL',(.112,.330,-.500)),pawHL=('mtL',(.112,.098,-.465)))
SC=np.array([0,.512,.553]);SS=np.array([.80,1.00,1.10])
P0=lambda x,y,z:np.array([x,y,z])*SS+SC
EB=P0(.066,.336,-.046);HB=P0(.030,.366,-.040)
CJ['earL']=('head',tuple(EB/H));CJ['hornL']=('head',tuple(HB/H))
OPT=dict(h=.0034,tri=13000,res=1024,half=1,detail=[(tuple(P0(0,.28,.03)),.07,.22,2.0)],look=(0,.80,.48),lookd=1.7,eyequad=.10,cost=5,sig=.011,aomin=.42,be=.0010)
def make():
    a=An('goat');h=H
    B=[(-.60,.925,.86,.775,.055),(-.52,.985,.83,.665,.115),(-.34,.985,.77,.530,.165),(-.08,.945,.74,.455,.195),(.14,.955,.735,.450,.190),(.31,.990,.75,.475,.158),(.44,.985,.775,.520,.120),(.54,.95,.80,.60,.085)]
    trunk(a,H,B,k=.05,w=[(0,'hips'),(2.4,'hips'),(3.4,'spine'),(4.6,'chest'),(7,'chest')])
    a.loft([(0,.80*h,.33*h,.115*h,.165*h,.235*h),(0,.915*h,.465*h,.090*h,.115*h,.175*h),(0,1.045*h,.565*h,.074*h,.086*h,.125*h),(0,1.155*h,.635*h,.066*h,.070*h,.090*h),(0,1.225*h,.675*h,.058*h,.058*h,.070*h)],k=.12*h,w=[(0,'chest'),(1,'neck1'),(2.4,'neck2'),(4,'head')],cd=-1,tag='neck',m=9)
    legF(a,H,.100,.445,.62,.515,.300,.092,.325,.330,.322,t=.98,sh=1.02,xs=.112,hs=1.05)
    legH(a,H,.120,-.38,.81,-.250,.545,-.500,.330,-.465,.098,t=.98,th=1.10,zb=-.555,yb=.865,xt=.118,hs=1.05)
    a.loft([(0,.945*h,-.555*h,.034*h,.022*h),(0,.990*h,-.615*h,.038*h,.018*h),(0,1.045*h,-.655*h,.032*h,.015*h),(0,1.10*h,-.675*h,.010*h,.008*h)],k=.04*h,up=(0,1,.4),w=[(0,'hips'),(1,'tail1'),(2,'tail2'),(3,'tail3')],tag='tail',m=5)
    G,o,q=heads.bull('skull');a.scan(G,o,q,c=SC,sc=SS,k=.045,w='head',tag='head')
    a.ell(P0(0,.352,-.030),(.040,.034,.044),k=.06,w='head',tag='head',cd=(0,.3,-1))
    # 鬍子
    a.loft([(*P0(0,.196,.070),.017,.016),(*P0(0,.165,.066),.018,.015),(*P0(0,.115,.056),.013,.011),(*P0(0,.070,.046),.003,.003)],k=.022,up=(0,0,1),w='head',tag='beard',m=5)
    ear(a,EB,EB+np.array([.080,-.078,.022]),(-.05,-.10,1),.0230,.0074,[(0,'head'),(1.2,'earL'),(5,'earL')],k=.012,bend=(.022,.018,.004))
    # 角：往後彎
    a.loft([(*(HB+np.array([0,-.012,.006])),.0155,.0205),(*(HB+np.array([.004,.030,-.006])),.0140,.0190),(*(HB+np.array([.014,.082,-.036])),.0118,.0160),(*(HB+np.array([.030,.118,-.088])),.0092,.0125),(*(HB+np.array([.048,.128,-.142])),.0064,.0085),(*(HB+np.array([.064,.114,-.186])),.0022,.0026)],k=.006,up=(0,.3,1),w=[(0,'head'),(.6,'hornL'),(5,'hornL')],mir=True,tag='horn',m=6)
    a.J=joints(H,CJ)
    eyes(a,P0(.060,.2918,-.003),(.90,.08,.42),.0120,.0024,iris=1.10,pupil=(.62,.18),col=((70,48,22),(204,160,84),(160,118,58)),sclera=(46,34,28),lid=(58,44,36))
    return a
def masks(c):
    c.q=(c.P-SC)/SS;c.hd=np.clip(tagw(c,'head','ear','beard','horn'),0,1);c.earm=tagw(c,'ear');c.hoof=tagw(c,'hoof');c.leg=np.clip(tagw(c,'legF','legH','hoof'),0,1);c.horn=tagw(c,'horn');c.beard=tagw(c,'beard');c.tl=tagw(c,'tail')
def flowfix(c):
    masks(c);q=c.q;f=np.stack([np.sign(q[:,0])*np.abs(q[:,0])*1.2,(q[:,1]-.22)*.9,q[:,2]-.115],1);h=tagw(c,'head')[:,None];c.flow=c.flow*(1-h)+nrm(f)*h;c.flow[:,1]-=.55*(1-c.hd)*(c.Nb[:,1]<.75)
def furlen(c):
    from build import ss
    y=c.P[:,1]/H;q=c.q;b=(1-c.hd)*(1-c.leg);L=.012+.020*b*ss(.95,.62,y);L=L*(1-c.hd)+.0055*c.hd;L=L*(1-.5*c.leg);L=np.where(c.beard>.4,.020,L);L=np.where(c.tl>.4,.020,L);L*=(1-c.hoof)*(1-np.clip(c.horn*2,0,1));L[(q[:,2]>.085)&(q[:,1]<.240)&(c.hd>.5)&(c.beard<.2)]*=.2;L*=1-np.exp(-((q[:,1]-.2918)**2+(q[:,2]+.003)**2)/.014**2)*(c.hd>.5);return L
def paint(c):
    from build import ss,mix,rgb
    P,N=c.P,c.N;n=len(P);full=lambda *k:np.repeat(rgb(*k)[None],n,0);y=P[:,1]/H;z=P[:,2]/H;q=c.q;x_,y_,z_=np.abs(q[:,0]),q[:,1],q[:,2];n1=noise(P,6,4);n2=noise(P,34,3);ny=c.Nb[:,1]
    # 深棕黑長毛，肩頭一圈米白
    col=mix(full(64,48,40),full(42,32,29),ss(.3,.75,n1));wb=ss(.30,.36,z+.07*(n1-.5)*2)*0;pt=ss(.56,.62,noise(P+11,3.4,3))*ss(.42,.52,y);col=mix(col,full(214,198,172),pt*(1-c.leg)*.95);col=mix(col,full(104,78,60),ss(-.2,-.9,ny)*.6)
    lg=mix(full(150,112,78),full(56,42,36),ss(.24,.34,y+.05*(n2-.5))*.55+ss(.10,.05,y)*.4);col=mix(col,lg,c.leg*ss(.52,.42,y))
    f=mix(full(62,46,38),full(44,33,30),n1);sx=np.abs(x_-(.034+.10*(y_-.24)));f=mix(f,full(196,160,118),ss(.0085,.0035,sx)*ss(.225,.25,y_)*ss(.34,.31,y_)*ss(-.02,.01,z_)*.9);f=mix(f,full(190,156,118),ss(.252,.236,y_)*ss(.050,.075,z_)*.8);f=mix(f,full(176,146,112),ss(.205,.190,y_)*ss(.02,.06,z_)*.6)
    nz=ss(.085,.096,z_)*ss(.243,.237,y_)*ss(.2075,.213,y_)*ss(.034,.028,x_);f=mix(f,full(62,46,44),nz*.8);f=mix(f,full(28,20,20),ss(1.2,.7,np.sqrt(((x_-.023)/.012)**2+((y_-.2275)/.0075)**2))*ss(.085,.097,z_)*.9);f=mix(f,full(34,25,24),ss(.0018,.0005,np.abs(y_-.1988))*ss(.02,.045,z_)*.8)
    de=np.sqrt((y_-.2918)**2+((z_+.003)/1.25)**2);f=mix(f,full(26,19,18),ss(.0145,.0105,de)*.9)
    hd=ss(.35,.75,c.hd);col=mix(col,f,hd);e=ss(.3,.65,c.earm);col=mix(col,mix(full(58,43,36),full(138,104,88),ss(.15,.6,N[:,2])*.75),e);col=mix(col,full(56,42,36),ss(.3,.6,c.beard))
    ho=ss(.35,.65,c.horn);s_=c.T[:,[i for i,m in enumerate(c.a.meta) if m['tag']=='horn'][0]] if P[:,0].mean()>=0 else 0*y;rg=.5+.5*np.sin(np.abs(s_)*34+noise(P,60,2)*3);col=mix(col,mix(full(122,102,82),full(62,52,46),ss(1.5,5,s_))*(.78+.32*rg)[:,None],ho)
    col=mix(col,full(40,33,31),ss(.35,.75,c.hoof))
    st=lic(P,c.C,c.N,400,.018,11)*.6+lic(P,c.C,c.N,105,.050,12)*.4;st=(st-st.mean())/st.std();fu=(1-c.hoof)*(1-nz*hd)*(1-ho);col=col*(1+np.clip(st,-2.5,2.5)*.115*fu)[:,None]*(1+.12*(n2-.5))[:,None]
    nzh=nz*hd;c.col=np.clip(col,0,1);c.rough=np.clip(.74-.36*nzh-.20*ss(.4,.8,c.hoof)-.18*ho,0,1);hm=ss(.35,.75,c.hoof);A=1+1.3*(1-c.hd)*(1-c.leg)
    c.hgt=lambda p:fu*A*(lic(p,c.C,c.N,400,.018,9)*.6+lic(p,c.C,c.N,105,.050,10))*.0012+hm*noise(p*np.array([1,6,1]),70,2)*.0010+ho*(.5+.5*np.sin(np.abs(s_)*34))*0
if __name__=='__main__':
    from pv import pv
    a=make();pv(a,'l.jpg',h=.0065,views=((90,4),(38,10),(0,4),(180,8),(60,45),(20,-20)));pv(a,'l2.jpg',h=.0030,views=((0,2),(40,6),(90,2)),at=(0,.80,.52),d=1.6,lo=(-1,.50,.20),W=620,H=600)
