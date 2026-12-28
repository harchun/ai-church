import numpy as np
# 翅膀：在 (y 向前, z 向上) 平面排羽毛，再彎成屋頂狀的弧面；每片羽毛都有羽軸、翼片弧度與刻紋
rng=np.random.default_rng(11)
S=np.array([-.060,.262]);E=np.array([-.150,.415]);W=np.array([-.085,.560]);H=np.array([.055,.598])
def bez(P,t):
    t=np.asarray(t,float)[...,None];n=len(P)-1;from math import comb
    return sum(comb(n,i)*(1-t)**(n-i)*t**i*P[i] for i in range(n+1))
def surf(q,off):  # q[...,2] -> 3D，off 為沿法向外移
    y,z=q[...,0],q[...,1]
    def X(y,z):
        k=np.clip((z-.262)/.30,0,1.2);f=np.clip((y+.06)/.46,-.3,1.1)
        return .040+.115*np.sin(np.clip(k,0,1)*1.75)-.030*np.clip(f,0,1)**1.5-.10*np.clip(z-.50,0,.2)-.25*np.clip(z-.47,0,.2)**1.0+.02*np.sin(np.clip(f,0,1)*3.1)
    e=1e-3;x=X(y,z);dy=(X(y+e,z)-X(y-e,z))/2/e;dz=(X(y,z+e)-X(y,z-e))/2/e
    n=np.stack([np.ones_like(x),-dy,-dz],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
    return np.stack([x,y,z],-1)+n*np.asarray(off)[...,None]
V=[];Fc=[];U=[];nv=0
def feather(b,ang,L,w,lay,curve=.0,tip=.55,nl=22,nw=8,camber=.0016,lift=.0):
    global nv
    t=np.linspace(0,1,nl+1);s=np.linspace(-1,1,nw+1)
    a=ang+curve*(t-.2);dt=L/nl;cx=b[0]+np.r_[0,np.cumsum(np.cos(a[:-1]))]*dt;cz=b[1]+np.r_[0,np.cumsum(np.sin(a[:-1]))]*dt
    prof=np.minimum(1,(t/.10+.35))*np.where(t>tip,np.sqrt(np.clip(1-((t-tip)/(1-tip))**2.3,0,1)),1);prof=np.maximum(prof,.02)
    T,Sg=np.meshgrid(t,s,indexing='ij');wd=w*prof[:,None]*Sg*np.where(Sg<0,1.12,.88)
    nx=-np.sin(a)[:,None];nz=np.cos(a)[:,None];q=np.stack([cx[:,None]+nx*wd,cz[:,None]+nz*wd],-1)
    off=lay+camber*(1-Sg**2)*np.sin(np.clip(T*1.15,0,1)*np.pi)**.6+.0011*np.exp(-(Sg/.13)**2)*(1-T*.6)-.0010*(Sg>.0)*Sg+lift*T**2
    # 翼片邊緣偶爾的裂口
    P=surf(q,off);i=np.arange((nl+1)*(nw+1)).reshape(nl+1,nw+1)
    A,B,C,D=i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel()
    V.append(P.reshape(-1,3));Fc.append(np.r_[np.c_[A,B,C],np.c_[A,C,D]]+nv);U.append(np.c_[(Sg*.5+.5).ravel(),(T*L/.10).ravel()]);nv+=len(i.ravel())
R=np.deg2rad
# 初級飛羽 11
for i in range(11):
    k=i/10;b=bez([H+[.0,.0],(H+W)/2+[0,.004],W],k);feather(b,R(-3-52*k**1.1),.375*(1-.40*k**.9),.0135+.002*k,-.0052+.0009*i,curve=R(-14+4*k),tip=.72,nl=20,nw=6)
# 次級飛羽 13
for i in range(13):
    k=(i+1)/13;b=bez([W,(W+E)/2+[-.028,.02],E],k);feather(b,R(-55-42*k**.8),.225-.045*k,.0145,-.0040+.0007*i,curve=R(-8),tip=.62,nl=16,nw=6)
for i in range(7):
    k=(i+1)/7;b=bez([E,(S+E)/2+[-.03,.0],S],k);feather(b,R(-97-6*k),.175-.055*k,.0140,.0050-.0002*i,curve=R(6),tip=.6,nl=14,nw=6)
arm=lambda k:np.where(k<.36,0,0)
def along(k): # 沿骨架 0..1：H->W->E->S
    if k<.36: return bez([H,(H+W)/2+[0,.004],W],k/.36),R(-5-48*(k/.36)**1.1),0
    if k<.74: j=(k-.36)/.38;return bez([W,(W+E)/2+[-.028,.02],E],j),R(-53-42*j**.8),1
    j=(k-.74)/.26;return bez([E,(S+E)/2+[-.03,0],S],j),R(-97-6*j),2
def cov(n,L0,L1,w,lay,d0,tip=.5,**o):
    for i in range(n):
        k=(i+.5)/n;b,a,_=along(k);L=(L0*(1-k)+L1*k);b=b+d0*np.array([np.cos(a),np.sin(a)]);feather(b,a+R(rng.uniform(-2,2)),L*rng.uniform(.96,1.04),w,lay+.0006*(i%2),curve=R(-6),tip=tip,**o)
cov(30,.190,.105,.0125,.0062,.0,.55,nl=11,nw=6)
cov(36,.118,.074,.0108,.0095,.0,.5,nl=8,nw=4)
cov(42,.076,.052,.0092,.0125,.0,.45,nl=6,nw=4)
cov(48,.047,.036,.0080,.0150,-.002,.4,nl=5,nw=4)
cov(54,.027,.024,.0070,.0172,-.004,.35,nl=4,nw=4)
# 內側覆羽（朝身體那一面也看得到）
cov(30,.150,.085,.0120,-.0078,.0,.55,nl=7,nw=4,camber=-.0016)
cov(36,.082,.052,.0105,-.0105,.0,.5,nl=5,nw=4,camber=-.0014)
cov(42,.042,.030,.0088,-.0128,-.002,.4,nl=4,nw=4,camber=-.0012)
# 翼骨：前緣圓潤的肌肉線，帶細鱗
K=np.linspace(0,1,44);C=np.array([along(k)[0] for k in K]);C[1:-1]=(C[:-2]+C[1:-1]*2+C[2:])/4
r=np.interp(K,[0,.05,.36,.55,.74,.9,1],[.003,.0085,.0135,.0135,.0165,.021,.024]);P0=surf(C,np.full(len(K),.0015));tg=np.gradient(P0,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True);n1=np.cross(tg,[1.,0,0]);n1/=np.linalg.norm(n1,axis=1,keepdims=True);n2=np.cross(tg,n1)
m=14;a=np.arange(m)/m*2*np.pi;pp=(P0[:,None]+(n1[:,None]*np.cos(a)[None,:,None]+n2[:,None]*np.sin(a)[None,:,None])*(r[:,None,None]))
i=np.arange(len(K)*m).reshape(-1,m);j=np.roll(i,-1,1);A,B,Cc,D=i[:-1].ravel(),i[1:].ravel(),j[1:].ravel(),j[:-1].ravel();V.append(pp.reshape(-1,3));Fc.append(np.r_[np.c_[A,B,Cc],np.c_[A,Cc,D]]+nv);U.append(np.c_[np.full(i.size,.5),np.full(i.size,-1.)]);nv+=i.size
V=np.concatenate(V);F=np.concatenate(Fc);U=np.concatenate(U)
V2=V*[-1,1,1];F2=F[:,::-1]+len(V)
np.savez('wing.npz',v=np.r_[V,V2].astype(np.float32),f=np.r_[F,F2].astype(np.int32),u=np.r_[U,U].astype(np.float32));print(len(F)*2,'tris',V.min(0),V.max(0))
