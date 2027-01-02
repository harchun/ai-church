"""造型用的小工具（numpy）：旋轉體、沿線的管子、削角的方塊、法線、亂數"""
import numpy as np
def rot(ax,a):
    ax=np.array(ax,float);ax/=np.linalg.norm(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
RX=lambda a:rot([1,0,0],a)
RY=lambda a:rot([0,1,0],a)
RZ=lambda a:rot([0,0,1],a)
class G:
    """一份模型：P 位置、U 貼圖座標、T 三角形、C 顏色(rgb)、M 金屬；N 由 norms() 算"""
    def __init__(s,P=None,U=None,T=None,C=None,M=None,N=None):
        s.P=np.zeros((0,3)) if P is None else np.asarray(P,float);n=len(s.P)
        s.U=np.zeros((n,2)) if U is None else np.asarray(U,float)
        s.T=np.zeros((0,3),int) if T is None else np.asarray(T,int)
        s.C=np.ones((n,3)) if C is None else np.broadcast_to(np.asarray(C,float),(n,3)).copy()
        s.M=np.zeros(n) if M is None else np.broadcast_to(np.asarray(M,float),(n,)).copy()
        s.N=N
    def add(s,o):
        k=len(s.P);a,b=s.N,o.N
        s.N=None if (a is None and k) or b is None else (b.copy() if not k else np.concatenate([a,b]))
        s.P=np.concatenate([s.P,o.P]);s.U=np.concatenate([s.U,o.U]);s.T=np.concatenate([s.T,o.T+k]);s.C=np.concatenate([s.C,o.C]);s.M=np.concatenate([s.M,o.M]);return s
    def cp(s): return G(s.P.copy(),s.U.copy(),s.T.copy(),s.C.copy(),s.M.copy(),None if s.N is None else s.N.copy())
    def tf(s,R=None,t=(0,0,0),k=1.):
        R=np.eye(3) if R is None else R;k=np.broadcast_to(np.asarray(k,float),(3,))
        s.P=(s.P*k)@R.T+np.asarray(t,float)
        if s.N is not None: s.N=(s.N/k)@R.T;s.N/=np.linalg.norm(s.N,axis=1,keepdims=True)
        if np.prod(k)<0: s.T=s.T[:,::-1]
        return s
    def col(s,c): s.C=s.C*np.asarray(c,float);return s
    def norms(s,ang=50):
        s.N=None;P,T=s.P,s.T;a,b,c=P[T[:,0]],P[T[:,1]],P[T[:,2]];F=np.cross(b-a,c-a);k=np.linalg.norm(F,axis=1)>1e-9;s.T=T=T[k];a,b,c,F=a[k],b[k],c[k],F[k];A=np.linalg.norm(F,axis=1,keepdims=True);f=F/np.maximum(A,1e-12)
        _,w=np.unique(np.round(P/2e-5).astype(np.int64),axis=0,return_inverse=True);w=w.reshape(-1)
        # 每個角點：同位置、夾角小於 ang 的面，照面積加權
        cf=np.repeat(np.arange(len(T)),3);cv=T.reshape(-1);cw=w[cv];o=np.argsort(cw,kind='stable');st=np.searchsorted(cw[o],np.arange(cw.max()+2))
        co=np.cos(np.radians(ang));N=np.zeros((len(cv),3))
        # 角度也算進去，避免長條面偏掉
        e=lambda p,q,r:np.arccos(np.clip(((q-p)*(r-p)).sum(1)/np.maximum(np.linalg.norm(q-p,axis=1)*np.linalg.norm(r-p,axis=1),1e-12),-1,1))
        W=np.stack([e(a,b,c),e(b,c,a),e(c,a,b)],1).reshape(-1)
        for i in range(len(st)-1):
            k=o[st[i]:st[i+1]]
            if len(k)==0: continue
            g=f[cf[k]];m=(g@g.T)>=co;N[k]=(m*W[k][None])@g
        N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
        # 同頂點不同法線的拆開
        K=np.concatenate([np.round(s.P[cv]/2e-5),np.round(s.U[cv]/2e-4),np.round(s.C[cv]/.01),np.round(s.M[cv][:,None]/.1),np.round(N*40)],1).astype(np.int64);_,i,j=np.unique(K,axis=0,return_index=True,return_inverse=True);j=j.reshape(-1)
        s.P=s.P[cv[i]];s.U=s.U[cv[i]];s.C=s.C[cv[i]];s.M=s.M[cv[i]];s.N=N[i];s.T=j.reshape(-1,3);return s
    def uv(s,r): # 收進圖集的一格 (x0,y0,x1,y1)，左下為原點
        s.U=np.stack([r[0]+s.U[:,0]*(r[2]-r[0]),r[1]+s.U[:,1]*(r[3]-r[1])],1);return s
def grid(nu,nv,fn,close=False,flip=False):
    """fn(u,v)->(點,uv)；u,v 在 0..1"""
    u=np.linspace(0,1,nu+1);v=np.linspace(0,1,nv+1);V,Uu=np.meshgrid(v,u,indexing='ij');p,q=fn(Uu.reshape(-1),V.reshape(-1))
    a=np.arange(nv)[:,None]*(nu+1)+np.arange(nu)[None];a=a.reshape(-1);T=np.concatenate([np.stack([a,a+1,a+nu+2],1),np.stack([a,a+nu+2,a+nu+1],1)])
    return G(p,q,T[:,::-1] if flip else T)
def lathe(prof,n=32,uvk=(1,1),a0=0,a1=2*np.pi):
    """prof [[r,y],…] 由下往上；面朝外"""
    pr=np.array(prof,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))];L/=L[-1]
    a=np.linspace(a0,a1,n+1);A,I=np.meshgrid(a,np.arange(len(pr)));A=A.reshape(-1);I=I.reshape(-1);P=np.stack([pr[I,0]*np.sin(A),pr[I,1],pr[I,0]*np.cos(A)],1);U=np.stack([(A-a0)/(a1-a0)*uvk[0],L[I]*uvk[1]],1)
    k=(np.arange(len(pr)-1)[:,None]*(n+1)+np.arange(n)[None]).reshape(-1);T=np.concatenate([np.stack([k,k+1,k+n+2],1),np.stack([k,k+n+2,k+n+1],1)]);return G(P,U,T)
def frames(C):
    """沿線的座標軸（不扭轉）"""
    C=np.array(C,float);t=np.gradient(C,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True);n=np.cross(t[0],[0,0,1.] if abs(t[0][2])<.9 else [1.,0,0]);n/=np.linalg.norm(n);N=[n]
    for i in range(1,len(C)):
        m=N[-1]-t[i]*(N[-1]@t[i]);N.append(m/np.linalg.norm(m))
    N=np.array(N);return t,N,np.cross(t,N)
def tube(C,r,n=10,uvk=(1,1),cap=True,sq=None,jit=0,rs=None):
    """沿 C 的管子；r 可以是一個數或每點一個；sq=(a,b) 橢圓"""
    C=np.array(C,float);t,N,B=frames(C);r=np.broadcast_to(np.asarray(r,float),(len(C),));a=np.linspace(0,2*np.pi,n+1);sa,sb=sq or (1,1)
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];P=[];U=[]
    for i in range(len(C)):
        q=r[i]*(1+(rs.normal(size=n+1)*jit if jit else 0))
        if jit: q=np.broadcast_to(q,(n+1,)).copy();q[-1]=q[0]
        P.append(C[i]+np.outer(np.cos(a)*q*sa,N[i])+np.outer(np.sin(a)*q*sb,B[i]));U.append(np.stack([a/(2*np.pi)*uvk[0],np.full(n+1,L[i]/L[-1]*uvk[1])],1))
    k=(np.arange(len(C)-1)[:,None]*(n+1)+np.arange(n)[None]).reshape(-1);T=np.concatenate([np.stack([k,k+1,k+n+2],1),np.stack([k,k+n+2,k+n+1],1)]);g=G(np.concatenate(P),np.concatenate(U),T)
    if cap:
        for i,s in ((0,-1),(len(C)-1,1)):
            c=C[i]+t[i]*r[i]*.25*s;q=P[i][:-1];T=[[n,j,(j+1)%n] if s>0 else [n,(j+1)%n,j] for j in range(n)];uvc=np.stack([.5+.5*np.cos(a[:-1]),.5+.5*np.sin(a[:-1])],1)*.12*np.array(uvk)
            g.add(G(np.r_[q,[c]],np.r_[uvc,[[.06*uvk[0],.06*uvk[1]]]],T))
    return g
def box(w,h,d,b=.01,seg=(1,1,1),uvk=1.,org=(0,0),grain=0,jit=0,rs=None):
    """削角的方塊，中心在原點。uv 照公尺，木紋（v）順著 grain 軸（0=x 1=y 2=z）"""
    S=np.array([w,h,d],float);b=min(b,S.min()*.45);g=G()
    for ax in range(3):
        i,j=(ax+1)%3,(ax+2)%3
        for s in (-1,1):
            ni,nj=seg[i],seg[j];li=np.r_[-S[i]/2,np.linspace(-S[i]/2+b,S[i]/2-b,ni+1),S[i]/2];lj=np.r_[-S[j]/2,np.linspace(-S[j]/2+b,S[j]/2-b,nj+1),S[j]/2]
            A,B=np.meshgrid(li,lj,indexing='ij');P=np.zeros(A.shape+(3,));P[...,i]=A;P[...,j]=B;P[...,ax]=s*S[ax]/2
            ed=((np.abs(A)>S[i]/2-b*.5)|(np.abs(B)>S[j]/2-b*.5));P[...,ax]=np.where(ed,s*(S[ax]/2-b*.45),P[...,ax])
            # 三面共用的稜線：往內收
            P[...,i]=np.where(np.abs(A)>S[i]/2-b*.5,np.sign(A)*(S[i]/2-b*.45),A);P[...,j]=np.where(np.abs(B)>S[j]/2-b*.5,np.sign(B)*(S[j]/2-b*.45),B)
            nI,nJ=len(li),len(lj);k=(np.arange(nI-1)[:,None]*nJ+np.arange(nJ-1)[None]).reshape(-1);T=np.concatenate([np.stack([k,k+nJ,k+nJ+1],1),np.stack([k,k+nJ+1,k+1],1)])
            if s<0: T=T[:,::-1]
            Q=P.reshape(-1,3);a,c=(i,j) if j==grain else (j,i)
            if grain==ax: a,c=i,j
            U=np.stack([Q[:,a]*uvk+org[0]+ax*.37,Q[:,c]*uvk+org[1]+s*.21],1);g.add(G(Q,U,T))
    if jit: g.P+=(rs.random(g.P.shape)-.5)*0
    return g
def noise(P,f,seed=0,o=3):
    """平滑的三維雜訊 -1..1"""
    r=np.zeros(len(P));a=1;s=0
    for k in range(o):
        q=P*f*2**k+seed*17.3+k*5.1;i=np.floor(q).astype(np.int64);t=q-i;t=t*t*(3-2*t);v=0
        for c in range(8):
            d=np.array([c&1,c>>1&1,c>>2&1]);h=((i+d)*np.array([73856093,19349663,83492791])).sum(1);h=(h^(h>>13))*1274126177;h=(h^(h>>16))&0xffff;w=np.prod(np.where(d,t,1-t),1);v=v+w*(h/32767.5-1)
        r+=a*v;s+=a;a*=.5
    return r/s
def weldp(g,e=1e-4):
    """同位置的點移到同一點（避免裂縫）"""
    return g
