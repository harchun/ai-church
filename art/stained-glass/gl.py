# 手繪彩繪玻璃：分片（鉛條）＋ 玻璃色 ＋ 褐彩描線與暈染
import numpy as np,cv2,ctypes as ct,pickle,sys,os
sys.path[:0]=['/home/claude/relief','/home/claude/zoo']
from rel import aomap,nfield,rx,ry,rz
LBG=ct.CDLL('/home/claude/glass/gr.so');fp=ct.POINTER(ct.c_float);ip=ct.POINTER(ct.c_int32)
HR=float(os.environ.get('HR',3));W0=int(os.environ.get('W0',768));H0=int(W0*HR);QS=1.5;Q=QS*(W0/768)**.75;W,H=int(W0*QS),int(H0*QS)
hx=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)],np.float32)/255
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
bl=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
nrm=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
XX,YY=np.meshgrid(np.arange(W,dtype=np.float32)+.5,np.arange(H,dtype=np.float32)+.5)   # 像素
UU=XX/W;VV=(H-YY)/W          # 以窗寬為單位：x 0..1，y 由下往上 0..3
def raster(P,N,I,C,w,h,UV=None,AT=None,ac=0):
    Z=np.full((h,w),-1e9,np.float32);ID=np.zeros((h,w),np.int32);NO=np.zeros((h,w,3),np.float32);UO=np.zeros((h,w,2),np.float32) if UV is not None else None
    P=np.ascontiguousarray(P,np.float32);N=np.ascontiguousarray(N,np.float32);I=np.ascontiguousarray(I,np.int32);C=np.ascontiguousarray(C,np.int32);f=lambda a:a.ctypes.data_as(fp) if a is not None else None
    if UV is not None: UV=np.ascontiguousarray(UV,np.float32)
    if AT is not None: AT=np.ascontiguousarray(AT,np.uint8)
    LBG.gr(f(P),f(N),f(UV),AT.ctypes.data_as(ct.POINTER(ct.c_uint8)) if AT is not None else None,AT.shape[1] if AT is not None else 0,AT.shape[0] if AT is not None else 0,ct.c_int(ac),I.ctypes.data_as(ip),C.ctypes.data_as(ip),len(I),w,h,f(Z),ID.ctypes.data_as(ip),f(NO),f(UO));return (Z,ID,NO) if UV is None else (Z,ID,NO,UO)
def clean(lab,M,amin):
    """把太小的碎片併進鄰近的大片。lab 從 1 起"""
    out=np.zeros_like(lab);n=0;big=np.zeros(lab.shape,bool)
    for k in np.unique(lab[M]):
        c,L,st,_=cv2.connectedComponentsWithStats(((lab==k)&M).astype(np.uint8),connectivity=4)
        for i in range(1,c):
            if st[i,4]>=amin: n+=1;m=L==i;out[m]=n;big|=m
    if n==0: return np.where(M,1,0).astype(np.int32),1
    if (M&~big).any():
        _,lb=cv2.distanceTransformWithLabels((~big).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);v=np.zeros(lb.max()+1,np.int32);v[lb[big]]=out[big];out=np.where(M,v[lb],0)
    return out.astype(np.int32),n
def smooth_lab(lab,M,s):
    """邊界弄平順：各片模糊後取最大"""
    best=np.full(lab.shape,-1,np.float32);o=np.zeros_like(lab)
    for k in np.unique(lab[M]):
        m=(lab==k);ys,xs=np.where(m);p=int(4*s)+2;y0,y1,x0,x1=max(ys.min()-p,0),ys.max()+p,max(xs.min()-p,0),xs.max()+p;b=bl(m[y0:y1,x0:x1],s);t=best[y0:y1,x0:x1];g=b>t;t[g]=b[g];o[y0:y1,x0:x1][g]=k
    return np.where(M,o,0)
class Glass:
    def __init__(s,seed=0):
        s.pid=np.zeros((H,W),np.int32);s.obj=np.zeros((H,W),np.int32);s.col=np.zeros((H,W,3),np.float32)+.5;s.T=np.ones((H,W),np.float32);s.ink=np.zeros((H,W),np.float32);s.var=np.ones((H,W),np.float32);s.n=1;s.no=1;s.rs=np.random.RandomState(seed);s.seed=seed;s.xl=np.zeros((H,W),np.float32);s.edge=np.zeros((H,W),bool);s.lw=np.ones((H,W),np.float32)
    def lay(s,M,lab,col,T=None,ink=None,obj=None,var=1.,bb=None,lw=1.):
        """M 遮罩、lab 片號（1 起）、col 顏色；bb=(y0,x0) 局部座標"""
        h,w=M.shape;y0,x0=bb or (0,0);sl=(slice(y0,y0+h),slice(x0,x0+w));lab=np.asarray(lab)
        s.pid[sl][M]=(lab+s.n)[M] if lab.ndim else s.n+1
        s.n+=int(lab.max() if lab.ndim else 1)+1;s.obj[sl][M]=obj if obj is not None else s.no;s.no+=1
        c=np.asarray(col,np.float32);s.col[sl][M]=c[M] if c.ndim==3 else c;s.T[sl][M]=T[M] if T is not None else 1.;s.ink[sl][M]=ink[M] if ink is not None else 0.;s.var[sl][M]=var;s.edge[sl][M]=False;s.lw[sl][M]=lw
        if lw<1: q=cv2.dilate(M.astype(np.uint8),np.ones((7,7),np.uint8))>0;s.lw[sl][q]=np.minimum(s.lw[sl][q],lw)
    def finish(s,lead=(2.7,4.3),bars=True):
        p=s.pid;o=s.obj;E=np.zeros((H,W),bool);O=np.zeros((H,W),bool)
        for a in(0,1):
            d=np.roll(p,-1,a)!=p;e=np.roll(o,-1,a)!=o
            if a==0:d[-1]=0;e[-1]=0
            else:d[:,-1]=0;e[:,-1]=0
            E|=d;O|=e
        O&=E;dE=cv2.distanceTransform((~E).astype(np.uint8),cv2.DIST_L2,5);dO=cv2.distanceTransform((~O).astype(np.uint8),cv2.DIST_L2,5);wob=nfield(H,W,70,s.seed+5,3)
        w1=lead[0]*Q/2*(1+.35*wob)*s.lw;w2=lead[1]*Q/2*(1+.25*wob)*s.lw;L=np.maximum(np.clip(w1-dE+.6,0,1),np.clip(w2-dO+.6,0,1));L=np.maximum(L,s.xl)
        # 每片玻璃自己的深淺、色偏與流紋
        r=np.random.RandomState(s.seed+77);n=s.n+5;k=1+r.normal(0,.085,n);hue=r.normal(0,.030,(n,3));st=[]
        for i,(sx,sy) in enumerate(((9,150),(120,14),(34,60))): st.append(cv2.resize(nfield(H//sy*6+8,W//sx*6+8,6,s.seed+20+i,3),(W,H),interpolation=cv2.INTER_CUBIC))
        st=np.stack(st,-1);q=(r.randint(0,3,n))[p];S=np.take_along_axis(st,q[...,None],2)[...,0];gn=nfield(H,W,7,s.seed+31,2);cl=nfield(H,W,150,s.seed+32,3)
        v=s.var;c=s.col*(1+(k[p]-1)*v)[...,None]*(1+hue[p]*v[...,None]);c=c*(1+.17*S*v+.045*gn+.10*cl*v)[...,None]
        # 氣泡
        bb=np.zeros((H,W),np.float32)
        for _ in range(int(520*W*H/3981312)): x,y=r.randint(0,W),r.randint(0,H);cv2.ellipse(bb,(int(x),int(y)),(int(r.randint(1,3)),int(r.randint(2,6))),float(r.uniform(0,180)),0,360,1.,-1,cv2.LINE_AA)
        c=c*(1+.16*bl(bb,.8)[...,None])
        # 靠近鉛條的地方，褐彩積得比較厚
        d=np.minimum(dE,dO);ed=.70+.30*ss(0,7.5*Q,d)
        T=s.T*ed;br=np.array([.30,.17,.09],np.float32);c=c*T[...,None]+br*c*(1-T)[...,None]*.55;ink=np.clip(s.ink,0,1)[...,None];c=c*(1-ink)+np.array([.055,.035,.030],np.float32)*ink
        # 鉛條：圓拱形，有一點光澤；交會處有焊點
        lc=np.array([.050,.052,.060],np.float32)*(1+.9*np.clip(1-np.abs(np.minimum(dE,dO)-w1*.35)/(w1*.5+.1),0,1))[...,None]*(1+.3*wob[...,None]);c=c*(1-L[...,None])+lc*L[...,None]
        if bars:
            for y in np.arange(.30 if HR>2 else .245,HR-.05,.262*768/W0*1.25 if HR<2 else .262):
                a=np.exp(-((VV-y)*W/(1.9*Q))**4);c=c*(1-.80*a[...,None])+.04*.8*a[...,None]
        s.out=np.clip(c,0,1);return s.out
    def save(s,f,q=84):
        im=cv2.resize((s.out*255).astype(np.float32),(W0,H0),interpolation=cv2.INTER_AREA);im=np.clip(im+.35*(im-cv2.GaussianBlur(im,(0,0),1.)),0,255).astype(np.uint8);cv2.imwrite(f,im[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,q] if f.endswith('webp') else [1,93]);return im
# ---------------- 人物 ----------------
LG=nrm(np.array([-.50,.62,.60],np.float32))
SKIN=('#f6d9b4','#ecc39a','#c98d66')
PAL=dict(blue=('#86b4f2','#2f63cf','#14307f'),ruby=('#f0585c','#bb1f2e','#6a0d1c'),green=('#7ec98a','#2a8a52','#0f4a30'),gold=('#ffe08a','#e2ab36','#97661a'),white=('#fdf9ee','#dfe0dc','#a8aeb6'),purple=('#b48be6','#6d3fae','#361a63'),brown=('#d09a62','#94602f','#543116'),orange=('#ffbb6a','#dc7a26','#8a4212'),teal=('#7fd6d2','#1f8f93','#0b4a55'),olive=('#d8d487','#9c9a3c','#57581c'),ivory=('#fff3d2','#ecd8a8','#b99a66'),grey=('#d5dbe2','#98a2ae','#59626e'),rose=('#f7b6b0','#d9777c','#8e3b48'))
def figure(g,parts,at,ht,pal,yaw=0.,hair=('#a8743c','#6e4320','#3a2110'),skin=SKIN,A=None,flip=False,items={},mouth=True,brows=None,h0=1.80,extra=None,eye='#5a3a1c',tone=1.,amin=700,step=150,hand_lead=True,tex=None,sx=1.,plain=()):
    """at=(x,y) 腳底中心（窗寬單位）；ht 1.8 公尺高的人在畫面上的高度（窗寬單位）"""
    k=ht*W/h0;R=ry(yaw).astype(np.float32);Ps=[];Ns=[];Is=[];Cs=[];Us=[];n=0;names=[]
    for q_ in parts+(extra or []):
        c,V,F,N=q_[:4];Us.append(q_[4] if len(q_)>4 else np.zeros((len(V),2),np.float32))
        p=V@R.T*np.array([sx,1,1],np.float32);m=N@R.T
        if flip:p=p*np.array([-1,1,1]);m=m*np.array([-1,1,1])
        names.append(c);Ps.append(np.stack([at[0]*W+p[:,0]*k,H-at[1]*W-p[:,1]*k,p[:,2]*k],1));Ns.append(m);Is.append(F+n);Cs.append(np.full(len(F),len(names)));n+=len(V)
    P=np.concatenate(Ps).astype(np.float32);N=np.concatenate(Ns);I=np.concatenate(Is);C=np.concatenate(Cs);pad=14;x0=max(int(P[:,0].min())-pad,0);x1=min(int(P[:,0].max())+pad,W);y0=max(int(P[:,1].min())-pad,0);y1=min(int(P[:,1].max())+pad,H);P[:,0]-=x0;P[:,1]-=y0;w,h=x1-x0,y1-y0
    if tex is None: Z,ID,NO=raster(P,N,I,C,w,h);TL=None
    else:
        Z,ID,NO,UO=raster(P,N,I,C,w,h,np.concatenate(Us),tex[...,3],names.index('hair')+1 if 'hair' in names else -1);tl=(tex[...,:3].astype(np.float32)@np.array([.114,.587,.299],np.float32))/255;TL=cv2.remap(tl,(UO[...,0]*tex.shape[1]-.5),(UO[...,1]*tex.shape[0]-.5),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    M=ID>0;NO=nrm(NO);z=np.where(M,Z,Z[M].min()-.05*k).astype(np.float32);cn=lambda *a:np.isin(ID,[i+1 for i,c in enumerate(names) if c in a or any(c.startswith(b[:-1]) for b in a if b.endswith('*'))])
    # 光影：主光＋環境遮蔽
    wm=lambda a,s_:bl(a*M,s_)/np.maximum(bl(M,s_),1e-3)
    df=np.clip((NO*LG).sum(-1),0,1);ao=np.clip(aomap(z,.085*k),0,1)*.6+np.clip(aomap(z,.028*k),0,1)*.4;sh=(.30+.80*df)*(.25+.85*ao);sh=sh/np.percentile(sh[M],92)
    val=wm(z,.0095*k)-z;val2=wm(z,.0032*k)-z     # 凹線：大褶與細節
    zd=np.zeros((h,w),np.float32)
    for a in(0,1):
        d=np.abs(np.roll(z,-1,a)-z);zd=np.maximum(zd,d);zd=np.maximum(zd,np.roll(d,1,a))
    LAB=np.zeros((h,w),np.int32);COL=np.zeros((h,w,3),np.float32);T=np.ones((h,w),np.float32);INK=np.zeros((h,w),np.float32);nl=0;rs=np.random.RandomState(int(at[0]*1000)+int(at[1]*977)+g.seed)
    # 布：依明暗分成三階，沿著衣褶的形狀切開
    for ci,c in enumerate(names):
        if not c.startswith('cloth'): continue
        m=ID==ci+1
        if m.sum()<60: continue
        pl=PAL[pal[c]] if isinstance(pal[c],str) else pal[c];s1=wm(sh,.010*k);q1,q2=np.percentile(s1[m],[34,76]);lv=1+(s1>q1).astype(np.int32)+(s1>q2);kk=max((k/960)**2,.50);lab,_=clean(lv,m,amin*kk*1.6);lab=smooth_lab(lab,m,.0055*k);out=np.zeros_like(lab);cc=np.zeros((h,w,3),np.float32);j=0
        for b in np.unique(lab[m]):
            mb=(lab==b)&m;l=int(np.median(lv[mb]))-1;ys,xs=np.where(mb);an=rs.uniform(-.5,.5);t=(ys*np.cos(an)+xs*np.sin(an)+10*np.sin(xs*.03+b))/(step*Q/1.5*max(k/960,.72)*rs.uniform(.8,1.25))+rs.uniform();t=np.floor(t).astype(int);t-=t.min();out[ys,xs]=j+t+1;j+=t.max()+1;cl_=(hx(pl[1])*.62+hx(pl[0])*.38,hx(pl[1]),hx(pl[1])*.55+hx(pl[2])*.45)[2-l];cc[mb]=cl_
        out,j=clean(out,m,amin*kk*.7);LAB[m]=out[m]+nl;nl+=j;COL[m]=cc[m];f=.34+.78*np.clip(sh,0,1.15);st=.62*ss(.0016*k,.0060*k,val)+.35*ss(.0006*k,.0022*k,val2);T[m]=np.clip(f*(1-st),.10,1.08)[m]
        hs=.5+.5*np.sin((XX[:h,:w]*.8+YY[:h,:w]*.6)*.95);INK[m]=np.maximum(INK,.30*hs*ss(.42,.18,sh)*ss(.25,.6,hs))[m]
    # 器物
    for ci,c in enumerate(names):
        if not c.startswith('item') and not c.startswith('x_'): continue
        m=ID==ci+1
        if m.sum()<20: continue
        nl+=1;LAB[m]=nl;pl=items.get(c,'gold');pl=PAL[pl] if isinstance(pl,str) else pl;s1=np.clip(sh,0,1.2)[...,None];COL[m]=(hx(pl[2])*(1-ss(.25,.6,s1))+hx(pl[1])*ss(.25,.6,s1)*(1-ss(.7,1.05,s1))+hx(pl[0])*ss(.7,1.05,s1))[m];T[m]=np.clip((.55+.55*np.clip(sh,0,1.1))*(1-(0. if c in plain else .75)*ss(.0007*k,.0025*k,val2)),.12,1.05)[m]
        if c in plain: q_=wm(sh,.030*k);q_=np.clip(q_/np.percentile(q_[m],60),.7,1.1);COL[m]=hx(pl[0])*.55+hx(pl[1])*.45;T[m]=(.98*q_)[m]
    # 臉與手：淡膚色玻璃上的褐彩
    sk=cn('skin');ey=cn('eye');bw=cn('brow');hr=cn('hair','beard');hy=None
    if A is not None:
        eL,eR=[(np.asarray(A[e])@R.T*np.array([sx,1,1])*(np.array([-1,1,1]) if flip else 1)) for e in('eL','eR')];Mh=A['head'][:3,:3];up=(R@Mh@np.array([0,1.,0]))*(np.array([-1,1,1]) if flip else 1);pj=lambda p:np.array([at[0]*W+p[0]*k-x0,H-at[1]*W-p[1]*k-y0]);hy=pj((eL+eR)/2-up*.17)[1]
    if sk.any() or hr.any():
        face=(sk|ey|bw)&(YY[:h,:w]<hy if hy is not None else True);hands=sk&~face
        if hr.any() or face.any():
            nl+=1;LAB[face|hr]=nl
        if hands.any():
            c,L=cv2.connectedComponents(hands.astype(np.uint8));L=np.where(hands,L,0)
            L,j=clean(L+0,hands,60);LAB[hands]=L[hands]+nl;nl+=j
        s1=np.clip(sh/np.percentile(sh[sk],88) if sk.any() else sh,0,1.15);f=ss(.18,.95,s1);f3=f[...,None];C3=hx(skin[2])*(1-f3)+(hx(skin[1])*(1-f3)+hx(skin[0])*f3)*f3;COL[sk]=C3[sk];T[sk]=np.clip(.60+.46*f,0,1.04)[sk];ln=.85*ss(.0007*k,.0024*k,val2)+.5*ss(.0022*k,.0055*k,val)
        if TL is not None: tb=bl(TL*sk,.011*k)/np.maximum(bl(sk,.011*k),1e-3);ln=np.maximum(ln*.40,ss(.12,.50,1-TL/np.maximum(tb,1e-3))*.80)
        INK[sk]=np.clip(ln*.72,0,.85)[sk]
        # 鬚髮：一綹一綹
        hc=[hx(c) for c in hair];s2=np.clip(sh/np.percentile(sh[hr],90) if hr.any() else sh,0,1.2);f=ss(.15,1.,s2)[...,None];COL[hr]=(hc[2]*(1-f)+(hc[1]*(1-f)+hc[0]*f)*f)[hr];T[hr]=np.clip(.55+.55*f[...,0],0,1.06)[hr];INK[hr]=np.clip(.80*ss(.0004*k,.0016*k,val2),0,.8)[hr]
        if bw.any(): COL[bw]=hc[2]*.6+hc[1]*.4;T[bw]=.75;INK[bw]=.55
        # 髮際線、下顎線：細描線，不用鉛條
        q=np.zeros((h,w),np.uint8);q[sk]=1;q[ey]=2;q[bw]=3;q[hr]=4;e=np.zeros((h,w),bool)
        for a in(0,1): d=(np.roll(q,-1,a)!=q)&(np.roll(q,-1,a)>0)&(q>0)&~((q==3)|(np.roll(q,-1,a)==3));e|=d
        ed=np.clip(1.15*Q*max(.7,k/960)-cv2.distanceTransform((~e).astype(np.uint8),cv2.DIST_L2,5)+.4,0,1)*(face|hr);INK=np.maximum(INK,.72*ed*(M))
        if A is not None and face.any():
            ey_=[pj(eL),pj(eR)];ir=.0060*k;fw=(R@Mh@np.array([0,0,1.]))*(np.array([-1,1,1]) if flip else 1)
            for p in ey_:
                p=p+np.array([fw[0],-fw[1]])*.0115*k;r=np.hypot(XX[:h,:w]-p[0],YY[:h,:w]-p[1]);COL[ey&(r<ir*4)]=hx('#f7f1e2');a=np.clip(ir-r+.5,0,1)*ey;COL[:]=COL*(1-a[...,None])+hx(eye)*a[...,None];b=np.maximum(np.clip(ir*.46-r+.5,0,1),np.clip(1.2-np.abs(r-ir),0,1)*.7)*ey;INK=np.maximum(INK,b*.95);T[ey]=1.;hl=np.clip(ir*.22-np.hypot(XX[:h,:w]-p[0]+ir*.35,YY[:h,:w]-p[1]+ir*.4)+.6,0,1)*ey;COL[:]=COL*(1-hl[...,None])+hl[...,None];INK*=1-hl
            # 上眼瞼
            up_=np.zeros((h,w),bool);up_[1:]=ey[1:]&~ey[:-1];lid=np.clip(1.5*Q*max(.7,k/960)-cv2.distanceTransform((~up_).astype(np.uint8),cv2.DIST_L2,5)+.4,0,1);INK=np.maximum(INK,.92*lid*(ey|sk))
            if mouth:
                mc=pj((eL+eR)/2-up*.0675+fw*.012);ax=nrm(np.array([up[1],up[0]]));dx=(XX[:h,:w]-mc[0]);dy=(YY[:h,:w]-mc[1]);u=(dx*ax[0]+dy*ax[1])/(.0245*k);v_=(-dx*ax[1]+dy*ax[0])/(.0088*k);a=np.exp(-(u**4+(v_)**2*1.1))*sk;COL[:]=COL*(1-.62*a[...,None])+hx('#c8574e')*.62*a[...,None];ml=np.exp(-((v_+.05-.10*u*u)/.16)**2)*(np.abs(u)<.95)*sk;INK=np.maximum(INK,.75*ml)
                for sg in(-1,1):
                    cc_=pj((eL+eR)/2-up*.036+fw*.0);dx=XX[:h,:w]-cc_[0]-sg*.036*k*max(.4,fw[2]);dy=YY[:h,:w]-cc_[1];a=np.exp(-((dx/(.017*k))**2+(dy/(.014*k))**2))*sk*.30;COL[:]=COL*(1-a[...,None])+hx('#e08a78')*a[...,None]
    # 同一類裡的前後落差：描線
    e=(zd>.018*k)&M;cc_,L_,st_,_=cv2.connectedComponentsWithStats(e.astype(np.uint8),connectivity=8);e&=(st_[:,4]>.030*k)[L_];INK=np.maximum(INK,.80*np.clip(1.4*Q-cv2.distanceTransform((~e).astype(np.uint8),cv2.DIST_L2,5)+.4,0,1)*(cn('cloth*')|sk))
    lost=M&(LAB==0)
    if lost.any(): nl+=1;LAB[lost]=nl;COL[lost]=.4
    T=np.clip(T*tone,.08,1.1);g.lay(M,LAB,COL,T,INK,var=.75,bb=(y0,x0),lw=float(np.clip(k/760,.55,1.)));return dict(M=M,bb=(y0,x0),k=k,head=(at[0]+(-1 if flip else 1)*float((np.asarray(A['top'])@R.T)[0])*sx*k/W,at[1]+float(A['top'][1])*k/W-.115*k/W) if A is not None else None)
def load(n): return pickle.load(open(f'/home/claude/glass/{n}.parts','rb'))
# ---------------- 一般人物（帶骨架的那五位）----------------
import rel as RL
_TX={}
def ptex(k):
    if k not in _TX:_TX[k]=cv2.imread(f'/home/claude/church/a/{k}.webp',cv2.IMREAD_UNCHANGED)
    t=_TX[k];return t if t.shape[2]==4 else np.dstack([t,np.full(t.shape[:2],255,np.uint8)])
_PC={}
def pcls(k):
    if k not in _PC:
        h,U=RL.loadz('people');q=h[k]['l'][0];_PC[k]=(RL.un(q['a'],U,np.uint8).astype(int),RL.un(q['u'],U,np.uint16).reshape(-1,2)/65535*np.array(q['ue'])+np.array(q['ul']))
    return _PC[k]
CN={0:'skin',1:'cloth0',2:'cloth1',3:'cloth2',4:'eye',6:'hair',7:'item0'}
def gperson(k,ps=({},0),bare=False):
    """擺好姿勢的人物，回傳 (parts,A,tex)"""
    pose,drop=ps;a,uv=pcls(k)
    if k not in RL.PM:RL.PM[k]=RL.pmesh(k)
    V,F,S,w,b,m,N=RL.PM[k];inv={v:n for n,v in m.items()};M=[]
    for i,q in enumerate(b):
        Rm=RL.eu(pose.get(inv[i],(0,0,0)));p=np.array(q['p'],float);A_=np.eye(4);A_[:3,:3]=Rm
        if q['k']<0:A_[:3,3]=p-np.array([0,drop,0]);M.append(A_)
        else:A_[:3,3]=p-np.array(b[q['k']]['p']);M.append(M[q['k']]@A_)
    B=np.array([(M[i]@np.block([[np.eye(3),-np.array(q['p'],float)[:,None]],[np.zeros((1,3)),np.ones((1,1))]])) for i,q in enumerate(b)]);v4=np.c_[V,np.ones(len(V))];o=np.zeros((len(V),3));No=np.zeros((len(V),3))
    for j in range(4):o+=w[:,j:j+1]*np.einsum('nij,nj->ni',B[S[:,j]],v4)[:,:3];No+=w[:,j:j+1]*np.einsum('nij,nj->ni',B[S[:,j]][:,:3,:3],N)
    No=nrm(No);P=[];fa=a[F[:,0]];B3=[]
    for i in range(4):
        for j in range(4-i):B3.append((i/3,j/3,1-(i+j)/3))
    B3=np.array(B3)
    for c in sorted(set(fa)):
        if c not in CN: continue
        f=F[fa==c];x,Fp=RL.phong(o,No,f,3);n=nrm(np.einsum('bi,fic->fbc',B3,No[f]).reshape(-1,3));t=np.einsum('bi,fic->fbc',B3,uv[f]).reshape(-1,2);P.append((CN[c],x.astype(np.float32),Fp.astype(np.int32),n.astype(np.float32),t.astype(np.float32)))
    Hm=M[m['head']];e=o[a==4];hc=Hm[:3,3];lx=(e-hc)@Hm[:3,:3];A=dict(head=Hm,eL=e[lx[:,0]>0].mean(0),eR=e[lx[:,0]<0].mean(0),top=hc+Hm[:3,:3]@np.array([0,.20,0]));J={inv[i]:M[i][:3,3].copy() for i in range(len(b))};A['J']=J;A['JM']={inv[i]:M[i] for i in range(len(b))};return P,A,ptex(k)
