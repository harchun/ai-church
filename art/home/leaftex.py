"""葉子、麥穗、瓜皮的貼圖（全部用算的）"""
import sys;sys.path.insert(0,'/home/claude/farm')
import numpy as np
from atlas import *
from scipy.ndimage import gaussian_filter as GF, distance_transform_edt as DT
from scipy.spatial import cKDTree
SS=2
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def seg(X,Y,a,b):
    ax,ay=a;bx,by=b;dx,dy=bx-ax,by-ay;t=np.clip(((X-ax)*dx+(Y-ay)*dy)/(dx*dx+dy*dy+1e-12),0,1);return np.hypot(X-ax-dx*t,Y-ay-dy*t),t
def leaf(w,h,skel,sub,teeth,k,base,vein,seed,view=(-.62,.62,-.12,1.1),net=900,bul=.9,edge=.05):
    """skel：[(起點,終點,起寬,終寬)]；sub：側脈 [(起點,終點,粗)]"""
    W,H=w*SS,h*SS;x0,x1,y0,y1=view;X,Y=np.meshgrid(x0+(x1-x0)*(np.arange(W)+.5)/W,y1-(y1-y0)*(np.arange(H)+.5)/H);R=np.random.default_rng(seed);wob_=fbm(W,H,7,3,seed)*.012;D=None
    for a,b,w0,w1 in skel:
        d,t=seg(X+wob_,Y+wob_,a,b);prof=w0+(w1-w0)*t;prof=prof*(1-.55*np.clip((t-.72)/.28,0,1)**2);d=d-prof;D=d if D is None else smin(D,d,k)
    if teeth: D=D+teeth*np.abs(((np.arctan2(X,Y+.1)*26+Y*9+fbm(W,H,5,2,seed+4)*2)%1)-.5)*2-teeth*.5
    al=np.clip(.5-D/(x1-x0)*W*.7,0,1);px=(x1-x0)/W;vn=np.zeros((H,W))
    for a,b,w0,w1 in skel: d,t=seg(X,Y,a,b);vn=np.maximum(vn,np.exp(-(d/(.011*(1.15-.8*t)))**2))
    v2=np.zeros((H,W))
    for a,b,q in sub: d,t=seg(X,Y,a,b);v2=np.maximum(v2,np.exp(-(d/(.0062*q*(1.2-.8*t)))**2)*.8)
    P=np.stack([R.uniform(x0,x1,net*2),R.uniform(y0,y1,net*2)],1);d,_=cKDTree(P).query(np.stack([X.ravel(),Y.ravel()],1),k=2);n3=np.exp(-((d[:,1]-d[:,0]).reshape(H,W)/.006)**2)*.35
    V=np.maximum(np.maximum(vn,v2),n3);far=np.minimum(DTv(np.maximum(vn,v2)>.45)*px,.06)/.06;hgt=bul*far**.7*.030-.012*V*(1)+.004*fbm(W,H,40,3,seed+1)
    col=np.array(base)[None,None]*(1+.22*fbm(W,H,5,4,seed+2)+.10*fbm(W,H,40,3,seed+3))[...,None]*(1+.30*far[...,None]-.12);m=np.clip(V*.9,0,1)[...,None];col=col*(1-m)+np.array(vein)*m
    e=np.clip(1+D/edge,0,1)*np.clip(-D*60,0,1);col=col*(1+.18*e[...,None]*np.array([1.5,1.1,.6]));nr=nfromh(GF(hgt,1.2)*W/(x1-x0)*1.0,1.)
    return srgb(np.clip(col,0,1)),nr,al
def DTv(m): return DT(~m)
def rotv(a,l): return (np.sin(a)*l,np.cos(a)*l)
def cucumber(w,h):
    sk=[];sb=[];R=np.random.default_rng(3)
    for a,l,q in ((0,.98,.44),(.92,.82,.38),(-.92,.82,.38),(1.80,.66,.32),(-1.80,.66,.32)):
        e=rotv(a,l);sk.append(((0,0),e,.06,q*.42));m=rotv(a,l*.55);sk.append((rotv(a,l*.25),m,q*.75,q));
        for k in range(5):
            t=.22+.15*k
            for s in (1,-1): p=rotv(a,l*t);d=rotv(a+s*.72,l*(.34-.05*k));sb.append((p,(p[0]+d[0],p[1]+d[1]),1))
    return leaf(w,h,sk,sb,.022,.14,(.052,.118,.016),(.155,.235,.062),5,view=(-1.06,1.06,-.72,1.24),bul=1.1)
def melon(w,h):
    sk=[((0,-.05),(0,.98),.045,.060)];sb=[]
    for y,a,l in ((.10,1.15,.56),(.36,.92,.50),(.62,.72,.32)):
        for s in (1,-1):
            d=rotv(s*a,l);p=(0,y);q=(p[0]+d[0],p[1]+d[1]);sk.append((p,q,.045,.062))
            for t,b,l2 in ((.46,.95,.115),(.56,-.90,.125),(.80,.70,.085),(.82,-.7,.08)): o=(p[0]+d[0]*t,p[1]+d[1]*t);e=rotv(s*a+s*b,l2);sk.append((o,(o[0]+e[0],o[1]+e[1]),.040,.050));
            for t in (.2,.35,.7,.9):
                o=(p[0]+d[0]*t,p[1]+d[1]*t)
                for b in (.8,-.8): e=rotv(s*a+b,.07);sb.append((o,(o[0]+e[0],o[1]+e[1]),.9))
    return leaf(w,h,sk,sb,0,.035,(.085,.150,.050),(.235,.300,.140),8,view=(-.62,.62,-.12,1.12),bul=.9)
def lentil(w,h):
    W,H=w*SS,h*SS;x0,x1,y0,y1=-.40,.40,-.05,1.15;X,Y=np.meshgrid(x0+(x1-x0)*(np.arange(W)+.5)/W,y1-(y1-y0)*(np.arange(H)+.5)/H);A=np.zeros((H,W));C=np.zeros((H,W,3));Hh=np.zeros((H,W));R=np.random.default_rng(2)
    d,t=seg(X,Y,(0,-.05),(.0,.88));m=np.clip((.012-d)*200,0,1);A=np.maximum(A,m);C+=m[...,None]*np.array([.12,.17,.05])
    for k in range(7):
        y=.10+.115*k
        for s in (1,-1):
            a=s*(1.05-.05*k)+R.normal()*.08;L=.30*(1-.04*k)*(.9+.2*R.random());yy=y+(.02 if s>0 else -.02);u=(X)*np.sin(a)+(Y-yy)*np.cos(a);v=X*np.cos(a)-(Y-yy)*np.sin(a);uu=u/L;wd=.062*np.sqrt(np.clip(uu*(1.06-uu)*4,0,1))*(1-.25*uu);m=np.clip((wd-np.abs(v))*160,0,1)*(uu>0)
            c=np.array([.085,.150,.030])*(.85+.3*R.random());c=c[None,None]*(1+.5*np.exp(-(v/.006)**2)[...,None]*.8+.15*np.sin(u*260+np.abs(v)*300)[...,None]*.3);A=np.maximum(A,m);C=C*(1-m[...,None])+c*m[...,None];Hh=np.where(m>.5,.02*(1-(v/np.maximum(wd,1e-3))**2)-.006*np.exp(-(v/.005)**2),Hh)
    for a,b in (((0,.88),(.05,1.0)),((.05,1.0),(.02,1.08)),((.02,1.08),(-.03,1.04)),((0,.9),(-.06,1.0))): d,t=seg(X,Y,a,b);m=np.clip((.0075-d)*260,0,1);A=np.maximum(A,m);C=C*(1-m[...,None])+np.array([.12,.17,.05])*m[...,None]
    C=np.where(A[...,None]>.02,C,np.array([.085,.150,.030]));return srgb(np.clip(C,0,1)),nfromh(GF(Hh,1)*W/(x1-x0),1.),A
def strip(w,h,kind):
    """長葉：v 由下往上。韭菜＝白到青綠；cer＝左半是莖、右半是葉（中性，顏色靠頂點）"""
    Y,X=np.mgrid[0:h,0:w];u=(X+.5)/w;v=1-(Y+.5)/h;n=fbm(w,h,w/4,2,3);ln=np.sin(u*w*.9+n*1.5)*.5+.5
    if kind=='lek':
        c=np.array([.62,.66,.42])*(1-np.clip(v/.22,0,1))[...,None]+np.clip(v/.22,0,1)[...,None]*(np.array([.085,.165,.070])*(1-v[...,None]*.25));c=c*(.86+.26*ln+.12*fbm(w,h,6,4,5))[...,None];c=c*(1-.10*np.exp(-((u-.5)/.04)**2))[...,None];t=np.clip((v-.965)/.035,0,1)[...,None];c=c*(1-t*.8)+np.array([.40,.33,.15])*t*.8
        return srgb(np.clip(c,0,1)),nfromh(ln*.5+2.0*np.abs(u-.5),1.0),np.ones((h,w))
    c=np.ones((h,w,3))*.42;c*=(.80+.34*ln+.16*fbm(w,h,5,4,6))[...,None];L=u<.42;nd=np.exp(-(((v*4)%1-.5)/.02)**2);c[L]*=(1-.35*nd[L])[...,None];mid=np.exp(-((u-.71)/.02)**2);c*=(1+.35*mid*(~L))[...,None];return srgb(np.clip(c,0,1)),nfromh(ln*.7-mid*1.2,1.),np.ones((h,w))
def rind(w,h):
    """西瓜皮：經線方向的深綠條紋，邊緣像水漬。上下是瓜蒂與瓜臍"""
    Y,X=np.mgrid[0:h,0:w];u=(X+.5)/w;v=(Y+.5)/h;n=fbm(w,h,10,5,3);n2=fbm(w,h,34,4,9);s=np.cos((u*9+.035*n+.010*n2)*2*np.pi);m=np.clip((s+.15+.75*n2*.5+.25*n)*2.4,0,1)
    a=np.array([.175,.255,.075])*(1+.30*n2[...,None]);b=np.array([.018,.050,.016])*(1+.35*n[...,None]);c=a*(1-m[...,None])+b*m[...,None];net=np.clip(1-np.abs(fbm(w,h,26,4,12))*9,0,1)*(1-m);c*=(1-.32*net)[...,None];p=np.clip((np.abs(v-.5)-.44)/.06,0,1)[...,None];c=c*(1-p*.6)+np.array([.24,.25,.09])*p*.6;return srgb(np.clip(c,0,1)),nfromh(n2*.25,1.),None
def cucskin(w,h):
    Y,X=np.mgrid[0:h,0:w];u=(X+.5)/w;v=(Y+.5)/h;n=fbm(w,h,8,4,5);st=np.clip(np.cos((u*10+.05*n)*2*np.pi)*.5+.5,0,1)**3*np.clip((v-.35)/.5,0,1);c=np.array([.028,.085,.018])*(1+.3*n[...,None]);c=c*(1-st[...,None]*.7)+np.array([.20,.28,.09])*st[...,None]*.7;R=np.random.default_rng(4);P=R.random((70,2));d=np.full((h,w),9.)
    for q in P:
        for dx in (-1,0,1): d=np.minimum(d,np.hypot((u-q[0]+dx)*w,(v-q[1])*h))
    b=np.exp(-(d/2.3)**2);c=c*(1+1.3*b[...,None]);return srgb(np.clip(c,0,1)),nfromh(b*2.6+st*.4,1.),None
def flower(s,pet,c0,c1,wd,ce,seed=1):
    S=s*SS;Y,X=np.mgrid[0:S,0:S];x=(X+.5)/S*2-1;y=1-(Y+.5)/S*2;r=np.hypot(x,y);a=np.arctan2(x,y);A=np.zeros((S,S));C=np.zeros((S,S,3));H=np.zeros((S,S))
    for k in range(pet):
        b=k/pet*2*np.pi;u=x*np.sin(b)+y*np.cos(b);v=x*np.cos(b)-y*np.sin(b);q=wd*np.sqrt(np.clip(u*(1.0-u)*4,0,1))*(.7+.5*u);m=np.clip((q-np.abs(v))*S*.35,0,1)*(u>0);ln=.5+.5*np.sin(v*70+np.sin(u*9)*1.5);c=(np.array(c0)*(1-u[...,None])+np.array(c1)*u[...,None])*(.82+.25*ln[...,None]);C=C*(1-m[...,None])+c*m[...,None];A=np.maximum(A,m);H=np.where(m>.5,.05*ln+.3*np.abs(v),H)
    m=np.clip((.17-r)*S*.3,0,1)[...,None];C=C*(1-m)+np.array(ce)*m;C=np.where(A[...,None]>.02,C,np.array(c0));return srgb(np.clip(C,0,1)),nfromh(GF(H,1)*6,1.),np.maximum(A,m[...,0])
def litter(s,n,seed):
    """地上的枯葉與塵土：邊緣散開"""
    R=np.random.default_rng(seed);S=s*SS;Y,X=np.mgrid[0:S,0:S];x=(X+.5)/S*2-1;y=(Y+.5)/S*2-1;r=np.hypot(x,y);d=fbm(S,S,7,5,seed);A=np.clip((.86-r+d*.55)*1.5,0,1)**1.5*(.72+.22*fbm(S,S,30,4,seed+1));C=np.array([.215,.165,.110])*(1+.35*fbm(S,S,22,5,seed+2))[...,None];H=fbm(S,S,40,4,seed+3)*.25
    for i in range(n):
        q=np.sqrt(R.random())*.80;a=R.random()*6.28;cx,cy=np.cos(a)*q,np.sin(a)*q;b=R.random()*6.28;L=.07+.09*R.random();u=((x-cx)*np.cos(b)+(y-cy)*np.sin(b))/L;v=(-(x-cx)*np.sin(b)+(y-cy)*np.cos(b))/L;wd=.42*np.sqrt(np.clip((1-u*u),0,1))*(1-.35*u);m=np.clip((wd-np.abs(v))*L*S*.35,0,1);sh=np.clip((wd+.20-np.hypot(0,np.abs(v+.10)))*2,0,1)*(np.abs(u)<1.05);C=C*(1-.35*sh[...,None]);c=np.array([[.30,.17,.06],[.22,.115,.045],[.36,.25,.10],[.16,.10,.05]][R.integers(4)])*(.7+.6*R.random());c=c[None,None]*(1+.35*np.cos(v*9+u*5)[...,None]*.5-.35*np.exp(-(v/.05)**2)[...,None]);C=C*(1-m[...,None])+c*m[...,None];A=np.maximum(A,m*.98);H=np.where(m>.5,.5+.25*np.abs(v),H)
    return srgb(np.clip(C,0,1)),nfromh(GF(H,1)*3.,1.),A
def web(s,seed=3):
    """蜘蛛網：掛在牆角，原點在左下"""
    R=np.random.default_rng(seed);S=s*SS;Y,X=np.mgrid[0:S,0:S];x=(X+.5)/S;y=1-(Y+.5)/S;A=np.zeros((S,S));o=(.02,.02);an=np.linspace(.04,np.pi/2-.04,9)+R.normal(size=9)*.03;L=.78+.20*R.random(9)
    for a,l in zip(an,L): d,t=seg(x,y,o,(np.cos(a)*l,np.sin(a)*l));A=np.maximum(A,np.exp(-(d*S/1.5)**2)*.95)
    for k in range(13):
        r=.10+.064*k+.02*R.random()
        for i in range(8):
            if R.random()<.14: continue
            p,q=r*(.92+.12*R.random()),r*(.92+.12*R.random());a=(np.cos(an[i])*p,np.sin(an[i])*p);b=(np.cos(an[i+1])*q,np.sin(an[i+1])*q)
            if p>L[i] or q>L[i+1]: continue
            m=((a[0]+b[0])/2*.94,(a[1]+b[1])/2*.94)
            for e,f in ((a,m),(m,b)): d,t=seg(x,y,e,f);A=np.maximum(A,np.exp(-(d*S/1.35)**2)*.7)
    A=np.clip(A+.05*np.clip(1-np.hypot(x,y)*1.1,0,1),0,1);return srgb(np.ones((S,S,3))*.62),None,A
if __name__=='__main__':
    from PIL import Image
    L=[cucumber(384,384),melon(384,384),lentil(256,384),strip(128,384,'lek'),strip(128,384,'cer'),rind(384,256),cucskin(128,256),flower(128,5,(.62,.36,.02),(.85,.62,.05),.36,(.55,.25,.02)),litter(256,26,4),web(256)];im=Image.new('RGB',(2100,820),(90,110,140));x=0
    for c,n,a in L:
        h,w=c.shape[:2];a=np.ones((h,w)) if a is None else a;I=Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)).convert('RGBA');I.putalpha(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)));I=I.resize((int(400*w/h),400)) if h!=400 else I;im.paste(I,(x%2100,0 if x<2100 else 410),I);N=Image.fromarray((np.clip(n if n is not None else np.ones((h,w,3))*.5,0,1)*255).astype(np.uint8)).resize((I.width,400));im.paste(N,(x%2100,410));x+=I.width+6
        if x>1900: break
    im.save('/tmp/leaf.jpg',quality=90)
