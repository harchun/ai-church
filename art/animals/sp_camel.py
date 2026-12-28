import numpy as np,heads
from ung import *
H=1.88
CJ=dict(hips=(None,(0,.86,-.33)),spine=('hips',(0,.87,-.06)),chest=('spine',(0,.86,.19)),neck1=('chest',(0,.80,.34)),neck2=('neck1',(0,.87,.56)),head=('neck2',(0,1.19,.665)),tail1=('hips',(0,.86,-.470)),tail2=('tail1',(0,.74,-.500)),tail3=('tail2',(0,.62,-.505)),
 scapL=('chest',(.05,.90,.24)),humL=('scapL',(.080,.690,.350)),radL=('humL',(.080,.590,.250)),mcL=('radL',(.076,.335,.256)),pawFL=('mcL',(.076,.085,.250)),
 femL=('hips',(.075,.82,-.32)),tibL=('femL',(.098,.590,-.215)),mtL=('tibL',(.088,.360,-.420)),pawHL=('mtL',(.088,.088,-.395)))
SC=np.array([0,1.185,1.030]);SS=np.array([2.75,2.95,2.95])
P0=lambda x,y,z:np.array([x,y,z])*SS+SC
EB=P0(.0235,.374,.088)
CJ['earL']=('head',tuple(EB/H))
OPT=dict(h=.0072,tri=15000,res=1024,half=1,detail=[(tuple(P0(0,.33,.15)),.14,.46,2.1)],look=(0,2.15,1.25),lookd=3.8,eyequad=.18,cost=5,sig=.018,aomin=.42,be=.0018,aor=.42,nb=.010)
def make():
    a=An('camel');h=H
    B=[(-.510,.860,.815,.745,.040),(-.440,.925,.810,.670,.085),(-.30,.975,.790,.605,.122),(-.08,.985,.765,.560,.148),(.12,.975,.755,.535,.150),(.27,.965,.755,.530,.124),(.38,.930,.765,.565,.090),(.46,.89,.775,.62,.065)]
    trunk(a,H,B,k=.04,w=[(0,'hips'),(2.4,'hips'),(3.4,'spine'),(4.6,'chest'),(7,'chest')])
    a.ell((0,1.055*h,-.035*h),(.068*h,.142*h,.150*h),(-6,0,0),k=.20*h,w='spine',tag='hump',cd=(0,-.8,-.35))
    a.ell((0,.555*h,.225*h),(.060*h,.040*h,.085*h),k=.08*h,w='chest',tag='body',cd=(0,-.2,-1))
    # 彎彎的長頸：先往下再往上
    a.loft([(0,.800*h,.27*h,.085*h,.135*h,.170*h),(0,.765*h,.40*h,.062*h,.098*h,.112*h),(0,.780*h,.51*h,.050*h,.078*h,.085*h),(0,.880*h,.595*h,.0445*h,.068*h,.072*h),(0,1.010*h,.638*h,.0410*h,.060*h,.062*h),(0,1.130*h,.660*h,.0385*h,.052*h,.052*h),(0,1.190*h,.668*h,.0360*h,.044*h,.044*h)],k=.12*h,w=[(0,'chest'),(1.4,'neck1'),(3,'neck2'),(5,'neck2'),(6,'head')],cd=-1,tag='neck',m=9)
    legF(a,H,.078,.350,.690,.590,.335,.085,.250,.256,.250,t=.86,sh=.86,xs=.086,hs=1.35,kb=1.28)
    legH(a,H,.094,-.32,.82,-.215,.590,-.420,.360,-.395,.088,t=.86,th=.92,zb=-.455,yb=.845,xt=.090,hs=1.35,kb=1.1)
    a.loft([(0,.880*h,-.455*h,.020*h,.018*h),(0,.820*h,-.497*h,.013*h,.012*h),(0,.72*h,-.510*h,.0105*h,.0100*h),(0,.62*h,-.508*h,.0120*h,.0110*h),(0,.555*h,-.504*h,.0110*h,.0100*h),(0,.505*h,-.500*h,.003*h,.003*h)],k=.03*h,up=(0,0,-1),w=[(0,'hips'),(1,'tail1'),(2.4,'tail2'),(4,'tail3')],tag='tail',m=6)
    G,o,q=heads.camel();a.scan(G,o,q,c=SC,sc=SS,k=.085,w='head',tag='head')
    a.ell(P0(0,.368,.098),(.058,.045,.075),(20,0,0),k=.08,w='head',tag='head',cd=(0,.3,-1))
    ear(a,EB,EB+np.array([.055,.085,-.040]),(.45,-.05,1),.0285,.0100,[(0,'head'),(1.2,'earL'),(5,'earL')],k=.020,bend=(.004,.0,-.004))
    # 眉骨與厚眼皮
    a.ell(P0(.0325,.3560,.1385),(.0165,.0115,.034),(18,0,0),k=.030,w='head',mir=True,tag='head',cd=(.5,.2,-1))
    a.J=joints(H,CJ)
    eyes(a,P0(.0362,.3478,.1385),(.92,.02,.40),.0235,.0036,iris=1.22,pupil=(.62,.28),col=((26,16,10),(92,58,32),(62,38,22)),sclera=(30,22,18),lid=(156,120,82))
    return a
def masks(c):
    c.q=(c.P-SC)/SS;c.hd=np.clip(tagw(c,'head','ear'),0,1);c.earm=tagw(c,'ear');c.hoof=tagw(c,'hoof');c.leg=np.clip(tagw(c,'legF','legH','hoof'),0,1);c.hp=tagw(c,'hump');c.tl=tagw(c,'tail');c.nk=tagw(c,'neck')
def flowfix(c):
    masks(c);q=c.q;f=np.stack([np.sign(q[:,0])*np.abs(q[:,0])*1.1,(q[:,1]-.30)*.9,q[:,2]-.235],1);h=tagw(c,'head')[:,None];c.flow=c.flow*(1-h)+nrm(f)*h
def furlen(c):
    from build import ss
    q=c.q;P=c.P;y=P[:,1]/H;L=.014*(1-c.hd)+.008*c.hd;L=L*(1-.5*c.leg);L+=.032*ss(.3,.7,c.hp)*ss(.98,1.10,y);L+=.030*c.nk*ss(-.1,-.7,c.Nb[:,1]*.5-c.Nb[:,2]*.0)*0;L+=.022*np.exp(-(P[:,0]/.05)**2)*c.nk*ss(.1,.6,c.Nb[:,1]-c.Nb[:,2])*ss(.9,1.0,y);L=np.where(c.tl>.4,.028*ss(.70,.60,y)+.012,L);cr=np.exp(-(q[:,0]/.018)**2-((q[:,1]-.383)/.014)**2)*(c.hd>.4);L+=.026*cr;L*=1-c.hoof;L[(q[:,2]>.205)&(q[:,1]<.318)&(c.hd>.5)]*=.3;L*=1-np.exp(-((q[:,1]-.348)**2+(q[:,2]-.1385)**2)/.0095**2)*(c.hd>.5);return L
def paint(c):
    from build import ss,mix,rgb
    P,N=c.P,c.N;n=len(P);full=lambda *k:np.repeat(rgb(*k)[None],n,0);y=P[:,1]/H;z=P[:,2]/H;q=c.q;x_,y_,z_=np.abs(q[:,0]),q[:,1],q[:,2];n1=noise(P,3,4);n2=noise(P,18,3);ny=c.Nb[:,1]
    col=mix(full(178,138,94),full(156,116,76),ss(.3,.8,n1)*.7+ss(.4,.95,ny)*.25);col=mix(col,full(206,172,128),ss(-.1,-.85,ny)*(1-c.leg)*.7);col=mix(col,full(112,78,50),ss(1.02,1.17,y)*ss(.25,.6,c.hp)*.75);cr=np.exp(-(P[:,0]/.045)**2)*c.nk*ss(.0,.6,ny-c.Nb[:,2]);col=mix(col,full(116,82,54),cr*.6)
    lg=mix(full(190,152,108),full(170,130,88),n1);kn=np.exp(-((y-.335)/.035)**2)*(c.P[:,2]>0)*ss(.2,.8,N[:,2]);col=mix(col,lg,c.leg*.8);col=mix(col,full(120,92,70),kn*c.leg*.7);pad=np.exp(-((y-.52)/.03)**2)*ss(-.6,-.95,ny)*(z>.1);col=mix(col,full(118,92,72),pad*.8)
    f=mix(full(184,144,100),full(162,122,82),ss(.25,.75,n1));f=mix(f,full(212,182,142),np.exp(-((y_-.341)**2+(z_-.1385)**2)/.013**2)*.5);f=mix(f,full(206,172,132),ss(.180,.200,z_)*.7);f=mix(f,full(210,180,140),ss(.288,.276,y_)*.7);f=mix(f,full(128,92,60),np.exp(-(q[:,0]/.018)**2-((y_-.380)/.014)**2)*.7)
    f=mix(f,full(60,44,38),ss(1.2,.75,np.sqrt(((y_-.3045-.35*(z_-.2085))/.0030)**2+((z_-.2085)/.0085)**2))*ss(.006,.011,x_)*.9);f=mix(f,full(92,68,56),ss(.0010,.0003,x_)*ss(.212,.218,z_)*ss(.300,.294,y_)*.8)
    de=np.sqrt((y_-.3478)**2+((z_-.1385)/1.25)**2);f=mix(f,full(38,27,22),ss(.0092,.0070,de)*.95);la=np.exp(-((y_-.3545+.25*(z_-.1385)**2*30)/.0014)**2)*ss(.0125,.008,np.abs(z_-.1385));f=mix(f,full(44,32,26),la*.7);f=mix(f,full(84,60,48),ss(.0013,.0003,np.abs(y_-(.2805+.05*np.clip(.215-z_,0,1))))*ss(.165,.182,z_)*.8)
    hd=ss(.35,.75,c.hd);col=mix(col,f,hd*(1-ss(.4,.7,c.earm)));e=ss(.3,.65,c.earm);col=mix(col,mix(full(168,128,88),full(214,186,150),ss(.1,.5,N[:,2])),e);col=mix(col,full(126,90,60),ss(.3,.6,c.tl)*ss(.72,.62,y)*.7);col=mix(col,full(122,98,78),ss(.35,.75,c.hoof))
    st=lic(P,c.C,c.N,300,.020,10)*.55+lic(P,c.C,c.N,80,.050,10)*.45;st=(st-st.mean())/st.std();fu=1-c.hoof;col=col*(1+np.clip(st,-2.5,2.5)*(.085+.05*ss(.3,.7,c.hp))*fu)[:,None]*(1+.12*(n2-.5))[:,None]
    c.col=np.clip(col,0,1);c.rough=np.clip(.86-.12*ss(.4,.8,c.hoof),0,1);hm=ss(.35,.75,c.hoof);A=1+.8*ss(.3,.7,c.hp)
    c.hgt=lambda p:fu*A*(lic(p,c.C,c.N,300,.020,8)*.55+lic(p,c.C,c.N,80,.050,9))*.0021+hm*noise(p*np.array([1,3,1]),50,2)*.0014
if __name__=='__main__':
    from pv import pv
    a=make();pv(a,'l_c.jpg',h=.015,views=((90,4),(38,10),(0,4),(180,8),(60,45),(20,-20)))
