import numpy as np
hx,hy=.34275,.57125   # 一肘半、二肘半 (45.7 cm) 的一半
Vs,Fs,Us,Ks=[],[],[],[];nv=0
def put(V,F,U=None,k=0):
    global nv
    V=np.asarray(V,float);F=np.asarray(F,int);Vs.append(V);Fs.append(F+nv);Us.append(np.zeros((len(V),2)) if U is None else np.asarray(U,float));Ks.append(np.full(len(V),k));nv+=len(V)
def flatq(P,flip=False):  # 不共用頂點，保留銳邊
    pass
def sweep(prof,bx=hx,by=hy,smooth=False,seg=1):
    """線腳繞矩形一圈，四角斜接"""
    prof=np.array(prof,float)
    for (sx,sy) in ((1,0),(0,1),(-1,0),(0,-1)):
        o,z=prof[:,0],prof[:,1]
        if sx: a=np.c_[sx*(bx+o),-sx*(by+o),z];b=np.c_[sx*(bx+o),sx*(by+o),z]
        else: a=np.c_[sy*(bx+o),sy*(by+o),z];b=np.c_[-sy*(bx+o),sy*(by+o),z]
        for i in range(len(prof)-1):
            put([a[i],b[i],b[i+1],a[i+1]],[[0,1,2],[0,2,3]])
def arc(c,r,a0,a1,n=7): t=np.deg2rad(np.linspace(a0,a1,n));return [(c[0]+r*np.cos(k),c[1]+r*np.sin(k)) for k in t]
def tube(C,r,m=10,closed=False,cap=False):
    C=np.asarray(C,float);t=(np.roll(C,-1,0)-np.roll(C,1,0)) if closed else np.gradient(C,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True);u=np.array([0,0,1.]) if abs(t[:,2]).max()<.9 else np.array([1.,0,0]);u=u if abs((t@u)).max()<.95 else np.array([0,1.,0])
    n=np.cross(t,u);n/=np.linalg.norm(n,axis=1,keepdims=True);b=np.cross(n,t);a=np.arange(m)/m*2*np.pi;r=np.broadcast_to(r,len(C));P=C[:,None]+(n[:,None]*np.cos(a)[None,:,None]+b[:,None]*np.sin(a)[None,:,None])*r[:,None,None]
    i=np.arange(len(C)*m).reshape(-1,m);i2=np.r_[i,i[:1]] if closed else i;A,B=i2[:-1],i2[1:];j=lambda q:np.roll(q,-1,1);put(P.reshape(-1,3),np.r_[np.c_[A.ravel(),B.ravel(),j(B).ravel()],np.c_[A.ravel(),j(B).ravel(),j(A).ravel()]])
def lathe(P,org,axis,n=28):
    P=np.array(P,float);axis=np.array(axis,float);u=np.cross(axis,[.3,.5,.81]);u/=np.linalg.norm(u);w=np.cross(axis,u);a=np.arange(n)/n*2*np.pi
    for k in range(len(P)-1):
        q=P[k:k+2];V=np.array(org)+q[:,None,1:2]*axis+q[:,None,0:1]*(u*np.cos(a)[:,None]+w*np.sin(a)[:,None])[None];i=np.arange(2*n).reshape(2,n);j=np.roll(i,-1,1);put(V.reshape(-1,3),np.r_[np.c_[i[0],j[0],j[1]],np.c_[i[0],j[1],i[1]]])
def smlathe(P,org,axis,n=28):
    P=np.array(P,float);axis=np.array(axis,float);u=np.cross(axis,[.3,.5,.81]);u/=np.linalg.norm(u);w=np.cross(axis,u);a=np.arange(n)/n*2*np.pi;m=len(P)
    V=np.array(org)+P[:,None,1:2]*axis+P[:,None,0:1]*(u*np.cos(a)[:,None]+w*np.sin(a)[:,None])[None];i=np.arange(m*n).reshape(m,n);j=np.roll(i,-1,1);A,B,C,D=i[:-1].ravel(),j[:-1].ravel(),j[1:].ravel(),i[1:].ravel();put(V.reshape(-1,3),np.r_[np.c_[A,B,C],np.c_[A,C,D]])
def ball(c,r,n=10,m=6):
    t=np.linspace(0,np.pi,m+1);smlathe(np.c_[r*np.sin(t),-r*np.cos(t)],c,(0,0,1),n)
rel=np.load('rel.npz')
def panel(h,org,ex,ey,W,H,uv,step,depth=1.0):
    """依高度圖真的凸出來的浮雕面；uv = (x0,y0,x1,y1) 圖集範圍"""
    nx,ny=int(W/step),int(H/step);u=np.linspace(0,1,nx+1);v=np.linspace(0,1,ny+1);import cv2
    q=cv2.resize(cv2.GaussianBlur(h,(0,0),2.0),(nx+1,ny+1),interpolation=cv2.INTER_AREA)/1000*depth
    U,Vv=np.meshgrid(u,v);ex=np.array(ex,float);ey=np.array(ey,float);n=np.cross(ex,ey);P=np.array(org)+U[...,None]*W*ex+(1-Vv)[...,None]*H*ey+q[...,None]*n
    i=np.arange(P.shape[0]*P.shape[1]).reshape(P.shape[:2]);A,B,C,D=i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel(),i[:-1,:-1].ravel();put(P.reshape(-1,3),np.r_[np.c_[A,B,C],np.c_[A,C,D]],np.c_[uv[0]+U.ravel()*(uv[2]-uv[0]),uv[1]+Vv.ravel()*(uv[3]-uv[1])],1)
T=2048.
UA=(2/T,2/T,2038/T,838/T);UB=(2/T,846/T,1118/T,1682/T);UC=(1128/T,846/T,2044/T,1394/T)
z0,z1=.146,.592
# 櫃身：四面浮雕板，外圍退兩層的框
for s in (1,-1):
    panel(rel['a'],(s*(hx-.004),-s*.51,z0+.013),(0,s,0),(0,0,1),1.02,.42,UA,.0085)
    panel(rel['b'],(s*.28,s*(hy-.004),z0+.013),(-s,0,0),(0,0,1),.56,.42,UB,.0085)
    for (bw,L,f) in ((hx,hy,0),(hy,hx,1)):
        a=.51 if f==0 else .28
        def P(o,l,z): return (s*o,s*l,z) if f==0 else (-s*l,s*o,z)
        for (l0,l1,za,zb) in ((-L-.004,-a-.006,z0-.01,z1+.01),(a+.006,L+.004,z0-.01,z1+.01),(-a-.006,a+.006,z0-.01,z0+.007),(-a-.006,a+.006,z0+.439,z1+.01)): put([P(bw+.004,l0,za),P(bw+.004,l1,za),P(bw+.004,l1,zb),P(bw+.004,l0,zb)],[[0,1,2],[0,2,3]])
        for A,B in (((-a-.006,z0+.007),(a+.006,z0+.007)),((a+.006,z0+.007),(a+.006,z0+.439)),((a+.006,z0+.439),(-a-.006,z0+.439)),((-a-.006,z0+.439),(-a-.006,z0+.007))):
            k=lambda q:(q[0]*(a/(a+.006)),z0+.013 if q[1]<.3 else z0+.433);A2,B2=k(A),k(B);put([P(bw+.004,*A),P(bw+.004,*B),P(bw-.004,*B2),P(bw-.004,*A2)],[[0,1,2],[0,2,3]])
        # 框上的金釘
        for l in np.linspace(-L+.018,L-.018,int(L*2/.045)):
            for z in (z0-.002,z1+.0): ball(P(bw+.0045,l,z),.0042,8,4)
# 底座、櫃頂線腳
sweep([(-.05,.056),(.026,.056),(.026,.074),(.022,.078)]+arc((.020,.0885),.0105,-80,80)+[(.017,.101),(.017,.105)]+[(.017-.013*np.sin(t),.105+.026*(1-np.cos(t))) for t in np.linspace(.2,1.5708,6)]+[(.004,.137)])
sweep([(.004,.600)]+[(.004+.016*(1-np.cos(t)),.600+.020*np.sin(t)) for t in np.linspace(.1,1.5708,6)]+[(.021,.622),(.021,.632),(.017,.635),(.017,.640),(-.03,.640)])
def rect(o,z,step,off=0):
    bx,by=hx+o,hy+o;L=[];
    for a,b,n in (((bx,-by),(bx,by),(1,0)),((bx,by),(-bx,by),(0,1)),((-bx,by),(-bx,-by),(-1,0)),((-bx,-by),(bx,-by),(0,-1))):
        a,b=np.array(a),np.array(b);l=np.hypot(*(b-a));k=int(round(l/step))
        for i in range(k): q=a+(b-a)*((i+off)/k);L.append((*q,z,*n))
    return L
# 金牙邊：絞繩、連珠、一圈立起的棕葉與蓮苞
def rope(o,z,R,r,pitch):
    p=np.array([[hx+o,-hy-o],[hx+o,hy+o],[-hx-o,hy+o],[-hx-o,-hy-o]]);d=np.linalg.norm(np.roll(p,-1,0)-p,axis=1);per=d.sum();n=int(per/pitch)*8;s=np.arange(n)/n*per;cum=np.r_[0,np.cumsum(d)];C=np.array([[np.interp(k,cum,np.r_[p[:,a],p[0,a]]) for a in (0,1)] for k in s])
    N=np.zeros((n,2))
    for i,k in enumerate(s): e=min(np.searchsorted(cum,k,side='right')-1,3);t=(p[(e+1)%4]-p[e])/d[e];N[i]=[t[1],-t[0]]
    tw=2*np.pi*int(per/pitch)/per*s/1
    for j in range(2): a=tw+j*np.pi;tube(np.c_[C+N*(np.cos(a)*R)[:,None],z+np.sin(a)*R],r,6,True)
rope(.0215,.6485,.0040,.0050,.030)
for q in rect(.024,.0665,.0125,.5): ball((q[0]+q[3]*.003,q[1]+q[4]*.003,.0655),.0046,8,4)
def leaf(c,n,h,w,cur,mid=.0016):
    n=np.array([n[0],n[1],0.]);t=np.array([-n[1],n[0],0]);nl,nw=9,6;P=[]
    for i in range(nl+1):
        v=i/nl;ww=w*np.sin(np.pi*min(1,.18+v*.82)**1.15)**.85 if i<nl else 0
        for j in range(nw+1): s=j/nw*2-1;P.append(np.array(c)+np.array([0,0,1])*(h*v-.10*h*max(0,v-.75)**1*4*max(0,v-.7))+t*s*ww+n*(cur*v**2.4*h-.0045*abs(s)**1.6*(ww/w)+mid*np.exp(-(s/.16)**2)+.0007*np.cos(s*9)))
    i=np.arange(len(P)).reshape(nl+1,nw+1);A,B,C,D=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel();put(P,np.r_[np.c_[A,B,C],np.c_[A,C,D]])
for q in rect(.0165,.655,.0415,0):
    leaf((q[0],q[1],.653),q[3:],.0700,.0170,.20)
for q in rect(.0145,.655,.0415,.5):
    leaf((q[0],q[1],.653),q[3:],.0500,.0120,.12);c=np.array([q[0]+q[3]*.0075,q[1]+q[4]*.0075,.708]);ball(c,.0052,8,6);tube([c+[0,0,.004],c+[0,0,.0125]],[.0022,.0006],6)
for a in (1,-1):
    for b in (1,-1): n=np.array([a,b])/2**.5;leaf((a*(hx+.0165),b*(hy+.0165),.653),n,.082,.021,.28)
sweep([(.0125,.640),(.0125,.690),(.0105,.693),(.002,.693)])
# 施恩座：厚一掌的精金板
sweep([(.000,.6855),(.000,.752)]+arc((-.006,.752),.006,0,90,5)+[(-.0065,.758)],hx-.0,hy-.0)
panel(rel['c'],(hx-.0065,-hy+.0065,.7575),(0,1,0),(-1,0,0),2*hy-.013,2*hx-.013,UC,.02,.6)
for q in rect(.0,.0,.0190,.5): ball((q[0],q[1],.7345),.0058,10,4)
# 四腳、環、槓
for a in (1,-1):
    for b in (1,-1):
        c=np.array([a*(hx-.034),b*(hy-.034)])
        def sq(P,ch=.0):
            P=np.array(P)
            for i in range(len(P)-1):
                for k in range(4):
                    d=[(1,-1),(1,1),(-1,1),(-1,-1)];p,q=d[k],d[(k+1)%4];put([[c[0]+p[0]*P[i,0],c[1]+p[1]*P[i,0],P[i,1]],[c[0]+q[0]*P[i,0],c[1]+q[1]*P[i,0],P[i,1]],[c[0]+q[0]*P[i+1,0],c[1]+q[1]*P[i+1,0],P[i+1,1]],[c[0]+p[0]*P[i+1,0],c[1]+p[1]*P[i+1,0],P[i+1,1]]],[[0,1,2],[0,2,3]])
        sq([(.0,.0),(.050,.0),(.052,.003),(.052,.013),(.047,.016)]+[(.047-.009*np.sin(t),.016+.022*(1-np.cos(t))) for t in np.linspace(.2,1.57,5)]+[(.038,.046),(.054,.056)])
        # 環座與金環（在櫃的四腳上）
        rx=a*(hx-.070);ry=b*(hy+.030);pz=.1500;o=np.array([rx,b*(hy+.0035),pz])
        smlathe([(.0,.012),(.010,.0115),(.012,.009),(.020,.0075),(.022,.005),(.031,.0045),(.034,.002),(.034,-.004)],o,(0,b,0),32)
        for k in range(12): t=k*np.pi/6;ball(o+[np.cos(t)*.0265,b*.0045,np.sin(t)*.0265],.0032,8,4)
        t=np.linspace(0,2*np.pi,48,endpoint=False);tube(np.c_[np.full(48,rx),b*(hy+.047)+np.cos(t)*.0365,pz+np.sin(t)*.0365],.0078+.0010*np.cos(t*1),12,True)
        smlathe([(.010,.0),(.0125,.004),(.010,.010),(.0125,.016),(.0085,.020)],o+[0,b*.006,0],(0,b,0),18)
for b in (1,-1):
    y=b*(hy+.047);z=.1500;R=.0245;P=[]
    L=1.45
    prof=[(-L-.050,0),(-L-.049,.008),(-L-.044,.0165),(-L-.034,.0205),(-L-.024,.0165),(-L-.018,.012),(-L-.014,.014),(-L-.011,.027),(-L-.004,.0295),(-L+.004,.027),(-L+.008,.025),(-L+.03,R)]
    prof+=[(-L+.034,R+.0025),(-L+.042,R+.0025),(-L+.046,R)]
    for k in (-.98,-.62): prof+=[(k-.010,R),(k-.007,R+.003),(k-.002,R+.003),(k,R+.0008),(k+.002,R+.003),(k+.007,R+.003),(k+.010,R)]
    prof+=[(-.36,R)];prof=prof+[(-p,r) for p,r in prof[::-1]]
    smlathe([(r,p) for p,r in prof],(0,y,z),(1,0,0),36)
V=np.concatenate(Vs);F=np.concatenate(Fs);U=np.concatenate(Us);K=np.concatenate(Ks)
np.savez('chest.npz',v=V.astype(np.float32),f=F.astype(np.int32),u=U.astype(np.float32),k=K.astype(np.int8));print(len(F),'tris',len(V),V.min(0),V.max(0))
