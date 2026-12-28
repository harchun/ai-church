# 石像：人體擺姿勢 → 內袍與外袍解算 → 鬚髮與器物 → 一體的大理石像
import sys,os,numpy as np,time,pickle
os.chdir('/home/claude/mh/w');sys.path[:0]=['/home/claude/mh/w','/home/claude/relief','/home/claude/zoo']
from body import *
import sim as SM
from sim import Sim,Body,tunic,sheet,topf,waist
from scipy.spatial.transform import Rotation as RO,Slerp
from scipy.spatial import cKDTree
OUT='/home/claude/statue/'
nz=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-12)
def frame(d,n):
    d=nz(d);n=np.asarray(n,float);n=nz(n-d*(n@d));return np.c_[d,n,np.cross(d,n)]
class Pose:
    """各骨頭的世界旋轉；最後換算成 pose() 要的相對旋轉"""
    def __init__(s,X): s.X=X;s.J=joints(X);s.W={};s.p={k:B[k]['parent'] for k in ORD}
    def d0(s,k): return nz(s.J[B[k]['tail']]-s.J[B[k]['head']])
    def par(s,k):
        p=s.p[k]
        while p:
            if p in s.W:return s.W[p]
            p=s.p[p]
        return np.eye(3)
    def turn(s,k,R): s.W[k]=np.asarray(R)@s.par(k) if k not in s.W else np.asarray(R)@s.W[k]
    def local(s):
        R={};A={}
        for k in ORD:
            p=s.p[k];P=A[p] if p else np.eye(3);w=s.W.get(k);A[k]=w if w is not None else P;R[k]=P.T@A[k]
        return R
def e2(x=0,y=0,z=0): return RO.from_euler('xyz',[x,y,z]).as_matrix()
FP={'relax':(.30,.30,.30),'grip':(1.05,1.25,.75),'hold':(.75,.95,.55),'flat':(.10,.10,.08),'open':(.16,.20,.15)}
def hand(P,s,kind,sg,thumb=.5):
    """手指：kind 決定彎曲；bless=食指中指伸直、無名指小指收起；point=食指伸直"""
    J=P.J;Rw=P.W.get(f'wrist.{s}',P.par(f'wrist.{s}'))
    k1,k2=f'finger1-1.{s}',f'finger2-1.{s}'
    pn=palm(P,s)
    for f in range(1,6):
        a=FP['relax'] if kind in('bless','point') else FP[kind]
        if kind=='bless': a=FP['flat'] if f in(2,3) else FP['grip']
        if kind=='point': a=FP['flat'] if f==2 else FP['grip']
        ac=np.zeros(3)
        for q in range(1,4):
            k=f'finger{f}-{q}.{s}'
            if k not in B: continue
            v=P.d0(k)
            if f==1:
                ax=nz(np.cross(v,nz(P.J[B[k2]['tail']]-P.J[B[k1]['head']]+pn*.05)));an=thumb*(.8,.45,.35)[q-1]
            else: ax=nz(np.cross(v,pn));an=a[q-1]*(.85+.05*f)
            pr=P.W.get(f'finger{f}-{q-1}.{s}',Rw) if q>1 else Rw
            P.W[k]=pr@rot(ax,an)
def palm(P,s):
    """掌心朝外的方向（靜止姿勢）"""
    J=P.J;w=J[B[f'wrist.{s}']['head']];i=J[B[f'finger2-1.{s}']['head']];l=J[B[f'finger5-1.{s}']['head']];n=nz(np.cross(i-w,l-w));return n if s=='R' else -n
def arm(P,s,up,lo,pn=None,hd=None,kind='relax',thumb=.5,cl=(0,0,0),hinge=None):
    """up、lo：上臂與前臂的世界方向；pn：掌心朝向；hd：手掌方向（預設同前臂）"""
    sg=1 if s=='L' else -1
    if any(cl): P.W[f'clavicle.{s}']=e2(*cl)@P.par(f'clavicle.{s}')
    u,l=f'upperarm01.{s}',f'lowerarm01.{s}';J=P.J;du=nz(J[B[l]['head']]-J[B[u]['head']]);dl=nz(J[B[f'wrist.{s}']['head']]-J[B[l]['head']]);h0=nz(np.cross(du,np.array([0,0,1.])));up=nz(up);lo=nz(lo);h=np.cross(up,lo);h=nz(h) if np.linalg.norm(h)>.12 else (nz(hinge) if hinge is not None else P.par(u)@h0)
    P.W[u]=frame(up,h)@frame(du,h0).T;P.W[l]=frame(lo,h)@frame(dl,h0).T
    w=f'wrist.{s}';p0=palm(P,s);d0=nz(J[B[f'finger3-1.{s}']['head']]-J[B[w]['head']]);hd=nz(hd) if hd is not None else lo;pn=nz(pn) if pn is not None else P.W[l]@p0
    P.W[w]=frame(hd,pn)@frame(d0,p0).T
    m=f'lowerarm02.{s}'
    if m in B: q=RO.from_matrix(P.W[l].T@P.W[w]).as_rotvec();ax=dl;P.W[m]=P.W[l]@rot(ax,.55*float(q@ax))
    hand(P,s,kind,sg,thumb)
def legs(P,free='L',k=1.):
    """重心在一腳，另一腳屈膝、腳尖外張"""
    sg=1 if free=='L' else -1;o='R' if free=='L' else 'L'
    P.W['root']=e2(0,0,-sg*.045*k)
    for s,g in(('L',1),('R',-1)):
        f=s==free
        P.W[f'upperleg01.{s}']=e2(-.30*k if f else -.01,g*(.28 if f else .10),-g*.030-(0 if f else 0))
        P.W[f'lowerleg01.{s}']=e2(.34*k if f else .02,g*(.28 if f else .10),-g*.02)
        P.W[f'foot.{s}']=e2(.06*k if f else 0,g*(.34 if f else .12),0)
    P.W['spine04']=e2(0,0,sg*.02*k);P.W['spine02']=e2(-.02,-sg*.05*k,sg*.05*k)
def solve(P,X):
    Y,M=pose(X,P.local());y=Y[FEET].min(0)[1];return Y,M,y
FEET=np.array(sorted({i for f,g in zip(F0,G0) if g=='body' for i in f}))
def lerpR(a,b,k):
    o={}
    for n in ORD:
        A=a.get(n,np.eye(3));C=b.get(n,np.eye(3))
        if np.allclose(A,C): o[n]=A;continue
        r=RO.from_matrix(A.T@C).as_rotvec();o[n]=A@RO.from_rotvec(r*k).as_matrix()
    return o
