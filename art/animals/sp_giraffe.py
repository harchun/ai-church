import numpy as np,heads
from ung import *
H=2.75
CJ=dict(hips=(None,(0,.80,-.23)),spine=('hips',(0,.83,-.04)),chest=('spine',(0,.86,.13)),neck1=('chest',(0,.90,.225)),neck2=('neck1',(0,1.24,.365)),head=('neck2',(0,1.640,.500)),tail1=('hips',(0,.815,-.365)),tail2=('tail1',(0,.66,-.395)),tail3=('tail2',(0,.50,-.395)),
 scapL=('chest',(.030,.97,.175)),humL=('scapL',(.058,.705,.250)),radL=('humL',(.058,.625,.180)),mcL=('radL',(.055,.355,.185)),pawFL=('mcL',(.055,.090,.180)),
 femL=('hips',(.055,.745,-.235)),tibL=('femL',(.070,.560,-.150)),mtL=('tibL',(.062,.355,-.305)),pawHL=('mtL',(.062,.092,-.285)))
SC=np.array([0,3.262,1.092]);SS=np.array([3.10,3.40,3.55])
P0=lambda x,y,z:np.array([x,y,z])*SS+SC
EB=P0(.0300,.372,.090);HB=P0(.0185,.380,.103)
CJ['earL']=('head',tuple(EB/H))
OPT=dict(h=.0095,tri=15000,res=1024,half=1,detail=[(tuple(P0(0,.33,.14)),.18,.55,2.2)],look=(0,4.40,1.45),lookd=3.8,eyequad=.24,cost=5,sig=.022,aomin=.45,be=.0022,aor=.5,nb=.014)
def make():
    a=An('giraffe');h=H
    B=[(-.395,.800,.755,.700,.028),(-.335,.848,.750,.625,.060),(-.215,.888,.745,.555,.090),(-.06,.920,.745,.525,.108),(.08,.962,.760,.525,.106),(.18,1.000,.785,.545,.088),(.26,.990,.810,.590,.064),(.32,.95,.83,.66,.045)]
    trunk(a,H,B,k=.03,w=[(0,'hips'),(2.4,'hips'),(3.4,'spine'),(4.6,'chest'),(7,'chest')])
    a.loft([(0,.835*h,.185*h,.066*h,.135*h,.170*h),(0,.955*h,.255*h,.050*h,.092*h,.118*h),(0,1.110*h,.320*h,.0400*h,.064*h,.082*h),(0,1.280*h,.385*h,.0335*h,.050*h,.062*h),(0,1.450*h,.442*h,.0290*h,.042*h,.050*h),(0,1.560*h,.477*h,.0262*h,.035*h,.040*h),(0,1.612*h,.492*h,.0240*h,.029*h,.033*h)],k=.07*h,w=[(0,'chest'),(1,'neck1'),(3.2,'neck1'),(4.2,'neck2'),(5.4,'neck2'),(6,'head')],cd=-1,tag='neck',m=9)
    a.loft([(0,1.000*h,.165*h,.0045*h,.006*h),(0,1.035*h,.200*h,.0055*h,.013*h),(0,1.150*h,.268*h,.0055*h,.015*h),(0,1.305*h,.342*h,.0055*h,.0145*h),(0,1.468*h,.405*h,.0055*h,.014*h),(0,1.606*h,.456*h,.0050*h,.012*h),(0,1.668*h,.487*h,.0040*h,.006*h)],k=.006*h,w=[(0,'chest'),(1,'neck1'),(3.6,'neck1'),(4.6,'neck2'),(6,'head')],cd=-1,tag='mane',m=8)
    legF(a,H,.056,.250,.705,.625,.355,.090,.180,.185,.180,t=.72,sh=.66,xs=.064,hs=1.25,kb=1.15)
    legH(a,H,.066,-.235,.745,-.150,.560,-.305,.355,-.285,.092,t=.72,th=.70,zb=-.350,yb=.780,xt=.062,hs=1.25)
    a.loft([(0,.818*h,-.355*h,.012*h,.012*h),(0,.770*h,-.392*h,.0085*h,.0085*h),(0,.66*h,-.400*h,.0062*h,.0062*h),(0,.53*h,-.400*h,.0050*h,.0050*h)],k=.02*h,up=(0,0,-1),w=[(0,'hips'),(1,'tail1'),(2.2,'tail2'),(3,'tail3')],tag='tail',m=6)
    a.loft([(0,.54*h,-.400*h,.006*h,.006*h),(0,.485*h,-.402*h,.0135*h,.0125*h),(0,.42*h,-.402*h,.0115*h,.0110*h),(0,.365*h,-.400*h,.003*h,.003*h)],k=.01*h,up=(0,0,-1),w='tail3',tag='tuft',m=6)
    G,o,q=heads.horse('skull');import scipy.ndimage as nd;G=nd.gaussian_filter(G,2.2);a.scan(G,o,q,c=SC,sc=SS,k=.11,w='head',tag='head')
    a.ell(P0(0,.368,.115),(.052,.044,.080),(30,0,0),k=.09,w='head',tag='head',cd=(0,.3,-1))
    ear(a,EB,EB+np.array([.185,.040,-.045]),(.20,-.10,1),.040,.0120,[(0,'head'),(1.2,'earL'),(5,'earL')],k=.022,bend=(.0,.022,-.004))
    # 角（帶毛的小角）
    a.loft([(*(HB+np.array([0,-.03,.01])),.019,.022),(*(HB+np.array([.008,.045,-.012])),.0150,.0165),(*(HB+np.array([.016,.095,-.030])),.0165,.0180),(*(HB+np.array([.019,.118,-.038])),.0120,.0130)],k=.012,up=(0,.2,1),w='head',mir=True,tag='horn',m=5)
    a.J=joints(H,CJ)
    eyes(a,P0(.0362,.3478,.1385),(.94,.05,.33),.0290,.0060,iris=1.25,pupil=(.62,.30),col=((20,13,9),(62,40,24),(42,27,16)),sclera=(26,18,14),lid=(150,112,76))
    return a
def masks(c):
    c.q=(c.P-SC)/SS;c.hd=np.clip(tagw(c,'head','ear','horn'),0,1);c.earm=tagw(c,'ear');c.hoof=tagw(c,'hoof');c.leg=np.clip(tagw(c,'legF','legH','hoof'),0,1);c.mn=tagw(c,'mane');c.tuft=tagw(c,'tuft');c.horn=tagw(c,'horn')
def flowfix(c):
    masks(c);q=c.q;f=np.stack([np.sign(q[:,0])*np.abs(q[:,0])*1.1,(q[:,1]-.30)*.9,q[:,2]-.235],1);h=tagw(c,'head')[:,None];c.flow=c.flow*(1-h)+nrm(f)*h;m=np.clip((c.mn-.3)/.4,0,1)[:,None];c.flow=c.flow*(1-m)+np.array([0,.6,-.8])*m
def furlen(c):
    q=c.q;L=.010*(1-c.hd)+.007*c.hd;L=np.where(c.mn>.4,.040,L);L=np.where(c.tuft>.4,.045,L);L*=1-c.hoof;L[(q[:,2]>.205)&(q[:,1]<.318)&(c.hd>.5)]*=.3;L*=1-np.exp(-((q[:,1]-.348)**2+(q[:,2]-.1385)**2)/.0095**2)*(c.hd>.5);return L
def paint(c):
    from build import ss,mix,rgb
    P,N=c.P,c.N;n=len(P);full=lambda *k:np.repeat(rgb(*k)[None],n,0);y=P[:,1]/H;z=P[:,2]/H;q=c.q;x_,y_,z_=np.abs(q[:,0]),q[:,1],q[:,2];n1=noise(P,2.6,4);n2=noise(P,14,3);ny=c.Nb[:,1]
    # 斑塊：脖子與腿上的較小
    sz=1+.95*c.leg*ss(.60,.54,y+.03*(n1-.5));d=(np.stack([noise(P+3,7,3),noise(P+9,7,3),noise(P+21,7,3)],1)-.5)*.10
    pp=P+d;K=[];lv=[4.1,5.9,8.4]
    A=[worley(pp*np.array([1.05,1,1]),s) for s in lv];w0=(sz<1.3)*1.;w2=(sz>1.62)*1.;w1=np.clip(1-w0-w2,0,1);gap=[ss(.10,.17,a[1]-a[0]) for a in A];g=gap[0]*w0+gap[1]*w1+gap[2]*w2;hv=A[0][2]*w0+A[1][2]*w1+A[2][2]*w2;ce=np.clip(1-(A[0][0]*w0+A[1][0]*w1+A[2][0]*w2)*1.5,0,1)
    cream=mix(full(222,196,154),full(206,176,132),n1);pc=mix(full(150,92,52),full(112,66,38),np.clip(hv*.6+ce*.5,0,1));bl=ss(-.35,-.8,ny)*(1-c.leg);fade=ss(.30,.36,y)*(1-bl);col=mix(cream,pc,g*fade*.97);col=mix(col,full(226,206,172),bl*.7);col=mix(col,full(218,196,160),ss(.34,.28,y))
    f=mix(full(188,150,106),full(164,124,82),ss(.25,.75,n1));F1,F2,h2,_=worley(P+d*.3,22);f=mix(f,full(128,84,52),ss(.26,.18,F1)*ss(.17,.13,z_)*.55);f=mix(f,full(150,108,72),ss(.018,.004,x_)*ss(.33,.36,y_)*.5);f=mix(f,full(214,190,156),np.exp(-((y_-.342)**2+(z_-.1385)**2)/.013**2)*.5);f=mix(f,full(196,172,140),ss(.192,.208,z_)*.7);f=mix(f,full(212,190,158),ss(.290,.278,y_)*.7)
    f=mix(f,full(92,72,62),ss(.212,.220,z_)*ss(.018,.012,x_)*ss(.300,.290,y_)*.6);f=mix(f,full(46,34,30),ss(1.2,.7,np.sqrt(((y_-.3045)/.0065)**2+((z_-.2115)/.0060)**2))*ss(.008,.013,x_)*.85)
    de=np.sqrt((y_-.3478)**2+((z_-.1385)/1.25)**2);f=mix(f,full(32,22,18),ss(.0092,.0070,de)*.95);f=mix(f,full(70,52,42),ss(.0012,.0003,np.abs(y_-(.2805+.05*np.clip(.215-z_,0,1))))*ss(.17,.185,z_)*.7)
    hd=ss(.35,.75,c.hd);col=mix(col,f,hd*(1-ss(.4,.7,c.earm)));e=ss(.3,.65,c.earm);col=mix(col,mix(full(184,146,104),full(226,206,176),ss(.1,.5,N[:,2])),e);ho=ss(.35,.65,c.horn);col=mix(col,mix(full(176,136,94),full(42,31,27),ss(HB[1]+.066,HB[1]+.094,P[:,1])),ho)
    col=mix(col,full(110,66,42),ss(.3,.6,c.mn));col=mix(col,full(40,30,27),ss(.3,.6,c.tuft));col=mix(col,full(70,56,48),ss(.35,.75,c.hoof))
    st=lic(P,c.C,c.N,260,.020,10)*.6+lic(P,c.C,c.N,70,.050,10)*.4;st=(st-st.mean())/st.std();fu=1-c.hoof;col=col*(1+np.clip(st,-2.5,2.5)*.065*fu)[:,None]*(1+.10*(n2-.5))[:,None]
    c.col=np.clip(col,0,1);c.rough=np.clip(.82-.22*ss(.4,.8,c.hoof),0,1);hm=ss(.35,.75,c.hoof)
    c.hgt=lambda p:fu*(lic(p,c.C,c.N,260,.020,8)*.6+lic(p,c.C,c.N,70,.050,9))*.0016+hm*noise(p*np.array([1,6,1]),30,2)*.0020
if __name__=='__main__':
    from pv import pv
    a=make();pv(a,'l_g.jpg',h=.020,views=((90,4),(38,10),(0,4),(180,8),(60,45),(20,-20)))
