# 打版 → 穿上 → 束腰 → 頭巾，全部用自己的布料解算
import numpy as np,ctypes,time,sys,os
from collections import defaultdict
from body import *
L=ctypes.CDLL('./cl.so');fp=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_float));ip=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_int));cf=ctypes.c_float
def topf(P,J,nk=.105):
    if J['head____head'][1]<1.3: nk=.085
    from scipy.ndimage import gaussian_filter1d
    B0=P[:13380];m=B0[:,1]<J['neck01____head'][1]+.10;xs=np.arange(0,.86,.01);t=np.array([max([-9]+list(B0[m&(abs(abs(B0[:,0])-x)<.012),1])) for x in xs]);i0=int(nk/.01);t[:i0]=t[i0];g=np.where(t>0)[0][-1];t[g:]=t[g];t=np.maximum(t,gaussian_filter1d(t,2));return lambda x:float(np.interp(abs(x),xs,t))+.016
def tunic(J,top,hem=.07,W=.72,hb=.36,flare=1.12,open_=.25,d=.17,neck=(.115,.10,.045),dx=.011,off=0.,split=False,sl=.105,zf=0.):
    """V 初始位置、P 版型（算原長）、U 貼圖座標（每面每角）、F 四邊形"""
    sh=J['upperarm01.L____head'];Y=top(neck[0])+off;N=int(round(W/dx));nb=int(round(hb/dx));R=int(round((Y-hem)/dx));ro=int(round(open_/dx));z0=sh[2]+zf;d=d+off;sl=sl+off;V=[];idx={};row={}
    nk=lambda side,i,r:abs((i+.5)*dx)<neck[0]*np.sqrt(max(0,1-((r+.5)*dx/neck[1+side])**2)) if (r+.5)*dx<neck[1+side] else False
    # 領口邊的點貼到橢圓上
    def snap(side,i,r):
        x,s=i*dx,r*dx;a,b=neck[0],neck[1+side]
        if s>b+dx: return x,s
        c=[nk(side,i+p,r+q) for p in(-1,0) for q in((-1,0) if r>0 else (0,))]
        if any(c) and not all(c):
            if r==0: return np.sign(x)*a,0.
            k=1/max(1e-6,np.hypot(x/a,s/b));k=np.clip(k,.6,1.6);return x*k,s*k
        return x,s
    def v(side,i,r):
        k=(side,i,r)
        if r==0 or (r>=ro and abs(i)==nb) or (r==ro and abs(i)>nb): k=(0,i,r)
        if split and side==0 and i==0 and r>0: k=(side,'c',r,side_[0])
        if k in idx: return idx[k]
        x,s=snap(side,i,r);t=(r-ro)/max(1,R-ro);Yr=top(x)+off
        if r<ro:
            y=Yr+(Y-ro*dx-Yr)*(s/(ro*dx));g=np.sin(min(1,s/.17)*np.pi/2);tz=d*np.sqrt(max(0,1-(i/nb)**2))*g if abs(i)<nb else 0;z=max(tz,sl*np.sin(np.pi*min(1,s/(ro*dx)))**.6) if abs(i)>nb*.55 else tz
        else: y=Y-s;f=1+(flare-1)*t;z=d*np.sqrt(max(0,1-(i/nb)**2))*(1+.25*t);x*=f
        if side==1: z=-z
        if split and side==0 and i==0 and r>0: x+=.004*side_[0]
        idx[k]=len(V);V.append([x,y,z0+z]);row[idx[k]]=r;return idx[k]
    Fc=[];FU=[];FP=[];side_=[1]
    for side in (0,1):
        for r in range(R):
            w=N if r<ro else nb
            for i in range(-w,w):
                if nk(side,i,r): continue
                side_[0]=1 if i>=0 else -1;q=[(i,r),(i+1,r),(i+1,r+1),(i,r+1)];a=[v(side,*k) for k in q];uv=[];pp=[]
                for k in q: x,s=snap(side,*k);uv.append([x+2.*side,-s]);t=max(0,(k[1]-ro)/max(1,R-ro));pp.append([x*(1+(flare-1)*t),-s])
                if side==0: a=a[::-1];uv=uv[::-1];pp=pp[::-1]
                Fc.append(a);FU.append(uv);FP.append(pp)
    return np.array(V),np.array(Fc),np.array(FU),np.array(FP),np.array([row[i] for i in range(len(V))])
def sheet(w,l,dx,f):
    nx,ny=int(round(w/dx)),int(round(l/dx));V=[];Fc=[];U=[];g=lambda i,j:[(i/nx-.5)*w,-j/ny*l]
    for j in range(ny+1):
        for i in range(nx+1): V.append(f((i/nx-.5)*w,j/ny*l))
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i;Fc.append([a,a+1,a+nx+2,a+nx+1]);U.append([g(i,j),g(i+1,j),g(i+1,j+1),g(i,j+1)])
    return np.array(V),np.array(Fc),np.array(U),(nx,ny)
def cons(Fc,FP,ks,kh,kb):
    """邊、對角、彎曲"""
    E=defaultdict(list);C=[];R=[];K=[]
    ln=lambda p,q:float(np.hypot(*(p-q)))
    for f,(q,p) in enumerate(zip(Fc,FP)):
        for i in range(4): a,b=q[i],q[(i+1)%4];E[(min(a,b),max(a,b))].append((f,i))
        for i,j in ((0,2),(1,3)): C.append((q[i],q[j]));R.append(ln(p[i],p[j]));K.append(kh)
    for (a,b),l in E.items(): C.append((a,b));R.append(np.mean([ln(FP[f][i],FP[f][(i+1)%4]) for f,i in l]));K.append(ks)
    for (a,b),l in E.items():
        if len(l)!=2: continue
        (f,i),(g,j)=l;q,p=Fc[f],FP[f];Q,P=Fc[g],FP[g]
        for v,o in ((q[i],q[(i-1)%4]),(q[(i+1)%4],q[(i+2)%4])):
            m=list(Q).index(v);o2=Q[(m-1)%4] if Q[(m+1)%4] in (a,b) else Q[(m+1)%4];iv=list(q).index(v);io=list(q).index(o);jo=list(Q).index(o2);C.append((o,o2));R.append(ln(p[iv],p[io])+ln(P[m],P[jo]));K.append(kb)
    return np.array(C,np.int32),np.array(R,np.float32),np.array(K,np.float32)
class Body:
    """身體：原頂點加上邊與面的中點，間距約八公釐"""
    def __init__(s):
        BF=np.array([f for f,g in zip(F0,G0) if g=='body']);s.F=BF;E=sorted({tuple(sorted((f[i],f[(i+1)%4]))) for f in BF for i in range(4)});s.E=np.array(E);s.u=np.unique(BF)
    def at(s,B):
        n=np.zeros_like(B);q=np.cross(B[s.F[:,2]]-B[s.F[:,0]],B[s.F[:,3]]-B[s.F[:,1]]);[np.add.at(n,s.F[:,i],q) for i in range(4)];n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12;P=np.concatenate([B[s.u],B[s.E].mean(1),B[s.F].mean(1)]);N=np.concatenate([n[s.u],n[s.E].mean(1),n[s.F].mean(1)]);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;return P.astype(np.float32).copy(),N.astype(np.float32).copy()
class Sim:
    def __init__(s): s.X=np.zeros((0,3),np.float32);s.V=s.X.copy();s.U=s.X.copy();s.W=np.zeros(0,np.float32);s.C=np.zeros((0,2),np.int32);s.R=np.zeros(0,np.float32);s.K=np.zeros(0,np.float32);s.pi=np.zeros(0,np.int32);s.pp=np.zeros((0,3),np.float32);s.g=0;s.f=0
    def add(s,V,Fc,FP,ks=1e-8,kh=6e-7,kb=2e-5):
        o=len(s.X);C,R,K=cons(Fc,FP,ks,kh,kb);U=np.zeros((len(V),3));U[Fc.ravel(),:2]=FP.reshape(-1,2);U[:,0]+=s.g*10
        # 前後片在版型上分開
        c=V[Fc].mean(1);z=np.median(V[:,2]);bk=np.zeros(len(V),bool);bk[Fc[c[:,2]<z].ravel()]=1;U[:,2]=np.where(bk,1.,0);s.g+=1
        s.X=np.r_[s.X,V.astype(np.float32)];s.V=np.r_[s.V,np.zeros_like(V,np.float32)];s.U=np.r_[s.U,U.astype(np.float32)];s.W=np.r_[s.W,np.ones(len(V),np.float32)];p=np.random.default_rng(1).permutation(len(C));s.C=np.r_[s.C,(C+o)];s.R=np.r_[s.R,R];s.K=np.r_[s.K,K];return np.arange(o,o+len(V))
    def pin(s,i,p):
        s.pi=np.asarray(i,np.int32);s.pp=np.asarray(p,np.float32).reshape(-1,3).copy();s.W[:]=1;s.W[s.pi]=0
    def free(s): s.W[:]=1;s.pi=np.zeros(0,np.int32);s.pp=np.zeros((0,3),np.float32)
    def step(s,b0,b1,sub=14,dt=1/60,grav=9.8,th=.0055,mu=.45,self_=.0088,drag=1.,vmax=1.3,mus=.22):
        X=np.ascontiguousarray(s.X);V=np.ascontiguousarray(s.V);C=np.ascontiguousarray(s.C)
        L.frame(len(X),fp(X),fp(V),fp(s.W),fp(s.U),len(C),ip(C),fp(s.R),fp(s.K),len(b0[0]),fp(b0[0]),fp(b1[0]),fp(b0[1]),fp(b1[1]),len(s.pi),ip(s.pi),fp(s.pp),sub,cf(dt),cf(grav),cf(th),cf(mu),cf(self_),cf(drag),cf(vmax),cf(mus),s.f);s.X=X;s.V=V;s.f+=1
CFG={'pilgrim':dict(tu=dict(W=.70,hb=.40,hem=.05,flare=1.14),belt=.055,veil=(1.55,1.62),arm=.16),
'pilgrim2':dict(tu=dict(W=.68,hb=.36,hem=.05,flare=1.10),belt=.05,coat=dict(W=.56,hb=.39,hem=.20,flare=1.12,open_=.29),veil=(.98,.98),arm=.18),
'pilgrim3':dict(tu=dict(W=.62,hb=.37,hem=.045,flare=1.20),belt=.09,veil=(1.42,1.45),arm=.14),
'pilgrim4':dict(tu=dict(W=.48,hb=.385,hem=.48,flare=1.10),belt=.04,arm=.19),
'pilgrim5':dict(tu=dict(W=.37,hb=.29,hem=.36,flare=1.12,open_=.185,d=.135,neck=(.094,.108,.034),sl=.085,zf=.014),belt=.03,arm=.17)}
def waist(P,y,tol=.012):
    q=P[:13380];k=min(1,q[:,1].max()/1.7);q=q[(abs(q[:,1]-y)<tol)&(abs(q[:,0])<(.26 if k>.95 else .165))];hx=np.percentile(abs(q[:,0]),97);return min(hx,.20 if k>.95 else .150),(q[:,2].max()-q[:,2].min())/2,(q[:,2].max()+q[:,2].min())/2
def main(n,dx=.011):
    c=CFG[n];t0=time.time();X=norm(shape(**CH[n]));J=joints(X);S=Sim();BO=Body();A=lambda k:BO.at(pose(X,arms(X,1.50+(c['arm']-1.50)*k,.05*k,-.40-.40*k))[0]);tp=topf(pose(X,arms(X,1.50,0,-.40))[0],J)
    V,Fc,U,FP,row=tunic(J,tp,dx=dx,**c['tu']);nt=len(V);ntf=len(Fc);it=S.add(V,Fc,FP);AF=Fc;AU=U
    if 'coat' in c:
        V2,F2,U2,P2,_=tunic(J,tp,dx=dx,off=.022,neck=(.120,.19,.05),split=True,**c['coat']);ic=S.add(V2,F2,P2,kb=6e-5);AF=np.r_[AF,F2+nt];AU=np.r_[AU,U2+np.array([10,0])]
    if 'coat' in c:
        # 肩線假縫在內衣上，胸前一條短繫帶
        cc=[];rr=[]
        for i in np.where(_==0)[0]:
            if abs(V2[i,0])>.21: continue
            j=np.where(row==0)[0];j=j[np.argmin(abs(V[j,0]-V2[i,0]))];cc.append((j,i+nt));rr.append(.0115)
        fr=[i for i in range(len(V2)) if abs(abs(V2[i,0])-.004)<1e-6 and V2[i,2]>J['upperarm01.L____head'][2]];fr=sorted(fr,key=lambda i:-V2[i,1]);k=[i for i in fr if .02<(V2[fr[0],1]-V2[i,1])<.05]
        for i in k:
            for j in k:
                if V2[i,0]>0>V2[j,0] and abs(V2[i,1]-V2[j,1])<1e-6: cc.append((i+nt,j+nt));rr.append(.10)
        print('basted',len(cc));S.C=np.r_[S.C,np.array(cc,np.int32)];S.R=np.r_[S.R,np.array(rr,np.float32)];S.K=np.r_[S.K,np.full(len(cc),1e-8,np.float32)]
    print(n,'verts',len(S.X),'cons',len(S.C),round(time.time()-t0,1),'s',flush=True);NA=84;ks=[max(0,min(1,(i-8)/(NA-14))) for i in range(NA+1)];ks=[k*k*(3-2*k) for k in ks];pv=A(0)
    for i in range(NA): nx=A(ks[i+1]) if ks[i+1]!=ks[i] else pv;S.step(pv,nx);pv=nx
    B=pose(X,arms(X,c['arm'],.05,-.80))[0];print('arms down',round(time.time()-t0,1),'s',flush=True)
    # 束腰：一整列收到腰上，打成細褶
    yb=J['spine05____head'][1]+c['belt']+.03;y_=np.array([V[row==r][:,1].mean() for r in range(row.max()+1)]);r=int(np.argmin(abs(y_-yb)));idx=np.where(row==r)[0];a,b,z0=waist(B,yb+.02);a+=.012;b+=.012;q=S.X[idx];th=np.arctan2(q[:,2]-z0,q[:,0]);o=np.argsort(th);m=len(o);t=np.arange(m)/m*2*np.pi-np.pi+.02;per=np.pi*(3*(a+b)-np.sqrt((3*a+b)*(a+3*b)));full=2*c['tu']['hb']*2*(1+(c['tu']['flare']-1)*.3);pl=max(16,int(m/6.5));lam=per/pl;rt=full/per;amp=min(.013,lam*np.sqrt(max(0,rt-1))/np.pi*1.05);T=np.zeros((m,3),np.float32);rr=1+amp/((a+b)/2)*(np.sin(t*pl)+.35*np.sin(t*pl*.37+1));T[o]=np.c_[np.cos(t)*a*rr,np.full(m,yb+.022),z0+np.sin(t)*b*rr];print('belt',m,'pleats',pl,'amp',round(amp,4),'ratio',round(rt,2))
    P0=S.X[idx].copy();NB=36
    for i in range(NB): k=(i+1)/NB;k=k*k*(3-2*k);S.pin(idx,P0+(T-P0)*k);S.step(pv,pv)
    S.pin(idx,T)
    for i in range(170): S.step(pv,pv,drag=.6 if i<110 else 4.)
    print('belted',round(time.time()-t0,1),'s',flush=True);out=dict(B=B,F=AF,U=AU,nt=nt,ntf=ntf,belt=idx,yb=yb,wa=np.array([a-.012,b-.012,z0]))
    if 'veil' in c:
        w,l=c['veil'];H=B[:13380];H=H[H[:,1]>J['head____head'][1]];yt=H[:,1].max();zc=H[H[:,1]>yt-.02][:,2].mean();zf=zc+.066
        def surf(x,z): q=H[(abs(H[:,0]-x)<.014)&(abs(H[:,2]-z)<.014)];return q[:,1].max() if len(q) else yt-.05
        ys={k/100:surf(k/100,zf) for k in range(0,8)}
        def f(u,v):
            k=min(ys,key=lambda q:abs(q-min(abs(u),.07)));t=min(1,v/.08);t=t*t*(3-2*t);s=min(1,max(0,(abs(u)-.07)/.05));s=s*s*(3-2*s);e=(1-t)*(1-s);return [u*(1-.0*e),(yt+.012)*(1-e)+(ys[k]+.007)*e,zf-v]
        V3,F3,U3,(nx,ny)=sheet(w,l,dx,f);F3=F3[:,::-1];U3=U3[:,::-1];im=S.add(V3,F3,U3,kb=1.2e-5 if n!='pilgrim2' else 2e-5);hp=np.array([i for i in range(nx+1) if abs(V3[i,0])<.052]+[i+nx+1 for i in range(nx+1) if abs(V3[i,0])<.040]);pi=np.r_[idx,im[hp]];pp=np.r_[T,V3[hp]];S.pin(pi,pp)
        for i in range(330): S.step(pv,pv,drag=.5 if i<210 else (2. if i<270 else 6.),vmax=1.6)
        out.update(M=S.X[im].astype(float),MV=V3,MF=F3,MU=U3,mw=w,ml=l);print('veil',round(time.time()-t0,1),'s',flush=True)
    out.update(C=S.X[:len(V)+(len(V2) if 'coat' in c else 0)].astype(float),V=V);np.savez(f'{n}.npz',**out);print('done',round(time.time()-t0,1),'s')
if __name__=='__main__':
    for n in sys.argv[1:]: main(n)
