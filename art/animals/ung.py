# 有蹄類身體：以關節位置與粗細倍率描述
import numpy as np
from core import *
def J2(J):
    o={b:(p,np.array(q,float)) for b,(p,q) in J.items()}
    for b,(p,q) in list(o.items()):
        if b.endswith('L'):o[b[:-1]+'R']=(p[:-1]+'R' if p and p.endswith('L') else p,q*np.array([-1,1,1]))
    r={}
    def put(b):
        if b in r:return
        if o[b][0]:put(o[b][0])
        r[b]=o[b]
    for b in o:put(b)
    return r
def hoof(a,x,z,y0,s,w,cloven=True,wide=1.):
    """蹄：y0 為上緣高；s=半寬基準"""
    pts=[(x,y0+.25*s,z-.10*s,1.02*s*wide,1.10*s,1.05*s),(x,y0*.55,z+.10*s,1.12*s*wide,1.38*s,1.05*s),(x,.012*s+.0,z+.22*s,1.20*s*wide,1.68*s,1.02*s)]
    a.loft(pts,k=.12*s,up=(0,0,1),w=w,mir=True,tag='hoof',m=4,cap=(.5,.06))
    if cloven:
        a.cap((x,y0*1.0,z+1.15*s),(x,.0,z+2.2*s),.10*s,.22*s,k=.12*s,op=1,mir=True);a.cap((x,.0,z+1.6*s),(x,.0,z-.6*s),.13*s,.10*s,k=.1*s,op=1,mir=True)
def legF(a,H,x,zs,ys,ye,yk,yf,ze,zk,zf,t=1.,sh=1.,xs=None,cloven=True,hs=1.,wt=('scapL','humL','radL','mcL','pawFL'),kb=1.,x2=None):
    """zs,ys 肩端；ze,ye 肘；zk,yk 腕；zf,yf 球節（都是 H 的倍數）"""
    h=H;xs=xs or x;x2=x if x2 is None else x2;P=lambda x_,y,z,a_,b,c:(x_*h,y*h,z*h,a_*h*t,b*h*t,c*h*t);S=lambda x_,y,z,a_,b,c:(x_*h,y*h,z*h,a_*h*sh,b*h*sh,c*h*sh)
    sz=zs-.17
    a.loft([S(xs*.42,.945,sz,.030,.040,.045),S(xs*.72,.86,sz+.045,.042,.070,.080),S(xs*.93,.76,sz+.095,.050,.080,.100),S(xs,.5*(ys+.76),zs-.045,.052,.080,.110),S(xs*.99,.5*(ys+ye)+.01,.5*(zs+ze)+.01,.047,.066,.090),S(x*.98,ye+.005,ze+.01,.040,.052,.066)],k=.04*h,up=(0,0,1),w=[(0,wt[0]),(2.4,wt[0]),(3.6,wt[1]),(4.6,wt[1]),(5,wt[2])],mir=True,tag='shoulder',m=8)
    a.ell((xs*.96*h,ys*h,(zs-.004)*h),(.036*h*sh,.050*h*sh,.040*h*sh),(-15,0,0),k=.04*h,w={wt[0]:.5,wt[1]:.5},mir=True,tag='shoulder',cd=(0,-1,-.3))
    a.ell((x*.97*h,(ye+.022)*h,(ze-.050*t)*h),(.017*h*t,.030*h*t,.018*h*t),(25,0,0),k=.025*h,w={wt[1]:.5,wt[2]:.5},mir=True,tag='shoulder',cd=(0,-1,0))
    L=ye-yk;xq=lambda f:x+(x2-x)*f
    a.loft([P(x,ye+.02,ze+.008,.036,.044,.058),P(xq(.2),ye-.30*L,ze+(zk-ze)*.30+.004,.031,.036,.042),P(xq(.5),ye-.68*L,ze+(zk-ze)*.68+.003,.0225,.0235,.026),P(xq(.7),yk+.030,zk,.0215,.0215,.0215),P(xq(.75),yk,zk,.0235*kb,.0240*kb,.0225*kb),P(xq(.8),yk-.032,zk-.001,.0185,.0180,.0215),P(xq(.9),.5*(yk+yf),.5*(zk+zf),.0150,.0150,.0200),P(xq(1),yf+.022,zf-.002,.0165,.0160,.0220),P(x2,yf,zf,.0195,.0190,.0245),P(x2,yf*.62,zf+.014,.0160,.0165,.0185),P(x2,yf*.40,zf+.024,.0185,.0195,.0195)],k=.02*h,up=(0,.1,1),w=[(0,wt[2]),(3.4,wt[2]),(4.7,wt[3]),(7.4,wt[3]),(8.6,wt[4]),(10,wt[4])],mir=True,tag='legF',m=5)
    hoof(a,x2*h,(zf+.030)*h,yf*.42*h,.0195*h*t*hs,wt[4],cloven)
def legH(a,H,x,zh,yh,zs,ys,zk,yk,zf,yf,t=1.,th=1.,cloven=True,hs=1.,zb=None,yb=None,wt=('hips','femL','tibL','mtL','pawHL'),kb=1.,xt=None):
    """zh,yh 髖；zs,ys 膝；zk,yk 飛節；zf,yf 球節；zb,yb 坐骨"""
    h=H;xt=xt or x;P=lambda x_,y,z,a_,b,c:(x_*h,y*h,z*h,a_*h*t,b*h*t,c*h*t);S=lambda x_,y,z,a_,b,c:(x_*h,y*h,z*h,a_*h*th,b*h*th,c*h*th)
    zb=zh-.13 if zb is None else zb;yb=yh+.02 if yb is None else yb
    a.loft([S(xt*.55,yh+.10,zh-.005,.036,.060,.080),S(xt*.86,yh+.015,zh-.010,.052,.092,.110),S(xt,.5*(yh+ys)+.03,.5*(zh+zs)-.035,.056,.100,.118),S(x,ys+.07,zs-.045,.050,.074,.094),S(x*.99,ys-.005,zs-.030,.038,.042,.062)],k=.05*h,up=(0,.15,1),w=[(0,wt[0]),(1.2,wt[1]),(3.3,wt[1]),(4,{wt[1]:.5,wt[2]:.5})],mir=True,tag='thigh',m=8)
    gy,gz=ys+(yk-ys)*.30,zs+(zk-zs)*.42 # 小腿上段後緣
    a.loft([S(xt*.60,yb+.01,zb+.035,.034,.045,.040),S(xt*.80,yb-.10,zb+.050,.044,.058,.050),S(x*.93,.55*(yb-.10)+.45*gy,.5*zb+.5*gz+.012,.039,.050,.046),S(x*.98,gy,gz-.008,.028,.034,.034)],k=.06*h,up=(0,.1,1),w=[(0,wt[0]),(1,wt[1]),(2.2,wt[1]),(3,wt[2])],mir=True,tag='thigh',m=6)
    a.ell((x*1.0*h,ys*h,(zs+.004)*h),(.026*h*th,.036*h*th,.028*h*th),k=.03*h,w={wt[1]:.5,wt[2]:.5},mir=True,tag='thigh',cd=(0,-1,.1))
    dz,dy=zk-zs,yk-ys
    a.loft([P(x,ys-.01,zs-.030,.040,.046,.062),P(x*.99,ys+dy*.33,zs+dz*.33-.018,.034,.036,.050),P(x*.97,ys+dy*.68,zs+dz*.68-.006,.0225,.0235,.031),P(x*.96,yk+.026,zk+.012,.0195,.0210,.0230),P(x*.96,yk-.004,zk,.0215*kb,.0235*kb,.0260*kb)],k=.03*h,up=(0,0,1),w=[(0,wt[2]),(3.2,wt[2]),(4,wt[3])],mir=True,tag='legH',m=6)
    qt=min(t,1.);a.cap((x*.965*h,(ys+dy*.55)*h,(zs+dz*.55-.036*qt)*h),(x*.96*h,(yk+.036*qt)*h,(zk-.034*qt)*h),.0095*h*t,.0125*h*t,k=.022*h,w={wt[2]:.7,wt[3]:.3},mir=True,tag='legH')
    a.ell((x*.96*h,(yk+.030*qt)*h,(zk-.034*qt)*h),(.0125*h*t,.022*h*t,.0135*h*t),(-22,0,0),k=.018*h,w=wt[3],mir=True,tag='legH',cd=(0,-1,0))
    a.loft([P(x*.96,yk+.008,zk-.008,.0205,.0220,.0260),P(x*.96,yk-.040,zk-.004+(zf-zk)*.12,.0185,.0195,.0235),P(x*.96,.5*(yk+yf),.5*(zk+zf),.0155,.0165,.0205),P(x*.96,yf+.024,zf-.002,.0170,.0170,.0225),P(x*.96,yf,zf,.0200,.0195,.0250),P(x*.96,yf*.62,zf+.014,.0165,.0170,.0190),P(x*.96,yf*.40,zf+.024,.0185,.0195,.0195)],k=.02*h,up=(0,.1,1),w=[(0,wt[3]),(3.4,wt[3]),(4.6,wt[4]),(6,wt[4])],mir=True,tag='legH',m=5)
    hoof(a,x*.96*h,(zf+.030)*h,yf*.42*h,.0190*h*t*hs,wt[4],cloven)
def trunk(a,H,B,k=.04,w=None,m=10,tag='body',cap=(.9,.9)):
    """B: z,top,cy,bottom,halfwidth（H 的倍數）"""
    h=H;a.loft([(0,cy*h,z*h,rx*h,(t-cy)*h,(cy-b)*h) for z,t,cy,b,rx in B],k=k*h,w=w,cd=-1,tag=tag,m=m,cap=cap)
def joints(H,p):
    """p: 名稱 -> (父, (x,y,z) 倍數)"""
    return J2({b:(q[0],np.array(q[1])*H) for b,q in p.items()})
def ear(a,base,tip,side,wid,thick,w,k=.006,cup=.6,mir=True,bend=(0,0,0),n=5,tag='ear',rd=0):
    """耳：底、尖、耳面朝向（內側法線）、最大半寬、厚；內側挖凹"""
    b,t=np.array(base,float),np.array(tip,float);f=nrm(np.array(side,float));L=np.linalg.norm(t-b);P=[];Q=[]
    for i in range(n+1):
        s=i/n;c=b*(1-s)+t*s+np.array(bend,float)*np.sin(np.pi*s);r=wid*max(np.sin(np.pi*(.16+.84*s)**.80)**.8,.10) if not rd else wid*max(np.sin(np.pi*(.24+(.66 if rd==1 else .73)*s))**(.5 if rd==1 else .62),.10);P.append((*c,r,thick*(1-.5*s)+.001,thick*(1-.5*s)+.001));Q.append((*(c+f*(thick*1.05+r*.10)),r*.76*max(.05,1-.15*s),thick*cup*2.0,thick*cup*2.0))
    a.loft(P,k=k,up=f,w=w,mir=mir,tag=tag,m=4,cd=1,cap=(.6,.6));a.loft(Q[:-1],k=.004,op=1,up=f,mir=mir,m=4,cap=(.2,.6),tag='earin')
def eyes(a,p,g,r,prot=.0012,head='head',**kw):
    """p: 眼睛大約位置（x>0），g: 看出去的方向；找到表面後挖眼窩、放眼球"""
    for sd,lb in((1,'lidL'),(-1,'lidR')):
        m=np.array([sd,1,1.]);q=np.array(p,float)*m;d=nrm(np.array(g,float)*m);t=np.linspace(-.05,.05,400);P=q+d*t[:,None];f=a.ev(P);i=np.nonzero(f<0)[0];s=P[i.max()] if len(i) else q;c=s-d*(r-prot);a.ell(c,(r*1.03,)*3,k=.0012,op=1,tag='socket');a.eyes.append(dict(c=c,g=d,r=r,lidb=lb,**kw));a.J[lb]=(head,c)
def tagw(c,*t):return c.w[:,[i for i,x in enumerate(c.U) if c.a.meta[x]['tag'] in t]].sum(1)
def lids(a,c,d,r,sd=1,hi=30,lo=22,tilt=12,axis=.5,th=.22,k=.006,w='head',tag='lid',cd=None):
    """杏仁形眼皮：沿著眼球的薄殼，開口是兩個平面夾成的楔形"""
    e3=nrm(np.asarray(d,float));e1=nrm(np.cross([0,1.,0],e3));e2=np.cross(e3,e1);t=np.radians(tilt)*sd;e1,e2=e1*np.cos(t)+e2*np.sin(t),e2*np.cos(t)-e1*np.sin(t)
    h=r*.075;m=int(1.75*r/h);g=(np.arange(-m,m+1)*h).astype(np.float32);Z,Y,X=np.meshgrid(g,g,g,indexing='ij');A=axis*r
    def pl(yy,zz,s):v=np.array([yy,zz-A]);n=s*np.array([v[1],-v[0]])/np.linalg.norm(v);return -(Y*n[0]+(Z-A)*n[1])
    H,L_=np.radians(hi),np.radians(lo);op=np.minimum(pl(r*np.sin(H),r*np.cos(H),1),pl(-r*np.sin(L_),r*np.cos(L_),-1));S=np.sqrt(X*X+Y*Y+Z*Z)-(1+th)*r;kk=r*.16;q=np.maximum(kk-np.abs(S-op),0)/kk;G=np.maximum(S,op)+q*q*kk*.25
    R=np.stack([e1,e2,e3],1);a.scan(G.astype(np.float32),(g[0],)*3,h,c=c,R=R,sc=1.,k=k,w=w,tag=tag,cd=cd)
    q=np.maximum(kk-np.abs(np.sqrt(X*X+Y*Y+Z*Z)-1.04*r+op),0)/kk;a.scan((np.maximum(np.sqrt(X*X+Y*Y+Z*Z)-1.04*r,-op)+q*q*kk*.25).astype(np.float32),(g[0],)*3,h,c=c,R=R,sc=1.,k=.0010,op=1,tag='socket')
