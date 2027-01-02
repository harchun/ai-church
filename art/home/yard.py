"""院子：柵欄、園門、水井的架子、寄賣箱、梯子、長凳、柴堆；還有一格翻過的土"""
from house2 import *
PL.clear()
def W(n,a,b,w,h,c=OLD*1.02,**k): k.setdefault('bev',.008);k.setdefault('rough',.006);return beam(n,a,b,w,h,c,**k)
# ---------- 柵欄 ----------
x0,x1,z0,z1=-9.2,5.2,-21.2,-10.8;gx=(-2.62,-1.38)
def run(a,b,ax): # 一段：柱子與兩道橫木
    L=b-a;n=max(1,int(round(abs(L)/1.5)));P=[a+L*i/n for i in range(n+1)];return P
def pole(p,q,r,n=6,seg=3,c=OLD):
    """沒削過的圓木"""
    p,q=np.array(p,float),np.array(q,float);t=np.linspace(0,1,seg+1)[:,None];C=p+(q-p)*t;C[1:-1]+=R.normal(size=(seg-1,3))*.012;g=tube(C,r*(1.08-.22*t[:,0]+.05*R.normal(size=seg+1)),n,(.35,np.linalg.norm(q-p)/1.6));g.U+=R.random(2);g.C=(np.array(c)*(.80+.36*R.random()))[None]*np.ones((len(g.P),1));g.norms(70);put('fn',g,'W')
def fence(P,f):
    for i,p in enumerate(P):
        q=f(p);l=R.normal(size=2)*.03;h=1.0+.14*R.random();pole([q[0],-.3,q[1]],[q[0]+l[0],h,q[1]+l[1]],.050+.010*R.random(),7,3,OLD*.95)
        if i:
            o=f(P[i-1]);d=np.array([q[0]-o[0],q[1]-o[1]]);d=d/np.linalg.norm(d);s_=np.array([-d[1],d[0]])*.055
            for y in (.40,.80): pole([o[0]-d[0]*.14+s_[0],y+R.normal()*.03,o[1]-d[1]*.14+s_[1]],[q[0]+d[0]*.14+s_[0],y+R.normal()*.03,q[1]+d[1]*.14+s_[1]],.034+.007*R.random(),6,3,OLD*1.05)
fence(run(x0,gx[0],0),lambda p:(p,z1));fence(run(gx[1],x1,0),lambda p:(p,z1));fence(run(x0,x1,0),lambda p:(p,z0));fence(run(z0,z1,0),lambda p:(x0,p));fence(run(z0,z1,0),lambda p:(x1,p))
# 園子會跟著職分變大：柵欄拆成一根根的柱子（fp）和橫木（fr，長 1.5 公尺，沿 +x），大小由遊戲裡排；fn 只留園門
PL.pop(('fn','W'));R_=R;R=np.random.default_rng(77)
for v in range(4):
    l=R.normal(size=2)*.03;pole([0,-.3,0],[l[0],1.0+.14*R.random(),l[1]],.050+.010*R.random(),7,3,OLD*.95);PL[(f'fp{v}','W')]=PL.pop(('fn','W'))
for v in range(5):
    pole([-.14,R.normal()*.03,0],[1.64,R.normal()*.03,0],.034+.007*R.random(),6,3,OLD*1.05);PL[(f'fr{v}','W')]=PL.pop(('fn','W'))
R=R_
# 園門：往裡開著
for y in (.28,.82): W('fn',[gx[1]-.02,y,z1-.05],[gx[1]-.16,y,z1-1.10],.03,.08,seg=2)
for i in range(6): t=.06+.97*i/5;W('fn',[gx[1]-.02-.14*t/1.0,.12,z1-.05-1.05*t],[gx[1]-.02-.14*t,.98+.05*R.random(),z1-.05-1.05*t],.075,.022,ups=(1,0,.1),seg=2)
# ---------- 水井的架子（原點在井心） ----------
for s in (-1,1): W('wf',[s*.66,-.1,0],[s*.60,1.95,0],.11,.11,c=OLD*1.1,ups=(0,0,1),bev=.012)
W('wf',[-.78,1.93,0],[.78,1.93,0],.12,.12,c=OLD*1.1,bev=.012);W('wf',[-.70,1.18,0],[.70,1.18,0],.095,.095,c=OLD*1.2,bev=.03)
for s in (-1,1):
    for k in (-1,1): W('wf',[s*.60,1.55,0],[s*.32,1.90,0],.05,.05) if k>0 else None
g=tube([[.70,1.18,0],[.80,1.18,0],[.82,1.02,0],[.82,1.0,0],[.95,1.0,0]],.014,7,(.2,.6));g.M[:]=.7;g.col(.6);g.norms(60);atl('wf',g,'irn')
t=np.linspace(0,1,40);g=tube(np.stack([-.16+.30*t,1.18+.058*np.cos(t*44),.058*np.sin(t*44)],1),.0105,5,(.5,1),cap=False);g.col([1.05,.9,.66]);g.norms(80);atl('wf',g,'hnd')
# ---------- 寄賣箱（原點在底面中間，蓋子鉸鏈在後上緣） ----------
WB,DB,HB=1.06,.62,.56
for s in (-1,1): W('bx',[-WB/2+.02,.05,s*(DB/2-.10)],[WB/2-.02,.05,s*(DB/2-.10)],.10,.10,c=OLD*.9)
for k in range(3):
    y=.10+(k+.5)*(HB-.02)/3;h=(HB-.02)/3-.006
    for s in (-1,1): W('bx',[-WB/2,y,s*(DB/2-.014)],[WB/2,y,s*(DB/2-.014)],.028,h,c=OLD*1.25,bev=.004,seg=4);W('bx',[s*(WB/2-.014),y,-DB/2+.03],[s*(WB/2-.014),y,DB/2-.03],.028,h,c=OLD*1.2,bev=.004,seg=2)
for s in (-1,1):
    for q in (-1,1): W('bx',[s*(WB/2-.045),.10,q*(DB/2+.012)],[s*(WB/2-.045),.10+HB,q*(DB/2+.012)],.07,.024,c=OLD,ups=(0,0,1),bev=.004)
for k in range(4): z=-DB/2+.03+(k+.5)*(DB-.06)/4;W('bx',[-WB/2+.02,.115,z],[WB/2-.02,.115,z],.14,.02,c=OLD*.8,bev=.003)
for k in range(4): z=.02+(k+.5)*(DB+.05)/4;W('bl',[-WB/2-.035,.014,z],[WB/2+.035,.014,z],(DB+.05)/4-.004,.028,c=OLD*1.3,bev=.005,seg=4)
for s in (-1,1): W('bl',[s*.36,.040,.04],[s*.36,.040,DB+.03],.075,.024,c=OLD*1.05,bev=.004)
# ---------- 梯子（靠在南邊的屋簷；世界座標＝屋子座標） ----------
a=np.array([0,0.,4.42]);b=np.array([0,3.15,3.28])
for s in (-1,1): W('ld',[-2.98+s*.21,a[1]-.05,a[2]],[-2.98+s*.185,b[1],b[2]],.045,.065,c=OLD*1.25,ups=(0,0,1))
for i in range(9): t=.08+.105*i;p=a+(b-a)*t;W('ld',[-2.98-.235,p[1],p[2]],[-2.98+.235,p[1],p[2]],.036,.036,c=OLD*1.2,bev=.012,seg=1)
# ---------- 長凳、柴堆、接雨水的桶 ----------
for k in range(2): W('bn',[.95,.445,3.19+.17*k],[2.45,.445,3.19+.17*k],.16,.042,c=OLD*1.1,seg=4)
for x in (1.2,2.2): W('bn',[x,0,3.18],[x,.42,3.20],.07,.07,ups=(0,0,1));W('bn',[x,0,3.38],[x,.42,3.35],.07,.07,ups=(0,0,1));W('bn',[x,.36,3.14],[x,.36,3.42],.05,.06)
for r in range(4):
    for k in range(7-r): drop('pl','logl',4.02+.02*R.normal()+.15,-1.55+.19*(k+.5*r),y=.0+.15*r,ry=.04*R.normal(),rx=R.random()*6,s=(.22+.03*R.random(),.58,.58),col=np.array([1.25,1.02,.80])*(.8+.4*R.random()))
drop('br','barrel',4.35,2.55,y=0,ry=.6)
# ---------- 一格翻過的土：三道壟，格子邊接得起來；M＝離南北兩端多近（沒有鄰格就壓平） ----------
n=28
def soil(u,v):
    x=u-.5;z=v-.5;P=np.stack([x*9.1,z*9.1,0*x],1);r=.5+.5*np.cos(2*np.pi*3*x+.35*np.sin(z*9+x*4));h=.085*r**.8-.018;c=noise(P,1.3,3)*.018+np.maximum(0,noise(P,3.4,5))*.022;e=np.minimum(.5-np.abs(x),.5-np.abs(z))/.09;h=h+c*np.clip(e,.0,1)*(.5+.6*r);return np.stack([x,h,z],1),np.stack([u,v],1)
g=grid(n,n,soil,flip=True);orient(g,[0,1,0]);g.norms(180);e=(.5-np.abs(g.P[:,2]))/.16;g.M=np.clip(1-e,0,1);g.C=(1-.30*np.clip((.03-g.P[:,1])/.05,0,1))[:,None]*np.ones(3);PL[('soil','G')]=g
q=G()
for i in range(3):
    for k in range(3): m=lathe([[.085,-.03],[.070,.006],[.045,.024],[.018,.031],[.001,.032]],9);m.P+=noise(m.P*[1,1,1]+[i*3.3,0,k*4.1],28,2)[:,None]*.006;m.tf(None,((i+.5)/3-.5+.02*R.normal(),.060,(k+.5)/3-.5+.02*R.normal()));q.add(m)
q.norms(80);q.M[:]=0;PL[('mnd','G')]=q
# ---------- 遠看的小屋 ----------
f=G();cw=np.array([.60,.51,.38]);cr=np.array([.42,.16,.075])
for s in (-1,1):
    for a,b in ((-X,X),): g=G([[a,-.3,s*Zo],[b,-.3,s*Zo],[b,YE,s*Zo],[a,YE,s*Zo]],[[.5,.5]]*4,[[0,1,2],[0,2,3]],cw*(1.05 if s>0 else .95));orient(g,[0,0,s]);f.add(g)
    g=G([[s*X,-.3,-Zo],[s*X,-.3,Zo],[s*X,YE,Zo],[s*X,roofY(0),0],[s*X,YE,-Zo]],[[.5,.5]]*5,[[0,1,2],[0,2,4],[4,2,3]],cw);orient(g,[s,0,0]);f.add(g)
    for k in range(6): a,b=EV*k/6,EV*(k+1)/6;y=lambda z:YE+SL*Zo+RH/CO+.10-SL*z;g=G([[-X-.3,y(a),s*a],[X+.3,y(a),s*a],[X+.3,y(b),s*b],[-X-.3,y(b),s*b]],[[.5,.5]]*4,[[0,1,2],[0,2,3]],cr*(.85+.3*(k%2)));orient(g,[0,1,s*.5]);f.add(g)
def bxx(x0,x1,y0,y1,z0,z1,c): g=box(x1-x0,y1-y0,z1-z0,.002);g.tf(None,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2));g.U[:]=.5;g.C[:]=c;f.add(g)
bxx(HX0+.40,HX1-.40,2.6,4.75,-2.33,-1.71,cw*.95);bxx(-2.12,-1.08,.1,2.15,2.86,2.93,np.array([.14,.11,.08]));bxx(1.3,2.1,1.05,1.95,2.86,2.93,np.array([.10,.08,.06]));bxx(-2.12,-1.08,.1,2.15,-2.93,-2.86,np.array([.14,.11,.08]))
for s in (-1,1): bxx(s*3.86-.03,s*3.86+.03,1.1,1.95,-.7 if s<0 else .5,.1 if s<0 else 1.3,np.array([.10,.08,.06]))
f.N=None;f.norms(40);atl('far',f,'wht')
if __name__=='__main__':
    for (n,m),g in PL.items():
        if g.N is None: g.norms(45)
        print(n,m,len(g.P),len(g.T),end='｜')
    pickle.dump({k:(g.P,g.N,g.U,g.T,g.C,g.M) for k,g in PL.items()},open('out/yard.pkl','wb'))
