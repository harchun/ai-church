# 組裝：布料加厚、撫平 → 合併 → 去掉看不到的面 → 遮蔽 → 簡化成三級
from hair import *
import stprops as PR
from rel import cat,rx,ry,rz,zbuf
import meshoptimizer as mo
def quads_of(D):
    """回傳各片布 (頂點索引陣列, 四邊形)"""
    L=[np.asarray(D['Fc'])]+[f+o for o,nu,nt_,f in D.get('sheets',[])];return L
def catmull(V,Q,it=1):
    """四邊形細分，邊界照邊界線處理"""
    V=np.asarray(V,float);Q=np.asarray(Q)
    for _ in range(it):
        n=len(V);E=np.sort(np.concatenate([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]),1);u,inv,cnt=np.unique(E,axis=0,return_inverse=True,return_counts=True);inv=inv.reshape(4,-1);fc=V[Q].mean(1);es=np.zeros((len(u),3));[np.add.at(es,inv[i],fc) for i in range(4)];mid=V[u].mean(1);bd=cnt==1;ep=np.where(bd[:,None],mid,(mid*2+es)/4)
        ep[cnt>2]=mid[cnt>2];F=np.zeros((n,3));c=np.zeros(n);[np.add.at(F,Q[:,i],fc) for i in range(4)];[np.add.at(c,Q[:,i],1) for i in range(4)];R=np.zeros((n,3));ce=np.zeros(n)
        for i in(0,1): np.add.at(R,u[:,i],mid);np.add.at(ce,u[:,i],1)
        k=np.maximum(ce,1)[:,None];W=(F/np.maximum(c,1)[:,None]+2*R/k+(k-3)*V)/k;bv=np.zeros(n,bool);bv[u[bd].ravel()]=1;Rb=np.zeros((n,3));cb=np.zeros(n)
        for i in(0,1): np.add.at(Rb,u[bd][:,i],V[u[bd][:,1-i]]);np.add.at(cb,u[bd][:,i],1)
        W=np.where(bv[:,None],np.where((cb==2)[:,None],.75*V+.125*Rb,V),W);W[c==0]=V[c==0];a=n+len(u);fi=a+np.arange(len(Q));e=n+inv
        Q=np.concatenate([np.c_[Q[:,i],e[i],fi,e[(i+3)%4]] for i in range(4)]);V=np.concatenate([W,ep,fc])
    return V,Q
def qn(V,Q):
    c=np.cross(V[Q[:,2]]-V[Q[:,0]],V[Q[:,3]]-V[Q[:,1]]);n=np.zeros_like(V);[np.add.at(n,Q[:,i],c) for i in range(4)];return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def lap(V,Q,it=2,a=.5):
    E=np.concatenate([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]);n=len(V)
    for i in range(it):
        for l in(a,-a*.96) if it>0 else (a,):
            S=np.zeros_like(V);c=np.zeros(n);np.add.at(S,E[:,0],V[E[:,1]]);np.add.at(S,E[:,1],V[E[:,0]]);np.add.at(c,E[:,0],1);np.add.at(c,E[:,1],1);V=V+l*(S/np.maximum(c,1)[:,None]-V)*(c>0)[:,None]
    return V
def solid(V,Q,th):
    """布加厚：往裡面推一層，四周封邊"""
    n=qn(V,Q);I=V-n*th;m=len(V);E=np.concatenate([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]);S=np.sort(E,1);u,inv,cnt=np.unique(S,axis=0,return_inverse=True,return_counts=True);b=E[cnt[inv.ravel()]==1];R=np.c_[b[:,1],b[:,0],b[:,0]+m,b[:,1]+m];return np.concatenate([V,I]),np.concatenate([Q,Q[:,::-1]+m,R])
def cloth(D,th=(.008,.010,.011),sm_=(2,7,4)):
    X=D['S'].X.astype(float);o=[]
    for i,Q in enumerate(quads_of(D)):
        ids,inv=np.unique(Q,return_inverse=True);q=inv.reshape(Q.shape);V=lap(X[ids],q,sm_[min(i,2)]);V,q=catmull(V,q,1);V,q=solid(V,q,th[min(i,2)]);o.append((V,QUAD(q)))
    return o
def bodyparts(D):
    X=D['B'];j=lambda k:J1(D,k);hd=D['X'][BQ][:,:,1].min(1)>1.42;W=wmat();nm=[k for k in ORD];hl=[i for i,k in enumerate(nm) if 'finger' in k or 'wrist' in k or 'metacarpal' in k or 'lowerarm' in k];ft=[i for i,k in enumerate(nm) if 'foot' in k or 'toe' in k or 'lowerleg02' in k];h=W[:,hl].sum(1)>.5;f=W[:,ft].sum(1)>.5;k=hd|h[BQ].all(1)|f[BQ].all(1);Q=BQ[k];ids,inv=np.unique(Q,return_inverse=True);V,q=catmull(X[ids],inv.reshape(Q.shape),1);return [(V,QUAD(q))]
def crease(V,F,deg=38):
    V=np.asarray(V,float);F=np.asarray(F);k=np.unique(np.round(V*2e4).astype(np.int64),axis=0,return_inverse=True)[1].ravel();fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);ar=np.linalg.norm(fn,axis=1);ok=ar>1e-12;F=F[ok];fn=fn[ok];u=fn/ar[ok][:,None];c=np.cos(np.radians(deg));O=[];N=[];T=np.zeros_like(F);G={}
    from collections import defaultdict
    at=defaultdict(list)
    for t,f in enumerate(F):
        for i in range(3): at[k[f[i]]].append(t)
    for t,f in enumerate(F):
        for i in range(3):
            kk=k[f[i]];s=[q for q in at[kk] if u[q]@u[t]>c];n=nz(fn[s].sum(0));key=(kk,tuple(np.round(n*40).astype(int)))
            if key not in G: G[key]=len(O);O.append(V[f[i]]);N.append(n)
            T[t,i]=G[key]
    return np.array(O),T,np.array(N)
def vnorm(V,F):
    c=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);n=np.zeros_like(V);[np.add.at(n,F[:,i],c) for i in range(3)];return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def weld(V,F,q=2e5):
    k,i,inv=np.unique(np.round(V*q).astype(np.int64),axis=0,return_index=True,return_inverse=True);F=inv.ravel()[F];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];return V[i],F
def fib(n):
    i=np.arange(n)+.5;y=1-2*i/n;a=np.pi*(1+5**.5)*i;r=np.sqrt(1-y*y);return np.c_[r*np.cos(a),y,r*np.sin(a)]
def vis(V,F,N,nd=160,res=640,floor=True):
    """從四面八方看：回傳每點遮蔽（天光）與是否看得到"""
    T=V[F];ds=fib(nd);ds=ds[ds[:,1]>-.55];num=np.zeros(len(V));den=np.zeros(len(V));see=np.zeros(len(V),np.int32);c=(V.min(0)+V.max(0))/2;s=res/(np.linalg.norm(np.ptp(V,axis=0))*1.02)
    for d in ds:
        a=nz(np.cross(d,[0,1,0] if abs(d[1])<.95 else [1,0,0]));b=np.cross(d,a);R=np.stack([a,b,d]);P=(V-c)@R.T*s;P[:,:2]+=res/2;z=zbuf(P[F],res,res);x=np.clip(P[:,0].astype(int),0,res-1);y=np.clip(P[:,1].astype(int),0,res-1);nd_=N@d;v=P[:,2]>z[y,x]-1.6-2.2*(1-np.clip(nd_,0,1));w=np.clip(nd_,0,1)*(1.0 if d[1]>0 else .35);num+=v*w;den+=w;see+=v&(nd_>.02)
    return num/np.maximum(den,1e-6),see
def simp(V,F,N,n,err=.02,wn=.35,prune=False):
    I=np.ascontiguousarray(F.ravel().astype(np.uint32));o=np.zeros_like(I);A=np.ascontiguousarray(N.astype(np.float32));P=np.ascontiguousarray(V.astype(np.float32));e=np.zeros(1,np.float32)
    k=mo.simplify_with_attributes(o,I,P,A,np.full(3,wn,np.float32),None,len(I),len(P),int(n*3),err,0,e) if 0 else mo.simplify(o,I,P,len(I),len(P),target_index_count=int(n*3),target_error=err,options=mo.SIMPLIFY_PRUNE if prune else 0)
    k=k if isinstance(k,(int,np.integer)) else k[0];T=o[:k].reshape(-1,3).astype(int);u,inv=np.unique(T,return_inverse=True);return u,inv.reshape(-1,3)
def handf(D,s):
    """手的座標：掌心位置、手指方向、掌心朝向、橫向（食指側）"""
    J=D['J'];M=D['M'][f'wrist.{s}'];h=lambda k:J[B[k]['head']];w=h(f'wrist.{s}');m=np.mean([h(f'finger{f}-1.{s}') for f in(2,3,4,5)],0);P=Pose(D['X']);pn=palm(P,s);d=nz(m-w);x=nz(h(f'finger2-1.{s}')-h(f'finger5-1.{s}'));c=w*.38+m*.62;R=M[:3,:3];o=(M@np.r_[c,1])[:3]-np.array([0,D['y'],0]);return o,R@d,R@pn,R@x
def place(m,o,X,Y,Z=None):
    """器物的 x、y 軸對到世界方向"""
    Y=nz(Y);X=np.asarray(X,float);X=nz(X-Y*(X@Y));Z=np.cross(X,Y);V=np.asarray(m[0],float);return V@np.stack([X,Y,Z])+np.asarray(o),m[1]
BUD=((4600,6000,9600,2800),(1100,1200,2800,700),(240,260,760,180))
def finish(D,name,hairs,items,plin=(.37,.31,.085),show=True,mir=False):
    t0=time.time();H=Head(D);Hs=[(H.world(v),f) for v,f in hairs+brows(H)];L=[]
    for S in(bodyparts(D)+[(H.world(v),f) for v,f in eyes(H)],Hs,cloth(D)): V,F=cat(S);V,F=weld(V,F);L.append((V,F,vnorm(V,F)))
    pr=[crease(*m) for m in items];pb=PR.plinth(*plin);pr.append(crease(pb[0]-np.array([0,plin[2]-.012,0]),pb[1],30));L+=pr;g_=[0,1,2]+[3]*(len(pr)-1)+[4]
    V=np.concatenate([a for a,_,_ in L]);o=np.cumsum([0]+[len(a) for a,_,_ in L]);F=np.concatenate([f+k for (_,f,_),k in zip(L,o)]);N=np.concatenate([a for _,_,a in L]);grp=np.concatenate([np.full(len(f),g) for g,(_,f,_) in zip(g_,L)])
    if mir: V=V*np.array([-1,1,1]);N=N*np.array([-1,1,1]);F=F[:,::-1]
    a,see=vis(V,F,N);keep=(see[F]>0).any(1);F=F[keep];grp=grp[keep];out=[]
    for li,bd in enumerate(BUD):
        T=[F[grp==4]]
        for g,tn in enumerate(bd):
            f=F[grp==g]
            if len(f): u,t=simp(V,f,N,tn,(.08,.25,1.)[li],prune=li>0);T.append(u[t])
        T=np.concatenate(T);u,t=np.unique(T,return_inverse=True);out.append((V[u],t.reshape(-1,3),N[u],a[u]))
    print(name,[len(x[1]) for x in out],round(time.time()-t0,1),flush=True);pickle.dump(out,open(OUT+name+'.st','wb'))
    if show:
        import cv2;im=[shade(out[0][0],out[0][1],y,H=1000,box=(-.75,.75,-.10,2.25),W=640) for y in(0,.75,-.75)]+[shade(out[1][0],out[1][1],0,H=1000,box=(-.75,.75,-.10,2.25),W=640)];cv2.imwrite(OUT+'p_'+name+'.jpg',np.hstack(im),[1,88])
    return out
