from rel import *
from core import noise as _ns
def rs_(k):return np.random.RandomState(k)
def rock(seed,r=(1,1,1),amp=.28,n=150,f=1.6):
    V,Fc=sph((0,0,0),1,n);d=_ns((V*f+seed*7.3).astype(np.float32),1.,4);d2=_ns((V*f*3.1+seed*3.1).astype(np.float32),1.,3);V=V*(1+amp*d+amp*.45*d2)[:,None]*np.array(r);return V,Fc
def star(R=.05,k=8,h=.35,r=.38):
    a=np.arange(2*k)*np.pi/k+np.pi/2;q=np.where(np.arange(2*k)%2==0,R,R*r);P=np.c_[np.cos(a)*q,np.sin(a)*q,np.zeros(2*k)];V=np.r_[P,[[0,0,R*h]]];return V,np.array([[i,(i+1)%(2*k),2*k] for i in range(2*k)])
def wings(open_=1.,sc=1.):
    """一對翅膀，肩點在原點，背向 -z"""
    L=[]
    for s in(-1,1):
        P=spl([(0,0,0),(.16,.20,-.05),(.36,.30,-.10),(.56,.24,-.16),(.68,.10,-.2)],40);P=P*np.array([s*open_,1,1]);L.append(tube(P,np.linspace(.035,.016,40),10))
        def row(n,u0,u1,l0,l1,w,a0,a1,z):
            for i in range(n):
                u=u0+(u1-u0)*i/(n-1);p=P[int(u*39)];l=l0+(l1-l0)*i/(n-1);a=a0+(a1-a0)*i/(n-1);R=rz(s*a)@rx(-.06);m=leaf(5,w,1.,.06,.35);L.append(put((m[0]*np.array([1,l,l]),m[1]),1.,R,p+np.array([0,0,z+.0015*i])))
        row(11,.30,1.,.52,.60,.045,-3.0,-2.15,.0);row(9,.02,.55,.42,.50,.045,-3.25,-2.9,.004);row(11,.10,.97,.26,.24,.036,-3.15,-2.2,.020);row(12,.05,.95,.13,.12,.028,-3.1,-2.2,.034)
    return put(cat(L),sc)
def angel(kind,ps,hold=None,open_=1.,sw=1.05):
    o,F,J,M=person(kind,*ps);b=M['body'];c=b[:3,:3]@np.array([0,1.40-HY,-.11])+b[:3,3];w=wings(open_,sw);return cat([(o,F),put(w,1.,b[:3,:3],c)])
def hand(J,M,s='FR',d=.27):return M[s+'l'][:3,:3]@np.array([0,-d,.02])+J[s+'l']
def tablets():
    L=[]
    for s in(-1,1):
        w,h,d=.15,.22,.035;L.append(box((s*w/2*1.02,h/2,0),(w,h,d)));a=np.linspace(0,np.pi,24);P=np.stack([np.stack([s*w/2*1.02+np.cos(a)*w/2*k,h+np.sin(a)*w/2*k,np.full(24,d/2)],-1) for k in(0,.5,1)]);L.append(grid(P));
        for i in range(5):L.append(box((s*w/2*1.02,h*.95-i*.04,d/2+.003),(w*(.7 if i%2 else .62),.010,.008)))
    return cat(L)
def lyre(sc=.30):
    L=[tube(spl([(0,0,0),(-.16,.06,0),(-.20,.24,0),(-.15,.42,0),(-.21,.56,0)],30),.018,10),tube(spl([(0,0,0),(.16,.06,0),(.20,.24,0),(.15,.42,0),(.21,.56,0)],30),.018,10),tube([(-.23,.50,0),(.23,.50,0)],.015,10),box((0,.05,0),(.24,.11,.06))]
    for i in range(7):x=-.09+i*.03;L.append(tube([(x,.06,.035),(x*1.25,.50,.015)],.0035,5))
    return put(cat(L),sc/.56)
def palm(seed=1,h=1.,n=15,fr=.5):
    r=rs_(seed);P=spl([(0,0,0),(.03,h*.35,0),(.0,h*.7,0),(.05,h,0)],40);L=[tube(P,np.linspace(.05,.032,40)*(1+.16*(np.arange(40)%2)),12)];c=P[-1]
    for i in range(n):
        a=i/n*2*np.pi+r.uniform(-.1,.1);e=r.uniform(-.1,.75);d=np.array([np.cos(a)*np.cos(e),np.sin(e)*.9+.25,np.sin(a)*np.cos(e)]);Q=spl([c,c+d*fr*.45+np.array([0,.06,0]),c+d*fr*.85+np.array([0,-.02,0]),c+d*fr*1.05+np.array([0,-.20,0])],22);L.append(tube(Q,np.linspace(.008,.003,22),5));t=np.gradient(Q,axis=0)
        for j in range(3,22):
            u=t[j]/np.linalg.norm(t[j]);sd=np.cross(u,[0,1,0]);sd/=np.linalg.norm(sd)+1e-9
            for s in(-1,1):
                y=u*.45+sd*s*.9+np.array([0,-.35,0]);y/=np.linalg.norm(y);z=np.cross(sd*s,y);z/=np.linalg.norm(z)+1e-9;x=np.cross(y,z);L.append(put(leaf(3,.10,1,.1,.2),fr*.30*np.sin(np.pi*(j/24)**.8)+.02,np.c_[x,y,z],Q[j]))
    return cat(L)
def tree(seed,h=.6,r=.32,n=700,size=.055,trunk=.05,fruit=0,twist=1.):
    q=rs_(seed);L=[];P=spl([(0,0,0),(.03*twist,h*.25,.0),(-.035*twist,h*.5,.01),(.015,h*.72,0)],30);a=np.linspace(0,7,30)
    for k in range(3):L.append(tube(P+np.c_[np.cos(a+k*2.09)*trunk*.42,np.zeros(30),np.sin(a+k*2.09)*trunk*.42],np.linspace(trunk*.85,trunk*.42,30),12))
    for k in range(5):b=k*1.257+q.uniform(-.3,.3);L.append(tube(spl([(0,.02,0),(np.cos(b)*trunk*1.6,.012,np.sin(b)*trunk*1.6),(np.cos(b)*trunk*3,-.02,np.sin(b)*trunk*3)],10),np.linspace(trunk*.5,trunk*.1,10),8))
    B=[(0,h*.98,0,r*.62)]
    for k in range(8):
        b=k/8*2*np.pi+q.uniform(-.2,.2);x,y=np.cos(b)*r*.66,h*.95+np.sin(b)*r*.46;B.append((x,y,.02*np.sin(k*3),r*q.uniform(.34,.44)));L.append(tube(spl([P[-1],(x*.5,(y+P[-1][1])/2+.01,0),(x,y,0)],12),np.linspace(trunk*.4,trunk*.12,12),8))
    L.append(foliage(B,n,size,q))
    for i in range(fruit):b=q.uniform(0,6.28);k=np.sqrt(q.uniform(0,1));L.append(sph((np.cos(b)*r*.95*k,h*.95+np.sin(b)*r*.75*k,r*.62*(1-.55*k*k)+.03),.026,14))
    return cat(L)
def cypress(seed,h=.6,r=.09):
    q=rs_(seed);B=[(0,h*(.12+.8*i/9),0,r*np.sin(np.pi*(.18+.80*i/9)**.8)*1.02+.008) for i in range(10)];return cat([tube([(0,-.02,0),(0,h*.2,0)],.018,8),foliage(B,420,.045,q,leaf(5,.16,1,.08,.2))])
def cloud(C,rz_=.7):
    L=[]
    for i,(x,y,r) in enumerate(C):
        L.append(sph((x,y,0),(r,r*.86,r*rz_),72));a=np.linspace(0,2.6*np.pi,60);q=r*.80*(1-a/a[-1]*.80);s=1 if i%2 else -1;px=np.cos(a*s+i)*q;py=np.sin(a*s+i)*q*.86;pz=r*rz_*np.sqrt(np.maximum(0,1-(px/r)**2-(py/(r*.86))**2));L.append(tube(np.c_[x+px,y+py,pz],np.linspace(r*.055,r*.02,60),8))
    return cat(L)
def train(n=26,l=1.15):
    L=[];q=rs_(3)
    for i in range(n):
        a=(i/(n-1)-.5);e=np.array([a*.55,-.10+.10*np.cos(a*3)-.05*(i%2),-l*(1-.18*(i%3))]);P=spl([(a*.06,.0,0),(a*.25,.05,-l*.35),tuple(e)],14);L.append(tube(P,.006,5));L.append(sph(e+np.array([0,.008,.02]),(.034,.014,.052),12));L.append(sph(e+np.array([0,.022,.02]),(.015,.010,.022),10))
        for k in range(4,13):
            for s in(-1,1):L.append(put(leaf(3,.10,1,.1,.1),.075,np.c_[[0,0,1.],[s*.8,.1,-.6],[0,1.,0]],P[k]))
    return cat(L)
def peacock(yaw_=0):
    o,f,J,M=animal('peacock');return cat([(o,f),put(train(),1.0,rx(-.10),J['tail1'] if 'tail1' in J else J['hips'])])
def arkship(nu=360,nv=130):
    u=np.linspace(-1,1,nu)[None,:];v=np.linspace(0,1,nv)[:,None];L=1.;sh=.055*np.abs(u)**2.4;b=.17*np.maximum(0,1-np.abs(u)**3.2)**.55*(.30+.70*v**.55);x=u*L*.5*(.90+.10*v);y=v*(.235+sh);g=np.abs(((v*10)%1)-.5)*2;gr=np.clip((g-.86)/.14,0,1);z=b-.006*gr;jt=np.abs((((u*9+np.floor(v*10)*.37)%1)-.5))*2;z=z-.0035*np.clip((jt-.97)/.03,0,1)*np.ones_like(v);P=np.stack([x*np.ones_like(v),y*np.ones_like(u),z],-1);M=[grid(P)]
    rim=np.stack([u[0]*L*.5*1.0,.235+sh[0]+.006,(.17*np.maximum(0,1-np.abs(u[0])**3.2)**.55)+.008],-1);M.append(tube(rim[2:-2],.011,8))
    for s in(-1,1):M.append(tube(spl([(s*.45,.0,.0),(s*.475,.10,.02),(s*.497,.24,.02),(s*.515,.345,.0)],20),np.linspace(.014,.018,20),10))
    # 船屋
    for i in range(7):M.append(box((0,.262+i*.0185,.03),(.62,.0165,.20)))
    for i in range(9):M.append(box((-.28+i*.07,.325,.137),(.026,.030,.012)))
    for s in(-1,1):# 屋頂
        for i in range(6):t=i/6;M.append(box((0,.398+t*.055,(.135-t*.125) if s>0 else -.05),(.68,.013,.045),rx(.42 if s>0 else -.42)))
    M.append(tube([(-.34,.458,.0),(.34,.458,.0)],.010,8))
    for i in range(12):M.append(tube(spl([(-.42+i*.0765,.012,.17*max(0,1-abs((-.42+i*.0765)*2)**3.2)**.55*.40),(-.42+i*.0765,.12,.17*max(0,1-abs((-.42+i*.0765)*2)**3.2)**.55*.80),(-.42+i*.0765,.235,.17*max(0,1-abs((-.42+i*.0765)*2)**3.2)**.55*1.0)],10),.0065,6))
    return cat(M)
def fish(l=.12):
    n=24;t=np.linspace(0,1,n);r=np.sin(np.pi*t**.72)**.9*.30;a=np.linspace(0,2*np.pi,17);P=np.stack([(t[:,None]-.5)*np.ones(17),r[:,None]*np.cos(a)*.62,r[:,None]*np.sin(a)*.4],-1);L=[grid(P)]
    for s in(-1,1):L.append(put(leaf(5,.22,.34,.05,.2),1,rz(-np.pi/2-s*.55),(.44,0,0)))
    L.append(put(leaf(5,.3,.24,.1,.2),1,rz(-.6),(-.05,.17,.02)));L.append(sph((-.36,.045,.085),.026,10));return put(cat(L),l)
def curl(x,y,r,s=1,turns=1.6,w=.016):
    a=np.linspace(0,turns*2*np.pi,60);q=r*(1-a/a[-1]*.86);return tube(np.c_[x+s*np.cos(a+1.2)*q,y+np.sin(a+1.2)*q,.01+.02*a/a[-1]],np.linspace(w,w*.35,60),8)
def grapes(seed,l=.2,r=.017):
    q=rs_(seed);L=[]
    for i in range(46):t=q.uniform(0,1);w=l*.34*(1-t)**.7*np.sqrt(q.uniform(0,1));a=q.uniform(0,6.28);L.append(sph((np.cos(a)*w,-t*l,np.sin(a)*w*.8),r,12))
    return cat(L)
def vleaf(sc=.1):
    """葡萄葉：五裂、鋸齒、葉脈"""
    a=np.linspace(-np.pi,np.pi,181);lb=((0,1.,.72),(1.12,.88,.62),(-1.12,.88,.62),(2.15,.62,.55),(-2.15,.62,.55));r=np.full_like(a,.16);vn=np.zeros_like(a)
    for c,l,w in lb:
        d=np.abs(a-c);r=np.maximum(r,l*np.clip(1-(d/w)**1.25,0,1)**.62);vn=np.maximum(vn,np.exp(-(d/.055)**2))
    r=np.maximum(r,.42*np.clip(1.25-(np.abs(a)/2.7)**6,0,1));r=r*(1+.055*np.abs(np.sin(a*11)))
    k=np.linspace(0,1,14)[:,None];z=.16*k-.20*k**2*(1+.35*np.cos(a*5))+.045*vn*(1-k**2*.7)+.03*np.cos(k*26+np.abs(a)*5)*k*.35;P=np.stack([np.sin(a)*r*k,np.cos(a)*r*k,z],-1);return put(grid(P),sc)
def swaddle():
    L=[];P=spl([(0,0,0),(.12,.012,0),(.28,.008,0),(.36,0,0)],40);L.append(tube(P,.052*np.sin(np.pi*np.linspace(.18,.93,40))**.6*(1+.07*(np.arange(40)%5==0)),16));L.append(sph((-.045,.015,.0),(.045,.05,.047),20));return cat(L)
def hay(seed,w,h,n=160,d=.1):
    q=rs_(seed);L=[]
    for i in range(n):x=q.uniform(-w/2,w/2);y=q.uniform(0,h);a=q.normal(0,1.0);l=q.uniform(.05,.12);L.append(tube([(x-np.cos(a)*l/2,y-np.sin(a)*l/2,q.uniform(0,d)),(x+np.cos(a)*l/2,y+np.sin(a)*l/2,q.uniform(0,d))],.0032,4))
    return cat(L)
# 影像式的紋理
def rays(P,cx,cy,n=36,h=.006,r0=.05,r1=1.2,a0=None,a1=None,seed=1):
    X,Y=P.XY();a=np.arctan2(Y-cy,X-cx);r=np.hypot(X-cx,Y-cy);q=rs_(seed);ph=((a/(2*np.pi)*n)%1);i=(np.floor(a/(2*np.pi)*n)%n).astype(int);L=np.where(np.arange(n)%2==0,1.,.62)[i];w=np.clip(1-np.abs(ph-.5)*2/ (.55),0,1);f=np.clip((r-r0)/.03,0,1)*np.clip((L*r1-r)/(.35*r1),0,1);o=h*w*f
    if a0 is not None:o=o*((a>a0)&(a<a1))
    return o.astype(np.float32)
def ridges(P,scale=.16,seed=3,amp=.01,ax=1.6):
    n=nfield(P.H,P.W,scale*P.k,seed,5);n2=nfield(P.H,P.W,scale*P.k*.6,seed+9,4);r=1-np.abs(n)*2.2;return (amp*(r*.7+.5*n2)).astype(np.float32)
def ground(P,pts,base,rel=.012,seed=4,amp=.004,rnd=.03):
    P.sil(list(pts)+[(1.1,-.1),(-1.1,-.1)],base,rel,rnd,ridges(P,.10,seed,amp));return P
def tufts(P,L,base,seed=5,s=.06):
    q=rs_(seed)
    for x,y in L:
        m=[]
        for i in range(9):a=q.normal(0,.5);m.append(put(leaf(3,.10,1,.3,.2),s*q.uniform(.6,1.1),rz(a)))
        P.el(cat(m),(x,y),1,base=base,rel=.014,rnd=.0025,det=.8,sg=.02)
