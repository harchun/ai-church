"""第一人稱的手：MakeHuman 的手，握住一根柄、或捏著種子"""
import sys;sys.path.insert(0,'/home/claude/mh/w');sys.path.insert(0,'/home/claude/farm')
import os;os.chdir('/home/claude/mh/w')
import numpy as np,body as Bd
os.chdir('/home/claude/farm')
from geo import *
V=Bd.shape('male',{'young':.5,'old':.5},{'caucasian':1.})
J=Bd.joints(V);B=Bd.B;s='R'
hd=lambda k:J[B[k]['head']]
tl=lambda k:J[B[k]['tail']]
W=hd('wrist.R');m2,m3,m5=hd('finger2-1.R'),hd('finger3-1.R'),hd('finger5-1.R')
Y=(m3-W);Y/=np.linalg.norm(Y);X=m2-m5;X-=Y*(X@Y);X/=np.linalg.norm(X);ZZ=np.cross(X,Y)  # X 往食指、Y 往指尖、Z 垂直手掌
# 手掌朝向：拇指那側、手心方向
th=tl('finger1-3.R')-W;print('thumb dot X',th@X,'dot Z',th@ZZ)
PN=ZZ if (tl('finger3-3.R')-m3)@ZZ>0 else -ZZ
print('palm',PN,'X',X,'Y',Y,'wrist',W)
def posed(cu,thumb,spread=0.):
    """cu: 每根手指三節的彎曲（度）；thumb: [(軸,度)…] 三節"""
    R={}
    for f in range(2,6):
        for q in range(1,4):
            k=f'finger{f}-{q}.R';v=tl(k)-hd(k);v/=np.linalg.norm(v);ax=np.cross(v,PN);ax/=np.linalg.norm(ax);R[k]=rot(ax,np.radians(cu[f-2][q-1]))
            if q==1 and spread: R[k]=rot(PN,np.radians(spread*(f-3.5)))@R[k]
    for q,(ax,a) in enumerate(thumb,1):
        R[f'finger1-{q}.R']=rot(np.array(ax)@np.stack([X,Y,PN]),np.radians(a))
    P,M=Bd.pose(V,R);return P,M
def hand(P,cut=.9):
    """取出手腕以下（含一小段前臂），轉到手的座標：原點在手腕，x 往食指側、y 往指尖、z 手心"""
    WM=Bd.wmat();nm=Bd.ORD;hb=[i for i,k in enumerate(nm) if k.endswith('.R') and (k.startswith('finger') or k.startswith('wrist') or k.startswith('metacarpal') or k.startswith('lowerarm'))]
    w=WM[:,hb].sum(1);Q=(P-W)@np.stack([X,Y,PN],1)*.1  # 公尺
    F=[];FU=[]
    for f,fu,g in zip(Bd.F0,Bd.FU0,Bd.G0):
        if g!='body': continue
        if min(w[i] for i in f)<.9: continue
        if min(Q[i][1] for i in f)<-.1*cut: continue
        for a,b,c in ((0,1,2),(0,2,3)):
            if len(f)>3 or a==0 and b==1: F.append([f[a],f[b],f[c]]);FU.append([fu[a],fu[b],fu[c]])
    F=np.array(F);FU=np.array(FU);K=np.stack([F.reshape(-1),FU.reshape(-1)],1);_,i,j=np.unique(K,axis=0,return_index=True,return_inverse=True);j=j.reshape(-1)
    return G(Q[K[i,0]],Bd.UV0[K[i,1]],j.reshape(-1,3))
GRIP=[[62,72,40],[66,76,42],[70,78,44],[74,78,44]]
def grip(c=GRIP,t=(([0,1,0],-28),([1,0,0],0),([1,0,0],0))): return hand(posed(c,t)[0])
if __name__=='__main__':
    g=grip();print(len(g.P),len(g.T),g.P.min(0),g.P.max(0),'uv',g.U.min(0),g.U.max(0))
    import bpy;from pv import *
    bpy.ops.wm.read_factory_settings(use_empty=True);setup(1400,700,24)
    g.norms(60);g.col([.75,.5,.38]);a=g.cp();mm=mat('s');mesh('a',a,mm)
    c=tube([[x,.083,.034] for x in np.linspace(-.12,.16,8)],.0165,14);c.norms();c.col([.35,.22,.12]);mesh('cyl',c,mm)
    b=g.cp().tf(RY(np.pi/2),(.32,0,0));mesh('b',b,mm);d=c.cp().tf(RY(np.pi/2),(.32,0,0));mesh('d',d,mm)
    e=g.cp().tf(RY(np.pi),(.62,0,0));mesh('e',e,mm);f=c.cp().tf(RY(np.pi),(.62,0,0));mesh('f',f,mm)
    shot((.32,.07,.95),(.32,.07,0),'/tmp/hand.jpg',45)
