# 用 MakeHuman（CC0）的基礎人體做出五種體型，擺好姿勢
import numpy as np,json,os,glob
D='/home/claude/mh/mh1/makehuman/data/';T=D+'targets/macrodetails/'
def obj():
    V=[];UV=[];F=[];FU=[];G=[];g=''
    for l in open(D+'3dobjs/base.obj'):
        p=l.split()
        if not p: continue
        if p[0]=='v': V.append([float(x) for x in p[1:4]])
        elif p[0]=='vt': UV.append([float(x) for x in p[1:3]])
        elif p[0]=='g': g=p[1]
        elif p[0]=='f': q=[x.split('/') for x in p[1:]];F.append([int(x[0])-1 for x in q]);FU.append([int(x[1])-1 if len(x)>1 and x[1] else 0 for x in q]);G.append(g)
    return np.array(V),np.array(UV),F,FU,G
V0,UV0,F0,FU0,G0=obj()
def tgt(f):
    A=np.zeros_like(V0)
    for l in open(f):
        if l[0]=='#': continue
        p=l.split()
        if len(p)>=4: A[int(p[0])]+= [float(x) for x in p[1:4]]
    return A
SK=json.load(open(D+'rigs/default.mhskel'));WT=json.load(open(D+'rigs/default_weights.mhw'))['weights']
def shape(gender,age,race,muscle='average',weight='average',extra=(),height=0.):
    """age: dict(young=.4,old=.6)"""
    V=V0.copy()
    for a,wa in age.items():
        for r,wr in race.items(): V+=wa*wr*tgt(f'{T}{r}-{gender}-{a}.target')
        V+=wa*tgt(f'{T}universal-{gender}-{a}-{muscle}muscle-{weight}weight.target')
        if height: V+=wa*abs(height)*tgt(f"{T}height/{gender}-{a}-{muscle}muscle-{weight}weight-{'max' if height>0 else 'min'}height.target")
    for f,w in extra: V+=w*tgt(D+'targets/'+f+'.target')
    return V
def joints(V): return {k:V[i].mean(0) for k,i in SK['joints'].items()}
def rot(ax,a):
    ax=np.array(ax,float);ax/=np.linalg.norm(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
B=SK['bones'];ORD=[]
def _o(k):
    if k in ORD: return
    if B[k]['parent']: _o(B[k]['parent'])
    ORD.append(k)
for k in B: _o(k)
WM=None
def wmat():
    global WM
    if WM is None:
        WM=np.zeros((len(V0),len(ORD)),np.float32)
        for k,l in WT.items():
            j=ORD.index(k)
            for v,w in l: WM[v,j]=w
        s=WM.sum(1,keepdims=True);WM=np.where(s>0,WM/np.maximum(s,1e-9),0);WM[WM.sum(1)==0,0]=1
    return WM
def pose(V,R):
    """R: {骨名: 3x3 旋轉（世界軸，以骨頭起點為中心）}"""
    J=joints(V);M={}
    for k in ORD:
        p=B[k]['parent'];h=J[B[k]['head']];A=np.eye(4)
        if k in R: A[:3,:3]=R[k];A[:3,3]=h-R[k]@h
        M[k]=(M[p] if p else np.eye(4))@A
    W=wmat();X=np.c_[V,np.ones(len(V))];Q=np.stack([M[k] for k in ORD]);return np.einsum('vb,bij,vj->vi',W,Q,X)[:,:3],M
def arms(V,down,fwd=0.,elbow=.0,curl=.35,asym=None):
    """down：上臂與垂直線的夾角（弧度）；兩臂轉到指定角度"""
    J=joints(V);R={}
    for s,sg in (('L',1),('R',-1)):
        R[f'upperleg01.{s}']=rot([0,0,1],-sg*.095);R[f'foot.{s}']=rot([0,0,1],sg*.095)@rot([0,1,0],-sg*.10)
        a=J[f'upperarm01.{s}____head'];b=J[f'lowerarm01.{s}____head'];d=b-a;cur=np.arctan2(sg*d[0],-d[1]);dn,fw,el=(down,fwd,elbow) if not (asym and s in asym) else asym[s]
        # 肩胛只動一點，其餘由上臂轉
        t=dn-cur;R[f'clavicle.{s}']=rot([0,0,1],sg*np.clip(t,-1,1)*.10);R[f'upperarm01.{s}']=rot([1,0,0],-fw)@rot([0,0,1],sg*t*.90)
        # 前臂往前彎
        ax=np.cross(d/np.linalg.norm(d),np.array([0,0,1.]));R[f'lowerarm01.{s}']=rot(ax,el)
        # 拇指往食指靠攏
        k1,k2=f'finger1-1.{s}',f'finger2-1.{s}'
        if k1 in B and k2 in B:
            v1=J[B[k1]['tail']]-J[B[k1]['head']];t1=J[B[f'finger1-3.{s}']['tail']]-J[B[k1]['head']];v2=J[B[f'finger2-3.{s}']['tail']]-J[B[k2]['head']];t1/=np.linalg.norm(t1);v2/=np.linalg.norm(v2);ax3=np.cross(t1,v2);ax3/=np.linalg.norm(ax3)+1e-9;R[k1]=rot(ax3,.62*np.arccos(np.clip(t1@v2,-1,1)))
        for f in range(1,6):
            for q in range(1,4):
                k=f'finger{f}-{q}.{s}'
                if k not in B: continue
                h=J[B[k]['head']];e=J[B[k]['tail']];v=e-h;v/=np.linalg.norm(v);ax2=np.cross(v,np.array([-sg*.9,-.25,0.]));n=np.linalg.norm(ax2);ax2=ax2/n if n>1e-3 else np.array([1.,0,0])
                if f==1:
                    if q>1: R[k]=rot(ax2,curl*.35)
                else: R[k]=rot(ax2,curl*(.75+.12*f))
    return R
def feet(V): return V[[i for f,g in zip(F0,G0) if g=='body' for i in f]].min(0)[1]
def norm(V):
    y=feet(V);return (V-np.array([0,y,0]))*.1
CH={'pilgrim':dict(gender='male',age=dict(young=.55,old=.45),race=dict(caucasian=.55,african=.25,asian=.20),height=.15),
'pilgrim2':dict(gender='male',age=dict(young=.12,old=.88),race=dict(caucasian=.70,african=.20,asian=.10),height=.05),
'pilgrim3':dict(gender='female',age=dict(young=.80,old=.20),race=dict(caucasian=.55,african=.20,asian=.25),height=.10),
'pilgrim4':dict(gender='male',age=dict(young=.85,old=.15),race=dict(caucasian=.45,african=.40,asian=.15),height=.10),
'pilgrim5':dict(gender='male',age=dict(child=1.),race=dict(caucasian=.60,african=.22,asian=.18),height=.0)}
if __name__=='__main__':
    print([k for k in ORD if 'finger' in k][:16])
    for n,c in CH.items():
        V=shape(**c);X=norm(V);J=joints(X);print(n,'height',round(float(X[:13380,1].max()),3),'shoulder',J['upperarm01.L____head'].round(3),'elbow',J['lowerarm01.L____head'].round(3),'wrist',J['wrist.L____head'].round(3),'hip',J['upperleg01.L____head'].round(3),'knee',J['lowerleg01.L____head'].round(3),'neck',J['neck01____head'].round(3),'head',J['head____head'].round(3))
