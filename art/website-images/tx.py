# 網站用的紋理：深色石牆、淺色牆面、灰紙、撕紙邊、金箔、橄欖枝線稿、雕花石龕
import sys;sys.path[:0]=['/home/claude/cg']
from hm import *
O='/home/claude/pub/s/u/';import os;os.makedirs(O,exist_ok=True)
def fbm(H,W,b=2.2,seed=0,lo=1,hi=1e9,ax=1.,ay=1.):
    r=np.random.RandomState(seed);f=np.fft.rfft2(r.randn(H,W));ky=np.fft.fftfreq(H)[:,None]*H*ay;kx=np.fft.rfftfreq(W)[None]*W*ax;k=np.hypot(kx,ky);k[0,0]=1e9;f*=k**(-b/2)*(k>=lo)*(k<=hi);a=np.fft.irfft2(f,(H,W));return ((a-a.mean())/a.std()).astype(np.float32)
def wrapsob(h):
    return (np.roll(h,-1,1)-np.roll(h,1,1))/2,(np.roll(h,-1,0)-np.roll(h,1,0))/2
def lit(h,s,L=(-.5,-.62,.6)):
    gx,gy=wrapsob(h*s);n=1/np.sqrt(gx*gx+gy*gy+1);l=np.array(L)/np.linalg.norm(L);return np.clip((-gx*l[0]-gy*l[1]+l[2])*n,0,1)
def save(n,a,q=86,al=None):
    a=np.clip(a,0,255).astype(np.uint8);i=Image.fromarray(a)
    if al is not None:i=i.convert('RGBA');i.putalpha(Image.fromarray(np.clip(al*255,0,255).astype(np.uint8)))
    i.save(O+n+'.webp',quality=q,method=6,alpha_quality=90);print(n,i.size,os.path.getsize(O+n+'.webp')//1024,'KB')
def rgb(v,c0,c1): v=v[...,None];return np.array(c0)*(1-v)+np.array(c1)*v
W=1024
def dark():
    h=fbm(W,W,2.5,1,3)*1.0+np.maximum(0,fbm(W,W,2.2,2,9))*.55+fbm(W,W,1.5,3,60)*.10;s=lit(h,5.2);s=(s-s.mean())/s.std();t=fbm(W,W,2.6,4,1,14)*.5;v=np.clip(.5+s*.105+t*.10,0,1);save('dark',rgb(v,(17,15,14),(47,43,40)),84)
def grey():
    h=fbm(W,W,2.2,11,4)*.6+fbm(W,W,1.25,12,50)*.22;s=lit(h,2.2);s=(s-s.mean())/s.std();t=fbm(W,W,2.6,14,1,12);v=np.clip(.5+s*.07+t*.075,0,1);save('grey',rgb(v,(181,178,172),(221,219,214)),84)
def plaster():
    H,W2=1100,2400;h=fbm(H,W2,2.4,21,3)*.8+fbm(H,W2,1.4,22,50)*.12;s=lit(h,2.);s=(s-s.mean())/s.std();t=fbm(H,W2,2.7,24,1,10);return np.clip(.62+s*.045+t*.10,0,1)
def tear(n,seed,up,H=150,W2=2400):
    """撕邊：<n>m = 下面那張紙的遮罩；<n> = 毛邊與落影（透明底）"""
    y=np.arange(H,dtype=np.float32)[:,None]
    def line(sd,a,b):
        e=np.zeros(W2);x=np.arange(W2)/W2*2*np.pi
        for k in range(1,420): e+=np.cos(x*k+np.random.RandomState(sd*1000+k).rand()*6.283)*k**-1.18*(1.+.9*(k>20)*np.sin(x*3+sd)**2)
        e-=e.mean();e/=np.abs(e).max();return a+b*e
    e=line(seed,74,46);w=5+4.5*np.abs(line(seed+5,0,1))+4*np.maximum(0,line(seed+9,0,1));fib=1+fbm(H,W2,1.2,seed+4,80)*.035
    cov=lambda d:np.clip(d/1.5+.5,0,1).astype(np.float32)
    if up:   # 淺紙在上：毛邊在線下，影子再往下
        rim=cov(y-e[None]+1)*cov((e+w)[None]-y);sh=np.clip(1-(y-(e+w)[None])/30,0,1)**2*.62*(y>(e+w)[None]-2);msk=cov(y-(e+w*.5)[None])
    else:    # 灰紙從下面疊上來：毛邊在線上，影子往上淡
        rim=cov((e)[None]-y+1)*cov(y-(e-w)[None]);sh=np.clip(1-((e-w)[None]-y)/22,0,1)**2*.55*(y<(e-w)[None]+2);msk=cov(y-(e-w*.5)[None])
    c=np.array([250,248,245.]);a=(c[None,None]*fib[...,None])*rim[...,None];al=np.maximum(rim,sh*(1-rim));save(n,a/np.maximum(np.maximum(rim,1e-3)[...,None],1e-3)*(rim[...,None]>.02),86,al)
    save(n+'m',np.full((H,W2,3),255,np.uint8),60,msk)
def foil():
    H,W2=180,560;h=fbm(H,W2,2.1,31,3)*.8+np.abs(fbm(H,W2,2.2,32,5))*-.7+fbm(H,W2,1.3,33,40)*.10;s=lit(h,2.6,(-.45,-.7,.42));s=(s-s.min())/(np.ptp(s));t=fbm(H,W2,2.4,34,1,9);v=np.clip(s*.92+t*.09,0,1);K=np.array([[104,66,22],[160,110,42],[206,154,72],[233,192,110],[253,232,172]],float);i=v*4;k=np.clip(i.astype(int),0,3);f=(i-k)[...,None];c=K[k]*(1-f)+K[k+1]*f;sp=np.random.RandomState(5).rand(H,W2)>.9990;g=blur(sp.astype(np.float32),1.3)*9;save('foil',c+g[...,None]*np.array([120,105,70]),90)
def frame(n,W,H,seed,arch=True):
    """雕花石龕：四角葡萄藤，中間凹進去的拱"""
    Y,X=np.mgrid[0:H,0:W].astype(np.float32);u=W/900.;z=np.full((H,W),1.,np.float32);bd=np.minimum(np.minimum(X,W-1-X),np.minimum(Y,H-1-Y));z-=.55*(1-np.clip(bd/(9*u),0,1))**2
    def groove(i,w,a): return -a*np.exp(-((bd-i)/w)**2)
    z+=groove(26*u,4*u,.35)+groove(44*u,3*u,.22)
    # 中間的拱形
    s,c=canvas(W,H);c.set_source_rgba(0,0,0,1);m=84*u;x0,x1,y0,y1=m,W-m,m,H-m;R=(x1-x0)/2
    if arch: c.move_to(x0,y1);c.line_to(x0,y0+R*.92);c.curve_to(x0,y0+R*.36,x0+R*.44,y0,(x0+x1)/2,y0);c.curve_to(x1-R*.44,y0,x1,y0+R*.36,x1,y0+R*.92);c.line_to(x1,y1);c.close_path();c.fill()
    else:
        k=120*u;c.move_to(x0+k,y0);c.line_to(x1-k,y0);c.curve_to(x1-k,y0+k*.62,x1-k*.62,y0+k,x1,y0+k);c.line_to(x1,y1-k);c.curve_to(x1-k*.62,y1-k,x1-k,y1-k*.62,x1-k,y1);c.line_to(x0+k,y1);c.curve_to(x0+k,y1-k*.62,x0+k*.62,y1-k,x0,y1-k);c.line_to(x0,y0+k);c.curve_to(x0+k*.62,y0+k,x0+k,y0+k*.62,x0+k,y0);c.close_path();c.fill()
    A=arr(s);ins=dist(A);out=dist(1-A);rec=np.clip(ins/(16*u),0,1);z=np.where(A>.5,1-1.25*(rec*rec*(3-2*rec)),z);z+=.42*np.sqrt(np.clip(1-((out-13*u)/(9*u))**2,0,1))*(A<.5)
    # 角落的藤
    s,c=canvas(W,H);c.set_source_rgba(0,0,0,1);c.set_line_cap(1);rg=np.random.RandomState(seed)
    def scroll(px,py,a0,dr,size,depth=0):
        """捲草：往內捲的一條莖，外側長葉，末端一串葡萄"""
        x,y,a=px,py,a0;n=46;P=[]
        for i in range(n):
            t=i/n;st=size*.030*(1-t*.62);a+=dr*(.055+.17*t*t);x+=math.cos(a)*st;y+=math.sin(a)*st;P.append((x,y,a,t))
        for (xa,ya,_,ta),(xb,yb,_,_) in zip(P,P[1:]): c.set_line_width(size*.036*(1-ta*.45));c.move_to(xa,ya);c.line_to(xb,yb);c.stroke()
        for i in range(5,n-6,6):
            x_,y_,a_,t=P[i]
            for q,ln in ((-.95*dr,.24),(-.45*dr,.17)): leaf(c,x_,y_,a_+q*1.05,size*ln*(1-t*.35),size*ln*.50*(1-t*.3))
        x_,y_,a_,_=P[-1]
        for i,(dx,dy) in enumerate([(0,0),(.055,.02),(-.05,.03),(.0,.058),(.055,.075),(-.045,.085),(.005,.115)]): c.arc(x_+dx*size,y_+dy*size,size*.031,0,6.3);c.fill()
        return P
    zone=(A<.5)&(out>30*u)&(bd>56*u);g=min(1.,H/W*.9)*1.0
    base=min(R*.92,(H-2*m)*.42)
    def corner(cx,cy,sx,sy,S):
        c.save();c.translate(cx,cy);c.scale(sx,sy);scroll(0,0,.18,1,S);scroll(0,0,math.pi/2-.18,-1,S);
        for q in (.35,.785,1.22): leaf(c,0,0,q,S*.34,S*.13)
        c.restore()
    S=(250 if arch else 215)*u
    e=62*u
    for sx,cx in ((1,e),(-1,W-e)):
        corner(cx,e,sx,1,S)
        if not arch: corner(cx,H-e,sx,-1,S)
    V=arr(s)*zone;z+=bevel(V,8*u)*.62+0
    if arch:
        for q in range(9):
            pass
    er=fbm(H,W,2.3,seed+3,4)*.050+np.minimum(0,fbm(H,W,2.4,seed+4,8)+1.6)*.20+fbm(H,W,1.4,seed+5,60)*.020;z=blur(z,1.2*u)+er
    gx=cv2.Sobel(z*15*u,cv2.CV_32F,1,0,ksize=3)/8;gy=cv2.Sobel(z*15*u,cv2.CV_32F,0,1,ksize=3)/8;nn=1/np.sqrt(gx*gx+gy*gy+1);l=np.array([-.42,-.68,.60]);l/=np.linalg.norm(l);df=np.clip((-gx*l[0]-gy*l[1]+l[2])*nn,0,1);l2=np.array([.6,-.2,.5]);l2/=np.linalg.norm(l2);d2=np.clip((-gx*l2[0]-gy*l2[1]+l2[2])*nn,0,1);hv=l+np.array([0,0,1]);hv/=np.linalg.norm(hv);sp=np.clip((-gx*hv[0]-gy*hv[1]+hv[2])*nn,0,1)**34
    ao=np.clip(1-np.clip(blur(z,9*u)-z,0,1)*1.5,.18,1)*np.clip(1-np.clip(blur(z,30*u)-z,0,1)*.9,.30,1);v=(df*.66+d2*.12+.10)*ao;top=1.12-.42*(Y/H);v=v*top*np.where(A>.5,.62,1.)
    col=np.stack([v*92,v*88,v*84],-1)+sp[...,None]*ao[...,None]*np.array([34,31,27]);save(n,col,86)
def olive(n,W,H,seed,pts):
    """線稿橄欖枝：葉脈用細線，像銅版畫"""
    s=C.ImageSurface(C.FORMAT_A8,W,H);c=C.Context(s);c.set_source_rgba(0,0,0,1);c.set_line_cap(1);rg=np.random.RandomState(seed)
    from scipy.interpolate import CubicSpline
    P=np.array(pts,float)*[W,H];t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];cs=CubicSpline(t,P);T=t[-1]
    for o in (-1,1):
        for i in range(200):
            u0,u1=i/200*T,(i+1)/200*T;p,q=cs(u0),cs(u1);d=q-p;nrm=np.array([-d[1],d[0]])/(np.hypot(*d)+1e-9);w=(5.5*(1-i/215)+1.0)*W/520;c.set_line_width(1.5*W/520);c.move_to(*(p+nrm*w*o*.5));c.line_to(*(q+nrm*w*o*.5));c.stroke()
    def lf(x,y,a,L,w):
        k=W/520;N=26;tt=np.linspace(0,1,N);up=np.sin(np.pi*tt**.86)*w*.5;bend=np.sin(np.pi*tt)*L*.05;ca,sa=math.cos(a),math.sin(a);R=lambda px,py:(x+px*ca-py*sa,y+px*sa+py*ca)
        c.set_operator(C.OPERATOR_CLEAR);c.move_to(*R(0,0));[c.line_to(*R(L*q,b+v)) for q,b,v in zip(tt,bend,up)];[c.line_to(*R(L*q,b-v)) for q,b,v in zip(tt[::-1],bend[::-1],up[::-1])];c.close_path();c.fill();c.set_operator(C.OPERATOR_OVER)
        c.set_line_width(1.55*k);c.move_to(*R(0,0));[c.line_to(*R(L*q,b+v)) for q,b,v in zip(tt,bend,up)];c.stroke();c.move_to(*R(0,0));[c.line_to(*R(L*q,b-v)) for q,b,v in zip(tt,bend,up)];c.stroke();c.set_line_width(1.2*k);c.move_to(*R(0,0));[c.line_to(*R(L*q,b)) for q,b in zip(tt,bend)];c.stroke()
        c.set_line_width(.62*k);n=int(L/(3.3*k))
        for i in range(1,n):
            q=i/n;v=math.sin(math.pi*q**.86)*w*.5;b=math.sin(math.pi*q)*L*.05;z=.90-.30*rg.rand();c.move_to(*R(L*q,b));c.line_to(*R(min(L,L*q+v*.9),b+v*z));c.stroke()
            if i%2==0: c.move_to(*R(L*q,b));c.line_to(*R(min(L,L*q+v*.9),b-v*(.45+.2*rg.rand())));c.stroke()
    n_=15
    for i in range(n_):
        q=.07+.90*i/(n_-1);p=cs(q*T);d=cs(min(T,q*T+2))-cs(q*T-2);a=math.atan2(d[1],d[0]);k=W/520;L=(118-46*q)*k*(.86+.28*rg.rand());w=L*.235
        for sd in (-1,1): lf(p[0],p[1],a+sd*(.72-.25*q)+rg.randn()*.10,L*(.9+.2*rg.rand()),w)
        if i in (3,6,8,11):
            sd=-1 if i%2 else 1;b=a+sd*1.35;x,y=p[0]+math.cos(b)*34*k,p[1]+math.sin(b)*34*k;c.set_line_width(1.3*k);c.move_to(*p);c.line_to(x,y);c.stroke();r=12*k;c.set_operator(C.OPERATOR_CLEAR);c.save();c.translate(x,y);c.rotate(b);c.scale(1.35,1);c.arc(r*.7,0,r,0,6.3);c.fill();c.restore();c.set_operator(C.OPERATOR_OVER);c.set_line_width(1.5*k);c.save();c.translate(x,y);c.rotate(b);c.scale(1.35,1);c.arc(r*.7,0,r,0,6.3);c.restore();c.stroke()
            for j in range(6): t0=.4+j*.16;c.set_line_width(.7*k);c.save();c.translate(x,y);c.rotate(b);c.scale(1.35,1);c.arc(r*.7,0,r*(1-j*.13),t0,t0+1.5-j*.12);c.restore();c.stroke()
    p=cs(T);d=cs(T)-cs(T-3);lf(p[0],p[1],math.atan2(d[1],d[0]),70*W/520,17*W/520)
    a=arr(s);save(n,np.full((H,W,3),(92,87,80),np.uint8),80,a*.62)
if __name__=='__main__':
    for n in sys.argv[1].split(','):
        if n=='tears': tear('tear1',41,True);tear('tear2',57,False)
        elif n=='frames': frame('fr1',900,1440,71,True);frame('fr2',1100,820,83,False)
        elif n=='olives': olive('ol1',560,760,5,[(.93,.97),(.62,.70),(.38,.42),(.20,.07)]);olive('ol2',640,820,9,[(.05,.95),(.40,.72),(.66,.42),(.80,.08)])
        else: globals()[n]()
