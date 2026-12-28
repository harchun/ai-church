from st import *
sys.path.insert(0,"/home/claude/statue")
from pvs import sheetv,shade
QUAD=lambda F:np.concatenate([np.asarray(F)[:,[0,1,2]],np.asarray(F)[:,[0,2,3]]])
BQ=np.array([f for f,g in zip(F0,G0) if g=='body'])
def simulate(n,cfg,dx=.011,log=1):
    t0=time.time();X=norm(shape(**cfg['body']));P=Pose(X);legs(P,cfg.get('free','L'),cfg.get('ck',1.));cfg['pose'](P);R1=P.local();R0=arms(X,1.50,0,-.40)
    def A(k):
        Y,M=pose(X,lerpR(R0,R1,k));y=Y[FEET][:,1].min();return Y-np.array([0,y,0]),M,y
    S=Sim();BO=Body();TP,_,yT=A(0.);J=joints(X);tp=topf(TP,J);c=cfg['tu']
    V,Fc,U,FPt,row=tunic(J,tp,dx=dx,**c);nt=len(V);S.add(V,Fc,FPt);NA=cfg.get('NA',96);ks=[max(0,min(1,(i-6)/(NA-14))) for i in range(NA+1)];ks=[k*k*(3-2*k) for k in ks];pv=BO.at(TP)
    for i in range(NA):
        nx=BO.at(A(ks[i+1])[0]) if ks[i+1]!=ks[i] else pv;S.step(pv,nx,vmax=2.2);pv=nx
    Bd,M,y=A(1.);print(n,'arms',round(time.time()-t0,1),flush=True)
    # 束腰
    Jp={k:(M[B0_(k)]@np.r_[J[k],1])[:3]-np.array([0,y,0]) for k in ()}
    wc=(M['spine04']@np.r_[J['spine04____head'],1])[:3]-np.array([0,y,0]);yb=wc[1]+cfg.get('belt',.02);y_=np.array([V[row==r][:,1].mean() for r in range(row.max()+1)]);r=int(np.argmin(abs(y_-(J['spine04____head'][1]+cfg.get('belt',.02)+.03))));idx=np.where(row==r)[0]
    q=Bd[FEETB];q=q[(abs(q[:,1]-yb)<.014)&(abs(q[:,0]-wc[0])<.24)];hx=np.percentile(abs(q[:,0]-wc[0]),97);hx=min(hx,.19);a=hx+.012;b=(q[:,2].max()-q[:,2].min())/2+.012;z0=(q[:,2].max()+q[:,2].min())/2
    qq=S.X[idx];th=np.arctan2(qq[:,2]-z0,qq[:,0]-wc[0]);o=np.argsort(th);m=len(o);t=np.arange(m)/m*2*np.pi-np.pi+.02;per=np.pi*(3*(a+b)-np.sqrt((3*a+b)*(a+3*b)));full=2*c['hb']*2*(1+(c['flare']-1)*.3);pl=max(16,int(m/6.5));lam=per/pl;rt=full/per;amp=min(.013,lam*np.sqrt(max(0,rt-1))/np.pi*1.05);T=np.zeros((m,3),np.float32);rr=1+amp/((a+b)/2)*(np.sin(t*pl)+.35*np.sin(t*pl*.37+1));T[o]=np.c_[wc[0]+np.cos(t)*a*rr,np.full(m,yb+.02),z0+np.sin(t)*b*rr]
    P0=S.X[idx].copy()
    for i in range(36): k=(i+1)/36;k=k*k*(3-2*k);S.pin(idx,P0+(T-P0)*k);S.step(pv,pv)
    S.pin(idx,T)
    for i in range(cfg.get('set',150)): S.step(pv,pv,drag=.6 if i<95 else 4.)
    print(n,'belt',round(time.time()-t0,1),'verts',len(S.X),flush=True)
    return dict(X=X,B=Bd,M=M,y=y,J=J,S=S,pv=pv,idx=idx,T=T,Fc=Fc,U=U,nt=nt,yb=yb,wc=wc,wa=(a,b,z0),BO=BO)
FEETB=np.unique(BQ)
def J1(D,k): return (D['M'][ [q for q in ORD if B[q]['head']==k][0] ]@np.r_[D['J'][k],1])[:3]-np.array([0,D['y'],0])
