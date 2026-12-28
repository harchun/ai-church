# 動物雕塑核心
import numpy as np,ctypes as ct,cv2,os,sys
L=ct.CDLL('/home/claude/zoo/sdf2.so');fp=ct.POINTER(ct.c_float);ip=ct.POINTER(ct.c_int)
class Pr(ct.Structure):_fields_=[('type',ct.c_int),('op',ct.c_int),('s0',ct.c_int),('n',ct.c_int),('k',ct.c_float),('a',ct.c_float*16),('grid',ct.c_int),('b',ct.c_float*4)]
def fa(a):a=np.ascontiguousarray(a,np.float32);return a,a.ctypes.data_as(fp)
def nrm(v):v=np.asarray(v,float);return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def rot(rx=0,ry=0,rz=0):
    a,b,c=np.radians([rx,ry,rz]);X=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]);Y=np.array([[np.cos(b),0,np.sin(b)],[0,1,0],[-np.sin(b),0,np.cos(b)]]);Z=np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]]);return Y@X@Z
def spline(P,m):
    # 向心 Catmull-Rom，各站之間 m 段
    P=np.asarray(P,float);n=len(P)
    if n==2:t=np.linspace(0,1,m+1)[:,None];return P[0]*(1-t)+P[1]*t,np.linspace(0,1,m+1)
    E=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);out=[];ti=[]
    for i in range(n-1):
        p0,p1,p2,p3=E[i:i+4];d=lambda a,b:max(np.linalg.norm(a[:3]-b[:3])**.5,1e-4)
        t0=0;t1=t0+d(p0,p1);t2=t1+d(p1,p2);t3=t2+d(p2,p3)
        for j in range(m+(i==n-2)):
            t=t1+(t2-t1)*j/m;A1=(t1-t)/(t1-t0)*p0+(t-t0)/(t1-t0)*p1;A2=(t2-t)/(t2-t1)*p1+(t-t1)/(t2-t1)*p2;A3=(t3-t)/(t3-t2)*p2+(t-t2)/(t3-t2)*p3
            B1=(t2-t)/(t2-t0)*A1+(t-t0)/(t2-t0)*A2;B2=(t3-t)/(t3-t1)*A2+(t-t1)/(t3-t1)*A3;C=(t2-t)/(t2-t1)*B1+(t-t1)/(t2-t1)*B2;
            q=P[i]*(1-j/m)+P[i+1]*j/m;C[3:]=np.maximum(C[3:],q[3:]*.75);out.append(C);ti.append(i+j/m)
    return np.array(out),np.array(ti)
MX=np.array([-1.,1,1])
def mb(w,mir):
    # 骨頭名字換邊
    if not mir or w is None:return w
    sw=lambda b:b[:-1]+'R' if b.endswith('L') else b
    if isinstance(w,str):return sw(w)
    if isinstance(w,dict):return {sw(k):v for k,v in w.items()}
    return [(t,mb(b,True)) for t,b in w]
class An:
    def __init__(s,name=''):s.name=name;s.P=[];s.S=[];s.meta=[];s.J={};s.grids=[];s.eyes=[];s.keep=[]
    def _add(s,type,op,k,a=None,smp=None,grid=0,ball=(0,0,0,9),**m):
        p=dict(type=type,op=op,k=k,a=np.zeros(16) if a is None else np.r_[a,np.zeros(16-len(a))],s0=sum(len(x) for x in s.S),n=0,grid=grid,b=ball)
        if smp is not None:p['n']=len(smp);s.S.append(smp)
        s.P.append(p);s.meta.append(m)
    def loft(s,pts,k=.03,op=0,up=(0,1,0),w=None,mir=False,m=5,cd=1,tag='',fur=None,cap=(.9,.9),**kw):
        """pts: x y z rx ru [rd]（rd 省略 = ru）"""
        P=np.array([list(p)+([p[4]] if len(p)==5 else []) for p in pts],float);C,ti=spline(P,m)
        T=nrm(np.gradient(C[:,:3],axis=0));u=np.asarray(up,float)
        if u.ndim==1:u=np.repeat(u[None],len(C),0)
        N=nrm(u-(u*T).sum(1,keepdims=True)*T);Sd=np.cross(N,T)
        for side in ((0,1) if mir else (0,)):
            q=MX if side else np.ones(3);smp=np.concatenate([C[:,:3]*q,T*q,Sd*q,N*q,C[:,3:6],ti[:,None]],1)
            r=C[:,3:6].max(1);c=(smp[:,:3].min(0)+smp[:,:3].max(0))/2;R=(np.linalg.norm(smp[:,:3]-c,axis=1)+r).max()
            s._add(0,op,k,a=np.array(cap,float),smp=smp,ball=(*c,R),w=mb(w,side),cd=cd,tag=tag,fur=fur,side=side,**kw)
    def ell(s,c,r,R=(0,0,0),k=.03,op=0,w=None,mir=False,tag='',cd=None,fur=None,**kw):
        A=rot(*R) if len(np.shape(R))==1 else np.asarray(R)  # 欄=本地軸
        for side in ((0,1) if mir else (0,)):
            q=MX if side else np.ones(3);ax=(A.T*q);a=np.r_[np.asarray(c,float)*q,ax.ravel(),r]
            s._add(1,op,k,a=a,ball=(*(np.asarray(c,float)*q),max(r)),w=mb(w,side),tag=tag,cd=(np.asarray(cd)*q if cd is not None else None),fur=fur,side=side,**kw)
    def cap(s,a,b,r0,r1=None,k=.02,op=0,w=None,mir=False,tag='',cd=1,fur=None,**kw):
        a=np.asarray(a,float);b=np.asarray(b,float);r1=r0 if r1 is None else r1
        for side in ((0,1) if mir else (0,)):
            q=MX if side else np.ones(3);A=a*q;B=b*q;s._add(2,op,k,a=np.r_[A,B,r0,r1],ball=(*((A+B)/2),np.linalg.norm(A-B)/2+max(r0,r1)),w=mb(w,side),tag=tag,cd=cd,fur=fur,side=side,**kw)
    def scan(s,G,o,h,c=(0,0,0),R=(0,0,0),sc=1.,k=.02,op=0,w=None,tag='',cd=None,fur=None,**kw):
        """G[z,y,x] 距離場；點 = c + R*(local*sc)"""
        sc=np.broadcast_to(np.asarray(sc,float),(3,));A=rot(*R) if len(np.shape(R))==1 else np.asarray(R);g=len(s.grids);G=np.ascontiguousarray(G,np.float32);s.grids.append((G,o,h))
        n=np.array(G.shape[::-1]);lc=(np.asarray(o)+np.asarray(o)+(n-1)*h)/2;c=np.asarray(c,float);cen=c+A@(lc*sc);R0=np.linalg.norm((n-1)*h/2*sc)
        s._add(3,op,k,a=np.r_[c,A.T.ravel(),sc],grid=g,ball=(*cen,R0),w=w,tag=tag,cd=cd,fur=fur,side=0,**kw)
    def pack(s):
        n=len(s.P);A=(Pr*n)()
        for i,p in enumerate(s.P):
            q=A[i];q.type=p['type'];q.op=p['op'];q.s0=p['s0'];q.n=p['n'];q.k=p['k'];q.grid=p['grid']
            for j in range(16):q.a[j]=float(p['a'][j])
            for j in range(4):q.b[j]=float(p['b'][j])
        S=np.concatenate(s.S).astype(np.float32) if s.S else np.zeros((1,16),np.float32)
        for i,(G,o,h) in enumerate(s.grids):L.setgrid(i,G.ctypes.data_as(fp),G.shape[2],G.shape[1],G.shape[0],ct.c_float(o[0]),ct.c_float(o[1]),ct.c_float(o[2]),ct.c_float(h))
        s._k=(A,n,S);return A,n,S.ctypes.data_as(fp)
    def coarse(s,tags=('lock',),k=.03,blur=2.0):
        """低模用的簡化版：毛綹融合得更圓、掃描體素先模糊"""
        import copy,scipy.ndimage as nd
        b=copy.copy(s);b.P=[dict(p) for p in s.P];b.grids=[(nd.gaussian_filter(G,blur).astype(np.float32) if blur else G,o,h) for G,o,h in s.grids]
        for p,m in zip(b.P,s.meta):
            if m['tag'] in tags and p['op']==0:p['k']=max(p['k'],k)
        return b
    def bounds(s,pad=.03):
        lo=np.full(3,1e9);hi=-lo
        for p in s.P:
            if p['op']:continue
            if p['type']==0:
                S=s.S[[i for i,x in enumerate(np.cumsum([0]+[len(x) for x in s.S])[:-1]) if x==p['s0']][0]];r=S[:,12:15].max(1)[:,None];lo=np.minimum(lo,(S[:,:3]-r).min(0));hi=np.maximum(hi,(S[:,:3]+r).max(0))
            else:b=np.array(p['b']);lo=np.minimum(lo,b[:3]-b[3]);hi=np.maximum(hi,b[:3]+b[3])
        return lo-pad,hi+pad
    def mesh(s,h=.012,lo=None,hi=None,half=False,close=None):
        A,n,S=s.pack();l,u=s.bounds();l=l if lo is None else np.maximum(l,lo);u=u if hi is None else np.minimum(u,hi)
        # x 方向以格心對準 0（左右對稱、中線頂點在 x=0）
        nx=int(np.ceil(max(-l[0],u[0])/h))+2;ox=-(nx+.5)*h;NX=2*nx+2
        if half:ox=-2.5*h;NX=nx+4
        o=np.array([ox,l[1],l[2]],np.float32);NY=int((u[1]-l[1])/h)+2;NZ=int((u[2]-l[2])/h)+2
        G=np.empty((NZ,NY,NX),np.float32);L.grid(A,n,S,o.ctypes.data_as(fp),ct.c_float(h),NX,NY,NZ,G.ctypes.data_as(fp))
        if close is not None:
            # 閉運算：把窄縫填平，低模才不會有破碎的拓樸
            import scipy.ndimage as nd
            fm,r=close;zz,yy,xx=np.meshgrid(o[2]+h*np.arange(NZ),o[1]+h*np.arange(NY),o[0]+h*np.arange(NX),indexing='ij');mk=fm(xx,yy,zz)
            d1=nd.distance_transform_edt(G>0,sampling=h);dl=d1<r;d2=nd.distance_transform_edt(dl,sampling=h);ph=nd.gaussian_filter((r-d2).astype(np.float32),1.6);G=np.where(mk,np.minimum(G,ph),G).astype(np.float32)
            ins=G<0;f=nd.binary_fill_holes(ins);G[f&~ins]=-h;op=nd.binary_opening(f,iterations=1);q=op;q=nd.binary_fill_holes(nd.binary_closing(q,iterations=2)|q);sd=nd.gaussian_filter((nd.distance_transform_edt(~q)-nd.distance_transform_edt(q)).astype(np.float32),1.5)*h;w=nd.gaussian_filter(mk.astype(np.float32),2.0);w=np.where(np.abs(G)>.9,(w>.5).astype(np.float32),w);G=np.where(w>.01,sd*w+np.where(np.abs(G)>.9,sd,G)*(1-w),G);G=np.ascontiguousarray(G.astype(np.float32))
        mv=int(NX*NY*NZ*.2)+400000;V=np.empty((mv,3),np.float32);I=np.empty(mv*6,np.int32);ni=ct.c_int()
        nv=L.nets(G.ctypes.data_as(fp),NX,NY,NZ,o.ctypes.data_as(fp),ct.c_float(h),V.ctypes.data_as(fp),mv,I.ctypes.data_as(ip),len(I),ct.byref(ni));assert nv>0,nv
        return V[:nv].copy(),I[:ni.value].reshape(-1,3).copy()
    def ev(s,P):A,n,S=s.pack();P,p=fa(P);o=np.empty(len(P),np.float32);L.evalp(A,n,S,p,len(P),o.ctypes.data_as(fp));return o
    def grad(s,P,e=.002):A,n,S=s.pack();P,p=fa(P);o=np.empty((len(P),3),np.float32);L.grad(A,n,S,p,len(P),ct.c_float(e),o.ctypes.data_as(fp));return o
    def proj(s,P,it=4,e=.002):A,n,S=s.pack();P=np.array(P,np.float32,copy=True,order='C');L.proj(A,n,S,P.ctypes.data_as(fp),len(P),it,ct.c_float(e));return P
    def ao(s,P,N,r=.12):A,n,S=s.pack();P,p=fa(P);N,q=fa(N);o=np.empty(len(P),np.float32);L.ao(A,n,S,p,q,len(P),ct.c_float(r),o.ctypes.data_as(fp));return o
    def parts(s,P):A,n,S=s.pack();P,p=fa(P);D=np.empty((len(P),n),np.float32);T=np.empty((len(P),n),np.float32);L.parts(A,n,S,p,len(P),D.ctypes.data_as(fp),T.ctypes.data_as(fp));return D,T
def biggest(V,F):
    # 只留最大的連通塊
    import scipy.sparse as sp,scipy.sparse.csgraph as cg
    n=len(V);E=np.concatenate([F[:,:2],F[:,1:]]);g=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n));c,l=cg.connected_components(g,False);b=np.bincount(l).argmax();k=l==b;m=np.cumsum(k)-1;f=k[F].all(1);return V[k],m[F[f]].astype(np.int32)
def m2s(V,F,h,pad=14,band=11):
    """三角網 -> 有號距離格 G[z,y,x], origin"""
    import scipy.ndimage as nd
    V=np.ascontiguousarray(V,np.float32);F=np.ascontiguousarray(F,np.int32);o=(V.min(0)-pad*h).astype(np.float32);n=np.ceil((V.max(0)-V.min(0))/h).astype(int)+2*pad+1
    G=np.empty((n[2],n[1],n[0]),np.float32);X=np.empty(G.shape,np.uint8);L.m2s(V.ctypes.data_as(fp),F.ctypes.data_as(ip),len(F),o.ctypes.data_as(fp),ct.c_float(h),int(n[0]),int(n[1]),int(n[2]),band,G.ctypes.data_as(fp),X.ctypes.data_as(ct.POINTER(ct.c_ubyte)))
    ins=X>=2;far=G>1e5
    if far.any():
        ref=float(np.percentile(G[~far&(nd.distance_transform_edt(~far)<=1.01)],50));d=nd.distance_transform_edt(far,sampling=h).astype(np.float32)-h+ref;Q=np.where(far,d,G);Q2=nd.gaussian_filter(Q,2.0);w=np.clip((np.where(far,ref+h,G)-ref*.72)/(ref*.28),0,1);G=Q*(1-w)+Q2*w
    return np.where(ins,-G,G).astype(np.float32),o
def noise(P,s,o=3):P,p=fa(P);r=np.empty(len(P),np.float32);L.noise(p,len(P),ct.c_float(s),o,r.ctypes.data_as(fp));return r
def worley(P,s):
    P,p=fa(P);a=np.empty(len(P),np.float32);b=a.copy();h=a.copy();c=np.empty((len(P),3),np.float32);L.worley(p,len(P),ct.c_float(s),a.ctypes.data_as(fp),b.ctypes.data_as(fp),h.ctypes.data_as(fp),c.ctypes.data_as(fp));return a,b,h,c
def lic(P,C,N,s,Ln,m=12,cur=0):P,p=fa(P);C,c=fa(C);N,n=fa(N);r=np.empty(len(P),np.float32);L.lic(p,c,n,len(P),ct.c_float(s),ct.c_float(Ln),m,ct.c_float(cur),r.ctypes.data_as(fp));return r
