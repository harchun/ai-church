# 掃描頭部 -> 距離場
import numpy as np,scan,os
from core import *
CA='/home/claude/zoo/cache/';os.makedirs(CA,exist_ok=True)
def cached(n,f):
    p=CA+n+'.npz'
    if os.path.exists(p):z=np.load(p);return z['G'],z['o'],float(z['h'])
    G,o,h=f();np.savez(p,G=G,o=o,h=h);return G,o,h
def raw(n):
    ms=scan.load(n);V=np.concatenate([m[1] for m in ms]);o=0;F=[]
    for m in ms:F.append(m[4]+o);o+=len(m[1])
    F=np.concatenate(F)
    # 以位置焊接
    q=np.round(V/2e-6).astype(np.int64);_,i,j=np.unique(q,axis=0,return_index=True,return_inverse=True);return V[i],j.ravel()[F].astype(np.int32)
def lion():
    def f():
        V,F=raw('lion_head');V,F=pick(V,F,lambda c:c[1]>.08);h=.0016;G,o=m2s(V,F,h);return G,o,h
    return cached('lion',f)
def symm(G,o,h,side=1,b=.006):
    """以 x>0（side=1）那一半左右對稱；中線附近兩邊平均"""
    nz,ny,nx=G.shape;x=o[0]+h*np.arange(nx);X=np.abs(o[0])+h*0
    n=int(np.ceil(max(-x[0],x[-1])/h))+1;xs=(np.arange(-n,n)+.5)*h
    def smp(xx):
        f=(xx-o[0])/h;i=np.clip(np.floor(f).astype(int),0,nx-2);t=np.clip(f-i,0,1);out=np.maximum(np.maximum(-f,f-(nx-1)),0)*h;return G[:,:,i]*(1-t)+G[:,:,i+1]*t+out
    A=smp(np.abs(xs)*side);B=smp(-np.abs(xs)*side);w=np.clip(1-np.abs(xs)/b,0,1);w=.5*w*w*(3-2*w);return (A*(1-w)+B*w).astype(np.float32),np.array([xs[0],o[1],o[2]],np.float32),h
def coords(G,o,h):
    z,y,x=np.meshgrid(o[2]+h*np.arange(G.shape[0]),o[1]+h*np.arange(G.shape[1]),o[0]+h*np.arange(G.shape[2]),indexing='ij');return x,y,z
def smax(a,b,k):
    h=np.maximum(k-np.abs(a-b),0)/k;return np.maximum(a,b)+h*h*h*k/6
def warpg(G,o,h,fn,lo,hi,sc=1.):
    """在新的格子上取樣：fn(x,y,z)->原座標"""
    import scipy.ndimage as nd
    n=np.ceil((np.array(hi)-np.array(lo))/h).astype(int)+1;x=lo[0]+h*np.arange(n[0]);y=lo[1]+h*np.arange(n[1]);z=lo[2]+h*np.arange(n[2]);Z,Y,X=np.meshgrid(z,y,x,indexing='ij');sx,sy,sz=fn(X,Y,Z);c=np.stack([(sz-o[2])/h,(sy-o[1])/h,(sx-o[0])/h]);out=np.zeros(c.shape[1:],np.float32)
    for a in range(3):e=np.maximum(np.maximum(-c[a],c[a]-(G.shape[a]-1)),0);out+=(e*h)**2
    return (nd.map_coordinates(G,c,order=1,mode='nearest')*sc+np.sqrt(out)).astype(np.float32),np.array(lo,np.float32),h
def muzzle(G,o,h,eye,u,k,tx,L,lo,hi,blur=0,dy=0):
    """口鼻沿 u 方向縮放 k 倍，往鼻端變窄 tx"""
    import scipy.ndimage as nd
    if blur:G=nd.gaussian_filter(G,blur)
    u=np.array(u,float);u/=np.linalg.norm(u)
    def f(X,Y,Z):
        s=(Y-eye[1])*u[0]+(Z-eye[2])*u[1];p=np.maximum(s,0);w=p*p/(p+.012);d=w/k-w;t=np.clip(s/L,0,1.3);return X/(1-tx*t*t*(3-2*np.minimum(t,1))/1),Y+u[0]*d-dy*t,Z+u[1]*d
    return warpg(G,o,h,f,lo,hi,.95)
def deer():
    def f():
        G,o,h=horse('skull');G,o,h=muzzle(G,o,h,(0,.348,.1385),(-.498,.867),.80,.16,.075,(-.050,.250,.045),(.050,.392,.215),blur=2.6);return G,o,h
    return cached('deer',f)
def camel():
    """駱駝：馬的頭骨短一點，上唇下垂、口鼻往前鼓"""
    def f():
        G,o,h=horse('skull');G,o,h=muzzle(G,o,h,(0,.348,.1385),(-.498,.867),.88,.04,.080,(-.050,.245,.045),(.050,.392,.222),blur=2.0);return G,o,h
    return cached('camel',f)
def catface():
    """獅臉：左右對稱、切掉鬃毛"""
    def f():
        import scipy.ndimage as nd
        G,o,h=lion();G,o,h=symm(G,o,h,1,.004);x,y,z=coords(G,o,h);ax=np.abs(x)
        e=np.sqrt((ax/.0635)**2+((y-.264)/np.where(y>.264,.088,.083))**2);e=e/(1-.42*np.clip((.062-z)/.075,0,1)**1.4);m=(e-1)*.060;m=np.maximum(m,-(z+.010));G=smax(G,m.astype(np.float32),.022);return crop(nd.gaussian_filter(G,.7),o,h)
    return cached('catface',f)
def crop(G,o,h,lim=.03):
    m=(G<lim);i=[np.nonzero(m.any(tuple(k for k in range(3) if k!=a)))[0] for a in range(3)];s=[slice(max(q[0]-1,0),q[-1]+2) for q in i];return np.ascontiguousarray(G[tuple(s)]),o+h*np.array([s[2].start,s[1].start,s[0].start],np.float32),h
def bull(kind='skull'):
    """kind: full(含角耳) skull(去角耳) ears"""
    def f():
        V,F=raw('bull_head');h=.0016;G,o=m2s(V,F,h);G,o,h=symm(G,o,h,1);x,y,z=coords(G,o,h)
        # 切掉脖子：喉嚨(y .165,z .0) 到後腦(y .33,z -.10) 之後的不要
        n=np.array([-.10,-.165])/np.hypot(.10,.165);d=(z-.004)*(-n[1])*1.0*-1+(y-.160)*0;p=((y-.160)*(-.10)-(z-.004)*(.165))/np.hypot(.10,.165);G=smax(G,p-np.maximum(np.abs(x)-.072,0)*3.0,.02) if kind!='skull' else smax(G,p,.02)
        ax=np.abs(x)
        if kind=='skull':
            # 角：用斜面切；耳：切在顱側
            G=smax(G,(ax-.066)-.35*np.clip(.36-y,0,.2)*0,.012*np.ones_like(G)) if False else G
            lim=np.where(y>.315,.058+(.0)*y,.079);lim=.079-(.079-.060)*np.clip((y-.300)/.03,0,1);G=smax(G,ax-lim,.016)
        return crop(G,o,h)
    return cached('bull_'+kind,f)
def horse(kind='skull'):
    def f():
        V,F=raw('horse_head');h=.0011;V,F=pick(V,F,lambda c:c[1]>.1);G,o=m2s(V,F,h);G,o,h=symm(G,o,h,1,.004);x,y,z=coords(G,o,h);p=((y-.275)*(-.045)-(z-.088)*(.105))/np.hypot(.045,.105);G=smax(G,p,.012)
        if kind=='skull':
            q=(y-.372)-.35*(z-.10);G=smax(G,q,.010)
        return crop(G,o,h)
    return cached('horse_'+kind,f)
def pick(V,F,test):
    # 選出中心通過 test 的連通塊
    import scipy.sparse as sp,scipy.sparse.csgraph as cg
    n=len(V);E=np.concatenate([F[:,:2],F[:,1:]]);g=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n));c,l=cg.connected_components(g,False);keep=np.zeros(n,bool)
    for b in range(c):
        k=l==b
        if k.sum()<30:continue
        m=(V[k].min(0)+V[k].max(0))/2;print('  塊',k.sum(),V[k].min(0).round(3),V[k].max(0).round(3))
        if test(m):keep|=k
    m=np.cumsum(keep)-1;f=keep[F].all(1);return V[keep],m[F[f]].astype(np.int32)

if __name__=='__main__':
    import sys
    from pv import pv
    for n in sys.argv[1:]:
        f,k=n.split(':');G,o,h=globals()[f](k);print(n,G.shape,o,h);a=An(n);a.scan(G,o,h);pv(a,f'h_{f}_{k}.jpg',h=.002 if f=='bull' else .0014,views=((0,0),(40,8),(90,0),(180,10),(25,-30),(90,60)),W=460,H=420)
