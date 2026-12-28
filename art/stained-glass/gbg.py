from gl import *
from PIL import Image,ImageDraw,ImageFont
import props as PR
from sc3 import dovedesc
P2=np.pi*2
F_=lambda px:ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc',px,index=3)
def cols(rs,pal,n): return np.array([hx(pal[i]) for i in rs.randint(0,len(pal),n)],np.float32)
def pick(g,lab,pal,jit=0.,seed=0):
    """每片隨機挑一個顏色"""
    rs=np.random.RandomState(seed+g.seed*13+5);n=int(lab.max())+2;c=cols(rs,pal,n);c=c*(1+rs.normal(0,jit,(n,1)));return c[lab].astype(np.float32)
def uniq(*a):
    """把好幾個整數場合成一個片號"""
    k=np.zeros(a[0].shape,np.int64)
    for v in a: v=v.astype(np.int64);v=v-v.min();k=k*(int(v.max())+1)+v
    u,i=np.unique(k,return_inverse=True);return i.reshape(k.shape).astype(np.int32)+1
BK=float(os.environ.get('BK',1))   # 邊框縮放
D_=np.minimum(np.minimum(UU,1-UU),np.minimum(VV,np.where(VV>HR-.5,.5-np.hypot(UU-.5,VV-HR+.5),9.)))
INN=D_*BK>.066
TT=np.where(VV>HR-.5,HR-.5+.5*np.arctan2(VV-HR+.5,np.abs(UU-.5)),VV)*BK;BE=D_*BK
def field(seed,sc=.05,oct=3): return nfield(H,W,max(2,int(sc*W)),seed,oct)
# ---- 邊框 ----
def border(g,a='ruby',b='blue',c='green',seed=0):
    M=~INN;q=.1045;bot=(D_==VV)&(VV*BK<.07);t=np.where(bot,UU*BK+.0225,TT+.06);k=np.floor(t/q);f=t/q-k;e=np.clip(BE,0,1);r=np.where(e<.010,0,np.where(e<.0545,1,2));lab=uniq(r,np.where(r==0,np.floor(t/.052),np.where(r==1,k*4+np.where(f<.18,0,np.where(f>.82,2,1)),np.floor((t+.02)/.0405))),(UU>.5),bot);C=np.zeros((H,W,3),np.float32)
    W_=hx('#f6efd8');Yl=hx('#f1c443');C[r==0]=W_*.97;pb=np.stack([hx(PAL[x][1]) for x in(a,b,a,c)]);mb=(r==1);C[mb]=pb[(k[mb].astype(int))%4]*1.02;g2=mb&((f<.18)|(f>.82));C[g2]=Yl*.98;C[r==2]=np.where((np.floor((t+.02)/.0405)%2==0)[...,None],W_,Yl)[r==2]
    # 每一格的花：四瓣或葉
    u=(f-.5)*q/.030;v=(e-.0322)/.030;ra=np.hypot(u,v);th=np.arctan2(v,u);pt=.72*np.abs(np.cos(2*th))**.6+.16;fl=(ra<pt)&mb&~g2&(k%2==0);lf=(np.abs(v)<.55*np.cos(np.clip(u*1.35,-1.57,1.57))**.8)&(np.abs(u)<1.05)&mb&~g2&(k%2==1);T=np.ones((H,W),np.float32);ink=np.zeros((H,W),np.float32)
    C[fl]=hx('#ffe9a6');C[lf]=hx('#cfe6b4');lab[fl]+=lab.max()+0;lab[fl]=lab[fl]+100000;lab[lf]+=200000;ink=np.where(fl,ss(.30,.18,ra)*.9+.55*ss(.16,.05,np.abs(ra-pt+.12)),0)+np.where(lf,.8*ss(.10,.03,np.abs(v))+.5*ss(.12,.02,np.abs(((u*3.2-np.abs(v)*2.)%1)-.5)),0);bd=(r!=1)|g2;ink=np.where(bd&(r==2),.55*ss(.0085,.0060,np.hypot(((t+.02)/.0405%1-.5)*.0405,e-.060))*0+.5*ss(.0016,.0008,np.abs(np.hypot(((t+.02)/.0405%1-.5)*.0405,e-.060)-.0036)),ink)
    lab=uniq(lab);g.lay(M,lab,C,T,ink.astype(np.float32),obj=9001)
# ---- 光芒 ----
def rays(g,M,c,n,pal,pal2=None,rings=(.22,.40,.62,.90,1.25,1.7),seed=1,twist=0.,jit=.05,alt=True,wave=.0,ink=True):
    dx,dy=UU-c[0],VV-c[1];r=np.hypot(dx,dy);a=(np.arctan2(dy,dx)+twist*r)/P2%1;rs=np.random.RandomState(seed);e=np.sort((np.arange(n)+rs.uniform(-.22,.22,n))/n);k=np.searchsorted(e,a)%n;R=np.array(rings);r_=r*(1+wave*np.sin(a*P2*n/2))+rs.uniform(-.035,.035,n)[k];q=np.searchsorted(R,r_);lab=uniq(k,q);C=pick(g,lab,pal,jit,seed)
    if pal2 is not None: C2=pick(g,lab,pal2,jit,seed+9);o=(k%2==0)[...,None];C=np.where(o,C,C2)
    f=ss(0,1.,np.clip(r/1.6,0,1));T=np.ones((H,W),np.float32)*(1.06-.20*f)
    ik=np.zeros((H,W),np.float32)
    if ink:# 每道光裡細細的刮線
        s=np.sin(a*P2*n*6.)*.5+.5;ik=.20*ss(.80,.99,s)*ss(.08,.3,r)
    g.lay(M,lab,C,T.astype(np.float32),ik.astype(np.float32),obj=1)
def quarry(g,M,pal,step=.105,seed=2,motif=True,obj=1,skew=1.35):
    """菱形格子的天空，每格畫一朵小花"""
    a=(UU*skew+VV)/step*.7071;b=(UU*skew-VV)/step*.7071;i,j=np.floor(a),np.floor(b);lab=uniq(i,j);C=pick(g,lab,pal,.06,seed);u,v=(a-i-.5)*2,(b-j-.5)*2;x=(u+v)/2;y=(u-v)/2;r=np.hypot(x,y);th=np.arctan2(y,x);ik=np.zeros((H,W),np.float32)
    if motif: p=.52*np.abs(np.cos(2*th))**.7+.08;ik=.42*ss(.05,.01,np.abs(r-p))+.5*ss(.09,.05,r)+.30*ss(.05,.015,np.abs(np.abs(u)-.86))+.30*ss(.05,.015,np.abs(np.abs(v)-.86))
    T=1.03-.16*ss(.4,1.1,np.maximum(np.abs(u),np.abs(v)));g.lay(M,lab,C,T.astype(np.float32),ik.astype(np.float32),obj=obj)
def shards(g,M,pal,size=.12,seed=3,stretch=1.5,obj=1,T=None,ink=None,jit=.06,lloyd=2):
    """不規則碎片（用在夜空、岩石、草地）"""
    rs=np.random.RandomState(seed);n=int(HR/(size*size*stretch));pts=np.c_[rs.uniform(0,1,n),rs.uniform(0,HR,n)*1.]
    s=4;ux,vy=UU[::s,::s],VV[::s,::s];sc=np.array([1,1/stretch]);from scipy.spatial import cKDTree;q=np.c_[ux.ravel(),vy.ravel()]*sc
    for _ in range(lloyd): i=cKDTree(pts*sc).query(q)[1];c=np.bincount(i,minlength=n);o=c>0;pts[o,0]=np.bincount(i,q[:,0],n)[o]/c[o];pts[o,1]=np.bincount(i,q[:,1],n)[o]/c[o]/sc[1]
    wx=field(seed+3,.09)*.016;wy=field(seed+4,.09)*.016;i=cKDTree(pts*sc).query(np.c_[(UU+wx).ravel(),(VV+wy).ravel()]*sc,workers=2)[1].reshape(H,W);lab=uniq(i);C=pick(g,lab,pal,jit,seed);g.lay(M,lab,C,T,ink,obj=obj);return lab
# ---- 天體 ----
def star(g,x,y,r,k=8,col='#fff6d0',rot=0.,q=.36):
    dx,dy=UU-x,VV-y;d=np.hypot(dx,dy);bb=d<r*1.05
    if not bb.any(): return
    a=(np.arctan2(dy,dx)+rot)/P2*k%1;t=np.abs(a-.5)*2;rad=r*q/(1-(1-q)*t);M=(d<rad)&INN;lw=1. if r>.09 else .75 if r>.05 else .5;lab=uniq((np.floor((np.arctan2(dy,dx)+rot)/P2*2*k)).astype(int)*M) if r>.09 else np.ones((H,W),np.int32);C=np.where((lab%2==0)[...,None],hx(col),hx(col)*np.array([1.,.88,.62],np.float32)) if r>.09 else hx(col)+np.zeros((H,W,3),np.float32);g.lay(M,lab,C,obj=None,var=.4,lw=lw)
def disc(g,x,y,r,pal,ring=None,face=False,seed=0):
    d=np.hypot(UU-x,VV-y);a=np.arctan2(VV-y,UU-x)/P2
    if ring:
        n,rr,pl=ring;t=np.abs((a*n)%1-.5)*2;M=(d<r+(rr-r)*(1-t)**1.0)&(d>=r)&INN;lab=uniq(np.floor(a*n));g.lay(M,lab,pick(g,lab,pl,.05,seed+3))
    M=(d<r)&INN;lab=uniq(np.where(d<r*.55,0,1+np.floor(a*7)));g.lay(M,lab,pick(g,lab,pal,.03,seed),(1.05-.25*ss(.3,1.,d/r)).astype(np.float32))
def moon(g,x,y,r,pal=('#f4f1e2','#dfe3ea')):
    d=np.hypot(UU-x,VV-y);d2=np.hypot(UU-x-r*.42,VV-y-r*.16);M=(d<r)&(d2>r*.86)&INN;lab=uniq(np.floor((VV-y)/r*1.6));g.lay(M,lab,pick(g,lab,pal,.03,3))
def halo(g,c,r,cross=False,ring='ruby',n=18,seed=0,pal=('#ffe48a','#f7cf57','#ffeeb0')):
    dx,dy=UU-c[0],VV-c[1];d=np.hypot(dx,dy);a=np.arctan2(dy,dx)/P2%1;M=(d<r)&INN;q=(d>r*.86).astype(int);k=np.floor(a*n);kk=np.where(q==1,np.floor(a*n*1.),k);lab=uniq(q,kk);C=pick(g,lab,pal,.03,seed);C[(q==1)&M]=hx(PAL[ring][1]) if ring else C[(q==1)&M];T=np.ones((H,W),np.float32);u=(a*n)%1-.5
    ik=np.where(q==1,.75*ss(r*.052,r*.036,np.hypot(u*P2*r*.93/n,d-r*.93))*0+0,0);sp=(q==1)&(np.hypot(u*P2*r*.93/n,d-r*.93)<r*.042);C[sp&M]=hx('#fff3c4');lab[sp]=lab.max()+0+lab[sp];ik=np.where(q==0,.55*ss(.10,.03,np.abs(u))*ss(.25,.6,d/r)+.5*ss(.012,.004,np.abs(d/r-.80)),0)
    if cross:
        cr=(q==0)&((np.abs(dx)<r*(.085+.10*d/r))|((np.abs(dy)<r*(.085+.10*d/r))));C[cr&M]=hx('#c4202c');lab[cr]=lab[cr]+lab.max()+3;ik=np.where(cr,.35*ss(.025,.008,np.abs(np.minimum(np.abs(dx),np.abs(dy))/r-.03)),ik)
    g.lay(M,uniq(lab),C,T,ik.astype(np.float32))
# ---- 雲 ----
def clouds(g,L,pal=('#fbfbff','#e6ebf8','#cfd8f0','#f3e6f2'),seed=4,shade='#8fa0cf'):
    """L=[(x,y,r)]，後面的蓋在前面上"""
    best=np.full((H,W),-1.,np.float32);k=np.zeros((H,W),np.int32)
    for i,(x,y,r) in enumerate(L):
        d=np.hypot(UU-x,(VV-y)*1.12);m=d<r;best=np.where(m,1,best);k=np.where(m,i+1,k)
    M=(best>0)&INN;C=pick(g,k,pal,.03,seed);T=np.ones((H,W),np.float32);ik=np.zeros((H,W),np.float32)
    for i,(x,y,r) in enumerate(L):
        m=k==i+1;d=np.hypot(UU-x,(VV-y)*1.12)/r;a=np.arctan2(VV-y,UU-x);f=ss(.9,-.9,(VV-y)/r)*.55;C=np.where(m[...,None],C*(1-f[...,None])+hx(shade)*f[...,None],C);sp=np.abs(((d*2.6-a/P2*1.)%1)-.5);ik=np.where(m,.34*ss(.07,.02,sp)*ss(.2,.5,d),ik)
    g.lay(M,k,C,T,ik.astype(np.float32))
def bank(rs,x0,x1,y,r,n,dy=.03): return [(x0+(x1-x0)*(i+.5)/n+rs.uniform(-.01,.01),y+rs.uniform(-dy,dy),r*rs.uniform(.75,1.2)) for i in rs.permutation(n)]
# ---- 地、水 ----
def curve(p,seed=0,amp=.012,sc=.12):
    p=np.array(p);y=np.interp(UU[0],p[:,0],p[:,1]);y=cv2.GaussianBlur(y[None].astype(np.float32),(0,0),W*.03)[0];n=nfield(8,W,int(sc*W),seed,3)[4];return y+n*amp
def land(g,p,pal,seed=5,step=.050,cut=.17,kind='grass',amp=.012,low=None,tone=1.):
    """p 地平線折點；一層一層順著地形的玻璃片"""
    y=curve(p,seed,amp);M=(VV<y[None])&INN
    if low is not None: M&=VV>low
    d=y[None]-VV;f=field(seed+1,.16)*.030;t=np.maximum((d+f)/step,0);b=np.floor(t**.80*1.);b=np.where(t<0,0,b);rs=np.random.RandomState(seed);off=rs.uniform(0,1,80);c=np.floor((UU+.035*np.sin(VV*23+b*2.1)+.02*field(seed+2,.1))/cut+off[b.astype(int)%80]);lab=uniq(b,c);C=pick(g,lab,pal,.07,seed);fr=t**.80-b;T=(1.04-.30*ss(.55,1.,fr))*tone
    if kind=='grass':
        a=UU*W/(5.2*Q);tf=np.abs(((a+np.sin(VV*70+a*.7)*.6)%1)-.5)*2;h_=(np.floor(a)*7.13%1);ik=.45*ss(.35,.1,tf)*ss(.10,.0,np.abs(fr-.15-.25*h_))
    elif kind=='rock':
        n=field(seed+7,.035,3);ik=.40*ss(.10,.02,np.abs(n))+.25*ss(.05,.0,np.abs(field(seed+8,.02,2)));T=T*(1-.18*ss(-.1,.5,n))
    else: ik=np.zeros((H,W))
    g.lay(M,lab,C,np.clip(T,.3,1.1).astype(np.float32),ik.astype(np.float32));return y
def water(g,M,pal=('#2f7fd0','#1d5fb8','#46a3d8','#7fc9e2','#2a6fc4'),seed=6,step=.046,k=5.,amp=.013,white=True,cut=.22):
    y=VV+amp*np.sin(UU*P2*k+np.sin(VV*31)*1.6)+.006*np.sin(UU*P2*k*2.3+VV*40);b=np.floor(y/step);f=y/step-b;rs=np.random.RandomState(seed);o=rs.uniform(0,1,400);c=np.floor(UU/cut+o[b.astype(int)%400]+.10*np.sin(b));cr=(f>.80) if white else np.zeros_like(M);lab=uniq(b,c,cr&(b%3==0));C=pick(g,lab,pal,.06,seed);C[cr&(b%3==0)]=hx('#eaf6fb');ik=.42*ss(.07,.02,np.abs(f-.35-.10*np.sin(UU*60+b)))+.30*ss(.05,.015,np.abs(f-.62-.06*np.sin(UU*47+b*2)));g.lay(M&INN,lab,C,(1.04-.22*ss(.5,0,f)).astype(np.float32),ik.astype(np.float32))
# ---- 樹與葉 ----
def leaf_px(cx,cy,l,w,a):
    u=np.linspace(0,1,14);r=w*np.sin(np.pi*u**.8)**.9;p=np.r_[np.c_[u*l,r],np.c_[u[::-1]*l,-r[::-1]]];c,s=np.cos(a),np.sin(a);return np.c_[cx+p[:,0]*c-p[:,1]*s,cy+p[:,0]*s+p[:,1]*c]
def stamp(g,polys,colsv,vein=.7,obj=None,var=.8,lw=1.):
    """一片一片疊上去的葉子；polys 以窗寬單位"""
    lab=np.zeros((H,W),np.int32);C=np.zeros((H,W,3),np.float32);ik=np.zeros((H,W),np.float32);X=lambda p:np.round(np.c_[p[:,0]*W,H-p[:,1]*W]*16).astype(np.int32)
    for i,(p,c) in enumerate(zip(polys,colsv)):
        q=X(p);cv2.fillPoly(lab,[q],i+1,cv2.LINE_8,4);cv2.fillPoly(C,[q],tuple(float(v) for v in c),cv2.LINE_8,4);cv2.fillPoly(ik,[q],0.,cv2.LINE_8,4)
        if vein: n=len(p)//2;cv2.line(ik,tuple(q[0]),tuple((q[n-1]+q[n])//2),float(vein),max(1,int(1.3*Q)),cv2.LINE_AA,4)
    M=(lab>0)&INN;g.lay(M,lab,C,None,ik,obj=obj,var=var,lw=lw);return lab
def branch(g,L,pal=('#8a5a30','#74461f','#a06c3a'),seed=7):
    """L=[(點列, 起寬, 末寬)]"""
    lab=np.zeros((H,W),np.int32);T=np.ones((H,W),np.float32);ik=np.zeros((H,W),np.float32);n=0;from rel import spl
    for P,a,b in L:
        q=spl(np.c_[np.array(P,float),np.zeros(len(P))],60)[:,:2]
        for i in range(59):
            w=a+(b-a)*i/58;cv2.line(lab,(int(q[i,0]*W),int(H-q[i,1]*W)),(int(q[i+1,0]*W),int(H-q[i+1,1]*W)),n+1+i//13,max(2,int(w*W)),cv2.LINE_8)
        n+=6
    M=(lab>0)&INN;C=pick(g,lab,pal,.05,seed);d=cv2.distanceTransform((lab>0).astype(np.uint8),cv2.DIST_L2,5);w=np.maximum(bl(d,9)*1.8,1);T=.62+.5*np.clip(d/w,0,1);nn=nfield(H,W,16,seed+3,2);ik=.45*ss(.10,.02,np.abs(np.sin(UU*W/9.+nn*2.5+VV*7)))
    g.lay(M,lab,C,np.clip(T,.4,1.05).astype(np.float32),ik.astype(np.float32),var=.7)
def crown(g,blobs,n,size,pal,seed=8,fruit=None,nf=0,fr=.020):
    """樹冠：外圈的葉子朝外，內圈蓋上來"""
    rs=np.random.RandomState(seed);A=[];tot=sum(b[2]**2 for b in blobs)
    for x,y,r in blobs:
        for _ in range(int(n*r*r/tot)):
            a=rs.uniform(0,P2);d=r*np.sqrt(rs.uniform(.0,1.));A.append((d/r,x+np.cos(a)*d*.86,y+np.sin(a)*d*.86,a+rs.normal(0,.55),rs.uniform(.8,1.2)))
    A.sort(key=lambda q:-q[0]);poly=[leaf_px(x,y,size*s,size*s*.30,a) for _,x,y,a,s in A];hi=np.array([(y) for _,x,y,_,_ in A]);c=cols(rs,pal,len(A));lt=(hi-hi.min())/(np.ptp(hi)+1e-6);c=c*(.72+.42*lt)[:,None]
    stamp(g,poly,c)
    if nf:
        P=[];
        while len(P)<nf:
            b=blobs[rs.randint(len(blobs))];a=rs.uniform(0,P2);d=b[2]*np.sqrt(rs.uniform(0,.8));p=(b[0]+np.cos(a)*d*.8,b[1]+np.sin(a)*d*.8)
            if all(np.hypot(p[0]-q[0],p[1]-q[1])>fr*3.4 for q in P): P.append(p)
        for x,y in P:
            d=np.hypot(UU-x,(VV-y));M=(d<fr)&INN;C=hx(fruit)+np.zeros((H,W,3),np.float32);h_=np.clip(1-np.hypot(UU-x+fr*.35,VV-y-fr*.35)/(fr*.8),0,1);C=C*(1-.6*h_[...,None])+hx('#fff2c8')*.6*h_[...,None];g.lay(M,np.ones((H,W),np.int32),C,(1.05-.4*ss(.5,1.,d/fr)).astype(np.float32),var=.4)
# ---- 立體物件（動物、方舟、馬棚…）----
def solid(g,m,at,sc,yaw=0.,pal=('#fff','#ccc','#888'),pitch=.0,roll=0.,flip=False,ink=1.,seg=False,lo=.52,N=None,rig=None,amin=900,var=.6,lines=(.0010,.0036),lw=None):
    """m=(V,F)；sc：1 公尺在畫面上的窗寬單位；三色依明暗"""
    V=np.asarray(m[0],float);F=np.asarray(m[1]);R=rx(pitch)@ry(yaw);V=V@R.T
    if roll:V=V@rz(roll).T
    if flip:V=V*np.array([-1,1,1])
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);q=np.unique(np.round(V*2e4).astype(np.int64),axis=0,return_inverse=True)[1].ravel();o=np.zeros((q.max()+1,3))
    for i in range(3):np.add.at(o,q[F[:,i]],n)
    Nn=nrm(o[q]);Nn=np.where(Nn[:,2:]<0,-Nn,Nn);k=sc*W;P=np.stack([at[0]*W+V[:,0]*k,H-at[1]*W-V[:,1]*k,V[:,2]*k],1).astype(np.float32);x0,x1=max(int(P[:,0].min())-8,0),min(int(P[:,0].max())+8,W);y0,y1=max(int(P[:,1].min())-8,0),min(int(P[:,1].max())+8,H)
    if x1<=x0 or y1<=y0:return None
    P[:,0]-=x0;P[:,1]-=y0;w,h=x1-x0,y1-y0;Z,ID,NO=raster(P,Nn,F,np.ones(len(F),int),w,h);M=ID>0
    if not M.any():return None
    NO=nrm(NO);z=np.where(M,Z,Z[M].min()-.03*k).astype(np.float32);S=max(np.ptp(P[:,0]),np.ptp(P[:,1]));ao=np.clip(aomap(z,.06*S),0,1);sh=(.30+.80*np.clip((NO*LG).sum(-1),0,1))*(.35+.75*ao);sh=sh/np.percentile(sh[M],92);wm=lambda a,s_:bl(a*M,s_)/np.maximum(bl(M,s_),1e-3);v2=wm(z,max(1.,.0035*S))-z;f=ss(.18,1.,sh)[...,None];c=[hx(p) for p in pal];C=c[2]*(1-f)+(c[1]*(1-f)+c[0]*f)*f;T=np.clip(lo+(1.06-lo)*np.clip(sh,0,1.),0,1.06);ik=np.clip(ink*.72*ss(lines[0]*S,lines[1]*S,v2),0,.85)
    e=np.zeros((h,w),bool)
    for a in(0,1): e|=(np.abs(np.roll(z,-1,a)-z)>.018*S)&M
    ik=np.maximum(ik,.75*np.clip(1.2*Q-cv2.distanceTransform((~e).astype(np.uint8),cv2.DIST_L2,5)+.4,0,1))
    lab=np.ones((h,w),np.int32)
    if seg: s1=wm(sh,.02*S);lv=1+(s1>np.percentile(s1[M],55)).astype(np.int32);lab,_=clean(lv,M,amin);lab=smooth_lab(lab,M,.008*S)
    M&=INN[y0:y1,x0:x1];g.lay(M,lab,C.astype(np.float32),T.astype(np.float32),ik.astype(np.float32),var=var,bb=(y0,x0),lw=lw or float(np.clip(S/230,.55,1.)));return P,V
ANI=dict(sheep=('#fffdf4','#efe7d6','#b9aa92'),lamb=('#ffffff','#f3ecdc','#c0b096'),lion=('#ffd98a','#d9963a','#7c4818'),lioness=('#ffdf9c','#d6a050','#84541f'),deer=('#f0bd7c','#b9763a','#5f3616'),elephant=('#dfe3ec','#9aa4b8','#525a70'),giraffe=('#ffe09a','#d6983e','#7f4d1a'),camel=('#f3cf94','#c08f4e','#6d4820'),ox=('#d99a62','#94582c','#4a2812'),donkey=('#d8d3cc','#948c84','#4e4844'),rabbit=('#f4e6cf','#c2a47c','#77593a'),peacock=('#6fc3f0','#1b62c4','#0c2d6e'),goat=('#f7efe0','#cdbb9d','#7f6b50'),dove=('#ffffff','#eef1fb','#b4bfde'),wolf=('#d9dbe0','#94969f','#4b4c56'),leopard=('#ffdc8c','#d79d3e','#7e5218'))
_AN={}
def beast(g,k,at,sc,yaw=.9,pose={},flip=False,pal=None,**kw):
    key=(k,str(sorted(pose.items())))
    if key not in _AN:_AN[key]=RL.animal(k,pose,curl=1 if k=='sheep' else 0)[:2]
    return solid(g,_AN[key],at,sc,yaw,pal or ANI[k],flip=flip,**kw)
def dove(g,at,sc,yaw=0,roll=0,desc=False,flip=False,pose=None,pitch=.0,pal=None):
    m=RL.animal('dovef',pose or {})[:2];return solid(g,m,at,sc,yaw,pal or ANI['dove'],pitch=pitch,roll=roll,flip=flip,lo=.62,ink=.8)
# ---- 題字 ----
def inscribe(g,t,y=(.082,.196),pal=('#f8edc9','#f3e2ae'),px=None,ribbon=True,x=(.085,.915),cells=4.):
    x0,x1=x;M=(UU>x0)&(UU<x1)&(VV>y[0]+.010*np.sin((UU-.5)*np.pi*1.0)**2*0)&(VV<y[1]);n=len(t);lab=uniq(np.floor((UU-x0)/(x1-x0)*cells));C=pick(g,lab,pal,.02,3);h=y[1]-y[0];px=px or int(min(h*W*.66,(x1-x0-.05)*W/n*.96));im=Image.new('L',(W,int(h*W)),0);d=ImageDraw.Draw(im);sp=min((x1-x0-.05)*W/n,px*1.16);cx=(x0+x1)/2*W-(n-1)*sp/2
    for i,c in enumerate('' if __import__('os').environ.get('NOINS') else t): d.text((cx+i*sp,h*W*.5),c,font=F_(px),fill=255,anchor='mm')
    a=np.asarray(im,np.float32)/255;ik=np.zeros((H,W),np.float32);yy=int(H-y[1]*W);ik[yy:yy+a.shape[0]]=a*.96;b=np.minimum(np.minimum(UU-x0,x1-UU),np.minimum(VV-y[0],y[1]-VV));ik=np.maximum(ik,.8*ss(.0022/BK,.0012/BK,np.abs(b-.0095/BK)));g.lay(M,lab,C,np.full((H,W),1.02,np.float32),ik,obj=9100,var=.5)
def base(g,pal=('#7a1f2c','#93283a','#5d1522'),y=.066,y1=.205):
    M=INN&(VV<y1);lab=uniq(np.floor(UU/.09),np.floor(VV/.06));g.lay(M,lab,pick(g,lab,pal,.05,2),obj=9050)
