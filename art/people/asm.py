# 組裝：可見的皮膚、眼睛、衣服、束帶、鬚髮 → 一張貼圖、一個低面數模型、十二根骨頭的權重
import numpy as np,json,base64,sys,cv2,os
from body import *
import meshoptimizer as mo,bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from PIL import Image
SKN='/home/claude/mh/npm/x_makehuman-data/package/public/data/skins/';SKF={'pilgrim':'middleage_caucasian_male/textures/middleage_lightskinned_male_diffuse.png','pilgrim2':'old_caucasian_male/textures/old_lightskinned_male_diffuse.png','pilgrim3':'young_caucasian_female/textures/young_lightskinned_female_diffuse.png','pilgrim4':'middleage_african_male/textures/middleage_darkskinned_male_diffuse.png'}
N=1024;rng=np.random.default_rng(3)
tri=lambda F:np.array([t for f in F for t in ((f[0],f[1],f[2]),(f[0],f[2],f[3])) ] if len(F[0])==4 else F)
def vnorm(V,T):
    fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);n=np.zeros_like(V);[np.add.at(n,T[:,i],fn) for i in range(3)];return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def weld(V,T,t=1e-5):
    q=np.round(V/t).astype(np.int64);_,i,inv=np.unique(q,axis=0,return_index=True,return_inverse=True);return V[i],inv.ravel()[T]
def simplify(V,U,T,n,err=.01,lock=None):
    """每個 (位置,uv) 一個頂點；回傳新的 V,U,T 與原索引"""
    I=np.ascontiguousarray(T.ravel().astype(np.uint32));d=np.zeros_like(I);X=np.ascontiguousarray(V.astype(np.float32));at=np.ascontiguousarray(np.c_[U*1.0,vnorm(V,T)*.35].astype(np.float32));c=mo.simplify_with_attributes(d,I,X,at,np.array([1.,1.,1.,1.,1.],np.float32),None,target_index_count=n*3,target_error=err) if 0 else mo.simplify(d,I,X,target_index_count=n*3,target_error=err);I=d[:c];u,k=np.unique(I,return_inverse=True);return u,k.reshape(-1,3)
class Mesh:
    def __init__(s): s.V=[];s.N=[];s.U=[];s.T=[];s.C=[];s.W=[];s.n=0
    def add(s,V,N_,U,T,C,W): s.V.append(V);s.N.append(N_);s.U.append(U);s.T.append(T+s.n);s.C.append(np.broadcast_to(C,(len(V),3)) if np.ndim(C)<2 else C);s.W.append(W);s.n+=len(V)
BN=['body','neck','head','tail','FLu','FLl','FRu','FRl','BLu','BLl','BRu','BRl'];PA=[-1,0,1,0,0,4,0,6,0,8,0,10]
def bmap(k):
    s='L' if k.endswith('.L') else 'R';b=k.split('.')[0]
    if b.startswith('neck'): return 1
    if b in('head','jaw') or b.startswith(('eye','oculi','special','oris','levator','risorius','temporalis','orbicularis','tongue')): return 2
    if b.startswith(('upperarm','shoulder')): return 4 if s=='L' else 6
    if b.startswith(('lowerarm','wrist','metacarpal','finger')): return 5 if s=='L' else 7
    if b.startswith('upperleg'): return 8 if s=='L' else 10
    if b.startswith(('lowerleg','foot','toe')): return 9 if s=='L' else 11
    return 0
def bw():
    W=wmat();O=np.zeros((len(W),12),np.float32)
    for j,k in enumerate(ORD): O[:,bmap(k)]+=W[:,j]
    return O
def raster(img,uv,T,A,mask=None):
    """把每個三角形的頂點屬性 A 畫進 uv（像素座標）"""
    H,W=img.shape[:2]
    for t in T:
        p=uv[t];x0,y0=np.floor(p.min(0)-1).astype(int);x1,y1=np.ceil(p.max(0)+1).astype(int);x0,y0=max(0,x0),max(0,y0);x1,y1=min(W-1,x1),min(H-1,y1)
        if x1<x0 or y1<y0: continue
        yy,xx=np.mgrid[y0:y1+1,x0:x1+1];d=(p[1,1]-p[2,1])*(p[0,0]-p[2,0])+(p[2,0]-p[1,0])*(p[0,1]-p[2,1])
        if abs(d)<1e-9: continue
        a=((p[1,1]-p[2,1])*(xx+.5-p[2,0])+(p[2,0]-p[1,0])*(yy+.5-p[2,1]))/d;b=((p[2,1]-p[0,1])*(xx+.5-p[2,0])+(p[0,0]-p[2,0])*(yy+.5-p[2,1]))/d;c=1-a-b;m=(a>=-.35)&(b>=-.35)&(c>=-.35)
        if mask is not None:
            In=(a>=-.001)&(b>=-.001)&(c>=-.001);S=mask[y0:y1+1,x0:x1+1];m=m&(In|(S<2))
        if not m.any(): continue
        v=a[...,None]*A[t[0]]+b[...,None]*A[t[1]]+c[...,None]*A[t[2]];img[y0:y1+1,x0:x1+1][m]=v[m]
        if mask is not None: S[In]=2;S[m&~In]=np.maximum(S[m&~In],1)
def noise(h,w,s,o=3,seed=0):
    r=np.random.default_rng(seed);a=np.zeros((h,w),np.float32);A=1;t=0
    for k in range(o): g=r.random((max(2,int(h/s)+3),max(2,int(w/s)+3))).astype(np.float32);a+=A*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC);t+=A;A*=.55;s=max(1.5,s/2.1)
    return a/t
lin=lambda c:np.where(np.asarray(c)<.04045,np.asarray(c)/12.92,((np.asarray(c)+.055)/1.055)**2.4);hexc=lambda h:lin(np.array([int(h[i:i+2],16)/255 for i in (1,3,5)]))
srgb=lambda c:np.where(c<.0031308,c*12.92,1.055*np.clip(c,1e-7,None)**(1/2.4)-.055)
LOOK={'pilgrim':dict(tunic='#d9cfb8',cloth2='#36465f',edge='#b89a64',hem='#3c4a62',belt='#6a4a2c',hair='#2a1a10',beard=(.030,800,.55),skin=(.92,.86,.80),stripe=0),
'pilgrim2':dict(tunic='#c9bda2',cloth2='#d8d0be',coat='#6e4a32',edge='#4a3424',hem='#8a6a48',belt='#4a3222',hair='#cfcac0',beard=(.110,1500,1.),skin=(.84,.75,.66),stripe=1),
'pilgrim3':dict(tunic='#a9b7b0',cloth2='#47665c',edge='#cbbd98',hem='#74493c',belt='#6b4334',hair='#22150e',beard=None,skin=(.90,.82,.74),stripe=0),
'pilgrim4':dict(tunic='#a8855c',edge='#6b4a2c',hem='#6b4a2c',belt='#3f2c1e',hair='#15100c',beard=(.019,650,.6),skin=(1.12,1.12,1.10),stripe=0,band='#8a3226')}
def build(n,quick=False):
    L=LOOK[n];d=np.load(f'{n}.npz');B=d['B'];C=d['C'].copy();F=d['F'];U=d['U'];nt=int(d['nt']);ntf=int(d['ntf']);J=joints(B);WB=bw();BF=[f for f,g in zip(F0,G0) if g=='body'];BU=[u for u,g in zip(FU0,G0) if g=='body'];M=Mesh()
    parts=[];fc=F[:ntf];front=U[:ntf][:,:,0].mean(1)<1.
    parts+=[('tf',C,fc[front],U[:ntf][front]),('tb',C,fc[~front],U[:ntf][~front]-np.array([2,0]))]
    if len(F)>ntf:
        k=F[ntf:];u=U[ntf:]-np.array([10,0]);fr=u[:,:,0].mean(1)<1.;parts+=[('cf',C,k[fr],u[fr]),('cb',C,k[~fr],u[~fr]-np.array([2,0]))]
    if 'M' in d: parts.append(('m',d['M'],d['MF'],d['MU']))
    # 領口與袖口的鋸齒：沿邊界平滑
    from collections import defaultdict
    def smooth(V,F,it=14):
        E=defaultdict(int);[E.__setitem__(tuple(sorted((f[i],f[(i+1)%len(f)]))),E[tuple(sorted((f[i],f[(i+1)%len(f)])))]+1) for f in F for i in range(len(f))];nb=defaultdict(list)
        for (a,b),c in E.items():
            if c==1: nb[a].append(b);nb[b].append(a)
        k=[i for i in nb if len(nb[i])==2];Q=np.array([nb[i] for i in k]);k=np.array(k)
        for _ in range(it): V[k]=V[k]*.5+.25*(V[Q[:,0]]+V[Q[:,1]])
        return V
    C=smooth(C,F);parts=[(a,C if a!='m' else smooth(d['M'].copy(),d['MF'],3),f,u) for a,_,f,u in parts]
    # 排版
    lay={};PPM=min(1012/sum(np.ptp(u[:,:,0])+.03 for a,v,f,u in parts),235) if len(parts)<4 else 0
    if not PPM:
        a=[p for p in parts if p[0][0]!='m' and p[0][0]!='x'];PPM=min(1012/sum(np.ptp(u[:,:,0])+.03 for _,_,_,u in a),235)
    x=6;y=6;h0=0
    for a,v,f,u in parts:
        w=np.ptp(u[:,:,0])*PPM;h=np.ptp(u[:,:,1])*PPM
        if x+w>1020: x=6;y+=h0+8;h0=0
        lay[a]=(x,y,u[:,:,0].min(),u[:,:,1].max());x+=w+6;h0=max(h0,h)
    y1=int(y+h0+8);print(n,'PPM',round(PPM),'cloth rows to',y1)
    col=np.zeros((N,N,3),np.float32)+.2;alp=np.ones((N,N),np.float32);NM=np.zeros((N,N,3),np.float32);NM[...,2]=1;PM=np.zeros((N,N),np.uint8);Hi=np.zeros((N,N,3),np.float32);HM=np.zeros((N,N),np.uint8)
    # 全部遮蔽體（算環境遮蔽）
    allV=[B];allT=[tri(BF)];off=len(B)
    for a,v,f,u in parts: allV.append(v);allT.append(tri(f)+off);off+=len(v)
    AV=np.concatenate(allV);AT=np.concatenate(allT);bvh=BVHTree.FromPolygons([tuple(map(float,p)) for p in AV],[tuple(map(int,t)) for t in AT])
    dirs=np.array([[np.sqrt(1-((i+.5)/40)**1)*np.cos(i*2.39996),np.sqrt(1-((i+.5)/40)**1)*np.sin(i*2.39996),np.sqrt((i+.5)/40)] for i in range(40)])
    def ao(P,Nn,far=.45):
        O=np.ones(len(P))
        for i,(p,q) in enumerate(zip(P,Nn)):
            t=np.cross(q,[0,1,0] if abs(q[1])<.9 else [1,0,0]);t/=np.linalg.norm(t);b=np.cross(q,t);h=0;o=Vector(p+q*.006)
            for D in dirs[::2] if quick else dirs:
                r=bvh.ray_cast(o,Vector(t*D[0]+b*D[1]+q*D[2]),far)
                if r[0] is not None: h+=1-(r[3]/far)*.8
            O[i]=1-h/len(dirs[::2] if quick else dirs)
        return O
    # ---- 布
    from scipy.spatial import cKDTree
    kd=cKDTree(B[:13380])
    def cw(V,T,kind):
        dd,ii=kd.query(V,k=8);w=1/(dd+.01)**2;w/=w.sum(1,keepdims=True);W=np.einsum('vk,vkb->vb',w,WB[ii]);hip=J['upperleg01.L____head'][1]
        lo=np.clip((hip+.02-V[:,1])/.22,0,1);lo=lo*lo*(3-2*lo);s=np.clip(V[:,0]/.20+.5,0,1);s=s*s*(3-2*s);kn=J['lowerleg01.L____head'][1];kl=np.clip((kn+.10-V[:,1])/.30,0,1)*.75
        arm=W[:,4:8].sum(1)
        LW=np.zeros_like(W);LW[:,0]=1-lo*.82;LW[:,8]=lo*.82*s*(1-kl);LW[:,9]=lo*.82*s*kl;LW[:,10]=lo*.82*(1-s)*(1-kl);LW[:,11]=lo*.82*(1-s)*kl
        if kind=='m':
            sh=J['upperarm01.L____head'][1];up=np.clip((V[:,1]-sh-.02)/.10,0,1)[:,None];Z=np.zeros_like(W);Z[:,2]=1;K=W.copy();K[:,8:]=0;K[:,0]+=1-K.sum(1);K[:,4:8]*=.6;K[:,0]+=1-K.sum(1);W=K*(1-up)+Z*up;LW2=LW.copy();LW2[:,8:]*=.45;LW2[:,0]=1-LW2[:,1:].sum(1);bk=np.clip((hip+.10-V[:,1])/.2,0,1)[:,None];W=W*(1-bk)+LW2*bk
        else:
            free=(np.clip((V[:,1]-hip+.05)/.12,0,1))[:,None];ins=(arm>.55)[:,None]*1.;g=np.maximum(free,0);W[:,8:]*=0;W[:,0]+=1-W.sum(1);W=W*g+LW*(1-g)
        A=[[] for _ in V];[(A[a].append(b),A[b].append(a)) for t in T for a,b in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0]))]
        m=max(map(len,A));Q=np.array([(a+[i]*m)[:m] for i,a in enumerate(A)])
        for _ in range(10): W=W*.4+.6*W[Q].mean(1)
        return W/W.sum(1,keepdims=True)
    tg={'tf':2300,'tb':2000,'cf':1500,'cb':1300,'m':3000}
    if n=='pilgrim2': tg.update(tf=1500,tb=700,m=1900)
    cv=lambda a,u:np.stack([lay[a][0]+(u[...,0]-lay[a][2])*PPM,lay[a][1]+(lay[a][3]-u[...,1])*PPM],-1)
    CN=vnorm(C,tri(F));vel=vnorm(parts[-1][1],tri(parts[-1][2])) if parts[-1][0]=='m' else None
    WC=cw(C,tri(F[:ntf]),'t') if len(F)==ntf else cw(C,tri(F),'t');WMt=cw(parts[-1][1],tri(parts[-1][2]),'m') if vel is not None else None
    for a,v,f,u in parts:
        g=np.unique(f);re=-np.ones(len(v),int);re[g]=np.arange(len(g));T=tri(re[f]);X=v[g];Nn=(CN if a!='m' else vel)[g];uv=np.zeros((len(g),2));uv[re[f].ravel()]=u.reshape(-1,2);px=cv(a,uv);raster(Hi,px,T,Nn,HM)
        A=ao(X,Nn)
        # 顏色：底色、染色不勻、滾邊、條紋、舊化、遮蔽
        cc=np.zeros((N,N,4),np.float32);m1=np.zeros((N,N),np.uint8);raster(cc,px,T,np.c_[uv,A,X[:,1]],m1);mm=m1>0
        base=hexc(L['cloth2'] if a=='m' else L.get('coat') if a[0]=='c' else L['tunic']);z=np.broadcast_to(base,(N,N,3)).copy();uu,vv,oc,hy=[cc[...,i] for i in range(4)]
        if a[0]=='c' or L['stripe'] and a=='m':
            p=(uu/.115)%1;st=(p<.30)|((p>.42)&(p<.47));z=np.where(st[...,None],z*(np.array([.42,.36,.32]) if a[0]=='c' else np.array([.55,.45,.40])),z)
        ed=hexc(L['edge']);
        if a=='m':
            w_,l_=float(d['mw']),float(d['ml']);e=np.minimum(np.minimum(w_/2-abs(uu),-vv),l_+vv);z=np.where(((e>.035)&(e<.052)|(e>.062)&(e<.070))[...,None],ed,z)
        else:
            hb=uv[:,1].min();e=vv-hb;z=np.where(((e>.05)&(e<.085)|(e>.10)&(e<.112))[...,None],hexc(L['hem']),z)
            if a[0]=='t':
                xx=abs(uu);W_=uv[:,0].max();q=(W_-xx);z=np.where(((q>.03)&(q<.055)&(vv>-.4))[...,None],hexc(L['hem']),z)
        nz=noise(N,N,60,4,1)[...,None];n2=noise(N,N,5,2,2)[...,None];we=(np.sin(np.arange(N)*2.1)[None,:,None]*np.sin(np.arange(N)*2.1)[:,None,None]);z=z*(.72+.56*nz)*(.90+.20*n2)*(1+.05*we);dirt=np.clip((.30-hy)/.30,0,1)[...,None];z=z*(1-.40*dirt)+hexc('#8a7350')*.40*dirt*.8
        z*=(.30+.70*np.clip(oc,0,1)**1.15)[...,None];col[mm]=z[mm];PM[mm]=1
        # 低面數
        u2,T2=simplify(X,uv,T,tg[a]);X2,U2=X[u2],px[u2];W2=(WC if a!='m' else WMt)[g][u2];M.add(X2,Nn[u2],U2,T2,np.array([1.,1,1]),W2)
    # ---- 皮膚：被衣服蓋住的不要
    allc=BVHTree.FromPolygons([tuple(map(float,p)) for p in np.concatenate(allV[1:])],[tuple(map(int,t)) for t in np.concatenate([t-len(B) for t in allT[1:]])]);BT=tri(BF);NB=vnorm(B,BT);vis=np.zeros(len(B),bool);used=np.unique(BT)
    for i in used:
        p,q=B[i],NB[i];hit=0
        for D in (q,q+np.array([0,.5,0]),q+np.array([0,-.6,0]),q+np.array([.5,0,0]),q+np.array([-.5,0,0]),q+np.array([0,0,.5])):
            D=D/np.linalg.norm(D);hit+=allc.ray_cast(Vector(p+q*.001),Vector(D),.35)[0] is not None
        vis[i]=hit<6
    vis|=B[:,1]>J['head____head'][1]-.03
    keep=[k for k,f in enumerate(BF) if vis[f].any()];fs=[BF[k] for k in keep];us=[BU[k] for k in keep]
    S=np.asarray(Image.open(SKN+SKF[n]).convert('RGB').resize((1024,1024),Image.LANCZOS),np.float32)/255;S=lin(S)*np.array(L['skin'])
    reg={'h':((325,88,512,442),1.50),'f':((10,408,395,512),1.0),'l':((0,6,392,446),.60)}
    xh=6;rects={};yy=y1
    for k in ('h','f','l'):
        (a0,b0,a1,b1),s=reg[k];w,h=int((a1-a0)*s),int((b1-b0)*s)
        if k=='h': rects[k]=(6,yy)
        elif k=='f': rects[k]=(6+int(187*1.5)+10,yy)
        else: rects[k]=(6+int(187*1.5)+10,yy+int(104)+8)
        X0,Y0=rects[k]
        if Y0+h>N: print('!! overflow',k,Y0+h)
        im=cv2.resize(S[b0*2:b1*2,a0*2:a1*2],(w,h),interpolation=cv2.INTER_AREA if s<2 else cv2.INTER_CUBIC);h2=min(h,N-Y0);col[Y0:Y0+h2,X0:X0+w]=im[:h2];PM[Y0:Y0+h2,X0:X0+w]=2
    def su(u):
        p=np.c_[u[:,0]*512,(1-u[:,1])*512];o=np.zeros_like(p);c=p.mean(0)
        for k in ('h','f','l'):
            (a0,b0,a1,b1),s=reg[k]
            if k=='h' and c[0]>325 and 88<c[1]<442 or k=='f' and c[1]>=404 and c[0]<395 or k=='l': X0,Y0=rects[k];return np.c_[X0+(p[:,0]-a0)*s,Y0+(p[:,1]-b0)*s]
    key={};SV=[];SU=[];SI=[];ST=[]
    for f,u in zip(fs,us):
        q=su(UV0[u]);r=[]
        for i,p in zip(f,q):
            k=(i,round(p[0]*4),round(p[1]*4))
            if k not in key: key[k]=len(SI);SI.append(i);SU.append(p)
            r.append(key[k])
        ST+=[(r[0],r[1],r[2]),(r[0],r[2],r[3])]
    SI=np.array(SI);SU=np.array(SU);ST=np.array(ST);print('skin tris',len(ST));yt=J['neck03____head'][1];XS=B[SI];hd=XS[ST].mean(1)[:,1]>yt
    # 皮膚的遮蔽與鬍渣、眉毛畫進貼圖
    As=ao(XS,NB[SI],.25);t=np.zeros((N,N,4),np.float32);mk=np.zeros((N,N),np.uint8);raster(t,SU,ST,np.c_[XS,As],mk);ok=mk>0;raster(Hi,SU,ST,NB[SI],HM);x_,y_,z_,o_=[t[...,i] for i in range(4)]
    ey=J['eye.L____head'];ez=ey[2];hair=hexc(L['hair']);sk=ok&(y_>yt)
    pore=(noise(N,N,2.2,2,5)-.5);col[sk]*=(1+pore[sk]*.16)[...,None]
    def brow():
        ax=abs(x_);u=(ax-.012)/.046;yc=ey[1]+.0205+.0075*np.sin(np.clip(u,0,1)*2.4)-.004*np.clip(u,0,1);w=.0062*(1-.50*np.clip(u,0,1));g=np.clip(1-abs(y_-yc)/w,0,1)*(u>0)*(u<1)*(z_>ez-.02);st=.45+.75*noise(N,N,1.6,1,8);return np.clip(g*2.6*st,0,1)*.93
    k=(brow()*ok)[...,None]*(1. if n!='pilgrim3' else .8);bc=hair*(1. if n!='pilgrim2' else .8);col=col*(1-k)+bc*k
    # 眼線與眼窩
    r=np.hypot((abs(x_)-ey[0])/.0175,(y_-ey[1])/.0095);lid=np.clip(1-abs(r-1.0)/.30,0,1)*(z_>ez)*ok;col*=(1-.55*lid*(y_>ey[1]-.002))[...,None]*1.;col*=(1-.18*np.clip(1-abs(r-1.6)/.7,0,1)*(z_>ez-.01)*ok)[...,None]
    beard=np.zeros((N,N),np.float32)
    lip=J['jaw____head'] if 'jaw____head' in J else ey;ym=ey[1]-.0665
    def bmask(x,y,z):
        ax=abs(x);jaw=np.clip((ey[1]-.040-(ax*.16)-y)/.018,0,1);ch=np.clip((z-(ez-.095))/.03,0,1);under=np.clip((y-(ey[1]-.150))/.02,0,1);mo_=np.hypot(ax/.027,(y-ym)/.0085)<1;cheek=np.clip(1-((z-(ez-.055))/.055-(ey[1]-y-.045)/.045)*1.2,0,1);return jaw*ch*under*(~mo_)*np.clip(cheek+(y<ym-.012)*1.+((ax<.034)&(y<ym+.022))*1.,0,1)
    if L['beard']: beard=bmask(x_,y_,z_)*ok*(y_>yt-.02);k=(beard*.62*(.55+.7*noise(N,N,1.6,1,9)))[...,None];k=np.clip(k,0,.86);col=col*(1-k)+hair*1.1*k
    col[ok]*=(.35+.65*np.clip(o_[ok],0,1))[...,None]
    WS=WB[SI]
    for msk,tn in ((hd,4600),(~hd,2600 if n!='pilgrim4' else 3600)):
        T1=ST[msk];g=np.unique(T1);re=-np.ones(len(SI),int);re[g]=np.arange(len(g));u2,T2=simplify(XS[g],SU[g],re[T1],tn,.004);M.add(XS[g][u2],NB[SI][g][u2],SU[g][u2],T2,np.array([1.,1,1]),WS[g][u2])
    # ---- 眼睛
    ex,ey0=1024-104,y1+4;q=np.mgrid[0:96,0:96].astype(np.float32);r=np.hypot(q[1]-47.5,q[0]-47.5)/47.5;a=np.arctan2(q[0]-47.5,q[1]-47.5);e=np.ones((96,96,3),np.float32)*np.array([.50,.45,.40])*(1-.55*np.clip(r-.4,0,1)[...,None]);ir=(r<.40)[...,None];fib=.7+.5*((np.sin(a*37)+np.sin(a*61+1))*.25+.5);ic=np.array([.060,.024,.009])*fib[...,None]*(1.35-1.15*np.clip((r-.28)/.12,0,1)[...,None]);e=np.where(ir,ic,e);e=np.where((r<.15)[...,None],.004,e);e=cv2.GaussianBlur(e.astype(np.float32),(0,0),.8);e[30:36,36:42]=1.;col[ey0:ey0+96,ex:ex+96]=e;PM[ey0:ey0+96,ex:ex+96]=3
    for s in (1,-1):
        c=J['eye.L____head' if s>0 else 'eye.R____head']+np.array([0,0,-.0002]);R=.0152;P=[];Q=[];T=[];nu,nv=14,9
        for i in range(nv+1):
            th=i/nv*1.25
            for j in range(nu): ph=j/nu*2*np.pi;v=np.array([np.sin(th)*np.cos(ph),np.sin(th)*np.sin(ph),np.cos(th)]);P.append(v);Q.append([ex+48+v[0]*47,ey0+48-v[1]*47])
        for i in range(nv):
            for j in range(nu): a_=i*nu+j;b_=i*nu+(j+1)%nu;T+=[(a_,a_+nu,b_+nu),(a_,b_+nu,b_)]
        P=np.array(P);W=np.zeros((len(P),12));W[:,2]=1;yaw=np.array([[1,0,.03*s],[0,1,-.02],[-.03*s,.02,1]]);M.add(c+P@yaw.T*R,P,np.array(Q),np.array(T),np.array([1.,1,1]),W)
    # ---- 束帶
    idx=d['belt'];R=C[idx];z0=float(d['wa'][2]);th=np.arctan2(R[:,2]-z0,R[:,0]);cl=BVHTree.FromPolygons([tuple(map(float,p)) for p in C[:nt]],[tuple(map(int,t)) for t in tri(F[:ntf])]);yb=R[:,1].mean();K=64;V=[];Q=[];T=[];bx,by=1024-200,y1+110;bcol=hexc(L['belt']);sw=np.ones((64,192,3),np.float32)*bcol*(.7+.6*noise(64,192,9,3,4)[...,None]);sw[6:10]*=.55;sw[-10:-6]*=.55;col[by:by+64,bx:bx+192]=sw;PM[by:by+64,bx:bx+192]=1
    prof=[(-.026,.004),(-.022,.012),(0,.015),(.022,.012),(.026,.004)]
    rad=[]
    for i in range(K):
        a=i/K*2*np.pi;D=np.array([np.cos(a),0,np.sin(a)]);rr=[]
        for dy in (-.018,0,.018):
            h=cl.ray_cast(Vector(np.array([0,yb+dy,z0])+D*.45),Vector(-D),.45)
            if h[0] is not None: rr.append(np.hypot(h[0][0],h[0][2]-z0))
        rad.append(np.median(rr) if rr else np.nan)
    rad=np.array(rad);rad=np.where(np.isnan(rad),np.nanmedian(rad),rad)
    for _ in range(3): rad=np.maximum(rad,.25*(np.roll(rad,1)+np.roll(rad,-1))+.5*rad)
    for i in range(K+1):
        a=i/K*2*np.pi;D=np.array([np.cos(a),0,np.sin(a)])
        for j,(dy,o) in enumerate(prof): V.append(np.array([0,yb+dy+.004*np.sin(a*3),z0])+D*(rad[i%K]+o-.002));Q.append([bx+2+i/K*188,by+4+j/4*56])
    for i in range(K):
        for j in range(4): a=i*5+j;b=a+5;T+=[(a,a+1,b+1),(a,b+1,b)]
    # 垂下的帶尾與結
    al=BVHTree.FromPolygons([tuple(map(float,p)) for p in np.concatenate([C]+([parts[-1][1]] if vel is not None else []))],[tuple(map(int,t)) for t in np.concatenate([tri(F)]+([tri(parts[-1][2])+len(C)] if vel is not None else []))])
    for s,(xx,ln) in enumerate(((.045,.40),(.085,.33))):
        o=len(V);n1=12
        for i in range(n1+1):
            t=i/n1;yy_=yb-.01-ln*t;xc=xx+.012*np.sin(t*3+s)+.02*t*s
            for j,dx in enumerate((-.017,0,.017)):
                h=cl.ray_cast(Vector((xc+dx,yy_,.8)),Vector((0,0,-1)),1.);zz=h[0][2] if h[0] is not None else z0+.14;V.append(np.array([xc+dx,yy_,zz+.007+(.004 if j==1 else 0)]));Q.append([bx+2+t*188,by+6+j*26])
        for i in range(n1):
            for j in range(2): a=o+i*3+j;b=a+3;T+=[(a,b,b+1),(a,b+1,a+1)]
    V=np.array(V);T=np.array(T);nn=vnorm(V,T);
    if (nn[:(K+1)*5]*(V[:(K+1)*5]-np.array([0,yb,z0]))).sum()<0: T[:K*8]=T[:K*8][:,::-1];nn=vnorm(V,T)
    dd,ii=cKDTree(C[:nt]).query(V,k=4);W=WC[:nt][ii].mean(1);M.add(V,nn,np.array(Q),T,np.array([1.,1,1]),W)
    # ---- 鬚髮：一片片帶髮絲的小片
    hx,hy=1024-262,y1+180
    if hy+256>N: hx,hy=6+int(187*1.5)+10+int(282*.92)+10,y1+118
    if hy+256>N or hx+256>N: print('!! hair overflow',hx,hy)
    ha=np.zeros((256,256),np.float32);hc=np.zeros((256,256),np.float32)
    for k in range(4):
        for i in range(46):
            x0=k*64+6+rng.random()*52;cx=k*64+32;ln=150+rng.random()*100;pts=[];am=rng.normal(0,3);ph=rng.random()*6
            for t in np.linspace(0,1,14): pts.append([x0+(cx-x0)*.35*t**2+am*np.sin(t*4+ph)*t,2+t*ln])
            sh=.45+rng.random()*.6;im=np.zeros((256,256),np.uint8);cv2.polylines(im,[np.round(np.array(pts)*8).astype(np.int32)],False,255,1 if rng.random()<.6 else 2,cv2.LINE_AA,3);m=im/255.;ha=np.maximum(ha,m);hc=hc*(1-m)+sh*m
    hc=np.where(ha>.02,hc,.6);col[hy:hy+256,hx:hx+256]=hc[...,None];alp[hy:hy+256,hx:hx+256]=np.clip(ha*1.6,0,1);PM[hy:hy+256,hx:hx+256]=4
    HV=[];HN=[];HU=[];HT=[];HC=[]
    def card(p,dr,nn,ln,wd,grav,seg=3,tile=None,c=1.,lift=.0):
        tile=rng.integers(4) if tile is None else tile;s=np.cross(dr,nn);s/=np.linalg.norm(s)+1e-9;o=len(HV);q=p.copy();v=dr/np.linalg.norm(dr)
        for i in range(seg+1):
            t=i/seg;w=wd*(1-.45*t)
            for e in (-.5,.5): HV.append(q+s*w*e);HN.append(nn*.75+v*.0+np.array([0,.25,0]));HU.append([hx+tile*64+3+(e+.5)*58,hy+3+t*250]);HC.append(c*(.62+.5*t))
            v=v+np.array([0,-grav/seg,0]);v/=np.linalg.norm(v);q=q+v*ln/seg
        for i in range(seg): a=o+i*2;HT.extend([(a,a+2,a+3),(a,a+3,a+1)])
    FV=XS[ST].mean(1);FN=np.cross(XS[ST][:,1]-XS[ST][:,0],XS[ST][:,2]-XS[ST][:,0]);FA=np.linalg.norm(FN,axis=1);FN=FN/(FA[:,None]+1e-12)
    if L['beard']:
        ln,cnt,den=L['beard'];bm=bmask(FV[:,0],FV[:,1],FV[:,2])*(FV[:,1]>yt-.02);p=bm*FA;p/=p.sum()
        for i in rng.choice(len(FV),cnt,p=p):
            t=ST[i];w=rng.dirichlet([1,1,1]);P=(XS[t]*w[:,None]).sum(0);nn=FN[i];must=(P[1]>ym+.002)&(abs(P[0])<.036);chin=np.clip(1-abs(P[0])/.05,0,1)*(P[1]<ym);l=ln*(.55+.75*chin)*(.8+.4*rng.random())*(.55 if must else 1.);l=max(l,.013)
            dr=nn*(.34 if ln>.05 else .26)+np.array([np.sign(P[0])*(.70 if must else .08),-.85 if not must else -.45,.04])+rng.normal(0,.09,3);card(P-nn*.001,dr,nn,l,min(.020,.010+l*.13),.65 if ln>.05 else .45,3 if ln>.05 else 2,c=.8+.8*rng.random())
    # 髮際：頭巾底下露出的頭髮
    if n in('pilgrim','pilgrim3','pilgrim4'):
        top=XS[:,1].max();sel=(FV[:,1]>ey[1]+.052-abs(FV[:,0])*.35)&(FV[:,2]>ez-.13)&(FN[:,1]>-.2) if n!='pilgrim4' else (FV[:,1]>ey[1]+.045-np.clip(.05-(FV[:,2]-ez+.09),0,.10))&(FN[:,1]>-.75);p=sel*FA
        if p.sum()>0:
            p/=p.sum();cnt=420 if n!='pilgrim4' else 900
            for i in rng.choice(len(FV),cnt,p=p):
                P=FV[i]+rng.normal(0,.003,3);nn=FN[i];s=np.sign(P[0]) or 1
                if n=='pilgrim4':
                    by_=ey[1]+.062+(P[2]-(ez-.062))*.108
                    if by_-.036<P[1]<by_+.030: continue
                    tv=rng.normal(0,1,3);tv-=nn*(tv@nn);tv/=np.linalg.norm(tv);dr=nn*.42+tv;l=.020+rng.random()*.014;card(P-nn*.001,dr,nn,l,.017,.25,2,c=.8+1.*rng.random())
                else:
                    dr=np.array([s*.85,-.25,-.55])+nn*.16+rng.normal(0,.06,3);l=.07+rng.random()*.05;card(P+nn*.002,dr,nn,l,.017,.55,4,c=.7+.6*rng.random())
    if HV:
        HV=np.array(HV);HN=np.array(HN);HN/=np.linalg.norm(HN,axis=1,keepdims=True);W=np.zeros((len(HV),12));W[:,2]=1;W[HV[:,1]<J['head____head'][1]-.06]=[0]*1+[.35,.65]+[0]*9;hcol=np.clip(hair/.55,0,1.)[None]*np.array(HC)[:,None];M.add(HV,HN,np.array(HU),np.array(HT),np.clip(hcol,0,1.),W);print('hair tris',len(HT))
    # ---- 頭箍、頭帶
    if n in('pilgrim2','pilgrim4'):
        bb=al if n=='pilgrim2' else BVHTree.FromPolygons([tuple(map(float,p)) for p in B],[tuple(map(int,t)) for t in BT]);hc0=np.array([0,ey[1]+.062,ez-.062]);V=[];Q=[];T=[];K=48;rows=(((-.010,.006),(-.004,.013),(.004,.013),(.010,.006)) if n=='pilgrim2' else ((-.028,.004),(-.022,.011),(-.006,.013),(.004,.010),(.018,.014),(.026,.005)));m=len(rows)
        for i in range(K+1):
            a=i/K*2*np.pi;D=np.array([np.cos(a),0,np.sin(a)]);yy_=hc0[1]+D[2]*.018*(-1 if n=='pilgrim2' else 1)*.6
            for j,(dy,o) in enumerate(rows):
                h=bb.ray_cast(Vector((hc0[0]+D[0]*.3,yy_+dy*.6,hc0[2]+D[2]*.3)),Vector(-D),.3);r=np.hypot(h[0][0]-hc0[0],h[0][2]-hc0[2]) if h[0] is not None else .09;V.append([hc0[0]+D[0]*(r+o),yy_+dy+(0 if n=='pilgrim2' else .004*np.sin(a*5+j)),hc0[2]+D[2]*(r+o)]);Q.append([bx+2+i/K*188,by+4+j/(m-1)*56])
        V=np.array(V)
        for j in range(m): r_=V[j::m];r_[:]=.25*np.roll(r_,1,0)+.5*r_+.25*np.roll(r_,-1,0) if 0 else r_
        for i in range(K):
            for j in range(m-1): a=i*m+j;b=a+m;T+=[(a,a+1,b+1),(a,b+1,b)]
        T=np.array(T);nn=vnorm(V,T)
        if (nn*(V-hc0)).sum()<0: T=T[:,::-1];nn=vnorm(V,T)
        cc=hexc(L['band'] if n=='pilgrim4' else '#1c1512')/np.maximum(bcol,1e-3);cc=np.clip(cc/max(1,cc.max()),0,1) if n=='pilgrim2' else cc
        if n=='pilgrim4':
            sx,sy=bx,by+70;col[sy:sy+64,sx:sx+192]=np.ones((64,192,3))*hexc(L['band'])*(.65+.7*noise(64,192,7,3,14)[...,None]);PM[sy:sy+64,sx:sx+192]=1;Q=np.array(Q)+np.array([0,70]);cc=np.array([1.,1,1])
        W=np.zeros((len(V),12));W[:,2]=1;M.add(V,nn,np.array(Q),T,cc,W)
    V=np.concatenate(M.V);Nn=np.concatenate(M.N);Uu=np.concatenate(M.U);T=np.concatenate(M.T);Cc=np.concatenate(M.C);W=np.concatenate(M.W);print(n,'verts',len(V),'tris',len(T))
    # ---- 法線貼圖：高面數法線換到低面數的切線空間
    LN=np.zeros((N,N,3),np.float32);LT=np.zeros((N,N,3),np.float32);LB=np.zeros((N,N,3),np.float32);m2=np.zeros((N,N),np.uint8);raster(LN,Uu,T,Nn,m2);ft=[];
    e1=V[T[:,1]]-V[T[:,0]];e2=V[T[:,2]]-V[T[:,0]];d1=Uu[T[:,1]]-Uu[T[:,0]];d2=Uu[T[:,2]]-Uu[T[:,0]];d1=d1*np.array([1,-1]);d2=d2*np.array([1,-1]);de=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1];de=np.where(abs(de)<1e-9,1e-9,de);tt=(e1*d2[:,1:2]-e2*d1[:,1:2])/de[:,None];bb=(e2*d1[:,0:1]-e1*d2[:,0:1])/de[:,None]
    VT=np.zeros_like(V);VB=np.zeros_like(V);[(np.add.at(VT,T[:,i],np.nan_to_num(tt/(np.linalg.norm(tt,axis=1,keepdims=True)+1e-12))),np.add.at(VB,T[:,i],np.nan_to_num(bb/(np.linalg.norm(bb,axis=1,keepdims=True)+1e-12)))) for i in range(3)];raster(LT,Uu,T,VT,np.zeros((N,N),np.uint8));raster(LB,Uu,T,VB,np.zeros((N,N),np.uint8))
    nz=lambda a:a/(np.linalg.norm(a,axis=2,keepdims=True)+1e-9);LN=nz(LN);LT=nz(LT-LN*(LT*LN).sum(2,keepdims=True));LB=nz(LB-LN*(LB*LN).sum(2,keepdims=True)-LT*(LB*LT).sum(2,keepdims=True));H=nz(Hi);ok=(HM>0)&(m2>0);TS=np.stack([(H*LT).sum(2),(H*LB).sum(2),np.maximum((H*LN).sum(2),.15)],2);TS=nz(TS);NM[ok]=TS[ok]
    lum=cv2.GaussianBlur((srgb(np.clip(col,0,1))@np.array([.3,.59,.11])).astype(np.float32),(0,0),.7);skm=(PM==2)|(PM==1);gx=cv2.Sobel(lum,cv2.CV_32F,1,0)*.55;gy=cv2.Sobel(lum,cv2.CV_32F,0,1)*.55;k=np.where(PM==2,1.,np.where(PM==1,.8,0))[...,None];NM=nz(NM+np.stack([-gx,gy,0*gx],2)*k)
    col=np.nan_to_num(col);NM=np.nan_to_num(NM);rgb=(np.clip(srgb(np.clip(col,0,1)),0,1)*255).astype(np.uint8);im=Image.fromarray(np.dstack([rgb,(alp*255).astype(np.uint8)]));im.save(f'{n}_c.png');Image.fromarray(((NM*.5+.5)*255).clip(0,255).astype(np.uint8)).save(f'{n}_n.png')
    np.savez(f'{n}_m.npz',V=V,N=Nn,U=Uu/N,T=T,C=Cc,W=W);jp={'body':[0,J['upperleg01.L____head'][1]+.03,0],'neck':J['neck01____head'],'head':J['head____head'],'tail':[0,J['upperleg01.L____head'][1],-.1],'FLu':J['upperarm01.L____head'],'FLl':J['lowerarm01.L____head'],'FRu':J['upperarm01.R____head'],'FRl':J['lowerarm01.R____head'],'BLu':J['upperleg01.L____head'],'BLl':J['lowerleg01.L____head'],'BRu':J['upperleg01.R____head'],'BRl':J['lowerleg01.R____head']};json.dump({k:[round(float(x),4) for x in v] for k,v in jp.items()},open(f'{n}_b.json','w'))
if __name__=='__main__':
    for n in sys.argv[1:]: build(n,quick=os.environ.get('Q')=='1')
