# 鬚髮：沿著頭皮流動的一綹一綹石雕髮束
from drape import *
class Head:
    def __init__(s,D):
        X=D['X'];s.D=D;s.J=D['J'];q=np.unique(BQ);h=q[X[q][:,1]>1.50];s.F=np.array([f for f in BQ if (X[f][:,1]>1.50).all()]);n=np.zeros_like(X);c=np.cross(X[s.F[:,2]]-X[s.F[:,0]],X[s.F[:,3]]-X[s.F[:,1]]);[np.add.at(n,s.F[:,i],c) for i in range(4)];n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
        # 面中心與邊中點加密
        f=s.F;P=[X[h]];N=[n[h]]
        for w in ((.25,.25,.25,.25),(.5,.5,0,0),(0,.5,.5,0),(.4,.1,.1,.4),(.1,.4,.4,.1)): P.append((X[f]*np.array(w)[None,:,None]).sum(1));N.append((n[f]*np.array(w)[None,:,None]).sum(1))
        P=np.concatenate(P);N=np.concatenate(N);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
        # 去掉嘴、鼻孔、耳朵裡面朝內的點：由外往內看得到的才留
        c0=np.array([0,1.72,.045]);keep=((P-c0)*N).sum(1)>-.02;s.P=P[keep];s.N=N[keep];s.t=cKDTree(s.P);s.e=s.J['eye.L____head'];s.ez=s.e[2]+.012;s.top=X[h][:,1].max();s.c=np.array([0,s.e[1]+.030,s.e[2]-.085])
    def surf(s,p):
        d,i=s.t.query(p,k=6);w=1/(d+1e-4);w/=w.sum(-1,keepdims=True);q=(s.P[i]*w[...,None]).sum(-2);n=(s.N[i]*w[...,None]).sum(-2);n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9;return q,n
    def world(s,V):
        D=s.D;M=D['M']['head'];return np.asarray(V)@M[:3,:3].T+M[:3,3]-np.array([0,D['y'],0])
def lock(P,Nn,w,th,gro=2,cap=True,seed=0):
    """P 路徑、Nn 法線、w 半寬、th 厚：斷面是帶兩道溝的扁拱形"""
    P=np.asarray(P,float);m=len(P);t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9;n=Nn-t*(Nn*t).sum(1,keepdims=True);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;b=np.cross(t,n)
    a=np.linspace(-1,1,13);prof=np.sqrt(np.clip(1-a*a,0,1));gr=1-.20*(.5+.5*np.cos(a*np.pi*(gro+.5)*2+seed))*np.clip(1.15-abs(a),0,1);h=prof*gr;k=np.linspace(0,1,m);env=np.minimum(1,np.minimum((k+.02)/.12,1))
    R=[]
    for i in range(m): R.append(P[i]+b[i]*(a*w[i])[:,None]+n[i]*(h*th[i])[:,None])
    R=np.array(R);R2=P[:,None]+b[:,None]*(a[None,:,None]*w[:,None,None]*.92)-n[:,None]*(th*.45)[:,None,None]*prof[None,:,None]
    G=np.concatenate([R,R2[:,::-1]],1);G=np.concatenate([G,G[:,:1]],1)
    from rel import grid;return grid(G)
def trace(H,p,flow,L,off,step=.006,wave=(0,1,0),grav=0.,lift=None):
    """從 p 沿 flow 走 L 長；off(s) 是離頭皮的高度"""
    n_=max(5,int(L/step));P=[];N=[];p=np.array(p,float);q,n=H.surf(p);d=None
    for i in range(n_):
        s=i/(n_-1);q,n=H.surf(p);h=(p-q)@n;f=flow(p,n,s);f=f-n*(f@n) if h<off(s)+.012 and (lift is None or s<.26 or h<off(s)) else f;f=nz(f);d=f if d is None else nz(d*.62+f*.38);sd=np.cross(n,d);w=wave[0]*np.cos(s*2*np.pi*wave[1]+wave[2])*2*np.pi*wave[1]/L;p=p+(d+sd*w)*step;q,n=H.surf(p);h=(p-q)@n;o=off(s)
        if h<o: p=p+n*(o-h)
        elif h<o+.03 and lift is None: p=p+n*(o-h)*.35
        P.append(p.copy());N.append(n)
    P=np.array(P);N=np.array(N);from scipy.ndimage import gaussian_filter1d as g;return g(P,1.2,axis=0),g(N,2.,axis=0)
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def scalp(H,front=.066,temple=.030,nape=-.080,side=-.020):
    p=H.P;e=H.e;ax=abs(p[:,0]);y=p[:,1]-e[1];z=p[:,2];zc=.050
    hl=np.interp(ax,[0,.030,.055,.070,.085],[front,front-.002,(front+temple)/2+.006,temple,side])   # 前額髮際
    bk=np.interp(z,[-.06,.0,.030,.055,.075,.110,.2],[nape,nape,-.030,side,temple*.6,.2,.3]) # 兩側往後
    m=np.where(z>.060,(y>hl)&((z<.095)|(y>front-.006)),y>np.minimum(bk,.05))
    ear=(((z-.032)/.030)**2+((y+.010)/.038)**2<1)&(ax>.064);return m&~ear
def beardm(H,thick=1.):
    p=H.P;ey=H.e;ez=H.e[2]+.0;x,y,z=p.T;ax=abs(x);ym=ey[1]-.0665;sd=ez-z;top=np.interp(sd,[-.02,.010,.035,.060,.082],[ym-.001,ym+.001,ym+.012,ym+.034,ym+.056]);side=sst(.0,.009,top-y);back=np.clip((z-(ez-.098))/.022,0,1);under=np.clip((y-(ey[1]-.150))/.022,0,1);lips=np.clip((np.hypot(ax/.0275,(y-ym)/.0088)-.95)/.25,0,1);mus=sst(.036,.028,ax)*sst(ym+.021,ym+.015,y)*sst(ym-.006,ym+.002,y)*(z>ez-.01);return side*back*under*lips,mus*lips
def poisson(P,r,seed=0,n=99999):
    g=np.random.default_rng(seed);o=g.permutation(len(P));k=[];Q=np.zeros((0,3))
    for i in o:
        if len(k) and ((Q-P[i])**2).sum(1).min()<r*r: continue
        k.append(i);Q=P[k]
        if len(k)>=n: break
    return np.array(k)
def taper(s,root=.18,tip=.42,pw=.62): return (np.clip(s/root,0,1)**.7)*np.clip((1-s)/tip,0,1)**pw
def cap(H,h=.006,m=None,pts=None):
    """頭皮上墊一層，縫裡看不到光頭"""
    X=H.D['X'];ids=np.unique(H.F);k=cKDTree(pts).query(X[ids])[0];w=sst(.016,.004,k);n=H.surf(X[ids])[1];Y=X.copy();Y[ids]+=n*(h*w)[:,None]-n*((1-w)*.004)[:,None];f=H.F[(np.isin(H.F,ids[w>.02])).any(1)];return Y,QUAD(f)
def hair(H,L=.055,w=.0095,th=.0085,r=.0125,wave=(.0035,1.2),base=.003,rise=.010,style='short',seed=1,curl=.0,layers=1,comma=0.,**hl):
    """style: short 由頂旋往外；part 中分往兩側往後；back 往後梳"""
    g=np.random.default_rng(seed);m=scalp(H,**hl);P=H.P[m];C=np.array([0,H.top,.012]);out=[cap(H,.0055,pts=P)]
    for ly in range(layers):
        k=poisson(P,r,seed+ly);RT=[(P[i],0) for i in k if style!='part' or abs(P[i][0])>.010]
        if style=='part':
            zf=max(P[abs(P[:,0])<.02][:,2]);RT+=[(H.surf(np.array([q*.0022,H.top+.03,z]))[0],q) for z in np.arange(-.030,zf,.0085/(1+.3*ly)) for q in(1,-1)]
        for p,sq in RT:
            n=H.surf(p)[1];sd=sq or (1 if (p[0]+.004)>0 else -1)
            def flow(q,nn,s):
                a=q-C;a=a-nn*(a@nn);v=nz(a)
                if style=='part':
                    fz=1.6*sst(.050,.100,q[2])*sst(H.top-.005,H.top-.05,q[1]);v=nz(np.array([sd*1.,-.30,-.40])*max(0,1-1.8*s)+np.array([sd*.10,-1.,-.20])*(.12+1.5*s)+np.array([sd*.9*(1 if abs(q[0])<.075 else .2),0,-1.2])*fz)
                if style=='back': v=nz(np.array([q[0]*3.,.05,-1.])*(1-s)+np.array([0,-1.2,-.5])*(.2+1.2*s))
                return v+np.array([0,-.35,0])*s*(style!='short')
            l=L*g.uniform(.8,1.2)*(1. if style=='short' else np.interp(p[1]-H.e[1],[-.08,.10],[.62,1.]));bs=base+g.uniform(-.001,.0025)+.004*ly;o=lambda s,b=bs:b*min(1,s/.15)-.002*(s<.08)+rise*np.sin(np.pi*min(1,s*1.02))**.8*(1-.30*s);ph=g.uniform(0,6.28)
            wv=(wave[0]*g.uniform(.6,1.3),wave[1]*g.uniform(.8,1.25)*l/L,ph) if not comma else (comma*g.uniform(.7,1.3)*(1 if np.sin(p[1]*70+p[2]*50+p[0]*40)>-.2 else -1)*sd,.5,np.pi/2)
            Q,N=trace(H,p,flow,l,o,wave=wv);mm=len(Q);s=np.linspace(0,1,mm)
            if curl: Q=Q+N*(curl*np.clip((s-.55)/.45,0,1)**2)[:,None]
            out.append(lock(Q,N,w*g.uniform(.85,1.2)*taper(s,.05 if sq else .18)+.0004,th*g.uniform(.85,1.15)*taper(s,.09 if sq else .2,.5,.5)+.0004,2,seed=ph))
    return out
def beard(H,L=.05,w=.0085,th=.0085,r=.0105,wave=(.004,1.2),seed=3,chin=2.0,conv=.35,mus=.066,fw=.30,layers=1,wid=.040):
    g=np.random.default_rng(seed);a,b=beardm(H);e=H.e;ym=e[1]-.0665;jaw=np.interp(H.P[:,2],[e[2]-.10,e[2]-.03,e[2]+.02],[e[1]-.088,e[1]-.112,e[1]-.128]);sel=(a>.30)&(H.P[:,1]>jaw);P=H.P[sel];out=[cap(H,.004,pts=P)]
    for ly in range(layers):
        for i in poisson(P,r*(1-.12*ly),seed+ly):
            p=P[i];cx=np.exp(-(p[0]/wid)**2)*sst(ym+.012,ym-.022,p[1])*sst(e[2]-.045,e[2]-.01,p[2]);l=L*(1+(chin-1)*cx)*g.uniform(.82,1.12);y0=p[1]
            def flow(q,nn,s): return np.array([-q[0]*conv*18*s*(.3+s)+.30*np.sign(q[0])*(1-s)**2*min(1,abs(q[0])/.03),-1.,fw*(1-s)**1.5-.06*s])
            bs=.002+g.uniform(0,.003)+.005*ly;o=lambda s,bb=bs:bb*min(1,s/.15)-.002*(s<.08)+.008*np.sin(np.pi*min(1,s))**.7;ph=g.uniform(0,6.28);Q,N=trace(H,p,flow,l,o,wave=(wave[0]*g.uniform(.6,1.4)*min(1,l/.06),wave[1]*l/L*g.uniform(.75,1.2),ph),lift=1);s=np.linspace(0,1,len(Q))
            out.append(lock(Q,N,w*g.uniform(.85,1.2)*(1+.30*cx)*taper(s,.16,.55)+.0004,th*g.uniform(.85,1.2)*(1+.35*cx)*taper(s,.18,.6,.55)+.0004,2,seed=ph))
    for sg in(1,-1):
        for j in range(7):
            u=j/6;p=H.surf(np.array([sg*(.0010+.0135*u),ym+.0165-.0030*u-.0045*(j%2),e[2]+.05]))[0]
            def flow(q,nn,s):
                tx=.033-abs(q[0]);return np.array([sg*np.clip(tx/.016,-.25,1.),-.30-1.1*sst(.012,.034,abs(q[0])),-.25])
            l=mus*(1-.42*u)*(1.12 if j%2 else 1);Q,N=trace(H,p,flow,l,lambda s:-.001*(s<.1)+.0024+.0052*np.sin(np.pi*min(1,s*.95)),step=.003,wave=(.0012,1.,j*1.7),lift=1);s=np.linspace(0,1,len(Q));out.append(lock(Q,N,.0082*taper(s,.16,.55)+.0004,.0072*taper(s,.18,.55,.5)+.0004,2,seed=j))
    # 下唇下方一小撮
    for x in(-.007,0,.007):
        p=H.surf(np.array([x,ym-.0175,e[2]+.05]))[0];Q,N=trace(H,p,lambda q,n,s:np.array([-x*20*s,-1.,.35*(1-s)]),.030,lambda s:.002+.003*np.sin(np.pi*s),step=.003,wave=(.0005,1,0),lift=1);s=np.linspace(0,1,len(Q));out.append(lock(Q,N,.0048*taper(s,.25,.5)+.0004,.005*taper(s,.25,.5)+.0004,1))
    return out
def eyes(H):
    from rel import sph;o=[]
    for s in('L','R'):
        c=H.J[f'eye.{s}____head'];V,F=sph(c,.0136,28);d=nz(np.array([0,-.05,1.]));r=np.arccos(np.clip(((V-c)@d)/.0136,-1,1));V=V-d*(np.clip(1-abs(r-.44)/.07,0,1)*.0007+np.clip(1-r/.20,0,1)**.5*.0022)[:,None];o.append((V,F))
    return o
def brows(H,h=1.):
    out=[];e=H.e
    for sg in(1,-1):
        p=H.surf(np.array([sg*.0085,e[1]+.0195,e[2]+.05]))[0];Q,N=trace(H,p,lambda q,n,s:np.array([sg*1.,.42-.95*s,-.25-.4*s]),.047,lambda s:.0002,step=.003,wave=(0,1,0));s=np.linspace(0,1,len(Q));out.append(lock(Q,N,.0058*taper(s,.22,.85,.9)+.0003,.0042*h*taper(s,.25,.9,.9)+.0003,1,seed=1.5))
    return out
