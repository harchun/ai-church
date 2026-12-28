# 浮雕工具：模型 → 正交深度 → 壓成淺浮雕
import numpy as np,ctypes as ct,pickle,json,zlib,base64,struct,cv2,sys,os
sys.path.insert(0,'/home/claude/zoo')
fp=ct.POINTER(ct.c_float);ip=ct.POINTER(ct.c_int32);LB=ct.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'rast.so'))
def F32(a):return np.ascontiguousarray(a,np.float32)
def zbuf(T,W,H):
    z=np.full((H,W),-1e9,np.float32);T=F32(T);LB.rast(T.ctypes.data_as(fp),len(T),z.ctypes.data_as(fp),W,H);return z
def aomap(h,R,nd=16,ns=14):
    h=F32(h);o=np.empty_like(h);LB.ao(h.ctypes.data_as(fp),o.ctypes.data_as(fp),h.shape[1],h.shape[0],ct.c_float(R),nd,ns);return o
def rx(a):c,s=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):c,s=np.cos(a),np.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a):c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
eu=lambda e:rx(e[0])@ry(e[1])@rz(e[2])
# ---- 人 ----
def loadz(n):
    d=json.load(open('/home/claude/church/a/%s.json'%n));U=zlib.decompress(base64.b64decode(d['z']));L=struct.unpack('<I',U[:4])[0];return json.loads(U[4:4+L]),np.frombuffer(U[4+L:],np.uint8)
_PH=None
def un(d,U,dt):
    p,n,w,c=d['$'];b=U[p:p+n]
    if not w:return b.tobytes() and np.frombuffer(b.tobytes(),dt)
    m=n//w;k=m//c;v=np.zeros(m,np.uint32)
    for i in range(w):v|=b[i*m:(i+1)*m].astype(np.uint32)<<(8*i)
    d_=((v>>1).astype(np.int64))^(-(v&1).astype(np.int64));d_=d_.reshape(c,k);a=np.cumsum(d_,1)&((1<<(8*w))-1);return np.frombuffer(a.T.astype({1:np.uint8,2:np.uint16,4:np.uint32}[w]).tobytes(),dt)
def phong(V,N,F,n=2,al=.6):
    """依法線把三角面撐圓（Phong tessellation），回傳各頂點的混合資訊"""
    a,b,c=F.T;B=[]
    for i in range(n+1):
        for j in range(n+1-i):B.append((i/n,j/n,1-(i+j)/n))
    ix={};k=0
    for i in range(n+1):
        for j in range(n+1-i):ix[(i,j)]=k;k+=1
    T=[]
    for i in range(n):
        for j in range(n-i):
            T.append((ix[(i,j)],ix[(i+1,j)],ix[(i,j+1)]))
            if i+j<n-1:T.append((ix[(i+1,j)],ix[(i+1,j+1)],ix[(i,j+1)]))
    out=[]
    pa,pb,pc=V[a],V[b],V[c];na,nb,nc=N[a],N[b],N[c]
    for u,v,w in B:
        p=u*pa+v*pb+w*pc;q=lambda P0,N0:p-((p-P0)*N0).sum(1,keepdims=True)*N0
        out.append((1-al)*p+al*(u*q(pa,na)+v*q(pb,nb)+w*q(pc,nc)))
    P=np.stack(out,1);m=len(B);FF=(np.arange(len(F))[:,None,None]*m+np.array(T)[None]).reshape(-1,3);return P.reshape(-1,3),FF
def pmesh(k):
    global _PH
    if _PH is None:_PH=loadz('people')
    h,U=_PH;q=h[k]['l'][0];V=un(q['p'],U,np.uint16).reshape(-1,3)/65535*np.array(q['e'])+np.array(q['lo']);F=un(q['i'],U,np.uint16).reshape(-1,3).astype(int);N=un(q['n'],U,np.int8).reshape(-1,3)/127.;S=un(q['s'],U,np.uint8).reshape(-1,4).astype(int);w=un(q['w4'],U,np.uint8).reshape(-1,4)/255.;w=w/w.sum(1,keepdims=True);return V,F,S,w,h[k]['b'],h[k]['m'],N
PM={}
def person(k,pose={},drop=0):
    """pose: 骨名 -> (rx,ry,rz)；drop: 身體往下移"""
    if k not in PM:PM[k]=pmesh(k)
    V,F,S,w,b,m,N=PM[k];inv={v:n for n,v in m.items()};M=[]
    for i,q in enumerate(b):
        R=eu(pose.get(inv[i],(0,0,0)));p=np.array(q['p'],float);A=np.eye(4);A[:3,:3]=R
        if q['k']<0:A[:3,3]=p-np.array([0,drop,0]);M.append(A)
        else:A[:3,3]=p-np.array(b[q['k']]['p']);M.append(M[q['k']]@A)
    B=np.array([(M[i]@np.block([[np.eye(3),-np.array(q['p'],float)[:,None]],[np.zeros((1,3)),np.ones((1,1))]])) for i,q in enumerate(b)]);v4=np.c_[V,np.ones(len(V))];o=np.zeros((len(V),3));No=np.zeros((len(V),3))
    for j in range(4):o+=w[:,j:j+1]*np.einsum('nij,nj->ni',B[S[:,j]],v4)[:,:3];No+=w[:,j:j+1]*np.einsum('nij,nj->ni',B[S[:,j]][:,:3,:3],N)
    No/=np.linalg.norm(No,axis=1,keepdims=True)+1e-9;o,F=phong(o,No,F,3)
    J={inv[i]:M[i][:3,3].copy() for i in range(len(b))};JM={inv[i]:M[i] for i in range(len(b))};return o,F,J,JM
HY=0.9952;KN=0.5613
def pose(n,**k):
    P={'body':(0,0,0),'neck':(0,0,0),'head':(0,0,0)};d=0
    if n=='kneel':
        P.update(BLu=(-.12,0,0),BRu=(-.12,0,0),BLl=(1.6,0,0),BRl=(1.6,0,0));d=HY-(HY-KN)-.10;P['body']=(.10,0,0)
    if n=='sit':
        a=1.35;d=HY-(.42+.10);P.update(BLu=(-a,0,-.03),BRu=(-a,0,.03),BLl=(a+.04,0,0),BRl=(a-.04,0,0),FLu=(-.42,0,-.06),FRu=(-.42,0,.06),FLl=(-.78,0,-.24),FRl=(-.78,0,.24))
    if n=='walk':
        P.update(BLu=(-.38,0,0),BRu=(.34,0,0),BLl=(.10,0,0),BRl=(.36,0,0),FLu=(.28,0,.05),FRu=(-.34,0,-.05),FLl=(-.2,0,0),FRl=(-.35,0,0))
    if k.get('fold'):P.update(FLu=(-.50,0,-.16),FLl=(-1.45,0,-.42),FRu=(-.50,0,.16),FRl=(-1.45,0,.42));P['neck']=(.18,0,0);P['head']=(.22,0,0)
    if k.get('raise'):P.update(FLu=(-2.35,0,.35),FLl=(-.35,0,0),FRu=(-2.35,0,-.35),FRl=(-.35,0,0));P['head']=(-.35,0,0)
    P.update({a:b for a,b in k.items() if isinstance(b,tuple)});return P,k.get('drop',d)
def headonly(k,yaw=0):
    V,F,S,w,b,m,N=PM.get(k) or PM.setdefault(k,pmesh(k));h=(w*(S==m['head'])).sum(1);f=F[(h[F]>.5).all(1)];P,f=phong(V,N,f,3);c=np.array(b[m['head']]['p']);return (P-c)@ry(yaw).T,f
# ---- 動物 ----
AM={}
def vnorm(V,F,N):
    f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);_,k=np.unique(np.round(V*1e4).astype(np.int64),axis=0,return_inverse=True);k=k.ravel();o=np.zeros((k.max()+1,3))
    for i in range(3):np.add.at(o,k[F[:,i]],f)
    o=o[k];o/=np.linalg.norm(o,axis=1,keepdims=True)+1e-12;c=V.mean(0);sg=np.sign(((V-c)*o).sum());return o*sg
def mirror(G):
    if not G.get('mirror') or G.get('done'):return G
    V,N,W,F=G['V'],G['N'],G['W'],np.array(G['F']);n=len(V);nm=G['names'];sw=[nm.index(a[:-1]+('R' if a[-1]=='L' else 'L')) if a[-1] in 'LR' and a[:-1]+('R' if a[-1]=='L' else 'L') in nm else i for i,a in enumerate(nm)];f=np.array([-1,1,1]);G=dict(G);G['V']=np.concatenate([V,V*f]);G['N']=np.concatenate([N,N*f]);G['W']=np.concatenate([W,W[:,sw]]);G['F']=np.concatenate([F,F[:,::-1]+n]);G['fur']=np.concatenate([G['fur']]*2);G['done']=1;return G
def animal(k,pose={},lod=0,curl=0,kid=1):
    if k not in AM:AM[k]=mirror(pickle.load(open(f'/home/claude/zoo/cache/{k}.pkl','rb')))
    G=AM[k];J=G['J'];N=G['names'];M={}
    for n in N:
        p,q=J[n];q=np.array(q,float);A=np.eye(4);A[:3,:3]=eu(pose.get(n,(0,0,0)))
        if p is None:A[:3,3]=q-np.array([0,pose.get('drop',0),0]);M[n]=A
        else:A[:3,3]=q-np.array(J[p][1],float);M[n]=M[p]@A
    B=np.array([M[n]@np.block([[np.eye(3),-np.array(J[n][1],float)[:,None]],[np.zeros((1,3)),np.ones((1,1))]]) for n in N]);V=G['V'].astype(float);F=np.array(G['F']);W=G['W'].astype(float);Nn=vnorm(V,F,G['N'].astype(float));fur=G['fur'].astype(float)
    if curl:# 細分一次，沿法線起伏成一撮一撮的毛
        for _ in range(2):V,Nn,W,fur,F=subd(V,Nn,W,fur,F)
        from core import worley,noise
        w=worley(V.astype(np.float32),26. if curl==1 else 40.);w=w[0] if isinstance(w,tuple) else w;w=np.asarray(w);w=w if w.ndim==1 else w[:,0];V=V+Nn*(np.clip(1-w*1.25,0,1)**.6*(fur>.002)*np.minimum(fur*1.2,.030)*1.0)[:,None]
    v4=np.c_[V,np.ones(len(V))];T=np.einsum('nb,bij->nij',W/W.sum(1,keepdims=True),B);o=np.einsum('nij,nj->ni',T,v4)[:,:3]
    if not curl:
        No=np.einsum('nij,nj->ni',T[:,:3,:3],Nn);No/=np.linalg.norm(No,axis=1,keepdims=True)+1e-9;o,F=phong(o,No,F,3)
    return o,F,{n:M[n][:3,3].copy() for n in N},M
def subd(V,N,W,f,F):
    E=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1);u,i=np.unique(E,axis=0,return_inverse=True);i=i.reshape(3,-1)+len(V);m=lambda A:np.concatenate([A,(A[u[:,0]]+A[u[:,1]])/2]);Nn=m(N);Nn/=np.linalg.norm(Nn,axis=1,keepdims=True)+1e-9;a,b,c=F.T;d,e,g=i;return m(V),Nn,m(W),m(f),np.concatenate([np.c_[a,d,g],np.c_[d,b,e],np.c_[g,e,c],np.c_[d,e,g]])
# ---- 簡單形體（全部回傳 (V,F)）----
def grid(P):
    h,w=P.shape[:2];i=np.arange(h*w).reshape(h,w);a,b,c,d=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel();return P.reshape(-1,3),np.concatenate([np.c_[a,b,c],np.c_[a,c,d]])
def cat(L):
    v=[];f=[];n=0
    for V,F in L:v.append(np.asarray(V,float));f.append(np.asarray(F,int)+n);n+=len(V)
    return np.concatenate(v),np.concatenate(f)
def lathe(pr,n=48):
    pr=np.array(pr,float);a=np.linspace(0,2*np.pi,n+1);return grid(np.stack([pr[:,0:1]*np.cos(a),np.repeat(pr[:,1:2],n+1,1),pr[:,0:1]*np.sin(a)],-1))
def tube(P,r,n=14,cap=True):
    P=np.array(P,float);r=np.broadcast_to(np.array(r,float),(len(P),));t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9;u=np.cross(t[0],[0,0,1.]);u=u if np.linalg.norm(u)>.1 else np.cross(t[0],[1.,0,0]);u/=np.linalg.norm(u);R=[];a=np.linspace(0,2*np.pi,n+1)
    for i in range(len(P)):
        u=u-t[i]*(u@t[i]);u/=np.linalg.norm(u)+1e-9;v=np.cross(t[i],u);R.append(P[i]+r[i]*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v))
    V,F=grid(np.array(R));return V,F
def sph(c,r,n=24):
    r=np.broadcast_to(np.array(r,float),(3,));a=np.linspace(0,np.pi,n//2+1);b=np.linspace(0,2*np.pi,n+1);return grid(np.stack([c[0]+r[0]*np.sin(a)[:,None]*np.cos(b),np.repeat((c[1]+r[1]*np.cos(a))[:,None],n+1,1),c[2]+r[2]*np.sin(a)[:,None]*np.sin(b)],-1))
def box(c,s,R=None):
    c=np.array(c,float);s=np.array(s,float)/2;v=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)],float)*s
    if R is not None:v=v@np.asarray(R).T
    f=np.array([[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]]);return v+c,f
def spl(P,n):
    P=np.array(P,float);t=np.linspace(0,len(P)-1,n);i=np.clip(t.astype(int),0,len(P)-2);u=(t-i)[:,None];g=lambda k:P[np.clip(i+k,0,len(P)-1)];p0,p1,p2,p3=g(-1),g(0),g(1),g(2);return .5*(2*p1+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u*u+(3*p1-p0-3*p2+p3)*u**3)
def leaf(n=7,w=.3,l=1.,bend=.25,cup=.2):
    """葉片：沿 +y，基部在原點"""
    u=np.linspace(0,1,9);W=w*np.sin(np.pi*u**.75)**.9;P=[]
    for k,uu in enumerate(u):P.append([[W[k]*x,l*uu,bend*l*uu*uu-cup*w*(1-abs(x))*0+cup*w*abs(x)] for x in np.linspace(-1,1,n)])
    return grid(np.array(P))
def put(m,s=1.,R=None,t=(0,0,0)):
    V=np.asarray(m[0],float)*s
    if R is not None:V=V@np.asarray(R).T
    return V+np.array(t,float),m[1]
def foliage(blobs,n,size,rs,shape=None):
    """一團一團的葉子：每一片朝外"""
    L=[];lf=shape or leaf();tot=sum(b[3]**2 for b in blobs)
    for (x,y,z,r) in blobs:
        L.append(sph((x,y,z-r*.2),(r*.8,r*.76,r*.55),20))
        for _ in range(max(6,int(n*r*r/tot))):
            a=rs.uniform(0,2*np.pi);e=np.arcsin(rs.uniform(-.25,1));d=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)]);p=np.array([x,y,z])+d*np.array([r,r*.95,r*.85])*rs.uniform(.86,1.05);up=d*.55+np.array([rs.normal(0,.5),rs.normal(-.1,.5),rs.normal(.2,.3)]);up/=np.linalg.norm(up);nn=d-up*(d@up);nn/=np.linalg.norm(nn)+1e-9;s=np.cross(up,nn);R=np.c_[s,up,nn];k=size*rs.uniform(.75,1.3);L.append(put(lf,k,R,p-up*k*.4))
    return cat(L)
# ---- 畫布 ----
class Panel:
    def __init__(s,W,H,ppm):s.W,s.H,s.k=W,H,ppm;s.h=np.zeros((H,W),np.float32);s.tilt=.16
    def px(s,V):# 公尺（x 向右、y 向上、z 向外）→ 像素
        return np.stack([V[:,0]*s.k+s.W/2,s.H-V[:,1]*s.k,V[:,2]*s.k],1)
    def el(s,m,at=(0,0),sc=1.,yaw=0,pitch=None,base=0.,rel=.04,det=.55,sg=.05,rnd=.006,flat=.85,roll=0,shift=0,clampd=.02,fine=.012):
        """放一件東西。at 腳底位置（公尺）；base 底面高；rel 最大厚度"""
        V=np.asarray(m[0],float)@ry(yaw).T
        if roll:V=V@rz(roll).T
        V=V@rx(s.tilt if pitch is None else pitch).T*sc+np.array([at[0],at[1],0]);T=s.px(V)[np.asarray(m[1])];z=zbuf(T,s.W,s.H)/s.k;M=z>-1e6
        if not M.any():return s
        return s.lay(np.where(M,z,0),M,base,rel,det,sg,rnd,flat,clampd,fine)
    def lay(s,z,M,base,rel,det=.55,sg=.05,rnd=.006,flat=.85,clampd=.02,fine=.012):
        lo,hi=np.percentile(z[M],[.5,99.9]);hi=max(hi,lo+1e-4);w=M.astype(np.float32);g=max(.6,sg*s.k);b=lambda a:cv2.GaussianBlur(a.astype(np.float32),(0,0),g);bl=b(z*w)/np.maximum(b(w),1e-3);d=np.tanh((z-bl)/clampd)*clampd*det;g2=max(.6,fine*s.k);b2=lambda a:cv2.GaussianBlur(a.astype(np.float32),(0,0),g2);l2=b2(z*w)/np.maximum(b2(w),1e-3);d=d+np.tanh((z-l2)/(clampd*.45))*clampd*.45*det*.9;t=np.maximum((bl-lo)/(hi-lo),0);c=rel*(1-np.exp(-2.1*t))/(1-np.exp(-2.1))*flat+rel*(1-flat)+d;e=cv2.distanceTransform(w.astype(np.uint8),cv2.DIST_L2,5)/s.k;r=np.clip(e/rnd,0,1);r=np.sqrt(np.clip(1-(1-r)**2,0,1));h=base+np.maximum(c,.0015)*(.35+.65*r)*np.clip(r*3,0,1);s.h=np.where(M,np.maximum(h,base*np.clip(r*3,0,1)+s.h*(1-np.clip(r*3,0,1))),s.h).astype(np.float32);return s
    def sil(s,poly,base,rel,rnd=.05,tex=None,lat=1.):
        """剪影形狀（山、雲、地面）；poly 公尺"""
        P=np.array(poly,float);P=np.stack([P[:,0]*s.k+s.W/2,s.H-P[:,1]*s.k],1);M=np.zeros((s.H,s.W),np.uint8);cv2.fillPoly(M,[np.round(P*16).astype(np.int32)],1,cv2.LINE_8,4);w=M>0
        if not w.any():return s
        e=cv2.distanceTransform(M,cv2.DIST_L2,5)/s.k;r=1-np.exp(-e/rnd);h=base+rel*r
        if tex is not None:h=h+tex*np.clip(e/.01,0,1)
        s.h=np.where(w,np.maximum(h,base),s.h).astype(np.float32);return s
    def add(s,d,M=None):s.h=s.h+(d if M is None else np.where(M,d,0)).astype(np.float32);return s
    def XY(s):return np.meshgrid((np.arange(s.W)+.5-s.W/2)/s.k,(s.H-np.arange(s.H)-.5)/s.k)
def nfield(H,W,scale,seed,oct=4):
    rs=np.random.RandomState(seed);o=np.zeros((H,W),np.float32);a=1;t=0
    for k in range(oct):
        g=scale/2**k;h,w=int(H/g)+4,int(W/g)+4;n=rs.uniform(-1,1,(h,w)).astype(np.float32);o+=a*cv2.resize(n,(int(w*g),int(h*g)),interpolation=cv2.INTER_CUBIC)[int(g):int(g)+H,int(g):int(g)+W];t+=a;a*=.5
    return o/t
def shade(h,k,L=(-.45,.55,.7),gold=True):
    """預覽：鎏金青銅"""
    gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8*k;gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8*k;n=np.dstack([-gx,gy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True);a=aomap(h*k,60);a=np.clip(a,0,1);L=np.array(L)/np.linalg.norm(L);d=np.clip(n@L,0,1);hv=L+np.array([0,0,1.]);hv/=np.linalg.norm(hv);sp=np.clip(n@hv,0,1)**28;sky=.5+.5*n[...,1];g=np.array([.83,.58,.22]);dk=np.array([.15,.10,.055]);t=np.clip((a-.35)/.5,0,1)[...,None]**1.3;c=dk*(1-t)+g*t;o=c*(.95*d[...,None]*np.clip(a[...,None]*1.3,0,1)+.32*a[...,None]*(.6+.6*sky[...,None]))+np.array([1.,.82,.5])*(sp*a*.55)[...,None];return (np.clip(o,0,1)**(1/2.2)*255).astype(np.uint8),n,a
