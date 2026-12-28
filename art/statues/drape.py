from mk import *
sm=lambda k:k*k*(3-2*k)
def grid2(nu,nt_):
    i=np.arange(nu*nt_).reshape(nt_,nu);a,b,c,d=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel();return np.c_[a,b,c,d]
def addsheet(D,P,dx,kb=2e-5,ks=1e-8,kh=6e-7):
    """P[t,u]：初始位置；原長一律是 dx 的方格"""
    S=D['S'];nt_,nu=P.shape[:2];F=grid2(nu,nt_);uv=np.stack(np.meshgrid(np.arange(nu)*dx,-np.arange(nt_)*dx),-1).reshape(-1,2);o=len(S.X);S.add(P.reshape(-1,3),F,uv[F],kb=kb,ks=ks,kh=kh);return o,F
def bodytop(D,x,z,r=.016):
    q=D['B'][FEETB];q=np.concatenate([q,D['S'].X[:D['nt']]]);q=q[q[:,1]<J1(D,'neck01____head')[1]+.035];m=(abs(q[:,0]-x)<r)&(abs(q[:,2]-z)<r);return q[m][:,1].max() if m.any() else None
def strip(D,w=.62,lf=.46,lb=1.05,dx=.012,side=1,x0=.075,x1=.27,zs=None,frames=150):
    """搭在肩上的一片：前面垂到腰，後面垂到小腿"""
    S=D['S'];sh=J1(D,'upperarm01.L____head' if side>0 else 'upperarm01.R____head');zs=sh[2]-.012 if zs is None else zs;nu=int(w/dx)+1;nf=int(lf/dx);nb=int(lb/dx);nt_=nf+nb+1
    xs=np.linspace(x0,x1,nu);per=(x1-x0);amp=min(.016,.5*per/14*np.sqrt(max(0,(w/per)**2-1))/np.pi*1.6);P=np.zeros((nt_,nu,3));top=[]
    for i,x in enumerate(xs):
        y=max([bodytop(D,side*x,zs+e) or 0 for e in(-.015,0,.015)]);top.append(y)
    top=np.array(top);from scipy.ndimage import gaussian_filter1d as g1;top=g1(np.maximum(top,g1(top,3)),3)+.018
    pl=np.sin(np.arange(nu)/nu*2*np.pi*13)*amp
    for r in range(nt_):
        b=(r-nf)*dx;s=abs(b);sg=-1 if b>0 else 1;R=.075;a=min(np.pi/2,s/R);dz=R*np.sin(a);dy=R*(1-np.cos(a))+max(0,s-R*np.pi/2)
        spread=min(1,s/.30);X=xs+(np.linspace(-.5,.5,nu)*.20)*spread*(1 if b>0 else .55)
        zz=zs+sg*(dz+ (.075 if b<0 else .11)*min(1,s/.12));P[r]=np.c_[side*X,top+pl*(1-.5*spread)-dy,np.full(nu,zz)]
    o,F=addsheet(D,P if side>0 else P[:,::-1],dx);rw=lambda r:o+r*nu+np.arange(nu);pr=np.concatenate([rw(nf-1),rw(nf),rw(nf+1)]);pi0,pp0=S_pins(D)
    S.pin(np.r_[pi0,pr],np.r_[pp0,S.X[pr]]);
    for i in range(frames): S.step(D['pv'],D['pv'],drag=.7 if i<frames*.6 else 3.5,vmax=1.6)
    D.setdefault('pins',[]).append((pr,S.X[pr].copy()));D.setdefault('sheets',[]).append((o,nu,nt_,F));return D
def S_pins(D):
    I=[D['idx']];T=[D['T']]
    for a,b in D.get('pins',[]): I.append(a);T.append(b)
    return np.concatenate(I),np.concatenate(T)
def wrap(D,l=1.02,fold=.15,gather=1.42,dx=.0125,th0=-.62*np.pi,extra=.36,yk=0.,rise=.05,bun=.74,rl=.02,hold='L',frames=(50,95,130)):
    """繞腰一圈：從左後方經右側到前面，再搭在左前臂上"""
    S=D['S'];a,b,z0=D['wa'];wc=D['wc'];yb=D['yb']+.03+yk;sg=1 if hold=='L' else -1
    # 角度：0=左(+x)，順時針看過去 後(-90°)→右(180°)→前(90°)；從 th0 往負方向轉到前面偏左
    ths=np.linspace(th0,-2*np.pi+.30*np.pi,400);ra,rb=a+.035,b+.045;g=np.c_[np.cos(ths)*ra,np.sin(ths)*rb];L=np.r_[0,np.cumsum(np.hypot(*np.diff(g,axis=0).T))];per=L[-1];nw=int(per*gather/dx);nx=int(extra/dx);nu=nw+nx+1;nt_=int(l/dx)+1;nf=int(fold/dx);P=np.zeros((nt_,nu,3))
    s=np.linspace(0,per,nw+1);tt=np.interp(s,L,ths);pl=.013*np.sin(np.arange(nw+1)/7.2*2*np.pi)+.004*np.sin(np.arange(nw+1)/17.*2*np.pi)
    # 前面的上緣由右往左升高
    fr=np.clip((-tt-np.pi)/(.70*np.pi),0,1);yl=yb+rise*fr-.015*np.sin(np.clip((-tt-.6*np.pi)/(np.pi),0,1)*np.pi)
    e1=np.array([.25,0,.97]);e1/=np.linalg.norm(e1)
    for r in range(nt_):
        t=(r-nf)*dx;out=(.012+.030*min(1,t/.25)+ .05*max(0,t-.2)) if t>=0 else .034+.012*min(1,-t/.05);n=np.c_[np.cos(tt)/ra,np.sin(tt)/rb];n/=np.linalg.norm(n,axis=1,keepdims=True);q=np.c_[np.cos(tt)*ra,np.sin(tt)*rb]+n*(out+pl)[:,None]
        y=yl-abs(t);P[r,:nw+1]=np.c_[sg*q[:,0]+wc[0],y,q[:,1]+z0]
        c=P[r,nw];k=np.arange(1,nx+1)*dx;P[r,nw+1:]=c+k[:,None]*np.array([sg*e1[0]*.35,0,e1[2]])
    if sg<0: pass
    o,F=addsheet(D,P,dx,kb=2.6e-5);id_=lambda r,c:o+np.asarray(r)*nu+np.asarray(c)
    top=np.concatenate([id_(nf,np.arange(nw+1)),id_(nf+1,np.arange(nw+1))]);pi0,pp0=S_pins(D);S.pin(np.r_[pi0,top],np.r_[pp0,S.X[top]])
    for i in range(frames[0]): S.step(D['pv'],D['pv'],drag=.8,vmax=1.6)
    # 左緣收到前臂上
    E=J1(D,f'lowerarm01.{hold}____head');W=J1(D,f'wrist.{hold}____head');ax=W-E;ln=np.linalg.norm(ax);ax/=ln;up=np.array([0,1.,0]);up-=ax*(up@ax);up/=np.linalg.norm(up);rows=np.arange(0,int(bun*nt_));m=len(rows);cb=nw+1
    f=np.linspace(0,1,m);zig=np.sin(f*2*np.pi*4.5);pos=E+ax*(ln*(.20+.50*f+.05*zig*0))[:,None]+up*(.058+.012*np.cos(f*2*np.pi*9))[:,None]+ax*(.012*np.sin(f*2*np.pi*9))[:,None]
    b0=id_(rows,cb);s0=S.X[b0].copy();mid=s0*.35+pos*.65+np.array([0,.17,0]);outd=nz(np.cross(ax,up));outd=outd if outd[0]*sg>0 else -outd
    lst=id_(rows,nu-1);l0=S.X[lst].copy();lm=l0*.3+(pos+outd*.10)*.7+np.array([0,.26,0]);l1=pos+outd*.17-np.array([0,.10,0])
    keep=top[(np.arange(len(top))%(nw+1))<nw-10];
    for i in range(frames[1]):
        k=sm((i+1)/frames[1]);q=(1-k)**2*s0+2*k*(1-k)*mid+k*k*pos;q2=(1-k)**2*l0+2*k*(1-k)*lm+k*k*l1;S.pin(np.r_[pi0,keep,b0,lst],np.r_[pp0,S_at(top,P,o,keep),q,q2]);S.step(D['pv'],D['pv'],drag=.8,vmax=2.4)
    S.pin(np.r_[pi0,keep,b0],np.r_[pp0,S_at(top,P,o,keep),pos])
    for i in range(frames[2]): S.step(D['pv'],D['pv'],drag=.7 if i<frames[2]*.6 else 4.,vmax=1.6)
    D.setdefault('pins',[]).append((np.r_[keep,b0],np.r_[S_at(top,P,o,keep),pos]));D.setdefault('sheets',[]).append((o,nu,nt_,F));return D
def S_at(top,P,o,ids): return P.reshape(-1,3)[np.asarray(ids)-o].astype(np.float32)
def geom(D):
    Q=D['S'].X.astype(float);V=[D['B'],Q];F=[QUAD(BQ),QUAD(D['Fc'])+len(D['B'])]
    for o,nu,nt_,f in D.get('sheets',[]): F.append(QUAD(f)+o+len(D['B']))
    return np.concatenate(V),np.concatenate(F)
