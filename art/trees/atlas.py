# 枝葉圖集：4x4 格，每格 512；先以 1024 畫再縮小。a_leaf：顏色與透明；a_leafn：法線與遮蔽
import numpy as np,cv2,math,cairocffi as cairo
D='/home/claude/dl/';C=1024
rng=np.random.default_rng(11)
def rd(p): return cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB)
def comps(im,th,minA,box=None):
    if box: im=im[box[1]:box[3],box[0]:box[2]]
    m=(im.max(2)>th).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));n,L,S,cen=cv2.connectedComponentsWithStats(m);out=[]
    for i in range(1,n):
        x,y,w,h,a=S[i]
        if a<minA: continue
        k=(L[y:y+h,x:x+w]==i).astype(np.uint8);c=im[y:y+h,x:x+w].copy()
        # 收掉黑邊，再把邊緣顏色往外推
        k2=cv2.erode(k,np.ones((3,3),np.uint8),iterations=2);col=cv2.inpaint(c,(1-k2).astype(np.uint8),5,cv2.INPAINT_TELEA)
        out.append((col,cv2.GaussianBlur(k.astype(np.float32),(0,0),1.0)))
    return out
def upright(col,m,flip=False):
    ys,xs=np.nonzero(m>.5);P=np.stack([xs,ys],1).astype(np.float32);c=P.mean(0);u,s,vt=np.linalg.svd(P-c,full_matrices=False);ax=vt[0]
    if ax[1]>0: ax=-ax
    if flip: ax=-ax
    a=math.degrees(math.atan2(ax[0],-ax[1]));L=int(np.hypot(*m.shape))+20;M=cv2.getRotationMatrix2D((float(c[0]),float(c[1])),a,1);M[:,2]+=L/2-c
    q=cv2.warpAffine(col,M,(L,L),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);k=cv2.warpAffine(m,M,(L,L),flags=cv2.INTER_CUBIC)
    ys,xs=np.nonzero(k>.4);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1;return q[y0:y1,x0:x1],np.clip(k[y0:y1,x0:x1],0,1)
isl=[(c,m) for c,m in comps(rd(D+'p_models-nature-2/island_tree_01/2k/textures/island_tree_01_leaves_diff_2k.jpg'),26,9000)]
sea=[upright(c,m) for c,m in comps(rd(D+'p_models-nature-5/searsia_lucida/2k/textures/searsia_lucida_diff_2k.jpg'),40,9000,(60,20,1240,840))]
print('leaves',len(isl),len(sea),[m.shape for _,m in isl][:9])
class Cell:
    def __init__(s): s.c=np.zeros((C,C,3),np.float32);s.a=np.zeros((C,C),np.float32);s.n=np.zeros((C,C,2),np.float32);s.o=np.ones((C,C),np.float32)
    def shade(s,m,k,r,dy):
        b=cv2.GaussianBlur(m,(0,0),r);b=np.roll(b,dy,0);s.o*=1-k*b
    def put(s,col,m,base,ang,L,gain=(1,1,1),tilt=(0,0),fold=.35,wid=1.0,sh=.45):
        h,w=m.shape;sc=L/h;ca,sa=math.cos(ang),math.sin(ang)
        # 葉基在圖的下緣中央；ang=0 朝上
        A=np.array([[ca*sc*wid,-sa*sc,0],[sa*sc*wid,ca*sc,0]],np.float32);A[:,2]=np.array(base)-A[:,:2]@np.array([w/2,h-1])
        cr=(A@np.array([[0,w,0,w],[0,0,h,h],[1,1,1,1]],np.float32));x0=max(0,int(cr[0].min())-46);x1=min(C,int(cr[0].max())+46);y0=max(0,int(cr[1].min())-46);y1=min(C,int(cr[1].max())+54)
        if x1<=x0 or y1<=y0: return
        A=A.copy();A[0,2]-=x0;A[1,2]-=y0;Z=(x1-x0,y1-y0);full=(s.c,s.a,s.n,s.o);R_=np.s_[y0:y1,x0:x1];s.c,s.a,s.n,s.o=s.c[R_],s.a[R_],s.n[R_],s.o[R_]
        k=cv2.warpAffine(m,A,Z,flags=cv2.INTER_AREA);q=cv2.warpAffine(col.astype(np.float32)/255,A,Z,flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        k=np.clip(k,0,1);s.shade(k,sh,14,8)
        X=np.tile(np.linspace(-1,1,w,dtype=np.float32),(h,1));fx=cv2.warpAffine(X,A,Z,flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        g=np.array(gain,np.float32)*(1-.14*np.abs(fx)[...,None]);k3=k[...,None];s.c=s.c*(1-k3)+q*g*k3;s.a=np.maximum(s.a,k)
        f=np.tanh(fx*3)*fold;nx=tilt[0]+f*ca;ny=tilt[1]+f*sa;s.n=s.n*(1-k3)+np.stack([nx,-ny],-1)*k3;s.o=s.o*(1-k)+k
        for F_,v in zip(full,(s.c,s.a,s.n,s.o)): F_[R_]=v
        s.c,s.a,s.n,s.o=full
    def cairo(s,f,sh=.4,r=12,n=(0,0)):
        S=cairo.ImageSurface(cairo.FORMAT_ARGB32,C,C);x=cairo.Context(S);f(x);S.flush();b0=np.frombuffer(S.get_data(),np.uint8).reshape(C,C,4);al0=b0[...,3];ys=np.flatnonzero(al0.any(1));xs=np.flatnonzero(al0.any(0))
        if not len(ys): return
        R_=np.s_[max(0,ys[0]-40):ys[-1]+42,max(0,xs[0]-40):xs[-1]+40];b=b0[R_].astype(np.float32)/255;k=b[...,3];q=b[...,2::-1];full=(s.c,s.a,s.n,s.o);s.c,s.a,s.n,s.o=s.c[R_],s.a[R_],s.n[R_],s.o[R_]
        if sh: s.shade(k,sh,r,6)
        k3=k[...,None];s.c=s.c*(1-k3)+q;s.a=np.maximum(s.a,k);s.n=s.n*(1-k3)+np.array(n,np.float32)*k3;s.o=s.o*(1-k)+k
        for F_,v in zip(full,(s.c,s.a,s.n,s.o)): F_[R_]=v
        s.c,s.a,s.n,s.o=full
def stem(cell,pts,w0,w1,col):
    def f(x):
        x.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(len(pts)-1):
            t=i/(len(pts)-1);x.set_line_width(w0+(w1-w0)*t);x.set_source_rgb(*[c*(1-.15*t) for c in col]);x.move_to(*pts[i]);x.line_to(*pts[i+1]);x.stroke()
    cell.cairo(f,.35,8)
def curve(p0,ang,L,bend,n=24):
    P=[p0]
    for i in range(n): a=ang+bend*(i/n);P.append((P[-1][0]+math.sin(a)*L/n,P[-1][1]-math.cos(a)*L/n))
    return P
def twig(leaves,n,Lf,gain,spread,seed,stemc=(.33,.27,.17),wid=1.0,branches=3,var=.16):
    r=np.random.default_rng(seed);c=Cell();main=curve((C/2+r.uniform(-40,40),C-14),r.uniform(-.12,.12),C*.80,r.uniform(-.5,.5));S=[(main,1.0)]
    for b in range(branches):
        t=.10+.66*(b+.5)/branches+r.uniform(-.04,.04);i=int(t*24);s=1 if b%2 else -1;a=math.atan2(main[i+1][0]-main[i][0],-(main[i+1][1]-main[i][1]));S.append((curve(main[i],a+s*r.uniform(.55,.95),C*r.uniform(.34,.50)*(1.15-t*.5),-s*r.uniform(.1,.5)),.8))
    I=[]
    for q,(P,k) in enumerate(S):
        m=n if q==0 else int(n*.62)
        for j in range(m):
            t=(j+.8)/m;i=min(23,int(t*24));a=math.atan2(P[i+1][0]-P[i][0],-(P[i+1][1]-P[i][1]));s=1 if j%2 else -1;last=j==m-1
            I.append((P[min(24,i+1)] if last else P[i],a+(0 if last else s*r.uniform(*spread)),Lf*k*r.uniform(.78,1.2)*(1.05-.3*t),r.random()))
    r.shuffle(I);h=len(I)//2
    def leafs(J,dk):
        for p,a,L,u in J:
            col,m=leaves[int(u*len(leaves))%len(leaves)];v=1+r.uniform(-var,var);w=r.uniform(-.07,.07);c.put(col,m,p,a,L,[gain[0]*v*(1+w)*dk,gain[1]*v*dk,gain[2]*v*(1-w)*dk],(r.uniform(-.5,.5),r.uniform(-.5,.5)),.32,wid*r.uniform(.8,1.05))
    leafs(I[:h],.80)
    for P,k in S[::-1]: stem(c,P,11*k,4,stemc)
    leafs(I[h:],1.0);return c
def blossom(seed,leaves):
    """杏花：五瓣、瓣端微缺、花心深紅、花絲頂著黃藥"""
    r=np.random.default_rng(seed);c=Cell();main=curve((C/2,C-14),r.uniform(-.1,.1),C*.82,r.uniform(-.5,.5));S=[main]
    for b in range(6):
        i=int((.10+.64*(b+.5)/6)*24);s=1 if b%2 else -1;a=math.atan2(main[i+1][0]-main[i][0],-(main[i+1][1]-main[i][1]));S.append(curve(main[i],a+s*r.uniform(.6,1.0),C*r.uniform(.30,.46),-s*r.uniform(.1,.4)))
    for P in S[::-1]: stem(c,P,12,5,(.30,.19,.14))
    F=[]
    for P in S:
        m=12 if P is main else 8
        for j in range(m):
            t=(j+.9)/m;i=min(23,int(t*24));F.append((P[i+1][0]+r.uniform(-46,46),P[i+1][1]+r.uniform(-46,46),r.uniform(44,66)))
    r.shuffle(F)
    for q in range(7):
        col,m=leaves[q%len(leaves)];P=S[r.integers(len(S))];i=int(r.integers(12,24));c.put(col,m,P[i],r.uniform(-1.6,1.6),r.uniform(90,140),[1.0,1.15,.7],(r.uniform(-.4,.4),r.uniform(-.4,.4)),.3,.8)
    for x0,y0,R in F:
        ro=r.uniform(0,6.28);sq=r.uniform(.62,1);dirr=r.uniform(0,6.28);tn=r.uniform(.0,1);bud=r.random()<.16
        def f(x):
            x.translate(x0,y0);x.rotate(dirr);x.scale(1,sq);x.rotate(ro)
            if bud:
                x.scale(.5,.62);g=cairo.RadialGradient(0,0,2,0,0,R);g.add_color_stop_rgb(0,.98,.72,.78);g.add_color_stop_rgb(1,.86,.42,.54);x.set_source(g);x.arc(0,0,R,0,7);x.fill();return
            for i in range(5):
                x.save();x.rotate(i*2*math.pi/5+r.uniform(-.06,.06));p=lambda:(x.move_to(0,0),x.curve_to(-R*.62,-R*.28,-R*.60,-R*.98,-R*.10,-R*1.02),x.line_to(0,-R*.90),x.line_to(R*.10,-R*1.02),x.curve_to(R*.60,-R*.98,R*.62,-R*.28,0,0));p()
                g=cairo.LinearGradient(0,0,0,-R);g.add_color_stop_rgb(0,.93,.44,.55);g.add_color_stop_rgb(.28,.985,.80-.05*tn,.855-.05*tn);g.add_color_stop_rgb(1,1.0,.955-.06*tn,.965-.04*tn);x.set_source(g);x.fill_preserve();x.set_line_width(1.6);x.set_source_rgba(.80,.50,.60,.42);x.stroke()
                x.set_line_width(1);x.set_source_rgba(.85,.52,.62,.30)
                for k in (-.24,0,.24): x.move_to(0,-R*.2);x.line_to(k*R,-R*.82);x.stroke()
                x.restore()
            for i in range(16):
                a=i*2.4;l=R*r.uniform(.24,.46);x.set_line_width(1.8);x.set_source_rgb(.98,.86,.88);x.move_to(0,0);x.line_to(math.cos(a)*l,math.sin(a)*l);x.stroke();x.set_source_rgb(.93,.72,.22);x.arc(math.cos(a)*l,math.sin(a)*l,3.4,0,7);x.fill()
            x.set_source_rgb(.72,.80,.38);x.arc(0,0,R*.07,0,7);x.fill()
        c.cairo(f,.5,11,(r.uniform(-.55,.55),r.uniform(-.55,.55)))
    return c
def frond(col,m,ang,L,gain,cells=1):
    """藍花楹的複葉：整片實拍葉擺進格子"""
    c=Cell();c.put(col,m,(C/2,C-10),ang,L,gain,(0,0),.10,1.0,0);return c
def cyp(seed):
    r=np.random.default_rng(seed);c=Cell()
    def sp(P0,a,L,w,dep,lt):
        n=18;P=curve(P0,a,L,r.uniform(-.25,.25),n)
        def f(x):
            x.set_line_cap(cairo.LINE_CAP_ROUND)
            for i in range(n):
                t=i/n;x.set_line_width(w*(1-.55*t));k=lt*(.72+.55*t);x.set_source_rgb(.165*k,.265*k,.115*k);x.move_to(*P[i]);x.line_to(*P[i+1]);x.stroke()
                # 鱗葉
                b=math.atan2(P[i+1][0]-P[i][0],-(P[i+1][1]-P[i][1]))
                for s in (-1,1):
                    x.set_line_width(w*.55*(1-.5*t));x.set_source_rgb(.20*k,.33*k,.14*k);x.move_to(*P[i]);x.line_to(P[i][0]+math.sin(b+s*.6)*w*.95,P[i][1]-math.cos(b+s*.6)*w*.95);x.stroke()
        c.cairo(f,.30,7,(r.uniform(-.45,.45),r.uniform(-.3,.3)))
        if dep:
            m=[13,8,5][3-dep] if dep<=3 else 13
            for j in range(m):
                t=.10+.84*(j+r.uniform(0,.6))/m;i=min(n-1,int(t*n));b=math.atan2(P[i+1][0]-P[i][0],-(P[i+1][1]-P[i][1]));s=1 if j%2 else -1;sp(P[i],b+s*r.uniform(.30,.62),L*(.56-.26*t)*r.uniform(.8,1.15),w*.80,dep-1,lt*r.uniform(.85,1.2))
    sp((C/2,C-10),r.uniform(-.08,.08),C*.70,14,3,1.25);return c
def palm():
    """棗椰葉：2 格寬；葉軸朝右"""
    W=2048;H=1024;S=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H);x=cairo.Context(S);r=np.random.default_rng(5);N=78;nm=np.zeros((H,W,2),np.float32);x.set_line_cap(cairo.LINE_CAP_BUTT)
    L=[]
    for i in range(N):
        t=(i+.5)/N;X=70+t*(W-190);ln=(H*.46)*(math.sin(math.pi*min(1,.10+.92*t))**.55)*(.92+r.uniform(-.08,.08));an=math.radians(62-40*t+r.uniform(-4,4))
        for s in (-1,1): L.append((X,ln,an,s,t,r.uniform(.8,1.2)))
    r.shuffle(L)
    for X,ln,an,s,t,v in L:
        dx,dy=math.cos(an)*ln,math.sin(an)*ln*s;ex,ey=X+dx,H/2+dy;nx,ny=-dy/ln,dx/ln;w=10.5*(1-.25*t);bx,by=X+dx*.5+nx*r.uniform(-14,14),H/2+dy*.5+ny*r.uniform(-14,14)
        x.move_to(X-nx*w*.55,H/2-ny*w*.55);x.curve_to(bx-nx*w,by-ny*w,bx+dx*.2-nx*w,by+dy*.2-ny*w,ex,ey);x.curve_to(bx+dx*.2+nx*w,by+dy*.2+ny*w,bx+nx*w,by+ny*w,X+nx*w*.55,H/2+ny*w*.55);x.close_path()
        g=cairo.LinearGradient(X,H/2,ex,ey);g.add_color_stop_rgb(0,.30*v,.38*v,.17*v);g.add_color_stop_rgb(.6,.34*v,.45*v,.22*v);g.add_color_stop_rgb(1,.50*v,.52*v,.28*v);x.set_source(g);x.fill();x.set_line_width(2);x.set_source_rgba(.62,.68,.42,.55);x.move_to(X,H/2);x.curve_to(bx,by,bx+dx*.2,by+dy*.2,ex,ey);x.stroke()
    g=cairo.LinearGradient(0,H/2-14,0,H/2+14);g.add_color_stop_rgb(0,.72,.66,.38);g.add_color_stop_rgb(1,.42,.38,.20);x.set_source(g);x.move_to(0,H/2-15);x.line_to(W-60,H/2-2);x.line_to(W-60,H/2+2);x.line_to(0,H/2+15);x.close_path();x.fill()
    S.flush();b=np.frombuffer(S.get_data(),np.uint8).reshape(H,W,4).astype(np.float32)/255;Y=np.linspace(-1,1,H)[:,None];n=np.stack([np.zeros((H,W)),-.35*np.sign(Y)*np.ones((H,W))],-1).astype(np.float32);k=b[...,3];return b[...,2::-1]/np.maximum(k[...,None],1e-3),k,n,np.ones((H,W),np.float32)
jac=[(c,m) for c,m in comps(rd(D+'p_models-nature-3/jacaranda_tree/2k/textures/jacaranda_tree_leaves_diff_2k.jpg'),20,60000)];print('jac',[m.shape for _,m in jac])
def horiz(col,m,left=True):
    """把葉柄轉到下方"""
    if not left: col,m=col[:,::-1],m[:,::-1]
    return np.rot90(col,1).copy(),np.rot90(m,1).copy()
G=[[None]*4 for _ in range(4)]
for i in range(4): G[0][i]=twig(isl,[17,16,18,16][i],172,(1.26,1.40,1.05),(.55,1.2),20+i,wid=.80,branches=6)
for i in range(2): G[1][i]=twig(sea,[16,17][i],148,(.94,1.06,.72),(.5,1.2),40+i,wid=.95,branches=6)
for i in range(2): G[1][2+i]=blossom(60+i,sea)
J=[]
for c,m in jac: J.append((c,m))
J.sort(key=lambda q:-q[1].size)
a,b=horiz(*J[0],True),None
print([q[1].shape for q in J])
G[2][0]=J;G[3][0]=twig(sea,20,112,(.74,.92,.54),(.5,1.3),70,wid=.85,branches=7)
G[3][1]=twig(sea,20,106,(1.10,1.14,.66),(.5,1.3),71,wid=.78,branches=7)
G[2][2]=cyp(80);G[2][3]=cyp(81)
np.save('/tmp/j.npy',np.array([0]))
out=np.zeros((4*C,4*C,3),np.float32);al=np.zeros((4*C,4*C),np.float32);no=np.zeros((4*C,4*C,2),np.float32);oc=np.ones((4*C,4*C),np.float32)
def place(r,c,q,w=1):
    s=np.s_[r*C:(r+1)*C,c*C:(c+w)*C];col,k,n,o=(q.c,q.a,q.n,q.o) if isinstance(q,Cell) else q;out[s]=col;al[s]=k;no[s]=n;oc[s]=o
for r_ in range(4):
    for c_ in range(4):
        if isinstance(G[r_][c_],Cell): place(r_,c_,G[r_][c_])
# 藍花楹：柄在左或右，轉成朝上
def jcell(q,left,L):
    c=Cell();col,m=horiz(*q,left);c.put(col,m,(C/2,C-8),0,min(L,(C-30)/m.shape[1]*m.shape[0]),(1.12,1.18,.86),(0,0),.10,1.0,0);return c
place(2,0,jcell(J[0],True,C-24));place(2,1,jcell(J[1],False,C-24));place(3,2,palm(),2)
# 顏色往透明處外推，避免縮圖時出現黑邊
S=2048;k=cv2.resize(al,(S,S),interpolation=cv2.INTER_AREA);pc=cv2.resize(out*al[...,None],(S,S),interpolation=cv2.INTER_AREA);pn=cv2.resize(np.concatenate([no,oc[...,None]],-1)*al[...,None],(S,S),interpolation=cv2.INTER_AREA)
def dil(p,k):
    q=p.copy();w=k.copy();o=np.zeros_like(p);f=np.zeros_like(k)
    for i in range(9):
        t=np.maximum(w,1e-4)[...,None];need=(f<.5)&(w>.02);o[need]=(q/t)[need];f[need]=1;s=2**i;q=cv2.GaussianBlur(p,(0,0),1.5*s+.5);w=cv2.GaussianBlur(k,(0,0),1.5*s+.5)
    o[f<.5]=p.sum((0,1))/max(k.sum(),1);return o
c=dil(pc,k);n=dil(pn,k);A=np.clip(c,0,1);print('mean colour',[(A[r*512:(r+1)*512,q*512:(q+1)*512][k[r*512:(r+1)*512,q*512:(q+1)*512]>.5].mean(0)).round(3).tolist() for r in range(4) for q in range(4)])
rgba=np.dstack([A[...,::-1]*255,k*255]).round().astype(np.uint8);cv2.imwrite('leaf.png',rgba)
N=np.dstack([np.clip(n[...,2],0,1)*255,np.clip(n[...,1]*.5+.5,0,1)*255,np.clip(n[...,0]*.5+.5,0,1)*255]).round().astype(np.uint8);cv2.imwrite('leafn.png',N)
pv=np.full((S,S,3),(110,80,70),np.float32);pv=pv*(1-k[...,None])+A[...,::-1]*255*n[...,2:3]*k[...,None];cv2.imwrite('leaf_pv.jpg',cv2.resize(pv.clip(0,255).astype(np.uint8),(1400,1400),interpolation=cv2.INTER_AREA))
