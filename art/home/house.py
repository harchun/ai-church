"""東門外的小屋：石牆、灰泥、木樑、一片片的瓦；整理前、整理後兩種樣子。
座標：原點在屋子中間的地面，x 往東、y 往上、z 往南（大門那一側）。單位公尺。"""
import sys,pickle;sys.path.insert(0,'/home/claude/farm')
import numpy as np
from geo import *
R=np.random.default_rng(7)
X,Zo,XI,ZI=3.8,2.9,3.3,2.4          # 外牆、內牆的半寬
F=.14                                # 地板高
YE,SL=2.55,.53                       # 外牆簷口高、屋頂斜度
TH=np.arctan(SL);CO,SI=np.cos(TH),np.sin(TH)
roofY=lambda z:YE+SL*(Zo-np.abs(z))  # 牆頂（椽子底）的高度
# 開口：名稱 -> (面, 沿牆 a0,a1, y0,y1, 內側多開多少)
OP={'door':('S',-2.125,-1.075,F,2.19,.10),'ws':('S',1.30,2.10,1.05,1.95,.14),'back':('N',-2.125,-1.075,F,2.19,.10),'ww':('W',-.70,.10,1.15,1.95,.14),'we':('E',.50,1.30,1.10,1.95,.14)}
HX0,HX1=.50,2.10                     # 壁爐
HOLE=(-2.92,-1.35,.80,2.28)          # 屋頂破洞 x0,x1,z0,z1（南坡）
PL={}                                # 名稱 -> (G, 材質)
def put(n,g,m,ang=45,own=None):
    if g.N is None: g.norms(ang)
    k=(n,m);PL[k]=PL[k].add(g) if k in PL else g
def wob(P,k=.013,s=0): return np.stack([noise(P,.9,s+1),noise(P,.9,s+2)*.5,noise(P,.9,s+3)],1)*k+np.stack([noise(P,3.1,s+4),0*P[:,0],noise(P,3.1,s+5)],1)*k*.35
def lines(br,ds,fix={}):
    """斷點之間等分；fix[i]=固定等分數"""
    o=[br[0]]
    for i,(a,b) in enumerate(zip(br,br[1:])): n=fix.get(i,max(1,int(round((b-a)/ds))));o+=list(np.linspace(a,b,n+1)[1:])
    return np.array(o)
b_=.022                              # 稜角修圓多少
def orient(g,nrm):
    a,b,c=(g.P[g.T[:,i]] for i in range(3));n=np.cross(b-a,c-a).sum(0)
    if n@np.array(nrm)<0: g.T=g.T[:,::-1]
    return g
def face(us,vs,holes,fn,nrm):
    """us×vs 的格子，挖掉 holes；fn(u,v)->P"""
    V,U=np.meshgrid(vs,us,indexing='ij');P=fn(U.reshape(-1),V.reshape(-1));nu=len(us);T=[]
    for j in range(len(vs)-1):
        for i in range(nu-1):
            cu,cv=(us[i]+us[i+1])/2,(vs[j]+vs[j+1])/2
            if any(h[0]<cu<h[1] and h[2]<cv<h[3] for h in holes): continue
            k=j*nu+i;T+=[[k,k+1,k+nu+1],[k,k+nu+1,k+nu]]
    g=G(P,np.stack([U.reshape(-1),V.reshape(-1)],1),T);return orient(g,nrm)
ND=6;NH=7                            # 開口範圍的等分數（內外一致，才接得起來）
def openings(side): return [(k,)+v[1:] for k,v in OP.items() if v[0]==side]
def wall(side,ds_o=.26,ds_i=.15):
    L,LI=(X,XI) if side in 'NS' else (Zo,ZI);sg=1 if side in 'SE' else -1;D,DI=(Zo,ZI) if side in 'NS' else (X,XI)
    pos=(lambda a,y,d:np.stack([a,y,np.full_like(a,sg*d)],1)) if side in 'NS' else (lambda a,y,d:np.stack([np.full_like(a,sg*d),y,a],1))
    nr=[0,0,sg] if side in 'NS' else [sg,0,0];ops=openings(side)
    for inner in (0,1):
        l,d=(LI,DI) if inner else (L,D);ds=ds_i if inner else ds_o;ab=[-l+(0 if inner else .05)];fa={};yb=[F if inner else -.35];hs=[]
        for k,a0,a1,y0,y1,s in sorted(ops,key=lambda q:q[1]):
            e=s if inner else 0;q=(a0-e-b_,a1+e+b_,(y0-(e*.5 if y0>F else 0)-b_) if y0>F else (F if inner else -.35),y1+e*.35+b_);fa[len(ab)]=ND;ab+=[q[0],q[1]];hs.append((k,q))
        ab.append(l-(0 if inner else .05));us=lines(ab,ds,fa);ys=sorted({round(v,5) for _,q in hs for v in q[2:]}|{yb[0],F+.0 if not inner else F,(YE if not inner else roofY(ZI) if side in 'NS' else roofY(ZI))});vs=lines(ys,ds)
        # 上緣順著屋頂
        g=face(us,vs,[q for _,q in hs],lambda a,y:pos(a,y,d),np.array(nr)*(-1 if inner else 1));st='wi' if inner else 'wo';put_w(st,g,side,inner,sg)
        if side in 'EW': # 山牆的三角
            z=lines([-l,0,l],ds);h0=YE if not inner else roofY(ZI);g=face(z,np.linspace(0,1,8 if inner else 6),[],lambda a,v:pos(a,h0+v*(roofY(a)-h0)+.10*0,d),np.array(nr)*(-1 if inner else 1));put_w(st,g,side,inner,sg)
    # 開口的側面
    for k,a0,a1,y0,y1,s in ops:
        dr=y0<=F+1e-6;o=(a0,a1,y0,y1);i=(a0-s,a1+s,y0-(s*.5 if not dr else 0),y1+s*.35);t=D-DI
        def loop(q,e,inner):
            a=np.linspace(q[0]-e,q[1]+e,ND+1);lo=(F if inner else -.35) if dr else q[2]-e;ys=[v for v in VS[(side,inner)] if lo-1e-6<=v<=q[3]+e+1e-6];hi=q[3]+e
            yy=np.array(ys);p=[(a[0],y) for y in yy]+[(x,hi) for x in a[1:]]+[(a[-1],y) for y in yy[::-1][1:]]
            if not dr: p+=[(x,lo) for x in a[::-1][1:]]
            return np.array(p)
        # 內外的 y 線不同：側面改用自己的細格，只有兩端貼到牆面
        def ring(q,e,n=9):
            a=np.linspace(0,1,ND+1);lo=-.35 if dr else q[2]-e;hi=q[3]+e;y=np.linspace(lo,hi,n+1);p=[(q[0]-e,v) for v in y]+[(q[0]-e+(q[1]-q[0]+2*e)*u,hi) for u in a[1:]]+[(q[1]+e,v) for v in y[::-1][1:]]
            if not dr: p+=[(q[0]-e+(q[1]-q[0]+2*e)*u,lo) for u in a[::-1][1:]]
            return np.array(p)
        dp=[(0,o,b_),(b_*.35,o,b_*.35),(b_*1.1,o,0),(.16,tuple(np.array(o)*.72+np.array(i)*.28),0),(.32,tuple(np.array(o)*.35+np.array(i)*.65),0),(t-b_*1.1,i,0),(t-b_*.35,i,b_*.35),(t,i,b_)];Q=[];U=[]
        for dd,q,e in dp:
            r=ring(q,e);Q.append(pos(r[:,0],r[:,1],D-dd));ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(r,axis=0),axis=1))];U.append(np.stack([np.full(len(r),dd)+a0,ln],1))
        m=len(Q[0]);g=G(np.concatenate(Q),np.concatenate(U));kk=(np.arange(len(dp)-1)[:,None]*m+np.arange(m-1)[None]).reshape(-1);g.T=np.concatenate([np.stack([kk,kk+1,kk+m+1],1),np.stack([kk,kk+m+1,kk+m],1)])
        # 朝開口中間
        c=pos(np.array([(a0+a1)/2]),np.array([(y0+y1)/2]),D-t/2)[0];a,b,cc=(g.P[g.T[:,j]] for j in range(3));nn=np.cross(b-a,cc-a);ok=((c-(a+b+cc)/3)*nn).sum()>0
        if not ok: g.T=g.T[:,::-1]
        put_w('wr',g,side,2,sg)
VS={}
def put_w(st,g,side,inner,sg):
    """牆面：貼圖座標照公尺、灰泥的比例、顏色深淺"""
    P=g.P.copy();per={'S':P[:,0],'E':X+Zo-P[:,2],'N':2*X+2*Zo-P[:,0],'W':3*X+3*Zo+P[:,2]}[side];n1=noise(P,.62,11);n2=noise(P,2.1,12);y=P[:,1]
    if inner==2: # 開口側面：貼圖用自己的座標
        g.U=np.stack([(per if side in 'NS' else per)+g.U[:,0]*0+(g.P[:,2] if side in 'NS' else g.P[:,0]),y],1)/2.1;pl=.5+1.0*n1+.25*n2+.25
    elif inner:
        g.U=np.stack([per,y],1)/2.1;pl=1.35+1.25*n1+.30*n2;pl-=.55*np.clip((.55-y)/.45,0,1);dh=np.hypot((P[:,0]+2.15)/1.3,(P[:,2]-2.0)/1.1)
        pl-=.9*np.clip(1.1-dh,0,1)*np.clip((y-1.7)/.7,0,1)
    else:
        g.U=np.stack([per,y],1)/2.1;pl=.42+1.35*n1+.28*n2+.34*(y/2.5-.5);cd=np.minimum(np.abs(X-np.abs(P[:,0])),9) if side in 'NS' else np.abs(Zo-np.abs(P[:,2]));pl-=.55*np.clip(.45-cd,0,.45)/.45
    g.M=np.clip(pl,0,1)
    d=np.ones(len(P))
    if inner==0: d*=1-.34*np.exp(-np.clip(y,0,9)/.22)-.16*np.clip((y-2.2)/.3,0,1)*(.5+.5*noise(P*[1,.12,1],2.6,21))-.10*noise(P*[1,.10,1],3.3,22)
    elif inner==1:
        d*=1-.20*np.exp(-(y-F)/.16)-.06*n2
        if side=='N': s=np.exp(-np.clip(np.abs(P[:,0]-(HX0+HX1)/2)-.52,0,9)/.10)*np.clip((1.16-y)/.15,0,1);d*=1-.86*s;g.M=np.maximum(0,g.M-s)
    d=np.clip(d,.05,1.2);g.C=d[:,None]*np.ones(3);g.P+=wob(P);g.norms(75);k=(st,'S');PL[k]=PL[k].add(g) if k in PL else g
for s in 'SNEW': wall(s)
# 外牆四個轉角：修圓的直條
ys=lines([-.35,0,YE],.26)
for sx in (-1,1):
    for sz in (-1,1):
        a=np.linspace(0,np.pi/2,5);A,Y=np.meshgrid(a,ys,indexing='ij');A=A.reshape(-1);Y=Y.reshape(-1);P=np.stack([sx*(X-.05+.05*np.sin(A)),Y,sz*(Zo-.05+.05*np.cos(A))],1);n=len(ys);k=(np.arange(4)[:,None]*n+np.arange(n-1)[None]).reshape(-1);g=G(P,np.zeros((len(P),2)),np.concatenate([np.stack([k,k+1,k+n+1],1),np.stack([k,k+n+1,k+n],1)]));orient(g,[sx,0,sz]);put_w('wo',g,'S' if sz>0 else 'N',0,sz)
# ---------- 地板 ----------
def floor(x0,x1,z0,z1,ds): 
    g=face(lines([x0,x1],ds),lines([z0,z1],ds),[],lambda a,b:np.stack([a,np.full_like(a,F),b],1),[0,1,0]);P=g.P.copy();g.U=P[:,[0,2]]*[1,-1]/1.9;e=np.minimum(XI-np.abs(P[:,0]),ZI-np.abs(P[:,2]));g.P[:,1]+=noise(P,1.6,31)*.006;g.C=(1-.28*np.exp(-np.clip(e,0,9)/.14)+.10*noise(P,1.1,32))[:,None]*np.array([.68,.555,.405])*2*.78;put('fl',g,'F')
floor(-XI,XI,-ZI,ZI,.15)
for z0,z1 in ((ZI,Zo-.02),(-Zo+.02,-ZI)): floor(-2.24,-.96,z0,z1,.16)
# ---------- 木頭 ----------
OLD=np.array([.40,.325,.245])*2;NEW=np.array([.60,.415,.235])*2
def beam(n,a,b,w,h,c=OLD,bev=.008,seg=None,rough=.003,ups=(0,1,0),cut=None,mat='W'):
    """從 a 到 b 的木料，寬 w（橫向）高 h"""
    a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);d=(b-a)/L;up=np.array(ups,float);r=np.cross(d,up);r/=np.linalg.norm(r);u=np.cross(r,d);sg=seg or max(1,int(L/.35));g=box(w,L,h,bev,(1,sg,1),1,(0,0),grain=1);g.U=np.stack([g.U[:,0]/1.3+R.random(),g.U[:,1]/1.6+R.random()],1)
    q=g.P.copy();g.P=q@np.stack([r,d,u])+(a+b)/2;s=int(R.integers(9999));g.P+=np.stack([noise(g.P,2.2,s),noise(g.P,2.2,s+1),noise(g.P,2.2,s+2)],1)*rough*1.8;g.C=(np.array(c)*(.80+.36*R.random()))[None]*(1+.10*noise(g.P,3,s+3))[:,None]
    if cut is not None: cut(g,q)
    put(n,g,mat,35);return g
def slab(n,c,w,h,d,bev=.02,rough=.006,mat='A',col=(1,1,1)):
    import props as Pp
    return None
# 門窗的過樑（外、內各一根）、窗臺
for k,(s,a0,a1,y0,y1,e) in OP.items():
    sg=1 if s in 'SE' else -1;D=Zo if s in 'NS' else X;Di=ZI if s in 'NS' else XI;f=(lambda a,y,d:[a,y,sg*d]) if s in 'NS' else (lambda a,y,d:[sg*d,y,a]);hh=.17 if y0<=F+.01 else .13
    beam('fr',f(a0-.24,y1+hh/2-.005,D-.085),f(a1+.24,y1+hh/2-.005,D-.085),.20,hh,bev=.012,rough=.006);beam('fr',f(a0-e-.2,y1+e*.35+hh/2-.005,Di+.07),f(a1+e+.2,y1+e*.35+hh/2-.005,Di+.07),.17,hh,bev=.012,rough=.006)
    # 框：靠外面一點
    dj=D-.17;z=.055
    for a in (a0+z/2,a1-z/2): beam('fr',f(a,y0-.0,dj),f(a,y1-.0,dj),z,.075,bev=.005,ups=f(0,0,1) if s in 'NS' else [sg,0,0])
    beam('fr',f(a0,y1-z/2,dj),f(a1,y1-z/2,dj),.075,z,bev=.005)
    if y0>F+.01:
        beam('fr',f(a0,y0+z/2,dj),f(a1,y0+z/2,dj),.075,z,bev=.005);beam('fr',f((a0+a1)/2,y0,dj),f((a0+a1)/2,y1,dj),.034,.034,bev=.003,ups=f(0,0,1) if s in 'NS' else [sg,0,0]);beam('fr',f(a0,(y0+y1)/2+.06,dj),f(a1,(y0+y1)/2+.06,dj),.03,.03,bev=.003)
# 屋架：脊樑、橫樑、椽子
yb=lambda z:roofY(z)+.0             # 椽子的底
beam('rf',[-X-.28,roofY(0)+.02,0],[X+.28,roofY(0)+.02,0],.15,.19,bev=.014,rough=.01)
for x in (-.62,2.28): beam('rf',[x,2.70,-ZI-.1],[x,2.70,ZI+.1],.17,.20,bev=.016,rough=.012);beam('rf',[x,2.78,0],[x,roofY(0)-.06,0],.13,.13,bev=.01,ups=(0,0,1))
RX_=np.arange(-3.6,3.61,.9);RH=.125
def onr(z,h,sz): return [0,roofY(z)+h/CO*1.0,sz*abs(z)]  # 斜面上方 h
EV=3.34                              # 簷口伸到哪裡（水平）
def raf(n,x,sz,z0,z1,c=OLD,w=.095,**k):
    a=np.array([x,roofY(z0)+RH/2/CO,sz*z0]);b=np.array([x,YE+SL*(Zo-z1)+RH/2/CO,sz*z1]);return beam(n,a,b,w,RH,c,bev=.008,rough=.006,ups=(0,1,0),**k)
def splint(end):
    def f(g,q):
        t=q[:,1]*end;m=t>t.max()-.02;r=R.random(3)*9;g.P[m]+=0
        L=q[:,1].max();k=np.clip((q[:,1]*end-(L-.22))/.22,0,1);j=.5+.5*np.sin(q[:,0]*90+r[0])*np.sin(q[:,2]*70+r[1]);d=(g.P[np.argmax(q[:,1]*end)]-g.P.mean(0));d/=np.linalg.norm(d);g.P-=d*(k*j*.16)[:,None]
    return f
for sz in (1,-1):
    for x in RX_:
        if sz>0 and abs(x+1.8)<.1:
            raf('rb',x,sz,.05,.92,cut=splint(1),seg=6);raf('rb',x,sz,2.06,EV,cut=splint(-1),seg=6);raf('rn',x,sz,.05,EV,c=NEW)
        else: raf('rf',x,sz,.05,EV)
# 屋面板：一條條橫著釘
CL=CO
def plank(n,x0,x1,s0,s1,sz,h,c,jag=0):
    """s 是沿斜面從屋脊往下的距離"""
    k=max(1,int((x1-x0)/.42));xs=np.linspace(x0,x1,k+1);o=R.random(2);g=G();col=np.array(c)*(.78+.40*R.random());e0=x0+(R.random(3)*jag if jag else np.zeros(3));e1=x1-(R.random(3)*jag if jag else np.zeros(3))
    def pt(x,s,hh): z=s*CO;return np.stack([x,YE+SL*Zo+RH/CO-s*SI+hh*CO,sz*(z+hh*SI)],1)
    t=.022
    for lo in (0,1):
        S=np.linspace(s0,s1,3);A,B=np.meshgrid(xs,S,indexing='ij');A=A.copy()
        if jag: A[0]=e0;A[-1]=e1
        P=pt(A.reshape(-1),B.reshape(-1),h+lo*t);kk=(np.arange(k)[:,None]*3+np.arange(2)[None]).reshape(-1);T=np.concatenate([np.stack([kk,kk+3,kk+4],1),np.stack([kk,kk+4,kk+1],1)]);q=G(P,np.stack([(B.reshape(-1))/1.3+o[0],A.reshape(-1)/1.6+o[1]],1),T);orient(q,[0,1 if lo else -1,0]);g.add(q)
    for ss in (s0,s1):
        A,B=np.meshgrid(xs,[0,t],indexing='ij');P=pt(A.reshape(-1),np.full(A.size,ss),h+B.reshape(-1));kk=np.arange(k)*2;T=np.concatenate([np.stack([kk,kk+2,kk+3],1),np.stack([kk,kk+3,kk+1],1)]);q=G(P,np.stack([B.reshape(-1)/1.3+o[0],A.reshape(-1)/1.6+o[1]],1),T);orient(q,[0,(-1 if ss==s1 else 1)*SI,sz*(1 if ss==s1 else -1)]);g.add(q)
    g.col(col);g.C=g.C*(1+.12*noise(g.P,2.6,int(R.integers(999))))[:,None];put(n,g,'W',30)
SLN=EV/CO;s=.02;hz=(HOLE[2]/CO,HOLE[3]/CO)
while s<SLN-.05:
    w=.165+.055*R.random();s1=min(SLN,s+w)
    for sz in (1,-1):
        x=-X-.27
        while x<X+.26:
            x1=min(X+.27,x+1.5+1.5*R.random());x1=X+.27 if X+.27-x1<.5 else x1;h=.004*R.random()
            if sz>0 and s1>hz[0]+.02 and s<hz[1]-.02 and x1>HOLE[0] and x<HOLE[1]:
                a,b=HOLE[0]+(R.random()-.5)*.24,HOLE[1]+(R.random()-.5)*.30
                if x<a-.06: plank('rf' if 0 else 'rb',x,a,s,s1-.005,sz,h,OLD*.8,.07)
                if x1>b+.06: plank('rb',b,x1,s,s1-.005,sz,h,OLD*.8,.07)
                plank('rn',x,x1,s,s1-.004,sz,h,OLD*.8 if 0 else NEW)
            else: plank('rf',x,x1,s,s1-.005,sz,h,OLD*.82)
            x=x1+.003
    s=s1
# 瓦：仰瓦、覆瓦
import props as Pp
T_=[];PITCH=.236;EXP=.335;TL=.42;hT=RH/CO*0
def tilep(i,w,L,seg,up,thick=.013):
    """一片瓦，中心在原點，+z 往下坡；up=1 覆瓦、0 仰瓦"""
    u0=(i%4)/4;v0=1-(i//4+1)/4;g=G()
    def f(u,v,r): a=(u-.5)*np.pi*.96;rr=r*(1-.13*(1-v if up else v));y=(np.cos(a)*rr-.03) if up else (-np.cos(a)*rr+.03);return np.stack([np.sin(a)*rr,y,-L/2+L*v],1),np.stack([u0+.02+u*.21,v0+.01+(1-v)*.23],1)
    q=grid(seg,2,lambda u,v:f(u,v,w));orient(q,[0,1,0]);g.add(q)
    q=grid(seg,1,lambda u,t:(np.stack([f(u,np.ones_like(u),w-thick*t*(1 if up else -1))[0][:,0],f(u,np.ones_like(u),w-thick*t*(1 if up else -1))[0][:,1],np.full_like(u,L/2)],1),np.stack([u0+.03+u*.19,v0+.012+t*.01],1)));orient(q,[0,0,1]);q.col(.9);g.add(q);return g
NT=int((2*X+.56)/PITCH);x0=-(NT-1)/2*PITCH;rows=int(np.ceil((SLN+.05)/EXP))
def inhole(x,s,m=0): z=s*CO;return HOLE[0]-m<x<HOLE[1]+m and HOLE[2]-m<z<HOLE[3]+m
for sz in (1,-1):
    M=np.stack([[1,0,0],[0,CO,0],[0,0,1]],0)
    for r in range(rows):
        sc=SLN+.045-TL/2-r*EXP
        if sc<TL*.2: continue
        for c in range(NT+1):
            for up in (0,1):
                if up==0 and c==NT: continue
                x=x0+(c+(0 if up else .5))*PITCH-(PITCH*.5 if 0 else 0)
                if up and not(-X-.3<x<X+.3): continue
                i=int(R.integers(16));g=tilep(i,.100 if up else .104,TL,6 if up else 4,up);tone=np.array([1,1,1])*(.80+.36*R.random())
                if R.random()<.10: tone=tone*[.72,.74,.70]
                ho=sz>0 and inhole(x+(R.random()-.5)*.16,sc+(R.random()-.5)*.16,.10);jit=1. if not ho else .4
                g.tf(RY(R.normal()*.018*jit)@RX(R.normal()*.008+.030),(R.normal()*.004*jit,0,R.normal()*.008*jit));h=.022+.036+(.052 if up else 0)+r*0
                e=np.array([[1,0,0],[0,CO,-SI*0],[0,0,0]]);  # 斜面座標：法線 (0,CO,sz*SI)、往下坡 (0,-SI,sz*CO)
                P=g.P;o=np.array([x,YE+SL*Zo+RH/CO-sc*SI+h*CO,sz*(sc*CO+h*SI)]);Q=np.outer(P[:,0]*(1 if sz>0 else -1),[1,0,0])+np.outer(P[:,1],[0,CO,sz*SI])+np.outer(P[:,2],[0,-SI,sz*CO])+o;g.P=Q;g.col(tone*(np.array([1.12,1.05,1.0]) if ho else 1));g.U=g.U
                put('tn' if ho else 'tl',g,'til',40)
for k in range(int(8.0/.36)): # 脊瓦
    g=tilep(int(R.integers(16)),.125,.42,7,1);g.tf(RY(np.pi/2)@RX(.02+R.normal()*.01),(-3.95+k*.36+.03,YE+SL*Zo+RH/CO+.085,R.normal()*.006));g.col(.85+.3*R.random());put('tl',g,'til',40)
# 山牆邊的封簷板
for sx in (-1,1):
    for sz in (-1,1): x=sx*(X+.285);beam('rf',[x,YE+SL*Zo+RH/CO-.02,sz*.02],[x,YE+SL*(Zo-EV)+RH/CO-.02,sz*EV],.028,.17,bev=.004,rough=.004)
if __name__=='__main__':
    t=0
    for (n,m),g in PL.items(): print(n,m,len(g.P),len(g.T),np.round(g.P.min(0),2),np.round(g.P.max(0),2));t+=len(g.T)
    print('合計',t);pickle.dump({k:(g.P,g.N,g.U,g.T,g.C,g.M) for k,g in PL.items()},open('out/house0.pkl','wb'))
