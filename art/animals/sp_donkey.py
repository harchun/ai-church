import numpy as np,heads
from ung import *
H=1.12
CJ=dict(hips=(None,(0,.86,-.36)),spine=('hips',(0,.85,-.08)),chest=('spine',(0,.85,.22)),neck1=('chest',(0,.86,.38)),neck2=('neck1',(0,1.04,.54)),head=('neck2',(0,1.24,.675)),tail1=('hips',(0,.93,-.545)),tail2=('tail1',(0,.72,-.605)),tail3=('tail2',(0,.47,-.612)),
 scapL=('chest',(.06,.92,.28)),humL=('scapL',(.095,.635,.430)),radL=('humL',(.095,.535,.310)),mcL=('radL',(.092,.310,.318)),pawFL=('mcL',(.092,.105,.310)),
 femL=('hips',(.09,.81,-.36)),tibL=('femL',(.118,.555,-.235)),mtL=('tibL',(.105,.350,-.485)),pawHL=('mtL',(.105,.110,-.455)))
SC=np.array([0,.295,.520]);SS=np.array([2.80,2.95,3.02])
P0=lambda x,y,z:np.array([x,y,z])*SS+SC
EB=P0(.0205,.381,.096)
CJ['earL']=('head',tuple(EB/H))
OPT=dict(h=.0050,tri=14000,res=1024,half=1,detail=[(tuple(P0(0,.33,.155)),.12,.40,2.0)],look=(0,1.22,.75),lookd=3.0,eyequad=.16,cost=5,sig=.015,aomin=.42,be=.0012,aor=.28)
def make():
    a=An('donkey');h=H
    B=[(-.575,.925,.86,.785,.055),(-.495,.985,.835,.680,.115),(-.33,.998,.78,.545,.165),(-.08,.955,.745,.470,.192),(.14,.960,.74,.468,.186),(.30,1.000,.76,.490,.155),(.43,.99,.785,.535,.115),(.53,.95,.81,.62,.082)]
    trunk(a,H,B,k=.05,w=[(0,'hips'),(2.4,'hips'),(3.4,'spine'),(4.6,'chest'),(7,'chest')])
    a.loft([(0,.80*h,.31*h,.110*h,.175*h,.225*h),(0,.930*h,.450*h,.086*h,.130*h,.165*h),(0,1.075*h,.560*h,.068*h,.102*h,.122*h),(0,1.200*h,.640*h,.057*h,.080*h,.095*h),(0,1.275*h,.685*h,.050*h,.062*h,.075*h)],k=.12*h,w=[(0,'chest'),(1,'neck1'),(2.4,'neck2'),(4,'head')],cd=-1,tag='neck',m=9)
    # 豎起的短鬃
    a.loft([(0,.998*h,.290*h,.010*h,.012*h),(0,1.022*h,.346*h,.012*h,.027*h),(0,1.142*h,.468*h,.0125*h,.033*h),(0,1.248*h,.561*h,.0125*h,.033*h),(0,1.316*h,.626*h,.012*h,.027*h),(0,1.350*h,.690*h,.010*h,.016*h)],k=.012*h,w=[(0,'chest'),(1,'neck1'),(3,'neck2'),(5,'head')],cd=-1,tag='mane',m=7)
    legF(a,H,.094,.430,.635,.535,.310,.105,.310,.318,.310,t=.98,sh=1.02,xs=.106,cloven=False,hs=1.05,kb=1.1)
    legH(a,H,.112,-.36,.81,-.235,.555,-.485,.350,-.455,.110,t=.98,th=1.12,zb=-.535,yb=.875,xt=.112,cloven=False,hs=1.05)
    a.loft([(0,.945*h,-.525*h,.026*h,.024*h),(0,.880*h,-.595*h,.019*h,.019*h),(0,.72*h,-.618*h,.0145*h,.0145*h),(0,.54*h,-.622*h,.0125*h,.0125*h)],k=.04*h,up=(0,0,-1),w=[(0,'hips'),(1,'tail1'),(2.2,'tail2'),(3,'tail3')],tag='tail',m=6)
    a.loft([(0,.56*h,-.622*h,.014*h,.014*h),(0,.47*h,-.624*h,.030*h,.028*h),(0,.37*h,-.624*h,.026*h,.024*h),(0,.285*h,-.620*h,.007*h,.007*h)],k=.02*h,up=(0,0,-1),w='tail3',tag='tuft',m=6)
    G,o,q=heads.horse('skull');import scipy.ndimage as nd;G=nd.gaussian_filter(G,1.1);a.scan(G,o,q,c=SC,sc=SS,k=.06,w='head',tag='head')
    a.ell(P0(0,.373,.106),(.066,.053,.082),(28,0,0),k=.08,w='head',tag='head',cd=(0,.3,-1))
    ear(a,EB,EB+np.array([.062,.262,-.030]),(.30,-.05,1),.0390,.0088,[(0,'head'),(1.2,'earL'),(5,'earL')],k=.020,bend=(.012,.0,.012))
    a.J=joints(H,CJ)
    eyes(a,P0(.0362,.3478,.1385),(.93,.10,.36),.0205,.0036,iris=1.22,pupil=(.62,.28),col=((24,15,10),(78,50,30),(52,33,20)),sclera=(30,22,18),lid=(150,134,118))
    return a
def masks(c):
    c.q=(c.P-SC)/SS;c.hd=np.clip(tagw(c,'head','ear'),0,1);c.earm=tagw(c,'ear');c.hoof=tagw(c,'hoof');c.leg=np.clip(tagw(c,'legF','legH','hoof'),0,1);c.mn=tagw(c,'mane');c.tuft=tagw(c,'tuft')
def flowfix(c):
    masks(c);q=c.q;f=np.stack([np.sign(q[:,0])*np.abs(q[:,0])*1.1,(q[:,1]-.30)*.9,q[:,2]-.235],1);h=tagw(c,'head')[:,None];c.flow=c.flow*(1-h)+nrm(f)*h;m=ss_(c.mn)[:,None];c.flow=c.flow*(1-m)+np.array([0,.86,-.5])*m
ss_=lambda x:np.clip((x-.3)/.4,0,1)
def furlen(c):
    q=c.q;L=.013*(1-c.hd)+.008*c.hd;L=L*(1-.4*c.leg);L=np.where(c.mn>.4,.030,L);L=np.where(c.tuft>.4,.034,L);L*=1-c.hoof;L[(q[:,2]>.205)&(q[:,1]<.318)&(c.hd>.5)]*=.3;L*=1-np.exp(-((q[:,1]-.348)**2+(q[:,2]-.1385)**2)/.0095**2)*(c.hd>.5);return L
def paint(c):
    from build import ss,mix,rgb
    P,N=c.P,c.N;n=len(P);full=lambda *k:np.repeat(rgb(*k)[None],n,0);y=P[:,1]/H;z=P[:,2]/H;q=c.q;x_,y_,z_=np.abs(q[:,0]),q[:,1],q[:,2];n1=noise(P,4,4);n2=noise(P,26,3);ny=c.Nb[:,1]
    g=mix(full(142,130,120),full(118,107,99),ss(.3,.8,n1)*.7+ss(.3,.95,ny)*.35);col=mix(g,full(210,200,184),ss(-.15,-.8,ny)*(1-c.leg)*.92);inner=ss(.0,-.6,c.Nb[:,0]*np.sign(P[:,0]))*ss(.75,.5,y);col=mix(col,full(196,186,170),inner*.7)
    # 背線與肩上的十字
    ds=ss(.022,.010,np.abs(P[:,0]))*ss(.4,.8,ny);cr=ss(.020,.007,np.abs(z-.285+.10*(y-.9)+.016*(n2-.5)))*ss(.68,.84,y)*ss(1.10,1.0,y)*.85;col=mix(col,full(58,48,44),np.clip(ds+cr*.95,0,1)*.88)
    lg=mix(full(166,155,142),full(96,84,76),ss(.40,.30,y)*.15+np.exp(-((y-.32)/.05)**2)*.25);bar=ss(.45,.75,np.sin(y*150+3*n2))*ss(.38,.44,y)*ss(.62,.54,y);col=mix(col,lg,c.leg*.8);col=mix(col,full(92,80,74),bar*c.leg*.45)
    f=mix(full(136,124,114),full(108,97,90),ss(.25,.75,n1));f=mix(f,full(214,205,190),np.exp(-((y_-.347)**2+((z_-.1385)/1.15)**2)/.0145**2)*.95);mz=ss(.312,.300,y_+.22*(.205-z_));f=mix(f,full(216,208,194),ss(.176,.192,z_)*.93);f=mix(f,full(208,199,184),ss(.287,.276,y_)*.7)
    f=mix(f,full(98,86,82),ss(.2085,.2165,z_)*ss(.020,.014,x_)*ss(.312,.300,y_)*.6);f=mix(f,full(40,33,32),ss(1.2,.7,np.sqrt(((y_-.3045)/.0085)**2+((z_-.2115)/.0065)**2))*ss(.008,.013,x_)*.85)
    de=np.sqrt((y_-.3478)**2+((z_-.1385)/1.25)**2);f=mix(f,full(38,30,28),ss(.0088,.0066,de)*.95);f=mix(f,full(70,60,56),ss(.0012,.0003,np.abs(y_-(.2805+.05*np.clip(.215-z_,0,1))))*ss(.17,.185,z_)*.7)
    hd=ss(.35,.75,c.hd);col=mix(col,f,hd*(1-ss(.4,.7,c.earm)));e=ss(.3,.65,c.earm);yt=ss(EB[1]+.18,EB[1]+.255,P[:,1]);inr=ss(.1,.5,N[:,2]+.2*N[:,0]*np.sign(P[:,0]));ec=mix(full(134,122,112),full(206,194,178),inr*.85);rim=ss(.030,.040,np.abs(np.abs(P[:,0])-(EB[0]+(P[:,1]-EB[1])*.24)));ec=mix(ec,full(54,44,41),np.clip(yt+rim*.6,0,1)*.9);col=mix(col,ec,e)
    col=mix(col,full(62,51,47),ss(.3,.6,c.mn));col=mix(col,full(58,48,44),ss(.3,.6,c.tuft));col=mix(col,full(56,49,45),ss(.35,.75,c.hoof))
    st=lic(P,c.C,c.N,380,.014,10)*.6+lic(P,c.C,c.N,100,.036,10)*.4;st=(st-st.mean())/st.std();fu=1-c.hoof;col=col*(1+np.clip(st,-2.5,2.5)*(.085+.08*ss(.3,.6,c.mn))*fu)[:,None]*(1+.10*(n2-.5))[:,None]
    c.col=np.clip(col,0,1);c.rough=np.clip(.84-.25*ss(.4,.8,c.hoof),0,1);hm=ss(.35,.75,c.hoof);A=1+1.5*ss(.3,.6,c.mn)
    c.hgt=lambda p:fu*A*(lic(p,c.C,c.N,380,.014,8)*.6+lic(p,c.C,c.N,100,.036,9))*.0013+hm*noise(p*np.array([1,6,1]),60,2)*.0012
if __name__=='__main__':
    from pv import pv
    a=make();pv(a,'l_d.jpg',h=.0095,views=((90,4),(38,10),(0,4),(180,8),(60,45),(20,-20)))
