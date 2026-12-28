import numpy as np,heads
from ung import *
H=.70
CJ=dict(hips=(None,(0,.86,-.42)),spine=('hips',(0,.86,-.10)),chest=('spine',(0,.86,.22)),neck1=('chest',(0,.86,.44)),neck2=('neck1',(0,.98,.60)),head=('neck2',(0,1.15,.765)),earL=('head',(.095,1.165,.800)),tail1=('hips',(0,.90,-.60)),tail2=('tail1',(0,.72,-.70)),tail3=('tail2',(0,.52,-.71)),
 scapL=('chest',(.07,.90,.34)),humL=('scapL',(.135,.60,.50)),radL=('humL',(.125,.50,.385)),mcL=('radL',(.120,.285,.385)),pawFL=('mcL',(.120,.095,.380)),
 femL=('hips',(.12,.80,-.42)),tibL=('femL',(.135,.52,-.285)),mtL=('tibL',(.125,.300,-.535)),pawHL=('mtL',(.125,.100,-.505)))
SC=np.array([0,.448,.622]);SS=np.array([.92,1.07,1.13])
OPT=dict(post=(1,1.02,.92),h=.0036,tri=13000,res=1024,half=1,detail=[((0,.74,.70),.08,.24,2.1)],look=(0,.75,.55),lookd=1.75,eyequad=.10,cost=5,sig=.012,aomin=.42,be=.0010)
def make():
    a=An('sheep');h=H
    # 羊毛厚的軀幹
    B=[(-.70,.90,.76,.62,.11),(-.62,.985,.74,.52,.175),(-.44,1.035,.72,.42,.235),(-.18,1.035,.70,.360,.268),(.08,1.025,.69,.345,.275),(.30,1.045,.70,.365,.255),(.46,1.06,.74,.42,.215),(.58,1.05,.80,.52,.165)]
    trunk(a,H,B,k=.12,w=[(0,'hips'),(2.2,'hips'),(3.6,'spine'),(5,'chest'),(7,'chest')],tag='wool',cap=(.7,.9))
    # 頸
    a.loft([(0,.78*h,.34*h,.205*h,.22*h,.30*h),(0,.86*h,.50*h,.185*h,.185*h,.265*h),(0,.965*h,.635*h,.150*h,.145*h,.205*h),(0,1.07*h,.735*h,.112*h,.105*h,.140*h),(0,1.13*h,.79*h,.085*h,.080*h,.100*h)],k=.16*h,w=[(0,'chest'),(1,'neck1'),(2.3,'neck2'),(4,'head')],cd=-1,tag='wool',m=9)
    legF(a,H,.120,.50,.60,.50,.285,.095,.385,.385,.380,t=1.12,sh=1.25,xs=.150)
    legH(a,H,.130,-.42,.80,-.285,.52,-.535,.300,-.505,.100,t=1.14,th=1.38,zb=-.60,yb=.83,xt=.150)
    a.ell((.128*h,.47*h,-.385*h),(.056*h,.105*h,.080*h),(38,0,0),k=.10*h,w='tibL',mir=True,tag='wool',cd=(0,-1,-.3))
    # 肥尾
    a.loft([(0,.90*h,-.60*h,.085*h,.05*h),(0,.80*h,-.725*h,.115*h,.050*h),(0,.64*h,-.745*h,.120*h,.052*h),(0,.50*h,-.735*h,.075*h,.040*h),(0,.42*h,-.720*h,.022*h,.018*h)],k=.12*h,up=(0,0,-1),w=[(0,'hips'),(1,'tail1'),(2.5,'tail2'),(4,'tail3')],tag='wool',m=6)
    # 頭
    G,o,q=heads.bull('skull');a.scan(G,o,q,c=SC,sc=SS,k=.022,w='head',tag='head')
    a.ell((0,SC[1]+.300*SS[1],SC[2]+.020*SS[2]),(.024,.024,.070),(41,0,0),k=.09,w='head',tag='head',cd=(0,.5,-1)) # 隆鼻
    a.ell((0,SC[1]+.372*SS[1],SC[2]-.050*SS[2]),(.052,.034,.052),k=.10,w='head',tag='wool',cd=(0,.2,-1)) # 頭頂毛
    b=(.060,SC[1]+.340*SS[1],SC[2]-.044*SS[2]);ear(a,b,(.150,b[1]-.070,b[2]+.012),(-.15,-.35,1),.0245,.0068,[(0,'head'),(1.2,'earL'),(5,'earL')],k=.012,bend=(.004,.016,-.004))
    a.J=joints(H,CJ)
    eyes(a,(.060*SS[0],SC[1]+.2925*SS[1],SC[2]-.002*SS[2]),(.90,.08,.42),.0118,.0022,iris=1.05,pupil=(.60,.20),col=((62,42,20),(196,150,80),(156,112,56)),sclera=(52,38,30),lid=(92,66,48))
    return a
def wool(p):
    """毛簇、粗捲、細捲（0..1）"""
    q=p+(np.stack([noise(p+7,24,2),noise(p+13,24,2),noise(p+29,24,2)],1)-.5)*.030;F1,F2,_,_=worley(q,30);r=lambda f,o:1-np.abs(2*noise(q*1.0+o,f,2)-1);a=np.clip((r(62,3)-.55)/.45,0,1);b=np.clip((r(135,5)-.5)/.5,0,1);return np.clip(1-F1*F1*1.25,0,1),a,b
def masks(c):
    P=c.P;y=P[:,1]/H;w=tagw(c,'wool','shoulder','thigh');hd=tagw(c,'head','ear');from build import ss
    c.hd=hd*(1-tagw(c,'wool')*.0);n=noise(P,30,3)-.5
    c.wool=np.clip(w,0,1)*ss(.36,.46,y+n*.10);c.leg=np.clip(tagw(c,'legF','legH','hoof'),0,1);c.wool=np.maximum(c.wool,c.leg*ss(.40,.52,y+n*.08)*.9);c.hoof=tagw(c,'hoof');c.earm=tagw(c,'ear')
def flowfix(c):
    masks(c);q=(c.P-SC)/SS;f=np.stack([np.sign(q[:,0])*np.abs(q[:,0])*1.2,(q[:,1]-.22)*.9,q[:,2]-.115],1);h=tagw(c,'head')[:,None];c.flow=c.flow*(1-h)+nrm(f)*h
def furlen(c):
    q=(c.P-SC)/SS;L=.022*c.wool+.0045*(1-c.wool);L*=1-c.hoof;L[(q[:,2]>.075)&(q[:,1]<.245)]*=.25;return L
def paint(c):
    from build import ss,mix,rgb
    P,N=c.P,c.N;n=len(P);full=lambda *k:np.repeat(rgb(*k)[None],n,0);y=P[:,1]/H;q=(P-SC)/SS;x_,y_,z_=np.abs(q[:,0]),q[:,1],q[:,2];n1=noise(P,7,4);n2=noise(P,45,3)
    # 羊毛：軟的毛簇，加上細捲
    wl=wool(P);w=mix(full(182,164,134),full(230,220,199),np.clip(.18+.52*wl[0]+.42*wl[1],0,1));w=mix(w,full(166,144,112),ss(.62,.34,y)*.5+ss(.55,.75,n1)*.16);w*=(1+.10*(noise(P,22,2)-.5))[:,None]
    # 短毛
    s=full(214,196,166);s=mix(s,full(128,94,66),ss(.46,.60,n1)*ss(.42,.30,y)*.5)
    f=mix(full(112,80,56),full(84,60,44),ss(.20,.75,n1));f=mix(f,full(140,106,78),ss(.034,.012,x_)*ss(.24,.30,y_)*.5);f=mix(f,full(70,46,36),ss(.262,.232,y_)*ss(.055,.085,z_)*.75);f=mix(f,full(176,140,108),ss(.205,.190,y_)*ss(.03,.07,z_)*.6)
    hd=np.clip(c.hd,0,1);cap=ss(.335,.362,y_+.18*(n2-.5)*.2);f=mix(f,w,cap*(1-c.earm));col=mix(s,f,ss(.35,.75,hd));col=mix(col,w,ss(.25,.7,c.wool)*(1-ss(.55,.9,hd)))
    er=c.earm;col=mix(col,full(196,150,128),er*ss(.0,.5,c.N[:,2]-.2*np.sign(P[:,0])*c.N[:,0])*.35)
    # 鼻、口、眼
    no=np.sqrt(((x_-.022)/.014)**2+((y_-.2265)/.0085)**2);nr=ss(1.25,.7,no)*ss(.08,.095,z_);col=mix(col,full(40,26,24),nr*.9);pad=ss(.034,.026,x_)*ss(.206,.214,y_)*ss(.244,.236,y_)*ss(.092,.101,z_);col=mix(col,full(88,60,54),pad*.65)
    my=.1985+.004*ss(.0,.03,x_)*0;col=mix(col,full(44,30,28),ss(.0022,.0006,np.abs(y_-my))*ss(.02,.05,z_)*.8*ss(.5,.9,hd))
    de=np.sqrt(((z_+.002)/1.25)**2+(y_-.2915)**2);col=mix(col,full(38,26,22),ss(.0145,.0100,de)*ss(.045,.052,x_)*.85*ss(.5,.9,hd))
    col=mix(col,full(58,48,42),ss(.35,.75,c.hoof))
    st=lic(P,c.C,c.N,430,.010,9);st=(st-st.mean())/st.std();sh=1-ss(.25,.7,c.wool);col=col*(1+np.clip(st,-2.5,2.5)*.085*sh*(1-c.hoof))[:,None]
    c.col=np.clip(col,0,1);c.rough=np.clip(.86-.35*pad-.25*ss(.4,.8,c.hoof),0,1);wm=ss(.25,.7,c.wool)*(1-ss(.55,.9,hd)*(1-cap));hm=ss(.35,.75,c.hoof)
    def hg(p):
        k=wool(p);return wm*(k[0]*.0050+k[1]*.0021+k[2]*.0009)+(1-wm)*(1-hm)*lic(p,c.C,c.N,430,.010,7)*.0011+hm*noise(p*np.array([1,6,1]),70,2)*.0012
    c.hgt=hg
if __name__=='__main__':
    from pv import pv
    a=make();pv(a,'l.jpg',h=.0065,views=((90,4),(38,10),(0,4),(180,8),(60,45),(20,-20)));pv(a,'l2.jpg',h=.0032,views=((0,2),(40,6),(90,2)),at=(0,.74,.60),d=1.5,lo=(-1,.40,.25),W=620,H=600)
