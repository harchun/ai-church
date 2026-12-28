import numpy as np,ctypes,json,base64,cv2,sys,os,math
from load import load,D
import meshoptimizer as mo
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
L=ctypes.CDLL('./tl.so');fp=lambda a:a.ctypes.data_as(ctypes.c_void_p)
AT=cv2.imread('leaf.png',cv2.IMREAD_UNCHANGED)[...,[2,1,0,3]].copy()
A0='/home/claude/church/a/'
def bark(src,s=512):
    im=cv2.cvtColor(cv2.imread(src),cv2.COLOR_BGR2RGB);im=cv2.resize(im,(s,s),interpolation=cv2.INTER_AREA);return np.dstack([im,np.full((s,s),255,np.uint8)]).copy()
def compact(m,idx=None):
    i=m['i'] if idx is None else idx;u,inv=np.unique(i,return_inverse=True);return dict(m,p=m['p'][u],n=m['n'][u],u=m['u'][u],i=inv.astype(np.uint32).ravel())
def simp(m,tris,sloppy=False):
    if len(m['i'])//3<=tris: return compact(m)
    dst=np.zeros_like(m['i']);f=mo.simplify_sloppy if sloppy else mo.simplify
    k=f(dst,np.ascontiguousarray(m['i']),np.ascontiguousarray(m['p']),target_index_count=tris*3,target_error=1.0);return compact(m,dst[:k].copy())
def comps(m):
    n=len(m['p']);t=m['i'].reshape(-1,3);r=np.r_[t[:,0],t[:,1]];c=np.r_[t[:,1],t[:,2]];return connected_components(coo_matrix((np.ones(len(r),np.int8),(r,c)),(n,n)),directed=False)[1]
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-6)
# 每一格圖實際有葉子的範圍
CB=[]
for c in range(16):
    k=AT[c//4*512:c//4*512+512,c%4*512:c%4*512+512,3]>60;y=np.flatnonzero(k.any(1));x=np.flatnonzero(k.any(0));CB.append([max(0,x[0]-3)/512,min(512,x[-1]+4)/512,max(0,y[0]-3)/512,min(512,y[-1]+4)/512])
cov=[float((AT[c//4*512:c//4*512+512,c%4*512:c%4*512+512,3]>110).mean()) for c in range(16)];print('coverage',np.round(cov,2))
class Tree:
    def __init__(s,name): s.name=name;s.wood=[];s.c=None;s.leafmesh=None
    def cards(s,base,dirv,nor,size,cell,droop=.10): s.c=dict(b=base.astype(np.float32),d=nz(dirv).astype(np.float32),n=nor.astype(np.float32),s=size.astype(np.float32),t=cell.astype(np.uint8));q=s.c;q['n']=nz(q['n']-(q['n']*q['d']).sum(1,keepdims=True)*q['d']);s.droop=droop
    def expand(s):
        """每片卡 6 個點、4 個三角形；頁面裡用同樣的算法展開"""
        q=s.c;N=len(q['b']);cb=np.array(CB,np.float32)[q['t']];r=np.cross(q['d'],q['n']);P=np.zeros((N,6,3),np.float32);U=np.zeros((N,6,2),np.float32)
        for j,v in enumerate((1.,.5,0.)):
            vv=cb[:,2]+(cb[:,3]-cb[:,2])*v;h=(1-vv);
            for i,e in enumerate((0,1)):
                uu=cb[:,e];P[:,j*2+i]=q['b']+q['d']*(h*q['s'])[:,None]+r*((uu-.5)*q['s'])[:,None]-np.array([0,1,0],np.float32)*(s.droop*h*h*q['s'])[:,None];U[:,j*2+i]=np.stack([(q['t']%4+uu)/4,(q['t']//4+vv)/4],1)
        I=(np.arange(N)[:,None]*6+np.array([0,1,3,0,3,2,2,3,5,2,5,4])).astype(np.uint32);return P.reshape(-1,3),U.reshape(-1,2),I.ravel()
    def light(s,cs,k=.5):
        P=[];W=[]
        if s.c is not None:
            q=s.c;ar=q['s']**2*np.array(cov,np.float32)[q['t']]
            for f in (.25,.5,.8): P.append(q['b']+q['d']*(q['s']*f)[:,None]);W.append(ar/3)
        if s.leafmesh is not None:
            p,u,i=s.leafmesh;t=i.reshape(-1,3);ce=p[t].mean(1);a=np.linalg.norm(np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]),axis=1)*.5*.55;P.append(ce);W.append(a)
        P=np.concatenate(P).astype(np.float32);W=(np.concatenate(W)*k/cs**3).astype(np.float32);lo=P.min(0)-cs*3;n=np.ceil((P.max(0)+cs*3-lo)/cs).astype(int);L.vox_init(int(n[0]),int(n[1]),int(n[2]),*[ctypes.c_float(float(x)) for x in lo],ctypes.c_float(cs));L.vox_add(len(P),fp(P),fp(W));s.R=float((P.max(0)-P.min(0)).max());print(s.name,'grid',n,'maxdens',W.max())
    def vis(s,p):
        p=np.ascontiguousarray(p.astype(np.float32));o=np.zeros((len(p),5),np.float32);L.vox_vis(len(p),fp(p),ctypes.c_float(s.R*1.1),fp(o));return o
def scanned(name,m,cells,ncard,size,tr=4200,br=6500,seed=1,cs=.16,bmat='branch',lm='leaves',jit=.25,cellp=None,droop=.1):
    rng=np.random.default_rng(seed);ms=load(m);lv=[x for x in ms if lm in x['mat']][0];b=[x for x in ms if bmat in x['mat']][0];tk=[x for x in ms if x is not lv and x is not b][0]
    base=tk['p'][tk['p'][:,1]<.15].mean(0) if len(tk['p'][tk['p'][:,1]<.15]) else np.zeros(3);sh=np.array([base[0],0,base[2]],np.float32)
    for x in (lv,b,tk): x['p']=x['p']-sh
    T=Tree(name);T.wood.append((simp(tk,tr,tr>6000),tk["tex"]));B=comps(b);ext=np.zeros(B.max()+1)
    for a in range(3):
        o=np.full(B.max()+1,1e9);h=-o;np.minimum.at(o,B,b['p'][:,a]);np.maximum.at(h,B,b['p'][:,a]);ext=np.maximum(ext,h-o)
    big=ext>np.quantile(ext,.80);x=compact(b,b['i'][np.repeat(big[B[b['i'][::3]]],3)]);T.wood.append((simp(x,br,True),b['tex']))
    t=lv['i'].reshape(-1,3);C=lv['p'][t[rng.choice(len(t),min(len(t),400000),replace=False)]].mean(1)
    # 以格子平均取樣，外層與內層都有葉
    g=np.floor(C/cs).astype(int);u,inv,n=np.unique(g,axis=0,return_inverse=True,return_counts=True);inv=inv.ravel();w=(1/np.maximum(n[inv],n.mean()*.35))**.55;pk=rng.choice(len(C),ncard,replace=False,p=w/w.sum());c=C[pk]
    # 往外的方向：遠離附近葉團的中心
    from scipy.spatial import cKDTree
    K=cKDTree(C[::4]);mid=C.mean(0);out=np.zeros_like(c)
    for rad in (cs*3.2,cs*7):
        ii=K.query_ball_point(c,rad)
        for i,q in enumerate(ii):
            if len(q): out[i]+=nz(c[i]-C[::4][q].mean(0))*(min(1,np.linalg.norm(c[i]-C[::4][q].mean(0))/(rad*.3)))
    d=nz(out+nz(c-mid)*.55+np.array([0,.25,0])+rng.normal(0,.38,c.shape));up=np.array([0,1,0])+rng.normal(0,.55,c.shape)+nz(c-mid)*.35;s=size*rng.uniform(1-jit,1+jit,ncard);T.cards(c-d*(s*.42)[:,None],d,up,s,np.array(cells)[rng.choice(len(cells),ncard,p=cellp)],droop);return T
def tube(P,R,seg,vs,u0=1.):
    """沿曲線的圓管；回傳帶 uv 的網格"""
    P=np.array(P,np.float32);n=len(P);T=nz(np.gradient(P,axis=0));up=np.array([1,0,0],np.float32);p=[];no=[];u=[];l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    for i in range(n):
        a=nz(np.cross(T[i],up));b=np.cross(T[i],a)
        for j in range(seg+1):
            t=j/seg*2*np.pi;q=a*np.cos(t)+b*np.sin(t);p.append(P[i]+q*R[i]);no.append(q);u.append([j/seg*u0,l[i]/vs])
    I=[]
    for i in range(n-1):
        for j in range(seg): a=i*(seg+1)+j;b=a+seg+1;I+=[a,b,a+1,b,b+1,a+1]
    return dict(p=np.array(p,np.float32),n=np.array(no,np.float32),u=np.array(u,np.float32),i=np.array(I,np.uint32))
def palm():
    rng=np.random.default_rng(4);T=Tree('palm');H=8.6;n=54;ys=np.linspace(-.2,H,n);cv=lambda y:np.stack([.55*(y/H)**2,y,.18*np.sin(y*.4)],-1);R=.215-.05*np.clip(ys/H,0,1)+.10*np.exp(-np.clip(ys,0,9)*2.2)+np.where(np.arange(n)%2,.016,0)+.05*np.exp(-((ys-H)/.5)**2)
    T.wood.append((tube(cv(ys),R,16,1.15,2.),D+'p_textures-wood-3/palm_tree_bark/1k/palm_tree_bark_diff_1k.jpg'));top=cv(np.array([H]))[0];p=[];u=[];I=[];F=58
    for f in range(F):
        t=f/F;az=f*2.39996+rng.uniform(-.1,.1);el=1.42-2.05*t**1.05+rng.uniform(-.08,.08);Ln=3.5*(.86+.28*math.sin(math.pi*min(1,t+.15)))*rng.uniform(.93,1.06);dr=1.15+.5*t;S=12;x=np.array(top,float)+np.array([math.cos(az)*.1,rng.uniform(-.25,.18)-.3*t,math.sin(az)*.1]);roll=rng.uniform(-.35,.35);w=.60*rng.uniform(.92,1.08);b=len(p)
        for k in range(S+1):
            s=k/S;e=el-dr*s**1.35;d=np.array([math.cos(az)*math.cos(e),math.sin(e),math.sin(az)*math.cos(e)]);side=np.array([-math.sin(az),0,math.cos(az)]);nn=np.cross(side,d);nn=nn if nn[1]>0 or abs(e)>1.5 else -nn;ro=roll*s;sd=side*math.cos(ro)+nn*math.sin(ro);nu=np.cross(sd,d);nu=nu if (nu@nn)>0 else -nu;V=.42-.75*s
            for q in (-1,0,1): p.append(x+sd*q*w*1.0+nu*(abs(q)*w*V*.55));u.append([.5+.5*(.02+.95*s),(3.5+q*.47)/4])
            x=x+d*Ln/S
        for k in range(S):
            for q in range(2): a=b+k*3+q;I+=[a,a+3,a+1,a+3,a+4,a+1]
    T.leafmesh=(np.array(p,np.float32),np.array(u,np.float32),np.array(I,np.uint32))
    # 垂下的棗串
    ds=[]
    for f in range(7):
        az=f*.9+.3;b=top+np.array([math.cos(az)*.22,-.35,math.sin(az)*.22]);P=[b+np.array([math.cos(az)*.55*s,.25*s-1.15*s*s,math.sin(az)*.55*s]) for s in np.linspace(0,1,7)];ds.append(tube(P,[.018]*7,5,1.))
    T.wood.append((dict(p=np.concatenate([m['p'] for m in ds]),n=np.concatenate([m['n'] for m in ds]),u=np.concatenate([m['u'] for m in ds]),i=np.concatenate([m['i']+sum(len(z['p']) for z in ds[:k]) for k,m in enumerate(ds)])),D+'p_textures-wood-3/palm_tree_bark/1k/palm_tree_bark_diff_1k.jpg'));return T
def cypress():
    rng=np.random.default_rng(6);T=Tree('cyp');H=11.;T.wood.append((tube([[0,y,0] for y in np.linspace(-.2,H*.93,16)],np.linspace(.19,.02,16),9,1.),D+'p_models-nature-5/tree_small_02/1k/textures/tree_small_02_diff_1k.jpg'));N=3000;t=(np.arange(N)+.5)/N;y=.35+(H-.55)*(1-(1-t)**.62);r=1.12*np.sin(np.pi*np.clip((y/H)**.62,0,1))**.75*(1-.25*(y/H))+.05;a=np.arange(N)*2.39996;lay=rng.random(N);rr=r*(1-.55*lay**1.6)*(1+.10*np.sin(a*3+y*1.7)+.08*np.sin(a*5-y*2.3));o=np.stack([np.cos(a),0*a,np.sin(a)],1);c=o*rr[:,None];c[:,1]=y;d=nz(o*(.38+.25*rng.random(N))[:,None]+np.array([0,1.,0])+rng.normal(0,.13,(N,3)));s=(.98-.42*(y/H))*rng.uniform(.78,1.15,N);T.cards(c-d*(s*.30)[:,None]-o*.10,d,o+rng.normal(0,.35,(N,3)),s,np.array([10,11])[rng.integers(0,2,N)],.0);return T
def bush(name,src,cells,ncard,size,seed):
    rng=np.random.default_rng(seed);ms=[x for x in load('models-nature-5/searsia_lucida') if f'_{src}_' in x['name']];lv=[x for x in ms if 'leaves' in x['mat']][0];wd=[x for x in ms if x['mat']=='searsia_lucida'][0];T=Tree(name);T.wood.append((simp(wd,1400,True),D+'p_models-nature-5/tree_small_02/1k/textures/tree_small_02_diff_1k.jpg'));t=lv['i'].reshape(-1,3);C=lv['p'][t].mean(1);pk=rng.choice(len(C),ncard,replace=False);c=C[pk];mid=np.array([C[:,0].mean(),C[:,1].mean()*.55,C[:,2].mean()]);o=nz(c-mid);d=nz(o+np.array([0,.55,0])+rng.normal(0,.35,c.shape));s=size*rng.uniform(.75,1.2,ncard);T.cards(c-d*(s*.35)[:,None],d,o+np.array([0,.6,0])+rng.normal(0,.5,c.shape),s,np.array(cells)[rng.integers(0,len(cells),ncard)],.08);return T
OUT={};b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def quant(p): lo=p.min(0);e=np.maximum(p.max(0)-lo,1e-6);return lo,e,np.round((p-lo)/e*65535).astype(np.uint16)
def finish(T,cs,scale,NAZ=12,els=(0,20,45),fw=256,fh=256,S=4,pad=.03):
    T.light(cs);o={};q=T.c;W=[]
    texs=[AT];TS=[2048];P=[];U=[];Bv=[];K=[];I=[];off=0
    for m,tx in T.wood:
        v=T.vis(m['p']+nz(m['n'])*cs*.8);m['k']=np.clip(v[:,4]*1.15,0.04,1);bi=len(texs);texs.append(bark(tx));TS.append(512);P.append(m['p']);U.append(m['u']);Bv.append(nz(m['n'])*(.75*m['k'][:,None]));I.append(m['i']+off);K.append(np.full(len(m['i'])//3,bi,np.uint8));off+=len(m['p'])
    if q is not None:
        p,u,i=T.expand();mid=q['b']+q['d']*(q['s']*.5)[:,None];v=T.vis(mid);q['a']=np.clip(v[:,:3],-1,1);cv=np.repeat(q['a'],6,0);P.append(p);U.append(u);Bv.append(cv);I.append(i+off);K.append(np.full(len(i)//3,16,np.uint8));off+=len(p)
    if T.leafmesh is not None:
        p,u,i=T.leafmesh;v=T.vis(p+np.array([0,.05,0]));T.lma=np.clip(v[:,:3],-1,1);P.append(p);U.append(u);Bv.append(T.lma);I.append(i+off);K.append(np.full(len(i)//3,16,np.uint8))
    P=np.concatenate(P).astype(np.float32);U=np.ascontiguousarray(np.concatenate(U).astype(np.float32));Bv=np.ascontiguousarray(np.concatenate(Bv).astype(np.float32));I=np.concatenate(I).astype(np.uint32);K=np.concatenate(K)
    y0,y1=P[:,1].min(),P[:,1].max();y0=max(y0,-.12);cy=(y0+y1)/2;rad=np.quantile(np.hypot(P[:,0],P[:,2]),.9995);hw=rad*(1+pad);hh=max((y1-y0)/2,max((y1-y0)/2*math.cos(math.radians(e))+rad*math.sin(math.radians(e)) for e in els))*(1+pad)
    A=np.zeros((fh*len(els),fw*NAZ,4),np.uint8);N=np.zeros((fh*len(els),fw*NAZ,3),np.float32);tp=(ctypes.c_void_p*len(texs))(*[t.ctypes.data for t in texs]);ts=(ctypes.c_int*len(texs))(*TS);el=(ctypes.c_float*len(els))(*els)
    L.bake(len(K),fp(I),fp(P),fp(U),fp(Bv),fp(K),len(texs),tp,ts,NAZ,len(els),el,ctypes.c_float(cy),ctypes.c_float(hw),ctypes.c_float(hh),fw,fh,S,fp(A),fp(N))
    # 顏色外推
    k=A[...,3].astype(np.float32)/255;c=A[...,:3].astype(np.float32);w=k.copy();o1=c.copy();f=k>.35;pc=c*k[...,None];pn=N*k[...,None];n1=N.copy()
    for j in range(7):
        s=1.2*2**j;b=cv2.GaussianBlur(pc,(0,0),s);bn=cv2.GaussianBlur(pn,(0,0),s);bw=cv2.GaussianBlur(k,(0,0),s);nd=(~f)&(bw>.004);o1[nd]=(b/np.maximum(bw,1e-4)[...,None])[nd];n1[nd]=(bn/np.maximum(bw,1e-4)[...,None])[nd];f|=nd
    o1[~f]=c[k>.5].mean(0);n1[~f]=0
    A[...,:3]=o1.clip(0,255).round();cv2.imwrite(A0+f'i_{T.name}.webp',A[...,[2,1,0,3]],[cv2.IMWRITE_WEBP_QUALITY,84]);
    B=cv2.resize(np.clip(n1*.5+.5,0,1),(fw*NAZ//2,fh*len(els)//2),interpolation=cv2.INTER_AREA);cv2.imwrite(A0+f'i_{T.name}_n.webp',(B[...,::-1]*255).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
    d=dict(cy=round(float(cy),4),hw=round(float(hw),4),hh=round(float(hh),4),naz=NAZ,els=list(els),h=round(float(y1),3),r=round(float(rad),3),droop=T.droop if q is not None else 0,w=[])
    for m,tx in T.wood:
        lo,e,pq=quant(m['p']);ul,ue,uq=quant(m['u']);big=len(m['p'])>65535;d['w'].append(dict(lo=lo.round(5).tolist(),e=e.round(5).tolist(),ul=ul.round(5).tolist(),ue=ue.round(5).tolist(),w=4 if big else 2,p=b64(pq),n=b64(np.round(nz(m['n'])*127).astype(np.int8)),u=b64(uq),k=b64((m['k']*255).round().astype(np.uint8)),i=b64(m['i'].astype(np.uint32 if big else np.uint16)),t=os.path.basename(tx)))
    if q is not None:
        lo,e,pq=quant(q['b']);d['c']=dict(lo=lo.round(5).tolist(),e=e.round(5).tolist(),n=len(pq),b=b64(pq),d=b64(np.round(q['d']*127).astype(np.int8)),z=b64(np.round(q['n']*127).astype(np.int8)),a=b64(np.round(q['a']*127).astype(np.int8)),sm=round(float(q['s'].max()),4),s=b64(np.round(q['s']/q['s'].max()*255).astype(np.uint8)),t=b64(q['t']))
    if T.leafmesh is not None:
        p,u,i=T.leafmesh;lo,e,pq=quant(p);ul,ue,uq=quant(u);d['l']=dict(lo=lo.round(5).tolist(),e=e.round(5).tolist(),ul=ul.round(5).tolist(),ue=ue.round(5).tolist(),w=2,p=b64(pq),u=b64(uq),n=b64(np.round(T.lma*127).astype(np.int8)),i=b64(i.astype(np.uint16)))
    OUT[T.name]=d;print(T.name,'tris',len(K),'h',d['h'],'r',d['r'],'a1',np.linalg.norm(Bv,axis=1).mean().round(3),os.path.getsize(A0+f'i_{T.name}.webp')//1024,os.path.getsize(A0+f'i_{T.name}_n.webp')//1024,'KB',flush=True)
if __name__=='__main__':
    finish(scanned('oak','models-nature-2/island_tree_01',[0,1,2,3],3600,.42,seed=1),.14,1)
    finish(scanned('oak2','models-nature-2/island_tree_02',[0,1,2,3],2600,.38,seed=2,cs=.13),.12,1)
    finish(scanned('elm','models-nature-5/tree_small_02',[4,5],3200,.36,seed=3,cs=.12),.12,1)
    finish(scanned('alm','models-nature-5/tree_small_02',[6,7,6,7,4],3400,.36,seed=4,cs=.12,cellp=[.24,.24,.24,.24,.04]),.12,1)
    finish(scanned('jac','models-nature-3/jacaranda_tree',[8,9],5200,1.45,tr=9000,br=14000,seed=5,cs=.6,droop=.22),.5,1)
    finish(palm(),.22,1,fw=192)
    finish(cypress(),.22,1,fw=96)
    finish(bush('busha','b',[12,4],420,.44,7),.10,1,fw=160,fh=160)
    finish(bush('bushb','c',[13,6,7],420,.40,8),.10,1,fw=160,fh=160)
    OUT['cb']=[[round(float(v),4) for v in c] for c in CB];s=json.dumps(OUT,separators=(',',':'));open(A0+'trees.json','w').write(s);print('trees.json',len(s)//1024,'KB')
    cv2.imwrite(A0+'leaf.webp',AT[...,[2,1,0,3]],[cv2.IMWRITE_WEBP_QUALITY,86]);n=cv2.imread('leafn.png');cv2.imwrite(A0+'leaf_n.webp',cv2.resize(n,(1024,1024),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,86]);print(os.path.getsize(A0+'leaf.webp')//1024,os.path.getsize(A0+'leaf_n.webp')//1024)
