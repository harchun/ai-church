# 高模 -> 遊戲模型：減面、UV、烘焙、骨架權重
import numpy as np,cv2,time,ctypes as ct,meshoptimizer as mo,xatlas,clay
from core import *
from meshoptimizer._loader import lib as _ML
_ML.meshopt_simplifyWithAttributes.argtypes=[ct.POINTER(ct.c_uint),ct.POINTER(ct.c_uint),ct.c_size_t,ct.POINTER(ct.c_float),ct.c_size_t,ct.c_size_t,ct.POINTER(ct.c_float),ct.c_size_t,ct.POINTER(ct.c_float),ct.c_size_t,ct.POINTER(ct.c_ubyte),ct.c_size_t,ct.c_float,ct.c_uint,ct.POINTER(ct.c_float)]
_ML.meshopt_simplifyWithAttributes.restype=ct.c_size_t
def warp(V,D):
    """D: [(center,r0,r1,scale)] 把重要部位放大，減面與 UV 就會多分一些"""
    W=np.asarray(V,float).copy()
    for c,r0,r1,s in D:
        c=np.asarray(c,float);d=W-c;r=np.linalg.norm(d,axis=1);x=np.linspace(0,max(r.max(),r1)*1.01,4000);t=np.clip((r1-x)/(r1-r0),0,1);m=1+(s-1)*t*t*(3-2*t);f=np.concatenate([[0],np.cumsum((m[1:]+m[:-1])/2*np.diff(x))]);W=c+d*(np.interp(r,x,f)/np.maximum(r,1e-9))[:,None]
    return W.astype(np.float32)
def simp(V,F,n,D=(),N=None,nw=.0,err=1.,lock=None):
    W=warp(V,D);lock=np.zeros(len(V),np.uint8) if lock is None else lock;I=np.ascontiguousarray(F,np.uint32).ravel();dst=np.empty_like(I);e=np.zeros(1,np.float32)
    if N is not None and nw>0:k=mo.simplify_with_attributes(dst,I,W,np.ascontiguousarray(N,np.float32),np.full(3,nw,np.float32),target_index_count=n*3,target_error=err,result_error=e,vertex_lock=lock)
    else:k=mo.simplify(dst,I,W,target_index_count=n*3,target_error=err,result_error=e)
    return dst[:k].reshape(-1,3).astype(np.int32),float(e[0])
def compact(V,F):
    u,i=np.unique(F,return_inverse=True);return V[u],i.reshape(-1,3).astype(np.int32),u
def unwrap(V,F,D=(),cost=4.,res=1024,pad=3):
    at=xatlas.Atlas();at.add_mesh(warp(V,D),F.astype(np.uint32));c=xatlas.ChartOptions();c.max_cost=cost;c.max_iterations=3;p=xatlas.PackOptions();p.resolution=res;p.padding=pad;p.bilinear=True;p.bruteForce=False
    at.generate(c,p);m,I,uv=at[0];print('  UV 塊',at.chart_count,'利用率',round(float(at.utilization),3) if not hasattr(at.utilization,'__len__') else at.utilization,'頂點',len(V),'->',len(m),'圖',at.width,at.height)
    w,h=at.width,at.height;s=max(w,h);uv=uv*np.array([w/s,h/s]) if w!=h else uv
    return m.astype(int),I.astype(np.int32),uv.astype(np.float32)
def raster(uv,F,R):
    """每個貼圖點屬於哪個三角形、重心座標"""
    P=np.stack([uv[:,0]*R,uv[:,1]*R,np.zeros(len(uv))],1).astype(np.float32);Z=np.empty(R*R,np.float32);O=np.zeros((R*R,9),np.float32);M=np.array([1,0,0,0, 0,-1,0,0, 0,0,1,1],np.float32)
    N=np.zeros_like(P);clay.R.ras(clay.P(P),clay.P(N),None,None,np.ascontiguousarray(F,np.int32).ctypes.data_as(clay.ip),len(F),clay.P(M),ct.c_float(1),ct.c_float(0),ct.c_float(0),1,R,R,clay.P(Z),clay.P(O))
    hit=Z<1e29;t=O[:,8].astype(np.int64);id=np.nonzero(hit)[0];t=t[id];x=(id%R)+.5;y=(id//R)+.5 # y = v*R（列 0 是 v=0）
    a,b,c=P[F[t,0]],P[F[t,1]],P[F[t,2]];A=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1])
    w0=((b[:,0]-x)*(c[:,1]-y)-(c[:,0]-x)*(b[:,1]-y))/A;w1=((c[:,0]-x)*(a[:,1]-y)-(a[:,0]-x)*(c[:,1]-y))/A
    return id,t,np.stack([w0,w1,1-w0-w1],1)
def uvgrad(V,uv,F):
    e1=V[F[:,1]]-V[F[:,0]];e2=V[F[:,2]]-V[F[:,0]];n=np.cross(e1,e2);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-20
    M=np.stack([e1,e2,n],1).astype(float);M+=np.eye(3)*1e-12;d1=uv[F[:,1]]-uv[F[:,0]];d2=uv[F[:,2]]-uv[F[:,0]];Z=np.zeros(len(F))
    gu=np.linalg.solve(M,np.stack([d1[:,0],d2[:,0],Z],1)[...,None])[...,0];gv=np.linalg.solve(M,np.stack([d1[:,1],d2[:,1],Z],1)[...,None])[...,0];return gu,gv
def tangent(nd,N,gu,gv):
    """物件空間法線 -> three.js perturbNormal2Arb 的切線空間"""
    pr=lambda g:g-N*(g*N).sum(1,keepdims=True)
    T,B=pr(gu),pr(gv);s=1/np.sqrt(np.maximum((T*T).sum(1),(B*B).sum(1))+1e-20);T*=s[:,None];B*=s[:,None];M=np.stack([T,B,N],2)
    x=np.linalg.solve(M+np.eye(3)*1e-9,nd[...,None])[...,0];x[:,2]=np.maximum(x[:,2],.15);return x/np.linalg.norm(x,axis=1,keepdims=True)
def fill(img,mask):
    """空白處填最近的顏色"""
    d,l=cv2.distanceTransformWithLabels((~mask).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    lab=np.zeros(l.max()+1,np.int64);ii=np.nonzero(mask.ravel())[0];lab[l.ravel()[ii]]=ii
    return img.reshape(-1,img.shape[-1])[lab[l.ravel()]].reshape(img.shape)
def flow(a,P,N,sig=.012,D=None,T=None):
    """依部位混合的毛流方向與骨頭、毛長"""
    if D is None:D,T=a.parts(P)
    n=len(a.P);U=[i for i in range(n) if a.P[i]['op']==0];w=D[:,U].astype(np.float32);w-=w.min(1,keepdims=True);w*=-1/sig;np.exp(w,out=w);w[w<.01]=0;w/=w.sum(1,keepdims=True)
    C=np.zeros((len(P),3));st=np.cumsum([0]+[len(x) for x in a.S])
    for j,i in enumerate(U):
        k=np.nonzero(w[:,j]>0)[0]
        if not len(k):continue
        p,m=a.P[i],a.meta[i]
        if p['type']==0:
            S=[x for x,s0 in zip(a.S,st) if s0==p['s0']][0];t=T[k,i];q=np.stack([np.interp(t,S[:,15],S[:,3+c]) for c in range(3)],1)*m['cd']
        elif p['type']==2:q=np.repeat(nrm(p['a'][3:6]-p['a'][:3])[None],len(k),0)*(m['cd'] or 1)
        else:
            q=np.zeros((len(k),3))
            if m.get('cd') is not None:q=np.repeat(np.asarray(m['cd'],float)[None],len(k),0)
        C[k]+=q*w[k,j][:,None]
    return C,w,U
def bones(a,D,T,sig=.018):
    n=len(a.P);U=[i for i in range(n) if a.P[i]['op']==0 and a.meta[i].get('w') is not None];d=D[:,U];dm=d.min(1,keepdims=True);w=np.exp(-(d-dm)/sig);w[w<.004]=0;w/=w.sum(1,keepdims=True);out={}
    def add(b,k,v):
        if b not in out:out[b]=np.zeros(len(D))
        out[b][k]+=v
    for j,i in enumerate(U):
        k=np.nonzero(w[:,j]>0)[0]
        if not len(k):continue
        W=a.meta[i]['w'];v=w[k,j]
        if isinstance(W,str):add(W,k,v)
        elif isinstance(W,dict):
            for b,x in W.items():add(b,k,v*x)
        else:
            t=T[k,i]
            for q in range(len(W)):
                t0,b=W[q];f=np.ones(len(k))
                if q>0:x=np.clip((t-W[q-1][0])/max(t0-W[q-1][0],1e-6),0,1);f=np.minimum(f,x*x*(3-2*x))
                if q<len(W)-1:x=np.clip((t-t0)/max(W[q+1][0]-t0,1e-6),0,1);f=np.minimum(f,1-x*x*(3-2*x))
                if isinstance(b,dict):
                    for bb,x_ in b.items():add(bb,k,v*f*x_)
                else:add(b,k,v*f)
    return out
def nbr_smooth(F,n,X,it=2,lam=.5):
    import scipy.sparse as sp
    E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);E=np.concatenate([E,E[:,::-1]]);A=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)).tocsr();A.data[:]=1;d=np.asarray(A.sum(1)).ravel();d[d==0]=1
    for _ in range(it):X=X*(1-lam)+lam*(A@X)/d[:,None]
    return X

def ridge(a,P,N,e=.004,sig=.012,k=40,ns=45000,seed=1):
    """沿雕塑的毛綹走向：取曲率最小方向，附近平均後回傳每點方向（無正負號）與可信度"""
    from scipy.spatial import cKDTree
    if getattr(a,'_rg',None):T,g_,M=a._rg;d,j=T.query(P,6);g=np.exp(-(d/sig)**2)+1e-9;M=np.einsum('nk,nkab->nab',g,M[j]);l,E=np.linalg.eigh(M);v=E[:,:,2];return nrm(v-N*(v*N).sum(1,keepdims=True)),(l[:,2]-l[:,1])/(l[:,2]+1e-9)
    R=np.random.RandomState(seed);i=R.permutation(len(P))[:ns];p=P[i];n=N[i];H=np.zeros((len(p),3,3))
    for q in range(3):
        d=np.zeros(3);d[q]=e;H[:,q]=(a.grad(p+d,.002)-a.grad(p-d,.002))/(2*e)
    H=(H+H.transpose(0,2,1))/2;t1=nrm(np.cross(n,np.array([.3,.2,1.])));t2=np.cross(n,t1);A=np.einsum('ni,nij,nj->n',t1,H,t1);B=np.einsum('ni,nij,nj->n',t1,H,t2);C=np.einsum('ni,nij,nj->n',t2,H,t2)
    th=.5*np.arctan2(2*B,A-C);v1=t1*np.cos(th)[:,None]+t2*np.sin(th)[:,None];v2=np.cross(n,v1);an=np.sqrt((A-C)**2+4*B*B);w=np.minimum(an,60)
    M=v2[:,:,None]*v2[:,None,:]*w[:,None,None];T=cKDTree(p);d,j=T.query(p,k);g=np.exp(-(d/sig)**2)*((n[j]*n[:,None]).sum(2)>.2);M=np.einsum('nk,nkab->nab',g,M[j]);M=np.einsum('nk,nkab->nab',g,M[j])
    a._rg=(T,None,M);return ridge(a,P,N,e,sig)
