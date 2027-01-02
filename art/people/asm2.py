# 組裝：衣服＋皮膚＋鬚髮＋鞋帶 → 一張貼圖、法線圖、兩級面數、十二根骨頭
import numpy as np,json,sys,cv2,os,ctypes,time
from body import *
import meshoptimizer as mo,bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from PIL import Image
from collections import defaultdict
from scipy.spatial import cKDTree,ConvexHull
from asm import BN,PA,bw,vnorm,tri,noise,lin,hexc,srgb,SKN,SKF,LOOK
D_='/home/claude/mh/mh1/makehuman/data/';LOOK['pilgrim']['hair']='#4a3122';LOOK['pilgrim3']['hair']='#3a2519';LOOK['pilgrim4']['hair']='#2e241d';LOOK['pilgrim5']=dict(tunic='#b9906a',edge='#6b3a26',hem='#6b3a26',belt='#4f3320',hair='#46301f',beard=None,skin=(.93,.83,.74),stripe=0,neck=(.094,.108,.034));SKF['pilgrim5']='young_caucasian_male/textures/'+[f for f in os.listdir(SKN+'young_caucasian_male/textures') if 'light' in f and 'diffuse' in f][0]
CL=ctypes.CDLL('./cl.so');N=1024;rng=np.random.default_rng(3);bvh=lambda V,T:BVHTree.FromPolygons([tuple(map(float,p)) for p in V],[tuple(map(int,t)) for t in T]);vec=lambda a:Vector([float(x) for x in a])
def ras(img,mk,T,uv,A,pad=1.6):
    u=np.ascontiguousarray(uv[T].reshape(-1,6).astype(np.float32));a=np.ascontiguousarray(A[T].reshape(len(T),-1).astype(np.float32));H,W=img.shape[:2];ch=img.shape[2];p=lambda x,t:x.ctypes.data_as(ctypes.POINTER(t));assert img.dtype==np.float32 and mk.dtype==np.uint8 and img.flags['C_CONTIGUOUS'];CL.ras(H,W,ch,p(img,ctypes.c_float),p(mk,ctypes.c_ubyte),len(T),p(u,ctypes.c_float),p(a,ctypes.c_float),ctypes.c_float(pad))
def simp(V,T,n,err=.006):
    I=np.ascontiguousarray(T.ravel().astype(np.uint32));d=np.zeros_like(I);c=mo.simplify(d,I,np.ascontiguousarray(V.astype(np.float32)),target_index_count=int(n)*3,target_error=err);I=d[:c];u,k=np.unique(I,return_inverse=True);return u,k.reshape(-1,3)
class Mesh:
    def __init__(s): s.V=[];s.N=[];s.U=[];s.T=[];s.C=[];s.W=[];s.P=[];s.n=0
    def add(s,V,N_,U,T,W,pid,C=None):
        if len(T)==0: return
        s.V.append(V);s.N.append(N_);s.U.append(U);s.T.append(T+s.n);s.C.append(np.ones(len(V)) if C is None else C);s.W.append(W);s.P.append(np.full(len(V),pid));s.n+=len(V)
    def cat(s): return [np.concatenate(x) for x in (s.V,s.N,s.U,s.T,s.C,s.W,s.P)]
def pack(items,W=N,H=N,g=6):
    """天際線排版；放不下回傳 None"""
    sk=[[g,g,W-g]];out={}
    for k,w,h in sorted(items,key=lambda q:-q[2]):
        best=None
        for i in range(len(sk)):
            x=sk[i][0]
            if x+w>W-g: continue
            y=0;rem=w;j=i
            while rem>0 and j<len(sk): y=max(y,sk[j][1]);rem-=sk[j][2];j+=1
            if rem>0 or y+h>H-g: continue
            if best is None or y+h<best[0] or y+h==best[0] and x<best[1]: best=(y+h,x,y)
        if best is None: return None
        _,x,y=best;out[k]=(x,y);n=[];e=x+w+g
        for a,b,c in sk:
            if a+c<=x or a>=e: n.append([a,b,c]);continue
            if a<x: n.append([a,b,x-a])
            if a+c>e: n.append([e,b,a+c-e])
        n.append([x,y+h+g,min(w+g,W-x)]);n.sort();sk=n
    return out
def relax(V,F,rings=3,it=8,edge=14):
    """領口、下襬：邊線拉順，附近幾圈跟著放鬆"""
    E=defaultdict(int);nb=defaultdict(set)
    for f in F:
        for i in range(len(f)): a,b=int(f[i]),int(f[(i+1)%len(f)]);E[(min(a,b),max(a,b))]+=1;nb[a].add(b);nb[b].add(a)
    bn=defaultdict(list);[(bn[a].append(b),bn[b].append(a)) for (a,b),c in E.items() if c==1];k=[i for i in bn if len(bn[i])==2];Q=np.array([bn[i] for i in k]);k=np.array(k);V=V.copy()
    for _ in range(edge): V[k]=V[k]*.5+.25*(V[Q[:,0]]+V[Q[:,1]])
    S=set(k.tolist());cur=set(S);lv=[]
    for r in range(rings): nx={j for i in cur for j in nb[i]}-S;lv.append(nx);S|=nx;cur=nx
    for _ in range(it):
        for r,l in enumerate(lv):
            l=list(l);V[l]=V[l]*.5+.5*np.array([V[list(nb[i])].mean(0) for i in l])
    return V
def clean(V,F,U,tags):
    """拿掉領口邊翻面的小碎片"""
    for _ in range(3):
        T=tri(F);N=vnorm(V,T);fn=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]);fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12;nb=defaultdict(set);E=defaultdict(int)
        for f in F:
            for i in range(4): a,b=int(f[i]),int(f[(i+1)%4]);nb[a].add(b);nb[b].add(a);E[(min(a,b),max(a,b))]+=1
        bd=set();[bd.update(e) for e,c in E.items() if c==1];near=set(bd);[near.update(nb[i]) for i in list(bd)];S=N.copy()
        for i in near: r=set(nb[i]);[r.update(nb[j]) for j in list(nb[i])];r2=[j for j in r if j not in bd] or list(r);m=N[r2].mean(0);S[i]=m/(np.linalg.norm(m)+1e-9)
        isb=np.array([sum(int(i) in bd for i in f)>=2 for f in F]);bad=isb&((fn*S[F].mean(1)).sum(1)<.15)
        if not bad.any(): break
        F=F[~bad];U=U[~bad];tags=tags[~bad]
    N=vnorm(V,tri(F))
    for i in near:
        if N[i]@S[i]<.35: N[i]=S[i]
    return F,U,tags,N
EXPR={'pilgrim':dict(smile=.42,brow=.55,ex=[('cheek/{}-cheek-bones-incr',.5),('nose/nose-hump-incr',.45),('chin/chin-width-incr',.3)]),
'pilgrim2':dict(smile=.34,brow=.70,ex=[('eyes/{}-eye-bag-incr',.7),('cheek/{}-cheek-volume-decr',.6),('nose/nose-hump-incr',.6),('nose/nose-scale-vert-incr',.3)]),
'pilgrim3':dict(smile=.45,brow=.60,ex=[('cheek/{}-cheek-volume-incr',.25),('eyes/{}-eye-scale-incr',.18),('chin/chin-width-decr',.25)]),
'pilgrim4':dict(smile=.45,brow=.55,ex=[('cheek/{}-cheek-bones-incr',.35),('chin/chin-prominent-incr',.25)]),
'pilgrim5':dict(smile=.55,brow=.60,ex=[('cheek/{}-cheek-volume-incr',.35),('eyes/{}-eye-scale-incr',.15)])}
def face(B,n):
    """溫和的表情，加上各人自己的五官"""
    e=EXPR[n];u='expression/units/caucasian/';L_=[(u+'mouth-corner-puller',e['smile'])]+[(u+f'eyebrows-{s}-inner-up',e['brow']) for s in('left','right')]+[(u+f'eyebrows-{s}-up',e['brow']*.35) for s in('left','right')]
    for f,w in e['ex']: L_+=[(f.format(s),w) for s in(('l','r') if '{}' in f else ('',))]
    A=np.zeros_like(B)
    for f,w in L_:
        p=D_+'targets/'+f+'.target'
        if not os.path.exists(p): print('no',f);continue
        A+=w*tgt(p)
    return B+A*.1*(B[:13380,1].max()/1.75 if n=='pilgrim5' else 1.)*(np.arange(len(B))<13380)[:,None]
SRC={'bishop':'pilgrim2'}
LOOK['bishop']=dict(tunic='#efe9dc',cloth2='#efe9dc',coat='#5b2450',edge='#c99a3c',hem='#c99a3c',belt='#c99a3c',hair='#dcd8cf',beard=(.085,1400,1.),skin=(.93,.82,.72),stripe=0)
SKF['bishop']=SKF['pilgrim2'];EXPR['bishop']=dict(smile=.62,brow=.80,ex=[('eyes/{}-eye-bag-incr',.35),('cheek/{}-cheek-volume-incr',.30),('nose/nose-scale-vert-incr',.2),('chin/chin-width-incr',.2)])
GOLD=hexc('#c9973a')
def brocade(u,v,k=.06):
    """織金：菱格裡一朵小花，亮暗交錯"""
    a,b=u/k+v/k,u/k-v/k;p=np.abs((a%1)-.5),np.abs((b%1)-.5);ln=np.clip((.055-np.minimum(.5-p[0],.5-p[1]))/.03,0,1);fl=np.clip((.17+.05*np.cos(4*np.arctan2(p[1]-.0,p[0]+1e-6))-np.hypot(p[0],p[1]))/.04,0,1);return np.maximum(ln,fl)
# 有名字的村民：衣服借用原來四種的版型，臉、膚色、鬚髮、布料各人不同
def _sk(k): q=SKN+k+'/textures/';return k+'/textures/'+sorted(f for f in os.listdir(q) if 'diffuse' in f and 'special' not in f)[0]
_cl=[('expression/units/caucasian/eye-left-closure',1.),('expression/units/caucasian/eye-right-closure',1.)]
BASE={'naomi':'pilgrim3','susanna':'pilgrim3','abigail':'pilgrim3','jesse':'pilgrim','asaph':'pilgrim','simeon':'pilgrim2'}
for n_,sk_,lk_,ex_ in (
 ('naomi','old_caucasian_female',dict(tunic='#b98d63',cloth2='#7d4437',edge='#e0cfa6',hem='#6a3a30',belt='#5a3b28',hair='#a9a298',skin=(.95,.87,.79)),dict(smile=.62,brow=.55,ex=[('head/head-age-incr',.45),('head/head-fat-incr',.55),('cheek/{}-cheek-volume-incr',.55),('eyes/{}-eye-bag-incr',.5),('nose/nose-scale-horiz-incr',.4),('nose/nose-volume-incr',.3)])),
 ('susanna','young_asian_female',dict(tunic='#d9b765',cloth2='#2f6c86',edge='#f0e2b8',hem='#b5533c',belt='#8a3f34',hair='#17110e',skin=(.97,.89,.80)),dict(smile=.85,brow=.75,ex=[('head/head-round',.6),('cheek/{}-cheek-volume-incr',.35),('eyes/{}-eye-scale-incr',.25)])),
 ('abigail','young_african_female',dict(tunic='#8a5a78',cloth2='#3f2e52',edge='#c9a45c',hem='#c9a45c',belt='#c9a45c',hair='#120d0b',skin=(1.05,1.0,.97)),dict(smile=.40,brow=.42,ex=[('chin/chin-width-decr',.5),('cheek/{}-cheek-bones-incr',.6),('nose/nose-scale-vert-incr',.25)])),
 ('jesse','middleage_asian_male',dict(tunic='#a08a6e',cloth2='#6b4a38',edge='#3f2e24',hem='#5a4030',belt='#3c2a1e',hair='#221a16',beard=(.018,620,.5),skin=(.92,.82,.70)),dict(smile=.50,brow=.60,ex=[('head/head-square',.6),('cheek/{}-cheek-volume-decr',.35),('chin/chin-width-incr',.4),('eyes/{}-eye-bag-incr',.4)])),
 ('asaph','old_african_male',dict(tunic='#e3d8bf',cloth2='#3f625c',edge='#c9a45c',hem='#3f625c',belt='#6a4a2c',hair='#8f8a84',beard=(.030,800,.55),skin=(1.05,1.02,1.0)),dict(smile=.66,brow=.85,ex=_cl+[('cheek/{}-cheek-volume-decr',.3),('cheek/{}-cheek-bones-incr',.4)])),
 ('simeon','old_caucasian_male',dict(tunic='#cdbf9a',cloth2='#e6dcc0',coat='#5b6a42',edge='#3c4a2c',hem='#8a7a4a',belt='#4a3a22',hair='#eeebe4',beard=(.125,1600,1.),skin=(.90,.79,.69)),dict(smile=.72,brow=.9,ex=[('head/head-age-incr',.9),('cheek/{}-cheek-volume-decr',.45),('eyes/{}-eye-bag-incr',.9),('nose/nose-scale-vert-incr',.5),('nose/nose-point-down',.5),('nose/nose-volume-incr',.5)]))):
    LOOK[n_]={**LOOK[BASE[n_]],**lk_};SKF[n_]=_sk(sk_);EXPR[n_]=ex_;SRC[n_]=BASE[n_]
def build(n,quick=False):
    nm=n;L=LOOK[n];B_=face(np.load(f'{SRC.get(n,n)}.npz')['B'],n);SKF_=SKF[nm];n=BASE.get(n,n);hn={'bishop':'pilgrim5'}.get(n,n);d=np.load(f'{SRC.get(nm,nm)}.npz');d={k:d[k] for k in d.files if n!='bishop' or k not in('M','MV','MF','MU','mw','ml')};B=d['B'];C=d['C'].copy();F=d['F'];U=d['U'];ntf=int(d['ntf']);nt=int(d['nt']);J=joints(B);B=B_;WB=bw();BF=[f for f,g in zip(F0,G0) if g=='body'];BU=[u for u,g in zip(FU0,G0) if g=='body'];M=Mesh();M1=Mesh();t0=time.time()
    C=relax(C,F);tg_=np.arange(len(F))<ntf;F,U,tg_,CN=clean(C,F,U,tg_);ntf=int(tg_.sum());MV=relax(d['M'],d['MF'],2,4,4) if 'M' in d else None;fr=lambda u:u[:,:,0].mean(1)<1.
    q=U[:ntf];k=fr(q);parts=[('tf',C,F[:ntf][k],q[k]),('tb',C,F[:ntf][~k],q[~k]-np.array([2,0]))]
    if len(F)>ntf: q=U[ntf:]-np.array([10,0]);k=fr(q);parts+=[('cf',C,F[ntf:][k],q[k]),('cb',C,F[ntf:][~k],q[~k]-np.array([2,0]))]
    if MV is not None: parts.append(('m',MV,d['MF'],d['MU']))
    MF,MU=(d['MF'],d['MU']) if MV is not None else (None,None)
    if MV is not None:
        q=vnorm(MV,tri(MF));c=MV-np.array([0,0,B[:,2].mean()]);c[:,1]=0
        if (q*c).sum()<0: MF=MF[:,::-1];MU=MU[:,::-1]
        parts[-1]=('m',MV,MF,MU)
    allV=[B];allT=[tri(BF)];off=len(B)
    for a,v,f,u in ([('t',C,F,U)]+([('m',MV,MF,MU)] if MV is not None else [])): allV.append(v);allT.append(tri(f)+off);off+=len(v)
    bv=bvh(np.concatenate(allV),np.concatenate(allT));nd=20 if quick else 48;dirs=np.array([[np.sqrt(1-(i+.5)/nd)*np.cos(i*2.39996),np.sqrt(1-(i+.5)/nd)*np.sin(i*2.39996),np.sqrt((i+.5)/nd)] for i in range(nd)])
    def ao(P,Nn,far=.45):
        O=np.ones(len(P));see=np.zeros(len(P),bool)
        for i,(p,q) in enumerate(zip(P,Nn)):
            t=np.cross(q,[0,1,0] if abs(q[1])<.9 else [1,0,0]);t/=np.linalg.norm(t)+1e-9;b=np.cross(q,t);h=0;o=vec(p+q*.004);D=t*dirs[:,:1]+b*dirs[:,1:2]+q*dirs[:,2:]
            for w in D:
                r=bv.ray_cast(o,vec(w),far)
                if r[0] is not None: h+=1-(r[3]/far)*.8
                else: see[i]=1
            O[i]=1-h/nd
        return O,see
    # ---- 版面
    reg={'h':((326,90,512,438),1.5),'b':((4,12,388,442),.62),'f':((10,409,393,508),1.)};fix=[(k,int((a[2]-a[0])*s),int((a[3]-a[1])*s)) for k,(a,s) in reg.items()]+[('eye',72,72),('lea',160,56),('card',208,176),('bd',176,150),('hr',150,200)]+([('band',160,40)] if n in('pilgrim2','pilgrim4') else [('mit',300,150),('sto',44,330),('gld',40,40),('clr',260,84)] if n=='bishop' else [])
    for PPM in range(320,120,-4):
        it=[(a,int(np.ptp(u[:,:,0])*PPM)+2,int(np.ptp(u[:,:,1])*PPM)+2) for a,v,f,u in parts];lay=pack(fix+it)
        if lay: break
    if n=='pilgrim2': print('coat hides most of the tunic')
    print(n,'PPM',PPM,round(time.time()-t0,1),'s',flush=True)
    col=np.zeros((N,N,3),np.float32)+.2;alp=np.ones((N,N),np.float32);NM=np.zeros((N,N,3),np.float32);NM[...,2]=1;PM=np.zeros((N,N),np.uint8);Hi=np.zeros((N,N,3),np.float32);HM=np.zeros((N,N),np.uint8);Fl=np.zeros((N,N),np.float32)
    kd=cKDTree(B[:13380]);hip=J['upperleg01.L____head'][1];kn=J['lowerleg01.L____head'][1]
    # 袖子跟著手臂，衣身不被手臂拉走
    import re as _re
    src=open('sim.py').read();cfg=eval(src[src.index('CFG={')+4:src.index('def waist')]);tu=cfg[SRC.get(n,n)]['tu'];ct=cfg[SRC.get(n,n)].get('coat',{});pat=np.zeros((len(C),2));isc=np.zeros(len(C),bool)
    for f,u,t in zip(F,U,np.arange(len(F))<ntf):
        for i,p in zip(f,u): x=p[0]-(0 if t else 10);pat[i]=(x-2 if x>1. else x,p[1]);isc[i]=not t
    def sleeve(V,W):
        hb=np.where(isc,ct.get('hb',.4),tu['hb']);op=np.where(isc,ct.get('open_',.25),tu.get('open_',.25));st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));ax=abs(pat[:,0]);up=st(-op-.03,-op+.05,pat[:,1]);sf=st(hb-.09,hb+.07,ax)*np.where(ax>hb+.005,1,up);al=st(hb-.20,hb-.02,ax)*up;W=W.copy();k=W[:,4:8]*al[:,None];W[:,4:8]=0;W[:,0]+=1-W.sum(1)-k.sum(1);W[:,4:8]=k;S=np.zeros_like(W)
        for sg,a,b,sd in ((1,4,5,'L'),(-1,6,7,'R')):
            m=pat[:,0]*sg>0;p0,p1,p2=[J[f'{q}.{sd}____head'] for q in('upperarm01','lowerarm01','wrist')];u2=(p2-p1)/np.linalg.norm(p2-p1);lo=st(-.075,.075,(V-p1)@u2);S[m,a]=(1-lo)[m];S[m,b]=lo[m]
        return W*(1-sf[:,None])+S*sf[:,None]
    def cw(V,T,kind):
        dd,ii=kd.query(V,k=8);w=1/(dd+.01)**2;w/=w.sum(1,keepdims=True);W=np.einsum('vk,vkb->vb',w,WB[ii]);lo=np.clip((hip+.02-V[:,1])/.22,0,1);lo=lo*lo*(3-2*lo);s=np.clip(V[:,0]/.20+.5,0,1);s=s*s*(3-2*s);kl=np.clip((kn+.10-V[:,1])/.30,0,1)*.75
        LW=np.zeros_like(W);LW[:,0]=1-lo*.82;LW[:,8]=lo*.82*s*(1-kl);LW[:,9]=lo*.82*s*kl;LW[:,10]=lo*.82*(1-s)*(1-kl);LW[:,11]=lo*.82*(1-s)*kl
        if kind=='m':
            sh=J['upperarm01.L____head'][1];up=np.clip((V[:,1]-sh-.02)/.10,0,1)[:,None];Z=np.zeros_like(W);Z[:,2]=1;K=W.copy();K[:,8:]=0;K[:,4]+=K[:,5]*.6;K[:,6]+=K[:,7]*.6;K[:,5]=K[:,7]=0;K[:,4:8]*=.55;K[:,0]+=1-K.sum(1);W=K*(1-up)+Z*up;L2=LW.copy();L2[:,8:]*=.45;L2[:,0]=1-L2[:,1:].sum(1);bk=np.clip((hip+.10-V[:,1])/.2,0,1)[:,None];W=W*(1-bk)+L2*bk
        else: g=(np.clip((V[:,1]-hip+.05)/.12,0,1))[:,None];W[:,8:]*=0;W[:,0]+=1-W.sum(1);W=W*g+LW*(1-g);W=sleeve(V,W)
        A=defaultdict(set);[(A[int(a)].add(int(b)),A[int(b)].add(int(a))) for t in T for a,b in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0]))];m=max(map(len,A.values()));Q=np.array([(list(A[i])+[i]*m)[:m] for i in range(len(V))])
        for _ in range(16 if kind=='m' else 9): W=W*.4+.6*W[Q].mean(1)
        return W/W.sum(1,keepdims=True)
    tg={'tf':2900,'tb':2500,'cf':2600,'cb':2200,'m':5200};CT=tri(F);WC=cw(C,CT,'t');MT=tri(MF) if MV is not None else None;MN=vnorm(MV,MT) if MV is not None else None;WM_=cw(MV,MT,'m') if MV is not None else None
    AO,SE=ao(C,CN);AM,SM=ao(MV,MN) if MV is not None else (None,None);print('ao',round(time.time()-t0,1),'s',flush=True)
    # 被外層蓋住的內層往裡縮進去一點，動起來不會頂出來
    offs=np.zeros(len(C));mb=bvh(MV,MT) if MV is not None else None;cb=bvh(C,tri(F[ntf:])) if len(F)>ntf else None
    for i in np.unique(F):
        p,q=C[i],CN[i]
        for b in ((mb,) if isc[i] else (mb,cb)):
            if b is None: continue
            h=b.ray_cast(vec(p+q*.0015),vec(q),.035)
            if h[0] is not None: offs[i]=.0095;break
    nb=defaultdict(set);[(nb[int(f[j])].add(int(f[(j+1)%4])),nb[int(f[(j+1)%4])].add(int(f[j]))) for f in F for j in range(4)]
    for _ in range(3): offs=np.array([offs[i]*.4+.6*np.mean([offs[j] for j in nb[i]]) if nb[i] else 0 for i in range(len(C))])
    C2=C-CN*offs[:,None];parts=[(a,v if a=='m' else C2,f,u) for a,v,f,u in parts]
    # 露邊往裡多留幾圈，袖子整隻都留，動起來才不會破
    for _ in range(8):
        q=SE[F].any(1);SE=SE.copy();SE[F[q].ravel()]=True
    SE|=abs(pat[:,0])>np.where(isc,ct.get('hb',.4),tu['hb'])-.04
    for a,v,f,u in parts:
        m_=a=='m';x0,y0=lay[a];umin,vmax=u[:,:,0].min(),u[:,:,1].max()
        # 接縫兩側各一份頂點
        key={};G=[];X=[];ff=[]
        for q,w in zip(f,u):
            r=[]
            for i,p in zip(q,w):
                k=(int(i),round(p[0]*2000),round(p[1]*2000))
                if k not in key: key[k]=len(G);G.append(i);X.append(p)
                r.append(key[k])
            ff.append(r)
        G=np.array(G);uv=np.array(X);T=tri(np.array(ff));px=np.c_[x0+1+(uv[:,0]-umin)*PPM,y0+1+(vmax-uv[:,1])*PPM];Nn=(MN if m_ else CN)[G];A=(AM if m_ else AO)[G];se=(SM if m_ else SE)[G];P=v[G];ras(Hi,HM,T,px,Nn)
        cc=np.zeros((N,N,4),np.float32);m1=np.zeros((N,N),np.uint8);ras(cc,m1,T,px,np.c_[uv,A,P[:,1]]);mm=m1>0;uu,vv,oc,hy=[cc[...,i] for i in range(4)];base=hexc(L['cloth2'] if m_ else L['coat'] if a[0]=='c' else L['tunic']);z=np.broadcast_to(base,(N,N,3)).copy().astype(np.float32)
        if a[0]=='c' and n!='bishop': p=(uu/.115)%1;st=(p<.30)|((p>.42)&(p<.47));z=np.where(st[...,None],z*np.array([.42,.36,.32]),z)
        ed=hexc(L['edge']);hm=hexc(L['hem']);B_=lambda e,a,b:np.clip((e-a)*PPM+.5,0,1)*np.clip((b-e)*PPM+.5,0,1);mixc=lambda z,c,k:z*(1-k[...,None])+c*k[...,None]
        if m_:
            w_,l_=float(d['mw']),float(d['ml']);e=np.minimum(np.minimum(w_/2-abs(uu),-vv),l_+vv);bandw=B_(e,.035,.052)+B_(e,.062,.070)
            if n=='pilgrim2': bandw=B_(e,.03,.040)+B_(e,.052,.058)+B_(e,.07,.075)
            z=mixc(z,ed,bandw)
            if n=='pilgrim':  # 寬邊條紋
                e2=l_+vv;z=mixc(z,ed*.9,B_(e2,.10,.17)+B_(e2,.185,.20)+B_(e2,.215,.222))
        else:
            e=vv-uv[:,1].min();z=mixc(z,hm if a[0]=='t' else ed*1.6,B_(e,.05,.085)+B_(e,.10,.112))
            if a[0]=='t': W_=uv[:,0].max();q=W_-abs(uu);z=mixc(z,hm,B_(q,.03,.055)*(vv>-.4));nk_=L.get('neck',(.115,.10,.045));s_=np.hypot(uu/nk_[0],vv/(nk_[1] if a=='tf' else nk_[2]));z=mixc(z,hm,np.clip((s_-1.06)*.1*PPM+.5,0,1)*np.clip((1.22-s_)*.1*PPM+.5,0,1)*(vv>-.14))
        if n=='bishop' and a[0]=='c':
            z=np.broadcast_to(base,(N,N,3)).astype(np.float32)*(1+.55*brocade(uu,vv,.085))[...,None];e=vv-uv[:,1].min();bd_=np.clip((.135-e)*PPM+.5,0,1)*np.clip((e-.018)*PPM+.5,0,1)
            if a=='cf': bd_=np.maximum(bd_,np.clip((.088-abs(uu))*PPM+.5,0,1)*np.clip((abs(uu)-.006)*PPM+.5,0,1))
            q=vv if a=='cf' else uu;c_=((vv+.02)%.19-.095) if a=='cf' else ((uu+.05)%.19-.095);o_=abs(uu)-.047 if a=='cf' else e-.077;o_=np.where(e<.135,e-.077,o_) if a=='cf' else o_;c_=np.where(e<.135,(uu+.05)%.19-.095,c_) if a=='cf' else c_;ro=np.hypot(c_,o_);cr=np.maximum(np.clip((.007-abs(c_))*PPM+.5,0,1)*(abs(o_)<.026),np.clip((.007-abs(o_))*PPM+.5,0,1)*(abs(c_)<.026));rg=np.clip((.036-ro)*PPM+.5,0,1)*np.clip((ro-.030)*PPM+.5,0,1)
            g_=GOLD*(.72+.60*brocade(uu,vv,.030))[...,None];g_=mixc(g_,GOLD*.34,np.maximum(cr,rg));z=mixc(z,g_.astype(np.float32),bd_);z=mixc(z,GOLD*1.5,np.clip((.145-e)*PPM+.5,0,1)*np.clip((e-.135)*PPM+.5,0,1))
            if a=='cf': z=mixc(z,GOLD*1.5,np.clip((.097-abs(uu))*PPM+.5,0,1)*np.clip((abs(uu)-.088)*PPM+.5,0,1))
        nz=noise(N,N,60,4,1)[...,None];n2=noise(N,N,5,2,2)[...,None];z=z*(.74+.52*nz)*(.90+.20*n2);dirt=np.clip((.30-hy)/.30,0,1)[...,None];z=z*(1-.40*dirt)+hexc('#8a7350')*.30*dirt;z*=(.26+.74*np.clip(oc,0,1)**1.1)[...,None];col[mm]=z[mm];PM[mm]=1
        # 永遠看不到的內層拿掉
        keep=se[T].any(1);T=T[keep];g=np.unique(T);re=-np.ones(len(G),int);re[g]=np.arange(len(g));T=re[T];W=(WM_ if m_ else WC)[G]
        for Q,tn,er in ((M,tg[a]*keep.mean(),.0035),(M1,tg[a]*keep.mean()*.30,.02)): u2,T2=simp(P[g],T,tn,er if not m_ else er*.6);i=g[u2];Q.add(P[i],Nn[i],px[i],T2,W[i],2 if m_ and n!='pilgrim2' or a[0]=='c' else 3 if m_ else 1)
    # ---- 皮膚
    ob=bvh(np.concatenate(allV[1:]),np.concatenate([t-len(B) for t in allT[1:]]));BT=tri(BF);NB=vnorm(B,BT);vis=np.zeros(len(B),bool);ey=J['eye.L____head'];ez=ey[2];yt=J['neck03____head'][1]
    for i in np.unique(BT):
        p,q=B[i],NB[i];hit=0
        for D in (q,q+[0,.5,0],q+[0,-.6,0],q+[.5,0,0],q+[-.5,0,0],q+[0,0,.5]): D=D/np.linalg.norm(D);hit+=ob.ray_cast(vec(p+q*.001),vec(D),.35)[0] is not None
        vis[i]=hit<6
    hd_=B[:,1]>J['head____head'][1]-.03
    if MV is not None:
        ot=bvh(MV,MT);ze=MV[:,2][MV[:,1]>B[:13380,1].max()-.05].max()
        for i in np.where(hd_&(NB[:,1]**2+NB[:,2]**2>0))[0]:
            if B[i,2]<ze-.040 and ot.ray_cast(vec(B[i]),vec(NB[i]),.05)[0] is not None and B[i,1]>ey[1]+.01: hd_[i]=0
    vis|=hd_
    # 緊貼衣服的皮膚往內縮一點，不穿出來
    B=B.copy();tk=[i for i in np.where(vis)[0] if B[i,1]<J['head____head'][1]+.02 and ob.ray_cast(vec(B[i]-NB[i]*.005),vec(NB[i]),.024)[0] is not None];B[tk]-=NB[tk]*.0055
    par=np.arange(len(UV0))
    def fd(i):
        while par[i]!=i: par[i]=par[par[i]];i=par[i]
        return i
    for u in BU:
        for k in u[1:]: par[fd(k)]=fd(u[0])
    isl={}
    for u in BU: isl.setdefault(fd(u[0]),[]).append(np.c_[UV0[u][:,0],1-UV0[u][:,1]]*512)
    kind={}
    for k,v in isl.items(): p=np.concatenate(v);a,b=p.min(0),p.max(0);kind[k]='h' if a[0]>320 and b[1]<440 else 'x' if a[0]>380 or b[0]<80 and b[1]<240 else 'b' if b[1]<445 and a[1]<100 else 'f'
    S=np.asarray(Image.open(SKN+SKF_).convert('RGB').resize((1024,1024),Image.LANCZOS),np.float32)/255;S=lin(S)*np.array(L['skin'])
    for k,((a0,b0,a1,b1),s) in reg.items():
        w,h=int((a1-a0)*s),int((b1-b0)*s);X0,Y0=lay[k];col[Y0:Y0+h,X0:X0+w]=cv2.resize(S[b0*2:b1*2,a0*2:a1*2].astype(np.float32),(w,h),interpolation=cv2.INTER_AREA if s<2 else cv2.INTER_CUBIC);PM[Y0:Y0+h,X0:X0+w]=2
    key={};SI=[];SU=[];ST=[];bs0=bvh(B,BT)
    for f,u in zip(BF,BU):
        k=kind[fd(u[0])]
        if k=='x' or not vis[f].any(): continue
        if k=='h':  # 嘴裡看不到的面
            p=B[f].mean(0)
            if abs(p[0])<.044 and abs(p[1]-(ey[1]-.0665))<.028 and p[2]>ez-.09:
                h=bs0.ray_cast(vec(p+np.array([0,0,.0006])),vec((0,0,1)),.05)
                if h[0] is not None and (abs(p[0])>.0225 and h[3]>.0008 or h[3]>.012): continue
        (a0,b0,_,_),s=reg[k];X0,Y0=lay[k];p=np.c_[UV0[u][:,0]*512,(1-UV0[u][:,1])*512];p=np.c_[X0+(p[:,0]-a0)*s,Y0+(p[:,1]-b0)*s];r=[]
        for i,w in zip(f,p):
            q=(i,round(w[0]*4),round(w[1]*4))
            if q not in key: key[q]=len(SI);SI.append(i);SU.append(w)
            r.append(key[q])
        ST+=[(r[0],r[1],r[2]),(r[0],r[2],r[3])]
    SI=np.array(SI);SU=np.array(SU);ST=np.array(ST);XS=B[SI];hd=XS[ST].mean(1)[:,1]>yt;As,_=ao(XS,NB[SI],.25);t=np.zeros((N,N,4),np.float32);mk=np.zeros((N,N),np.uint8);ras(t,mk,ST,SU,np.c_[XS,As]);ok=mk>0;ras(Hi,HM,ST,SU,NB[SI]);x_,y_,z_,o_=[t[...,i] for i in range(4)];hair=hexc(L['hair']);sk=ok&(y_>yt)
    pore=noise(N,N,2.2,2,5)-.5;blot=noise(N,N,26,3,6)-.5;col[ok]*=(1+pore[ok]*.14)[...,None]*(1+blot[ok][:,None]*np.array([.10,.20,.20]))
    # 眉、眼線、嘴唇邊
    ax=abs(x_);u=(ax-.012)/.046;yc=ey[1]+.0232+.0040*np.sin(np.clip(u,0,1)*2.7)-.0042*np.clip(u,0,1);w=.0058*(.55+.45*np.clip(u/.18,0,1))*(1-.62*np.clip(u,0,1))*(.72 if n=='pilgrim3' else 1);g=np.clip(1-abs(y_-yc)/w,0,1)*(u>0)*(u<1)*(z_>ez-.02)*np.clip(u/.10,0,1)*np.clip((1-u)/.22,0,1);k=(np.clip(g*2.5*(.45+.75*noise(N,N,1.5,1,8)),0,1)*ok*(.74 if n!='pilgrim3' else .60))[...,None];col=col*(1-k)+hair*(.85 if n=='pilgrim2' else 1.)*k
    r=np.hypot((ax-ey[0])/.0175,(y_-ey[1])/.0095);lid=np.clip(1-abs(r-1.)/.30,0,1)*(z_>ez)*ok;col*=(1-(.42 if n!='pilgrim3' else .50)*lid*(y_>ey[1]-.002))[...,None];col*=(1-.07*np.clip(1-abs(r-1.6)/.7,0,1)*(z_>ez-.01)*ok)[...,None]
    ym=ey[1]-.0665;sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    def bmask(x,y,z):
        ax=abs(x);sd=ez-z;top=np.interp(sd,[-.02,.010,.035,.060,.082],[ym-.001,ym+.001,ym+.012,ym+.034,ym+.056]);side=sst(.0,.009,top-y);back=np.clip((z-(ez-.098))/.022,0,1);under=np.clip((y-(ey[1]-.150))/.022,0,1);lips=np.clip((np.hypot(ax/.0275,(y-ym)/.0088)-.95)/.25,0,1);mus=sst(.036,.028,ax)*sst(ym+.021,ym+.015,y)*sst(ym-.006,ym+.002,y)*(z>ez-.01);return np.maximum(side*back*under,mus)*lips
    beard=None
    if L['beard']: k=bmask(x_,y_,z_)*ok*(y_>yt-.02);k=np.clip(k*.75*(.55+.7*noise(N,N,1.6,1,9)),0,.92)[...,None];col=col*(1-k)+hair*1.05*k
    col[ok]*=(.35+.65*np.clip(o_[ok],0,1))[...,None];WS=WB[SI]
    for msk,a,b,e in ((hd,4600,1300,.0012),(~hd,2600 if n!='pilgrim4' else 3600,700,.002)):
        T1=ST[msk];g=np.unique(T1);re=-np.ones(len(SI),int);re[g]=np.arange(len(g))
        for Q,tn,er in ((M,a,e),(M1,b,e*6)): u2,T2=simp(XS[g],re[T1],tn,er);i=g[u2];Q.add(XS[i],NB[SI][i],SU[i],T2,WS[i],0)
    # ---- 眼睛
    ex,ey0=lay['eye'];q=np.mgrid[0:72,0:72].astype(np.float32);r=np.hypot(q[1]-35.5,q[0]-35.5)/35.5;a=np.arctan2(q[0]-35.5,q[1]-35.5);e=np.ones((72,72,3),np.float32)*np.array([.46,.41,.37])*(1-.55*np.clip(r-.4,0,1)[...,None]);fib=.7+.5*((np.sin(a*37)+np.sin(a*61+1))*.25+.5);ic=np.array([.055,.022,.009])*fib[...,None]*(1.35-1.15*np.clip((r-.28)/.12,0,1)[...,None]);e=np.where((r<.42)[...,None],ic,e);e=np.where((r<.16)[...,None],.003,e);e=cv2.GaussianBlur(e.astype(np.float32),(0,0),.8);e[23:27,28:32]=.8;col[ey0:ey0+72,ex:ex+72]=e;PM[ey0:ey0+72,ex:ex+72]=3
    for s in (1,-1):
        c=J['eye.L____head' if s>0 else 'eye.R____head']+np.array([0,0,-.0002]);P=[];Q=[];T=[];nu,nv=14,8
        for i in range(nv+1):
            th=i/nv*1.25
            for j in range(nu): ph=j/nu*2*np.pi;v=np.array([np.sin(th)*np.cos(ph),np.sin(th)*np.sin(ph),np.cos(th)]);P.append(v);Q.append([ex+36+v[0]*35,ey0+36-v[1]*35])
        for i in range(nv):
            for j in range(nu): a_=i*nu+j;b_=i*nu+(j+1)%nu;T+=[(a_,a_+nu,b_+nu),(a_,b_+nu,b_)]
        P=np.array(P);W=np.zeros((len(P),12));W[:,2]=1;yaw=np.array([[1,0,.03*s],[0,1,-.02],[-.03*s,.02,1]]);[Q_.add(c+P@yaw.T*.0152,P,np.array(Q),np.array(T),W,4) for Q_ in (M,M1)]
    # ---- 皮帶類：繞一圈的帶子
    lx,ly=lay['lea'];lea=np.ones((56,160,3),np.float32)*hexc(L['belt'])*(.62+.76*noise(56,160,9,4,4)[...,None]);lea[3:6]*=.5;lea[-6:-3]*=.5;lea[:2]*=.7;lea[-2:]*=.7;col[ly:ly+56,lx:lx+160]=lea;PM[ly:ly+56,lx:lx+160]=1
    def ring(tree,c,ux,uz,ax_,K,prof,R=.45,wob=0.,rect=None,smooth=3,fn=None):
        rad=[]
        for i in range(K):
            a=i/K*2*np.pi;D=ux*np.cos(a)+uz*np.sin(a);rr=[];R_=R if fn is None else fn(a)
            for dy in (-.012,0,.012):
                h=tree.ray_cast(vec(c+ax_*dy+D*R_),vec(-D),R_)
                if h[0] is not None: rr.append(np.dot(np.array(h[0])-c,D))
            rad.append(np.max(rr) if rr else np.nan)
        rad=np.array(rad);rad=np.where(np.isnan(rad),np.nanmedian(rad),rad)
        for _ in range(smooth): rad=np.maximum(rad,.25*(np.roll(rad,1)+np.roll(rad,-1))+.5*rad)
        X,Y,w,h=rect or (lx,ly,160,56);V=[];Q=[];T=[];m=len(prof)
        for i in range(K+1):
            a=i/K*2*np.pi;D=ux*np.cos(a)+uz*np.sin(a)
            for j,(dy,o) in enumerate(prof): V.append(c+ax_*(dy+wob*np.sin(a*3))+D*(rad[i%K]+o));Q.append([X+2+i/K*(w-4),Y+3+j/(m-1)*(h-6)])
        for i in range(K):
            for j in range(m-1): a=i*m+j;b=a+m;T+=[(a,a+1,b+1),(a,b+1,b)]
        V=np.array(V);T=np.array(T);nn=vnorm(V,T)
        if (nn*(V-c)).sum()<0: T=T[:,::-1];nn=vnorm(V,T)
        nn[:m]=nn[-m:]=(nn[:m]+nn[-m:])/2;return V,nn,np.array(Q),T
    ov=[(v,tri(f)) for v,f in (([(C,F[ntf:])] if len(F)>ntf else [])+([(MV,MF)] if MV is not None else []))];obt=bvh(np.concatenate([a for a,_ in ov]),np.concatenate([b+sum(len(q[0]) for q in ov[:i]) for i,(_,b) in enumerate(ov)])) if ov else None
    def under(V,c):
        if obt is None: return V
        V=V.copy()
        for i,q in enumerate(V):
            v=q-c;v[1]=0;l=np.linalg.norm(v)
            if l<.02: continue
            h=obt.ray_cast(vec((c[0],q[1],c[2])),vec(v/l),l+.012)
            if h[0] is not None: V[i]=np.array([c[0],q[1],c[2]])+v/l*max(.05,h[3]-.006)
        return V
    I3=np.eye(3);cl=bvh(C[:nt],tri(F[:ntf]));yb=C[d['belt']][:,1].mean();c0=np.array([0,yb,float(d['wa'][2])]);kc=cKDTree(C[:nt])
    if n!='pilgrim2' or True:
        V,nn,Q,T=ring(cl,c0,I3[0],I3[2],I3[1],64,[(-.027,-.004),(-.024,.007),(-.008,.0095),(.008,.0095),(.024,.007),(.027,-.004)],wob=.004,fn=lambda a:(lambda p,q:p*q/np.hypot(q*np.cos(a),p*np.sin(a))+.050)(float(d['wa'][0])+.006,float(d['wa'][1])+.006));V=under(V,c0);W=WC[:nt][kc.query(V,k=6)[1]].mean(1);M.add(V,nn,Q,T,W,5);M1.add(V,nn,Q,T,W,5)
        V=[];Q=[];T=[]
        hk=min(1,B[:13380,1].max()/1.72);hk=hk if hk>.9 else hk*.86
        for s,(xx,ln) in enumerate(((.040,.40*hk),(.080,.32*hk)) if n!='bishop' else ()):
            o=len(V);n1=14;pz=None
            for i in range(n1+1):
                t=i/n1;yy=yb-.008-ln*t;xc=xx+.012*np.sin(t*3+s)+.02*t*s
                for j,dx in enumerate((-.016,0,.016)):
                    h=cl.ray_cast(vec((xc+dx,yy,.8)),vec((0,0,-1)),1.);zz=h[0][2] if h[0] is not None else c0[2]+.14;V.append(np.array([xc+dx,yy,zz+.010+(.003 if j==1 else 0)]));Q.append([lx+2+t*156,ly+6+j*22])
            for i in range(n1):
                for j in range(2): a=o+i*3+j;b=a+3;T+=[(a,b,b+1),(a,b+1,a+1)]
        # 結
        o=len(V);KN=0 if n=='bishop' else 1;kc_=np.array([.058,yb-.002,0]);h=cl.ray_cast(vec((.058,yb,.8)),vec((0,0,-1)),1.);kc_[2]=(h[0][2] if h[0] is not None else c0[2]+.14)+.013
        for i in range(7*KN):
            th=i/6*np.pi
            for j in range(10): ph=j/10*2*np.pi;V.append(kc_+np.array([.026*np.cos(th),.019*np.sin(th)*np.cos(ph),.013*np.sin(th)*np.sin(ph)]));Q.append([lx+30+i*10,ly+6+j*4.6])
        for i in range(6*KN):
            for j in range(10): a=o+i*10+j;b=o+i*10+(j+1)%10;T+=[(a,a+10,b+10),(a,b+10,b)]
        if KN:
            V=under(np.array(V),c0);T=np.array(T);nn=vnorm(V,T);k=nn[o:]*(V[o:]-kc_)
            if k.sum()<0: T[-120:]=T[-120:][:,::-1];nn=vnorm(V,T)
            W=WC[:nt][kc.query(V,k=6)[1]].mean(1);Q=np.array(Q);M.add(V,nn,Q,T,W,5);M1.add(V,nn,Q,T,W,5)
    # ---- 涼鞋
    bb=bvh(B,BT)
    for s,sd in (('L',1),('R',-1)):
        an=J[f'foot.{s}____head'];ft=B[np.unique(BT)];ft=ft[(ft[:,0]*sd>0)&(ft[:,1]<.05)];q=ft[:,[0,2]];hu=q[ConvexHull(q).vertices];c=hu.mean(0);hu=np.concatenate([hu[i]+(hu[(i+1)%len(hu)]-hu[i])*np.linspace(0,1,8,endpoint=False)[:,None] for i in range(len(hu))]);th=np.arctan2(hu[:,1]-c[1],hu[:,0]-c[0]);o=np.argsort(th);K=30;tt=np.linspace(-np.pi,np.pi,K,endpoint=False);rr=np.interp(tt,th[o],np.hypot(*(hu-c).T)[o],period=2*np.pi)+.004;V=[];Q=[];T=[]
        for y,e in ((.004,0.),(.0,.002),(-.011,.002),(-.012,0)):
            for i in range(K): V.append([c[0]+np.cos(tt[i])*(rr[i]+e),y,c[1]+np.sin(tt[i])*(rr[i]+e)]);Q.append([lx+4+i/K*150,ly+10+(.004-y)*900])
        V.append([c[0],.004,c[1]]);Q.append([lx+80,ly+28])
        for j in range(3):
            for i in range(K): a=j*K+i;b=j*K+(i+1)%K;T+=[(a,b,b+K),(a,b+K,a+K)]
        for i in range(K): T.append((4*K,(i+1)%K,i))
        V=np.array(V);T=np.array(T);nn=vnorm(V,T);rad=V-np.array([c[0],0,c[1]]);rad[:,1]=0
        if (nn[K:3*K]*rad[K:3*K]).sum()<0: T[:K*6]=T[:K*6][:,::-1];nn=vnorm(V,T)
        W=np.zeros((len(V),12));W[:,9 if sd>0 else 11]=1;M.add(V,nn,np.array(Q),T,W,5);M1.add(V,nn,np.array(Q),T,W,5)
        zt=ft[:,2].max();zh=ft[:,2].min();ln=zt-zh;P8=[(-.0075,-.002),(-.006,.0022),(.006,.0022),(.0075,-.002)]
        cx=lambda z:np.median(ft[abs(ft[:,2]-z)<.015][:,0])
        for zz,yy,tl in ((zh+ln*.70,.022,.25),(zh+ln*.50,.040,.55),(zh+ln*.16,.085,1.25)):
            ax_=np.array([0,np.sin(tl),np.cos(tl)]);uz=np.array([0,np.cos(tl),-np.sin(tl)]);c3=np.array([cx(zz),yy,zz]);V,nn,Q,T=ring(bb,c3,I3[0],uz,ax_,22,P8,R=.12,smooth=2);V[:,1]=np.maximum(V[:,1],-.002);W=np.zeros((len(V),12));W[:,9 if sd>0 else 11]=1;M.add(V,nn,Q,T,W,5)
    # ---- 鬚髮：貼著頭的一層，加上散開的小片
    hx,hy=lay['card'];cwid,chgt=208,176;ha=np.zeros((chgt,cwid),np.float32);hc=np.zeros_like(ha);curl=n=='pilgrim4'
    for k in range(4):
        for i in range(23):
            x0=k*52+5+rng.random()*42;cx=k*52+26;ln=chgt*(.40+rng.random()*.57);am=rng.normal(0,2.2);ph=rng.random()*6;fq=4 if not curl else 13;pts=[[x0+(cx-x0)*.45*t**2+am*np.sin(t*fq+ph)*(t if not curl else .5+t),2+t*ln] for t in np.linspace(0,1,22)];im=np.zeros((chgt,cwid),np.uint8);cv2.polylines(im,[np.round(np.array(pts)*8).astype(np.int32)],False,255,1 if rng.random()<.8 else 2,cv2.LINE_AA,3);m=im/255.;sh=.35+rng.random()*.75;ha=np.maximum(ha,m);hc=hc*(1-m)+sh*m
    hc=np.where(ha>.02,hc,.5);col[hy:hy+chgt,hx:hx+cwid]=hc[...,None]*hair*(1.7 if n=='pilgrim' else 1.25 if n=='pilgrim4' else 1.)/.42;alp[hy:hy+chgt,hx:hx+cwid]=np.clip(ha*1.5,0,1);PM[hy:hy+chgt,hx:hx+cwid]=4;FT=BT[vis[BT].any(1)];bself=bvh(B,BT);fc=B[FT].mean(1);fn_=np.cross(B[FT][:,1]-B[FT][:,0],B[FT][:,2]-B[FT][:,0]);fn_/=np.linalg.norm(fn_,axis=1,keepdims=True)+1e-12;FT=FT[[bself.ray_cast(vec(p+q*.0006),vec(q),.022)[0] is None for p,q in zip(fc,fn_)]]
    HV=[];HN=[];HU=[];HT=[];HC=[]
    def card(p,dr,nn,ln,wd,grav,seg=3,c=1.):
        tile=rng.integers(4);s=np.cross(dr,nn);s/=np.linalg.norm(s)+1e-9;o=len(HV);q=p.copy();v=dr/np.linalg.norm(dr)
        for i in range(seg+1):
            t=i/seg;w=wd*(1-.45*t)
            for e in (-.5,.5): HV.append(q+s*w*e);HN.append(nn*.8+np.array([0,.2,0]));HU.append([hx+tile*52+2+(e+.5)*48,hy+2+t*(chgt-5)]);HC.append(c*(.62+.5*t))
            v=v+np.array([0,-grav/seg,0]);v/=np.linalg.norm(v);q=q+v*ln/seg
        for i in range(seg): a=o+i*2;HT.extend([(a,a+3,a+2),(a,a+1,a+3)])
    outer=bvh(MV,MT) if MV is not None else None
    def shell(msk,disp,T):
        """面片往外推；回傳位置與法線（只算用到的點）"""
        X=B+disp;nb=defaultdict(set);[(nb[int(a)].add(int(b)),nb[int(b)].add(int(a))) for t in T for a,b in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0]))]
        for _ in range(3): Y=X.copy();[Y.__setitem__(i,X[i]*.5+.5*X[list(j)].mean(0)) for i,j in nb.items() if msk[i]>.02];X=Y
        return X,vnorm(X,T)
    def sub(X,Nn,ms,T):
        """一分四，讓邊緣細一點"""
        E={};X=list(X);Nn=list(Nn);ms=list(ms);o=[]
        def md(a,b):
            k=(min(a,b),max(a,b))
            if k not in E: E[k]=len(X);X.append((X[a]+X[b])/2);v=Nn[a]+Nn[b];Nn.append(v/np.linalg.norm(v));ms.append((ms[a]+ms[b])/2)
            return E[k]
        for a,b,c in T: p,q,r=md(a,b),md(b,c),md(c,a);o+=[(a,p,r),(p,b,q),(r,q,c),(p,q,r)]
        return np.array(X),np.array(Nn),np.array(ms),np.array(o)
    if L['beard']:
        ln,cnt,_=L['beard'];bmV=bmask(B[:,0],B[:,1],B[:,2])*(B[:,1]>yt-.03);T=FT[(bmV[FT].max(1)>.03)];b=sst(0,.75,bmV)[:,None];chin=(np.clip(1-abs(B[:,0])/.058,0,1)**.7*sst(ym+.004,ym-.022,B[:,1]))[:,None];long=ln>.06;disp=NB*b*(.0045+ln*(.10 if long else .22))+b*chin*np.array([0,-ln*(.72 if long else .55),ln*(.16 if long else .12)]);X,Nn=shell(bmV,disp,T);g=np.unique(T);re=-np.ones(len(B),int);re[g]=np.arange(len(g));X,Nn,ms,T=sub(X[g],Nn[g],bmV[g],re[T]);bx,by=lay['bd'];zc=ez-.075;yt_=X[:,1].max();yb_=X[:,1].min();uu=np.c_[bx+3+np.clip((np.arctan2(X[:,0],X[:,2]-zc)+1.65)/3.3,0,1)*170,by+3+(yt_-X[:,1])/(yt_-yb_)*144];h,w=150,176;im=np.ones((h,w),np.float32)*.42;ga=np.zeros((h,w),np.float32)
        for i in range(1500):
            x0=rng.random()*w;y0=rng.random()*h*1.1-10;l=(14 if not long else 34)*(.6+.8*rng.random());am=rng.normal(0,1.6 if not curl else 2.6);ph=rng.random()*6;fan=(x0-w/2)/w*.25;pts=[[x0+fan*t*l+am*np.sin(t*(4 if not curl else 9)+ph),y0+t*l] for t in np.linspace(0,1,10)];m=np.zeros((h,w),np.uint8);cv2.polylines(m,[np.round(np.array(pts)*8).astype(np.int32)],False,255,1,cv2.LINE_AA,3);m=m/255.;sh=.30+rng.random()**1.6*1.15;im=im*(1-m)+sh*m;ga=np.maximum(ga*.995,m*rng.random())
        t=np.zeros((N,N,1),np.float32);mk2=np.zeros((N,N),np.uint8);ras(t,mk2,T,uu,ms[:,None]);bmm=t[by:by+h,bx:bx+w,0];gr=.75+.5*noise(h,w,14,3,21);yy=np.linspace(0,1,h)[:,None];gl=np.ones((h,w));wh=(hair*(1.7 if n=='pilgrim' else 1.25 if n=='pilgrim4' else 1.))[None,None]*(im*gr)[...,None]/.62
        if n=='pilgrim2': wh=wh*(.86+.2*yy[...,None])
        col[by:by+h,bx:bx+w]=wh;alp[by:by+h,bx:bx+w]=np.clip((bmm-.10)/.24+(ga-.35)*.9,0,1);PM[by:by+h,bx:bx+w]=5;W=np.zeros((len(X),12));W[:,2]=1;ras(Hi,HM,T,uu,Nn)
        for Q,tn,er in ((M,2200,.0012),(M1,420,.008)): u2,T2=simp(X,T,tn,er);Q.add(X[u2],Nn[u2],uu[u2],T2,W[u2],6)
        FV=X[T].mean(1);A=np.linalg.norm(np.cross(X[T][:,1]-X[T][:,0],X[T][:,2]-X[T][:,0]),axis=1);mc=ms[T].mean(1);p=A*np.clip(mc-.10,0,1);p/=p.sum()
        for i in rng.choice(len(T),640 if not long else 980,p=p):
            r=rng.dirichlet([1,1,1]);P=(X[T[i]]*r[:,None]).sum(0);nn=Nn[T[i]].mean(0);nn/=np.linalg.norm(nn);must=(P[1]>ym+.002)&(abs(P[0])<.036);tip=np.clip((ym-.01-P[1])/.05,0,1);l=(.011+ln*(.42 if not long else .30))*(.7+.6*rng.random())*(.75 if must else 1)
            dr=np.array([np.sign(P[0])*.75 if must else P[0]*4.,-.9 if not must else -.55,.05])+rng.normal(0,.10 if not curl else .28,3);dr-=nn*(dr@nn)*.92;dr/=np.linalg.norm(dr);dr+=nn*(.13 if not curl else .24);card(P-nn*.0012,dr,nn,l*1.08,.0115+l*.10,.30,2 if not long else 3,c=.75+.7*rng.random())
    # 頭髮
    u0=np.full(len(B),-1);[u0.__setitem__(i,k) for f,u in zip(BF,BU) if kind[fd(u[0])]=='h' for i,k in zip(f,u)];g=np.where(u0>=0)[0];lum=cv2.GaussianBlur((S@np.array([.3,.59,.11])).astype(np.float32),(0,0),5);p=UV0[u0[g]];lv=lum[np.clip(((1-p[:,1])*1024).astype(int),0,1023),np.clip((p[:,0]*1024).astype(int),0,1023)];ck=(abs(B[g][:,1]-(ey[1]-.03))<.015)&(B[g][:,2]>ez-.01);ref=np.median(lv[ck]);hmV=np.zeros(len(B));hmV[g]=sst(.80,.50,lv/ref);x,y,z=B.T;hmV*=np.clip((y-(ey[1]-.075))/.02,0,1)*(1-((z>ez-.035)&(y<ey[1]+.036)));hmV*=np.clip(((ez-.030)-z)/.012+np.clip((y-ey[1]-.040)/.012,0,1),0,1)
    if hn in('pilgrim4','pilgrim5'): hmV=np.maximum(hmV,sst(ey[1]-.088,ey[1]-.066,y)*sst(ez-.108,ez-.124,z)*(u0>=0))  # 後腦勺
    if hn!='pilgrim4':  # 頭巾底下露出的髮際線
        hl=np.interp(z-ez,[-.100,-.078,-.060,-.040,-.012,.02],[-.050,-.022,.004,.034,.050,.053] if hn!='pilgrim2' else [-.055,-.030,.000,.045,.064,.068]);front=sst(-.004,.007,(y-ey[1])-hl)*(z>ez-.115)*(y>ey[1]-.055);ear=np.clip(1-np.hypot((z-(ez-.092))/.026,(y-(ey[1]-.022))/.036),0,1)*(abs(x)>.062);hmV=np.maximum(hmV*(z<ez-.05),front*(1-np.clip(ear*3,0,1)));hmV[u0<0]=0
    lim=np.full(len(B),9.)
    if outer is not None:
        for i in g:
            h=outer.ray_cast(vec(B[i]-NB[i]*.002),vec(NB[i]),.06)
            if h[0] is not None: lim[i]=max(0,h[3]-.002)*.72
    T=FT[(hmV[FT].max(1)>.04)]
    if len(T):
        if outer is not None:
            ze=MV[:,2][MV[:,1]>B[g,1].max()-.05].max();cov=np.zeros(len(B),bool);cov[np.unique(T)]=[outer.ray_cast(vec(B[i]),vec(NB[i]),.05)[0] is not None and B[i,2]<ze-.030 for i in np.unique(T)];T=T[~cov[T].all(1)]
        th={'pilgrim5':.015,'pilgrim':.012,'pilgrim2':.007,'pilgrim3':.013,'pilgrim4':.013}[hn];b=sst(0,.7,hmV);rough=(np.random.default_rng(5).random(len(B))-.5)*(.006 if curl else .002);disp=NB*np.minimum(b*(th+rough),lim)[:,None];X,Nn=shell(hmV,disp,T);g=np.unique(T);re=-np.ones(len(B),int);re[g]=np.arange(len(g));lm=lim[g];X,Nn,ms,T=sub(X[g],Nn[g],hmV[g],re[T]);hx2,hy2=lay['hr'];w,h=150,200;zf=X[:,2].max();ycc=ey[1]+.015;ang=np.arctan2(X[:,0],X[:,1]-ycc);uu=np.c_[hx2+3+np.clip((zf-X[:,2])/.235,0,1)*144,hy2+3+(ang/2.6+1)/2*194];im=np.ones((h,w),np.float32)*(.34 if not curl else .30)
        for i in range(2200 if not curl else 3000):
            if curl: x0,y0=rng.random()*w,rng.random()*h;rr=1.5+rng.random()*3;a0=rng.random()*6;pts=[[x0+rr*np.cos(a0+t*4),y0+rr*np.sin(a0+t*4)] for t in np.linspace(0,1,8)]
            else: sg=1 if rng.random()<.5 else -1;x0=rng.random()*w*1.1-10;d0=rng.random()*90;l=18+rng.random()*34;y0=h/2+sg*d0;bk=.25+.5*rng.random();am=rng.normal(0,1.2);ph=rng.random()*6;pts=[[x0+bk*t*l+am*np.sin(t*4+ph),y0+sg*t*l] for t in np.linspace(0,1,10)]
            m=np.zeros((h,w),np.uint8);cv2.polylines(m,[np.round(np.array(pts)*8).astype(np.int32)],False,255,1,cv2.LINE_AA,3);m=m/255.;im=im*(1-m)+(.22+rng.random()**1.7*1.1)*m
        if not curl: im*=1-.55*np.exp(-((np.arange(h)-h/2)/2.2)**2)[:,None]
        t=np.zeros((N,N,1),np.float32);mk2=np.zeros((N,N),np.uint8);ras(t,mk2,T,uu,ms[:,None]);hmm=t[hy2:hy2+h,hx2:hx2+w,0];col[hy2:hy2+h,hx2:hx2+w]=(hair[None,None]*(im*(.75+.5*noise(h,w,16,3,23)))[...,None]/.55);alp[hy2:hy2+h,hx2:hx2+w]=np.clip((hmm-.18)/.36+(noise(h,w,2.0,1,24)-.5)*1.1,0,1);PM[hy2:hy2+h,hx2:hx2+w]=5;W=np.zeros((len(X),12));W[:,2]=1;ras(Hi,HM,T,uu,Nn)
        for Q,tn,er in ((M,1900,.0015),(M1,420,.01)): u2,T2=simp(X,T,tn,er);Q.add(X[u2],Nn[u2],uu[u2],T2,W[u2],6)
        HX,HT_,HN_=X,T,Nn;mc=ms[T].mean(1);A=np.linalg.norm(np.cross(X[T][:,1]-X[T][:,0],X[T][:,2]-X[T][:,0]),axis=1);edge=np.clip(1-abs(mc-.45)/.45,0,1);vis2=np.ones(len(T))
        if outer is not None:
            for i,t in enumerate(T): q=X[t].mean(0);w_=Nn[t].mean(0);vis2[i]=outer.ray_cast(vec(q),vec(w_/np.linalg.norm(w_)),.05)[0] is None
        p=A*vis2*(mc>.15)*(edge*2.2+(1. if curl else .35));cnt=(860 if curl else 0 if n=='pilgrim2' else 620 if hn=='pilgrim5' else 210) if p.sum()>0 else 0
        for i in (rng.choice(len(T),cnt,p=p/p.sum()) if cnt else []):
            r=rng.dirichlet([1,1,1]);P=(X[T[i]]*r[:,None]).sum(0);nn=Nn[T[i]].mean(0);nn/=np.linalg.norm(nn);s=np.sign(P[0]) or 1
            if curl: tv=rng.normal(0,1,3);tv-=nn*(tv@nn);tv/=np.linalg.norm(tv);card(P-nn*.002,tv+nn*.34,nn,.013+rng.random()*.010,.015,.1,1,c=.7+.9*rng.random())
            else: dr=np.array([s*.55,-.42,-.72] if hn!='pilgrim5' else [s*.45,-.6,.35 if P[2]>ez-.05 else -.45])+rng.normal(0,.06 if hn!='pilgrim5' else .14,3);dr-=nn*(dr@nn)*(1.02 if hn!='pilgrim5' else .90);dr/=np.linalg.norm(dr);card(P-nn*.001,dr,nn,.022+rng.random()*.022,.012,.12,3,c=.7+.7*rng.random())
    if HV:
        HV=np.array(HV);HN=np.array(HN);HN/=np.linalg.norm(HN,axis=1,keepdims=True)
        if outer is not None:  # 不穿出頭巾
            cc=np.array([0,ey[1]+.01,ez-.075]);bad=set()
            for i,q in enumerate(HV):
                v=q-cc;l=np.linalg.norm(v);h=outer.ray_cast(vec(cc),vec(v/l),l+.002)
                if h[0] is not None: HV[i]=cc+v/l*max(.02,h[3]-.005)
        W=np.zeros((len(HV),12));W[:,2]=1;M.add(HV,HN,np.array(HU),np.array(HT),W,6,np.clip(np.array(HC)*.62,0,1.));print('cards',len(HT))
    # ---- 頭箍、頭帶
    if n in('pilgrim2','pilgrim4'):
        X,Y=lay['band'];bc=hexc(L['band'] if n=='pilgrim4' else '#1c1512');col[Y:Y+40,X:X+160]=np.ones((40,160,3))*bc*(.6+.8*noise(40,160,6,3,14)[...,None])*(.8+.2*np.sin(np.arange(40)*1.1)[:,None,None]);PM[Y:Y+40,X:X+160]=1;tree=outer if n=='pilgrim2' else bvh(HX,HT_);bh=bvh(np.concatenate([B,HX]) if n=='pilgrim4' else np.concatenate([B,MV]),np.concatenate([BT,HT_+len(B)]) if n=='pilgrim4' else np.concatenate([BT,MT+len(B)]));tl=-.10 if n=='pilgrim4' else .10;ax_=np.array([0,np.cos(tl),np.sin(tl)]);uz=np.array([0,-np.sin(tl),np.cos(tl)]);c=np.array([0,ey[1]+(.060 if n=='pilgrim4' else .064),ez-.080]);prof=[(-.020,-.002),(-.018,.0035),(-.006,.0055),(.004,.0045),(.014,.0055),(.017,-.002)] if n=='pilgrim4' else [(-.011,.0),(-.009,.006),(-.002,.008),(.001,.004),(.004,.008),(.011,.006),(.013,.0)];V,nn,Q,T=ring(bh,c,I3[0],uz,ax_,44,prof,R=.3,rect=(X,Y,160,40),smooth=2,wob=.0015);W=np.zeros((len(V),12));W[:,2]=1;M.add(V,nn,Q,T,W,7);M1.add(V,nn,Q,T,W,7)
    if n=='bishop':
        KEEP0={id(Q_):len(Q_.V) for Q_ in (M,M1)}
        X,Y=lay['mit'];w,h=300,150;yy,xx=np.mgrid[0:h,0:w].astype(np.float32);ang=xx/w*2*np.pi;hp,hs=.285,.120;tp_=lambda a:hp-(hp-hs)*np.abs(np.cos(a))**1.05;y_m=(1-yy/h)*hp;H_=tp_(ang);fx=np.minimum(abs(ang-np.pi/2),abs(ang-np.pi*1.5))*.098;im_=np.ones((h,w,3),np.float32)*hexc('#f3ecdc')*(.86+.22*brocade(ang*.098,y_m,.030))[...,None];gb=np.clip((.046-y_m)*520+.5,0,1);gb=np.maximum(gb,np.clip((.021-fx)*520+.5,0,1)*(np.sin(ang)**2>.3));gb=np.maximum(gb,np.clip((y_m-(H_-.015))*520+.5,0,1));g_=GOLD*(.80+.55*brocade(ang*.098,y_m,.016))[...,None];im_=im_*(1-gb[...,None])+g_*gb[...,None]
        for c_ in (np.pi/2,np.pi*1.5):
            for dx_,dy_,rc in ((.0,.024,(.30,.02,.03)),(.038,.024,(.02,.13,.06)),(-.038,.024,(.02,.13,.06)),(.0,.080,(.30,.02,.03)),(0,.215,(.30,.02,.03))):
                rr_=np.hypot((ang-c_)*.098-dx_,y_m-dy_);k=np.clip((.0085-rr_)*520+.5,0,1)[...,None];im_=im_*(1-k)+GOLD*.40*k;k=np.clip((.0062-rr_)*520+.5,0,1)[...,None];im_=im_*(1-k)+np.array(rc,np.float32)*(1+1.4*np.clip(1-np.hypot((ang-c_)*.098-dx_+.002,y_m-dy_-.002)/.003,0,1))[...,None]*k
            x1=(ang-c_)*.098;y1=y_m-.150;k=np.maximum(np.clip((.0065-abs(x1))*520+.5,0,1)*(abs(y1)<.045),np.clip((.0065-abs(y1-.010))*520+.5,0,1)*(abs(x1)<.033))[...,None];im_=im_*(1-k)+GOLD*.30*k
        col[Y:Y+h,X:X+w]=im_;PM[Y:Y+h,X:X+w]=1
        hy_=ey[1]+.046;pt=np.concatenate([HX,B[np.unique(BT)]]);sl=pt[(abs(pt[:,1]-hy_)<.02)&(pt[:,1]>ey[1])];Rx=np.percentile(abs(sl[:,0]),99)+.007;z0_,z1_=sl[:,2].min()-.006,sl[:,2].max()+.006;zc_=(z0_+z1_)/2;Rz=(z1_-z0_)/2;K,mv=96,18;V=[];Q=[];T=[];tl=-.14
        for i in range(K+1):
            a=i/K*2*np.pi
            for j in range(mv+1):
                yv=j/mv*tp_(a);t=yv/hp;p=np.array([np.cos(a)*Rx*(1+.16*t*(1.5-t)),yv,np.sin(a)*Rz*(1-.66*t**1.35)]);p=np.array([p[0],p[1]*np.cos(tl)-p[2]*np.sin(tl)*.0+(-p[2]*np.sin(-tl))*.55,p[2]+p[1]*np.sin(tl)]);V.append(p+np.array([0,hy_-.006,zc_]));Q.append([X+1+i/K*(w-2),Y+1+(1-t)*(h-2)])
        for i in range(K):
            for j in range(mv): a=i*(mv+1)+j;b=a+mv+1;T+=[(a,a+1,b+1),(a,b+1,b)]
        V=np.array(V);T=np.array(T);nn=vnorm(V,T);c3=np.array([0,hy_+.10,zc_])
        if (nn*(V-c3)).sum()<0: T=T[:,::-1];nn=vnorm(V,T)
        e=nn[:mv+1]+nn[-mv-1:];e/=np.linalg.norm(e,axis=1,keepdims=True);nn[:mv+1]=nn[-mv-1:]=e;W=np.zeros((len(V),12));W[:,2]=1;M.add(V,nn,np.array(Q),T,W,1);M1.add(V,nn,np.array(Q),T,W,1)
        # 聖帶：從肩上順著胸前垂下來；背後是主教冠的兩條飄帶
        X,Y=lay['sto'];w,h=44,330;yy,xx=np.mgrid[0:h,0:w].astype(np.float32);u_=(xx-w/2)/w*.078;v_=yy/h*1.0;im_=np.ones((h,w,3),np.float32)*hexc('#f4eddd')*(.84+.26*brocade(u_,v_,.026))[...,None];k=np.clip((abs(u_)-.030)*520+.5,0,1);k=np.maximum(k,np.clip((v_-.955)*300,0,1));im_=im_*(1-k[...,None])+GOLD*k[...,None]
        for cv_ in (.30,.52,.74,.90): x1=u_;y1=v_-cv_;k=np.maximum(np.clip((.0055-abs(x1))*520+.5,0,1)*(abs(y1)<.034),np.clip((.0055-abs(y1+.008))*520+.5,0,1)*(abs(x1)<.022))[...,None];im_=im_*(1-k)+GOLD*.55*k
        col[Y:Y+h,X:X+w]=im_;PM[Y:Y+h,X:X+w]=1;allc=bvh(C2,tri(F));kc2=cKDTree(C);ys=J['neck01____head'][1]
        def strip(xf,y0,y1,wd,sg,off,n1=34,Wt=None,zlim=None):
            V=[];Q=[];T=[]
            for i in range(n1+1):
                t=i/n1;yy_=y0+(y1-y0)*t;xc=xf(t)
                for j in range(5):
                    dx=(j/4-.5)*wd;hh=allc.ray_cast(vec((xc+dx,yy_,.9*sg)),vec((0,0,-sg)),1.4);zz=hh[0][2] if hh[0] is not None else np.nan;V.append([xc+dx,yy_,zz+sg*off]);Q.append([X+2+j/4*(w-4),Y+2+t*(h-4)])
            V=np.array(V);zz=V[:,2].reshape(-1,5)
            for i in range(len(zz)):
                if np.isnan(zz[i]).any(): zz[i]=np.where(np.isnan(zz[i]),np.nanmean(zz[i]) if not np.isnan(zz[i]).all() else zz[i-1].mean(),zz[i])
            for _ in range(3): q_=zz.copy();q_[1:-1]=np.maximum(zz[1:-1],(zz[:-2]+2*zz[1:-1]+zz[2:])/4) if sg>0 else np.minimum(zz[1:-1],(zz[:-2]+2*zz[1:-1]+zz[2:])/4);zz[:]=q_
            V[:,2]=zz.reshape(-1)
            for i in range(n1):
                for j in range(4): a=i*5+j;b=a+5;T+=[(a,b,b+1),(a,b+1,a+1)]
            T=np.array(T);nn=vnorm(V,T)
            if (nn[:,2]*sg).sum()<0: T=T[:,::-1];nn=vnorm(V,T)
            W=WC[kc2.query(V,k=6)[1]].mean(1);M.add(V,nn,np.array(Q),T,W,1);M1.add(V,nn,np.array(Q),T,W,1);return V
        for s in (1,-1): strip(lambda t,s=s:s*(.064-.006*min(1,t*3.2)),ys-.115,.30,.070,1,.011)
        # 披肩：蓋住兩肩，外緣一道金邊，貼著脖子立起來一點
        bl_=tri(BF);bl_=bl_[(B[bl_][:,:,1]<ys+.015).all(1)];sh_=bvh(np.concatenate([B,C2]),np.concatenate([bl_,tri(F)+len(B)]));nk=B[np.unique(BT)];nk=nk[abs(nk[:,1]-(ys+.035))<.012];nk=nk[np.hypot(nk[:,0],nk[:,2]-np.median(nk[:,2]))<.11];zn=(nk[:,2].max()+nk[:,2].min())/2;rn=(abs(nk[:,0]).max()+.006,(nk[:,2].max()-nk[:,2].min())/2+.006);K,mr=72,16;K_=K;c5=np.array([0,ys-.115,zn+.005]);RD=np.zeros((K,mr+1));DD=np.zeros((K,mr+1,3))
        for i in range(K):
            a=i/K*2*np.pi;ca,sa=np.cos(a),np.sin(a);r0=1/np.hypot(ca/rn[0],sa/rn[1]);f0=np.arctan2(r0,.115);f1=1.72+.10*abs(ca)+(.12 if sa>0 else .05)*abs(sa)**2
            for j in range(mr+1):
                t=max(0,(j-2)/(mr-2));f=f0+(f1-f0)*t;D=np.array([ca*np.sin(f),np.cos(f),sa*np.sin(f)]);DD[i,j]=D;hh=sh_.ray_cast(vec(c5+D*.50),vec(-D),.50);RD[i,j]=.50-hh[3] if hh[0] is not None else np.nan
        for i in range(K):
            g_=RD[i];ok_=~np.isnan(g_);g_[~ok_]=np.interp(np.where(~ok_)[0],np.where(ok_)[0],g_[ok_]) if ok_.any() else .2
        for k_ in range(14):
            q_=RD.copy();q_[:,1:-1]=.25*(RD[:,:-2]+RD[:,2:]+np.roll(RD,1,0)[:,1:-1]+np.roll(RD,-1,0)[:,1:-1]);q_[:,-1]=.5*RD[:,-1]+.25*(np.roll(RD[:,-1],1)+np.roll(RD[:,-1],-1));RD=np.maximum(q_,RD) if k_<9 else q_
        PT_=c5+DD*(RD+.015)[...,None];XZ=PT_[:,:,[0,2]];YY=PT_[:,:,1].copy();XZ[:,0]=XZ[:,1]=XZ[:,2];XZ[:,0]=np.array([0,zn])+(XZ[:,2]-np.array([0,zn]))*.96;YY[:,0]=YY[:,2]+.040;YY[:,1]=YY[:,2]+.018
        X,Y=lay['clr'];w,h=260,84;yy,xx=np.mgrid[0:h,0:w].astype(np.float32);uu_=xx/w*1.42;v_=yy/h*.23;im_=hexc(L['coat'])*(1+.55*brocade(uu_,v_,.0592))[...,None]*(.80+.42*noise(h,w,20,3,31)[...,None]);g_=GOLD*(.74+.60*brocade(uu_,v_,.0237))[...,None];k=np.clip((v_-.186)*400+.5,0,1);im_=im_*(1-k[...,None])+g_*k[...,None];k=np.clip((.0035-abs(v_-.184))*500+.5,0,1);im_=im_*(1-k[...,None])+GOLD*1.5*k[...,None];k=np.clip((.030-v_)*500+.5,0,1);im_=im_*(1-k[...,None])+hexc('#f3ecdc')*k[...,None];k=np.clip((.0030-abs(v_-.030))*500+.5,0,1);im_=im_*(1-k[...,None])+GOLD*1.4*k[...,None]
        col[Y:Y+h,X:X+w]=im_;PM[Y:Y+h,X:X+w]=1;V=[];Q=[];T=[]
        for i in range(K+1):
            for j in range(mr+1): V.append([XZ[i%K,j,0],YY[i%K,j],XZ[i%K,j,1]]);Q.append([X+1+i/K*(w-2),Y+1+j/mr*(h-2)])
        for i in range(K):
            for j in range(mr): a=i*(mr+1)+j;b=a+mr+1;T+=[(a,a+1,b+1),(a,b+1,b)]
        V=np.array(V);T=np.array(T);nn=vnorm(V,T)
        if nn[:,1].sum()<0: T=T[:,::-1];nn=vnorm(V,T)
        e=nn[:mr+1]+nn[-mr-1:];e/=np.linalg.norm(e,axis=1,keepdims=True);nn[:mr+1]=nn[-mr-1:]=e;W=WC[kc2.query(V,k=6)[1]].mean(1);up_=np.clip((V[:,1]-ys-.01)/.05,0,1)[:,None];Z=np.zeros_like(W);Z[:,1]=1;W=W*(1-up_)+Z*up_;M.add(V,nn,np.array(Q),T,W,1);M1.add(V,nn,np.array(Q),T,W,1)
        # 胸前的十字架：金的，掛在鍊子上
        X,Y=lay['gld'];col[Y:Y+40,X:X+40]=np.array([.86,.56,.18]);PM[Y:Y+40,X:X+40]=1;yc_=ys-.235;hh=allc.ray_cast(vec((0,yc_,.9)),vec((0,0,-1)),1.4);zc0=(hh[0][2] if hh[0] is not None else .15)+.022;V=[];T=[]
        def bx(cx,cy,hx_,hy__,d_=.006):
            o=len(V);V.extend([[cx+a*hx_,cy+b*hy__,zc0+c_*d_] for a in(-1,1) for b in(-1,1) for c_ in(-1,1)]);T.extend([(o+a,o+b,o+c_) for a,b,c_ in((0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(1,5,7),(1,7,3),(0,2,6),(0,6,4))])
        bx(0,yc_,.0075,.046);bx(0,yc_+.014,.029,.0075,.0052)
        for s in (1,-1):
            p0=np.array([0,yc_+.046,zc0]);p1=np.array([s*.052,ys-.120,0.])
            hh=allc.ray_cast(vec((p1[0],p1[1],.9)),vec((0,0,-1)),1.4);p1[2]=(hh[0][2] if hh[0] is not None else .06)+.014;L_=[]
            for i in range(25):
                t=i/24;q_=p0*(1-t)+p1*t;hh=allc.ray_cast(vec((q_[0],q_[1],.9)),vec((0,0,-1)),1.4);q_[2]=max(q_[2],(hh[0][2] if hh[0] is not None else -9)+.015);L_.append(q_)
            for i in range(24):
                a,b=L_[i],L_[i+1];o=len(V);d_=np.array([b[1]-a[1],-(b[0]-a[0]),0]);d_=d_/np.linalg.norm(d_)*.0028;V.extend([a-d_,a+d_,b+d_,b-d_]);T.extend([(o,o+1,o+2),(o,o+2,o+3)])
        V=np.array(V);T=np.array(T);V2=V[T].reshape(-1,3);T2=np.arange(len(V2)).reshape(-1,3);nn=vnorm(V2,T2);fl=nn[:,2]<-.5;W=WC[kc2.query(V2,k=6)[1]].mean(1);M.add(V2,nn,np.tile([X+20,Y+20],(len(V2),1)).astype(float),T2,W,8);M1.add(V2,nn,np.tile([X+20,Y+20],(len(V2),1)).astype(float),T2,W,8)
    if n=='bishop':
        KEEP_={id(Q_):set(range(KEEP0[id(Q_)],len(Q_.V))) for Q_ in (M,M1)}
        for Q_ in (M,M1):
            for i,(v,t,p) in enumerate(zip(Q_.V,Q_.T,Q_.P)):
                if len(p) and p[0] in (0,6) and v[:,1].max()>hy_:
                    o=sum(len(q) for q in Q_.V[:i]);yy_=v[t-o][:,:,1];k=(yy_.max(1)>hy_+.002) if p[0]==6 else (yy_.min(1)>hy_+.030);Q_.T[i]=t[~k]
            # 披肩底下看不到的衣服和皮膚也拿掉，動起來才不會頂出來
            for i,(v,t,p) in enumerate(zip(Q_.V,Q_.T,Q_.P)):
                if i in KEEP_[id(Q_)] or not len(p) or p[0] not in (0,1,2): continue
                o=sum(len(q) for q in Q_.V[:i]);q=v-c5;R_=np.linalg.norm(q,axis=1)+1e-9;f=np.arccos(np.clip(q[:,1]/R_,-1,1));a=np.arctan2(q[:,2],q[:,0])%(2*np.pi);ca,sa=np.cos(a),np.sin(a);f0=np.arctan2(1/np.hypot(ca/rn[0],sa/rn[1]),.115);f1=1.72+.10*abs(ca)+np.where(sa>0,.12,.05)*abs(sa)**2;tt=np.clip((f-f0)/(f1-f0),0,1);ii=np.round(a/(2*np.pi)*K_).astype(int)%K_;jj=np.round(2+tt*(mr-2)).astype(int);in_=(f>f0+.03)&(f<f1-.05)&(R_<RD[ii,jj]+.060);k=in_[t-o].all(1);Q_.T[i]=t[~k]
    V,Nn,Uu,T,Cc,W,Pd=M.cat();print(n,'verts',len(V),'tris',len(T),round(time.time()-t0,1),'s')
    # ---- 法線貼圖
    LN=np.zeros((N,N,3),np.float32);LT=LN.copy();LB=LN.copy();m2=np.zeros((N,N),np.uint8);ok_=np.isin(Pd[T[:,0]],(0,1,2,3));e1=V[T[:,1]]-V[T[:,0]];e2=V[T[:,2]]-V[T[:,0]];d1=(Uu[T[:,1]]-Uu[T[:,0]])*np.array([1,-1]);d2=(Uu[T[:,2]]-Uu[T[:,0]])*np.array([1,-1]);de=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1];de=np.where(abs(de)<1e-9,1e-9,de);tt=(e1*d2[:,1:2]-e2*d1[:,1:2])/de[:,None];bb_=(e2*d1[:,0:1]-e1*d2[:,0:1])/de[:,None];VT=np.zeros_like(V);VB=np.zeros_like(V)
    for i in range(3): np.add.at(VT,T[:,i],np.nan_to_num(tt/(np.linalg.norm(tt,axis=1,keepdims=True)+1e-12)));np.add.at(VB,T[:,i],np.nan_to_num(bb_/(np.linalg.norm(bb_,axis=1,keepdims=True)+1e-12)))
    ras(LN,m2,T[ok_],Uu,Nn);ras(LT,np.zeros((N,N),np.uint8),T[ok_],Uu,VT);ras(LB,np.zeros((N,N),np.uint8),T[ok_],Uu,VB);nz=lambda a:a/(np.linalg.norm(a,axis=2,keepdims=True)+1e-9);LN=nz(LN);LT=nz(LT-LN*(LT*LN).sum(2,keepdims=True));LB=nz(LB-LN*(LB*LN).sum(2,keepdims=True)-LT*(LB*LT).sum(2,keepdims=True));H=nz(Hi);ok=(HM>0)&(m2>0);TS=nz(np.stack([(H*LT).sum(2),(H*LB).sum(2),np.maximum((H*LN).sum(2),.15)],2));NM[ok]=TS[ok]
    lum=cv2.GaussianBlur((srgb(np.clip(col,0,1))@np.array([.3,.59,.11])).astype(np.float32),(0,0),.7);gx=cv2.Sobel(lum,cv2.CV_32F,1,0)*.55;gy=cv2.Sobel(lum,cv2.CV_32F,0,1)*.55;k=np.select([PM==2,PM==1,PM==5],[1.,.5,2.2],0)[...,None];NM=nz(NM+np.stack([-gx,gy,0*gx],2)*k)
    # 透明處的底色向外擴，縮圖時不會滲白
    a8=(alp>.05).astype(np.uint8);hp=np.isin(PM,(4,5));inp=cv2.inpaint((np.clip(srgb(np.clip(col,0,1)),0,1)*255).astype(np.uint8),((a8==0)&hp).astype(np.uint8),3,cv2.INPAINT_TELEA);col=np.nan_to_num(col);NM=np.nan_to_num(NM);rgb=(np.clip(srgb(np.clip(col,0,1)),0,1)*255).astype(np.uint8);rgb[(a8==0)&hp]=inp[(a8==0)&hp];Image.fromarray(np.dstack([rgb,(alp*255).astype(np.uint8)])).save(f'{nm}_c.png');Image.fromarray(((NM*.5+.5)*255).clip(0,255).astype(np.uint8)).save(f'{nm}_n.png')
    up=np.array([0,.012,0]);sv=lambda Q,s:(lambda V,Nn,Uu,T,Cc,W,Pd:np.savez(f'{nm}_m{s}.npz',V=V+up,N=Nn,U=Uu/N,T=T,C=np.repeat(Cc[:,None],3,1),W=W,P=Pd))(*Q.cat());sv(M,'');sv(M1,'1');print('lod1 tris',len(M1.cat()[3]))
    jp={'body':[0,hip+.03,0],'neck':J['neck01____head'],'head':J['head____head'],'tail':[0,hip,-.1],'FLu':J['upperarm01.L____head'],'FLl':J['lowerarm01.L____head'],'FRu':J['upperarm01.R____head'],'FRl':J['lowerarm01.R____head'],'BLu':J['upperleg01.L____head'],'BLl':J['lowerleg01.L____head'],'BRu':J['upperleg01.R____head'],'BRl':J['lowerleg01.R____head']};json.dump({k:[round(float(x)+(.012 if i==1 else 0),4) for i,x in enumerate(v)] for k,v in jp.items()},open(f'{nm}_b.json','w'))
if __name__=='__main__':
    for n in sys.argv[1:]: build(n,quick=os.environ.get('Q')=='1')
