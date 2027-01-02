"""小屋第二部分：壁爐、煙囪、臺階、門、窗板、雜物、家具。每一組各有名字，島上照進度開關"""
from house import *
RC=pickle.load(open('out/props.pkl','rb'));PR=RC['P'];RC=RC['R']
def prop(k): P,N,U,T,C,M=PR[k];return G(P.copy(),U.copy(),T.copy(),C.copy(),M.copy(),N.copy())
def place(n,k,t,ry=0,rx=0,rz=0,s=1.,col=None):
    g=prop(k);g.tf(RY(ry)@RX(rx)@RZ(rz),t,s)
    if col is not None: g.col(col)
    q=(n,'A');PL[q]=PL[q].add(g) if q in PL else g;return g
def drop(n,k,x,z,y=F,ry=0,rx=0,rz=0,s=1.,col=None,sink=.004):
    """放到地上：最低點貼著 y"""
    g=prop(k);g.tf(RY(ry)@RX(rx)@RZ(rz),(0,0,0),s);g.P+=[x,y-sink-g.P[:,1].min(),z]
    if col is not None: g.col(col)
    q=(n,'A');PL[q]=PL[q].add(g) if q in PL else g;return g
def atl(n,g,tile,ang=45):
    if g.N is None: g.norms(ang)
    g.uv(RC[tile]);q=(n,'A');PL[q]=PL[q].add(g) if q in PL else g;return g
def stone(n,c,w,h,d,bev=.02,rough=.008,col=(1,1,1),ry=0,seg=(2,2,2)):
    g=box(w,h,d,bev,seg,1,(0,0));o=R.random(2);r=max(1.,np.ptp(g.U,0).max());g.U=(g.U-g.U.min(0))/r*.62;g.U=np.clip(g.U+o*(.96-np.ptp(g.U,0))+.02,.01,.99);sd=int(R.integers(999));g.P+=(noise(g.P,7,sd)[:,None]*1.4+noise(g.P,21,sd+3)[:,None]*.5)*rough*np.stack([g.P[:,0]/w,g.P[:,1]/h,g.P[:,2]/d],1)*2;g.col(np.array([1,1-.05*R.random(),1-.14*R.random()])*(.78+.34*R.random())*np.array(col));g.tf(RY(ry),c);return atl(n,g,'stn',50)
# ---------- 壁爐 ----------
zf=-ZI+.50;ym=1.16                                   # 爐口前緣、樑下緣
for a,b in ((HX0,HX0+.27),(HX1-.27,HX1)):
    y=F
    for k,h in enumerate((.26,.22,.24,.20,.10)):
        o=.012*R.normal();w=b-a+.03*(k%2);stone('hs',((a+b)/2+o,y+h/2,-ZI+.235+.01*R.normal()),w,h-.006,.50+.03*R.random(),col=(.96,.93,.9));y+=h
beam('hsw',[HX0-.10,ym+.085,zf-.13],[HX1+.10,ym+.085,zf-.13],.27,.19,c=OLD*.75,bev=.018,rough=.014,seg=8)
beam('hsw',[HX0-.16,ym+.20,zf-.165],[HX1+.16,ym+.20,zf-.165],.36,.045,c=OLD*.9,bev=.008,rough=.006,seg=8)   # 爐臺
stone('hs',((HX0+HX1)/2,F+.028,-ZI+.40),HX1-HX0+.18,.056,.82,bev=.016,rough=.004,seg=(6,1,3),col=(.72,.68,.64))
# 爐膛裡燻黑的底與側
def soot(u,v): return np.stack([HX0+.27+(HX1-HX0-.54)*u,F+.05+v*1.02,np.full_like(u,-ZI+.035)+.01*noise(np.stack([u*6,v*6,0*u],1),1.5,4)],1),np.stack([u*.6+.2,v*.6+.2],1)
g=grid(8,8,soot);orient(g,[0,0,1]);g.C=(np.array([.10,.085,.075])*(.8+.9*np.clip(np.abs(g.U[:,:1]-.5)*2,0,1)**2)+.02);atl('hs',g,'stn',60)
# 煙罩：往上收，穿過屋頂
def hood(y0,y1,w0,w1,d0,d1,n,x0=None,x1=None,flip=False):
    c0=(HX0+HX1)/2 if x0 is None else x0;c1=c0 if x1 is None else x1
    def f(u,v): # u 繞三面：左側、前、右側
        w=(w0+(w1-w0)*v)/2;d=d0+(d1-d0)*v;c=c0+(c1-c0)*v;t=u*3;x=np.where(t<1,c-w,np.where(t<2,c-w+2*w*(t-1),c+w));z=np.where(t<1,-ZI+d*t,np.where(t<2,-ZI+d,-ZI+d*(3-t)));return np.stack([x,y0+(y1-y0)*v,z],1),np.stack([(x+z)/2.1,(y0+(y1-y0)*v)/2.1],1)
    g=grid(24,n,f);orient(g,[0,0,1]);return g
g=hood(ym+.22,2.62,1.62,.86,.46,.40,10);g.add(hood(2.62,roofY(2.0)+.30,.86,.78,.40,.40,6));g.M=np.clip(1.15+1.1*noise(g.P,1.3,61),0,1);y=g.P[:,1];g.C=((1-.45*np.exp(-(y-ym-.2)/.22)-.10*noise(g.P,2,62))[:,None])*np.ones(3);g.P+=wob(g.P,.016,9);put('hsp',g,'S',50)
# 屋頂上的煙囪
cx,cz=(HX0+HX1)/2,-2.02
def stack(w,d,y0,y1,nm='hsc',M0=.25):
    def f(u,v): t=u*4;x=np.select([t<1,t<2,t<3],[-w/2+w*t,np.full_like(t,w/2),w/2-w*(t-2)],np.full_like(t,-w/2));z=np.select([t<1,t<2,t<3],[np.full_like(t,d/2),d/2-d*(t-1),np.full_like(t,-d/2)],-d/2+d*(t-3));return np.stack([cx+x,y0+(y1-y0)*v,cz+z],1),np.stack([u*2*(w+d)/2.1+.13,(y0+(y1-y0)*v)/2.1+.3],1)
    g=grid(24,8,f);orient(g.cp() if 0 else g,[0,0,0]);a,b,c=(g.P[g.T[:,i]] for i in range(3));nn=np.cross(b-a,c-a);ce=(a+b+c)/3-[cx,0,cz]
    if (nn*ce).sum()<0: g.T=g.T[:,::-1]
    g.M=np.clip(M0+1.2*noise(g.P,1.2,71),0,1);g.C=(1-.35*np.clip((g.P[:,1]-y1+.35)/.35,0,1))[:,None]*np.ones(3);g.P+=wob(g.P,.012,13);put(nm,g,'S',40)
CHY=5.02;stack(.80,.62,2.55,CHY)
for k,(w,d,h,y) in enumerate(((.94,.76,.07,CHY+.03),)): 
    for sx,sz,ww,dd in ((0,.27,.94,.22),(0,-.27,.94,.22),(-.36,0,.22,.34),(.36,0,.22,.34)): stone('hsk',(cx+sx,y,cz+sz),ww,h,dd,col=(.85,.82,.78))
for sx in (-.33,.33):
    for sz in (-.24,.24): stone('hsk',(cx+sx,y+.13,cz+sz),.16,.20,.16,col=(.8,.77,.72))
stone('hsk',(cx,y+.26,cz),1.0,.06,.82,col=(.85,.82,.78),seg=(4,1,3))
# ---------- 只用來擋光的牆與屋頂（不畫出來）：放在牆的正中間，屋裡的牆腳才不會漏光 ----------
def quad(n,p): g=G(p,[[.5,.5]]*4,[[0,1,2],[0,2,3]]);g.norms(10);k=(n,'X');PL[k]=PL[k].add(g) if k in PL else g
def shw(side,d,l):
    ops=sorted([v[1:5] for v in OP.values() if v[0]==side]);f=(lambda a,y:[a,y,d]) if side in 'NS' else (lambda a,y:[d,y,a]);top=(lambda a:roofY(d)+.24) if side in 'NS' else (lambda a:roofY(a)+.24)
    xs=[-l]
    def rdg(a,b): # 山牆：橫跨屋脊的那一段，補上屋脊下的三角形，不然月光會從那裡漏進來
        if side in 'EW' and a<0<b: g=G([f(a,top(a)),f(b,top(b)),f(0,top(0))],[[.5,.5]]*3,[[0,1,2]]);g.norms(10);PL[('sx','X')].add(g)
    for a0,a1,y0,y1 in ops:
        quad('sx',[f(xs[-1],-.5),f(a0,-.5),f(a0,top(a0)),f(xs[-1],top(xs[-1]))]);
        if y0>F+.01: quad('sx',[f(a0,-.5),f(a1,-.5),f(a1,y0),f(a0,y0)])
        quad('sx',[f(a0,y1),f(a1,y1),f(a1,top(a1)),f(a0,top(a0))]);rdg(xs[-1],a0);rdg(a0,a1);xs.append(a1)
    if side in 'EW' and xs[-1]<0<l: quad('sx',[f(xs[-1],-.5),f(0,-.5),f(0,top(0)),f(xs[-1],top(xs[-1]))]);xs.append(0)
    quad('sx',[f(xs[-1],-.5),f(l,-.5),f(l,top(l)),f(xs[-1],top(xs[-1]))])
shw('S',2.66,3.56);shw('N',-2.66,3.56);shw('W',-3.56,2.66);shw('E',3.56,2.66)
rp=lambda x,z,h=.11:[x,YE+SL*Zo+RH/CO+h-SL*abs(z),z];EX,EZ=4.08,3.40
quad('sx',[rp(-EX,0),rp(EX,0),rp(EX,-EZ),rp(-EX,-EZ)])
h0,h1,h2,h3=HOLE[0]-.02,HOLE[1]+.02,HOLE[2]-.02,HOLE[3]+.02
for q in ((-EX,h0,0,EZ),(h1,EX,0,EZ),(h0,h1,0,h2),(h0,h1,h3,EZ)): quad('sx',[rp(q[0],q[2]),rp(q[1],q[2]),rp(q[1],q[3]),rp(q[0],q[3])])
quad('sy',[rp(h0,h2),rp(h1,h2),rp(h1,h3),rp(h0,h3)])
# 屋面板上面墊一層深色的底，從屋裡往上看，板縫裡不會透出天空
def under(n,x0,x1,z0,z1,sz):
    g=face(lines([x0,x1],.6),lines([z0,z1],.5),[],lambda a,b:np.stack([a,YE+SL*Zo+RH/CO+.030-SL*b,sz*b],1),[0,-1,-sz*SL]);g.U[:]=.5;g.C[:]=[.16,.075,.045];g.norms(60);atl(n,g,'wht')
under('ru',-EX,EX,0,EZ-.1,-1);under('ru',-EX,h0+.06,0,EZ-.1,1);under('ru',h1-.06,EX,0,EZ-.1,1);under('ru',h0+.06,h1-.06,0,h2,1);under('ru',h0+.06,h1-.06,h3,EZ-.1,1);under('rv',h0,h1,h2,h3,1)
# 鍋架鐵條、鉤
b=tube([[HX0+.27,ym-.10,-ZI+.27],[HX1-.27,ym-.10,-ZI+.27]],.010,7,(.1,.9));b.M[:]=.8;b.norms(60);b.col(.5);atl('hs',b,'irn')
# ---------- 臺階、門檻 ----------
for sz in (1,-1):
    stone('st',(-1.6,F-.055,sz*(Zo-.055)),1.22,.13,.27,bev=.018,rough=.005,seg=(5,1,2),col=(.9,.87,.82));stone('st',(-1.6,.012,sz*(Zo+.24)),1.55,.10,.52,bev=.02,rough=.007,seg=(5,1,2),col=(.86,.83,.78))
# ---------- 門：鉸鏈在原點，往 +x 1.02 公尺 ----------
def leaf(n,W,H,np_,c,th=.036,miss=(),new=(),ledge=(.16,.5,.84),strap=True,ring=True,ins=-1):
    ws=np.array([1+.25*R.normal()*.5 for _ in range(np_)]);ws=ws/ws.sum()*W;x=0
    for i,w in enumerate(ws):
        h0=0;h1=H
        if i in miss: h1=H*.38
        if not(i in miss and miss[i]==0) if isinstance(miss,dict) else i not in miss: 
            beam(n,[x+w/2,h0+.004*R.random(),0],[x+w/2,h1-.006*R.random(),0],w-.006,th,c=NEW if i in new else c,bev=.004,rough=.002,ups=(0,0,1),seg=6)
        x+=w
    for v in ledge: beam(n,[.03,H*v,ins*(th/2+.014)],[W-.03,H*v,ins*(th/2+.014)],.03,.11,c=np.array(c)*.92,bev=.004,rough=.002,seg=3)
    if strap:
        for v in (ledge[0],ledge[-1]):
            b=box(W*.72,.045,.006,.002,(6,1,1),1,(0,0));b.U=np.stack([b.P[:,0]/W*.9+.5,b.P[:,1]/.045*.12+.45],1);b.tf(None,(W*.36-.01,H*v,-ins*(th/2+.004)));b.M[:]=.8;b.col([.55,.5,.46]);atl(n,b,'irn',30);k=tube([[0,H*v-.05,-ins*.010],[0,H*v+.05,-ins*.010]],.013,8,(.2,.2));k.M[:]=.8;k.col([.5,.46,.42]);k.norms(50);atl(n,k,'irn')
    if ring:
        for s in (-ins,ins): a=np.linspace(0,2*np.pi,17);q=tube(np.stack([W-.085+.036*np.sin(a),1.02-.036-.0*a+.036*np.cos(a),0*a+s*(th/2+.016)],1),.0052,6,(.5,.1),cap=False);q.add(box(.05,.11,.006,.002).tf(None,(W-.085,1.02,s*(th/2+.003))));q.U=np.clip(q.U*.3+.5,.02,.98);q.M[:]=.8;q.col([.6,.52,.42]);q.norms(50);atl(n,q,'irn')
leaf('df',1.025,2.02,5,OLD*.95);leaf('dg',1.025,2.02,5,OLD*.95,miss=(2,));leaf('dk',1.025,2.02,5,OLD*.85)
leaf('sh',.40,.90,3,OLD*1.05,th=.024,ledge=(.18,.82),ring=False);leaf('sn',.40,.90,3,OLD*1.05,th=.024,ledge=(.18,.82),ring=False,new=(1,))
beam('dp',[0,0,0],[0,2.02,0],.20,.036,c=NEW,bev=.004,rough=.002,ups=(0,0,1),seg=6)   # 補上去的那塊新門板
# ---------- 雜物 ----------
def pile(n,L):
    for a in L: drop(n,*a[:3],**(a[3] if len(a)>3 else {}))
pile('j0',[('bp1',1.15,.85,dict(ry=.5)),('bp4',.55,1.35,dict(ry=1.2)),('bp5',1.65,1.45,dict(ry=-.6)),('bp6',.75,.45,dict(ry=2.2,rx=.1)),('bp8',1.25,1.62,dict(ry=.3,rx=.12)),('shard',.62,1.62,dict(s=.8))])
pile('j1',[('crate',-2.70,1.55,dict(ry=.25)),('urn2',-2.35,.98,dict(rz=1.45,ry=.7,s=1.1)),('wicker',-2.95,1.02,dict(rx=.9,ry=1.1)),('bka',-2.3,1.72,dict(ry=2)),('bp5',-2.62,1.95,dict(ry=.1))]);place('j1','crate',(-2.78,F+.345,1.62),ry=.55,rz=.04,s=.82)
pile('j2',[('tiler',.35,-.55,{}),('tiler',-.10,-.15,dict(ry=2.2,s=.8)),('rockb',.05,-.95,dict(ry=.6)),('rockb',.72,-.18,dict(ry=2.6,s=.7)),('bp4',.1,.05,dict(ry=.9,rz=.1)),('bkb',.62,-.85,dict(ry=.4)),('brc',-.35,-.72,dict(ry=1.9))])
pile('j3',[('bp3',-1.72,-1.95,dict(ry=.25,rx=-.25)),('bp6',-1.25,-1.55,dict(ry=.8)),('log',-1.55,-1.72,dict(ry=.15,s=(.42,.62,.62))),('bra',-2.15,-1.45,dict(ry=1.3)),('urn',-2.28,-2.0,dict(ry=1)),('stool',-1.05,-1.95,dict(rx=1.5,ry=.5))])
pile('j4',[('bra',2.55,-1.15,dict(ry=.4)),('brb',2.85,-.75,dict(ry=2.1)),('brc',2.35,-1.62,dict(ry=1.1)),('bkc',2.65,-1.45,dict(ry=.3)),('bka',2.95,-1.25,dict(ry=1.9)),('bp8',2.75,-1.95,dict(ry=.2,rx=-1.15)),('shard',2.25,-.72,dict(s=.7,ry=2))])
pile('j5',[('urn',-2.92,-.62,dict(ry=.4,rz=.06)),('shard',-2.45,-.45,dict(ry=.7)),('urn2',-2.95,-1.02,dict(ry=.4)),('bkb',-2.55,-.95,dict(ry=2.4)),('plate',-2.28,-.78,dict(rx=.35,ry=1)),('candle',-2.62,-.2,dict(rz=1.5,ry=.5))])
# 壁爐裡本來的灰燼與鳥窩，生火後的柴
pile('hc',[('bka',1.15,-2.05,dict(y=F+.055,ry=.4,s=.8,col=.35)),('bkb',1.45,-2.0,dict(y=F+.055,ry=1.9,s=.8,col=.3)),('tiler',1.28,-1.85,dict(y=F+.055,s=.42,ry=.5)),('bkc',1.35,-2.15,dict(y=F+.09,ry=.9,s=.7,col=.4))])
for k,(x,z,ry,y,s) in enumerate(((1.30,-2.02,.12,.09,1),(1.28,-2.14,-.10,.09,.95),(1.34,-2.07,.95,.17,.9),(1.24,-2.06,-.8,.18,.85))): drop('hl','log',x,z,y=F+y-.03,ry=ry,rx=k*1.3,s=(.19*s,.34,.34),col=(.55,.42,.32) if k<2 else (.42,.33,.26))
# ---------- 家具 ----------
bx,bz=2.74,-1.24                                     # 床：靠東牆，頭朝北
for sx in (-1,1):
    for z,h in ((-.97,.86),(.97,.52)): beam('f0',[bx+sx*.44,F,bz+z],[bx+sx*.44,F+h,bz+z],.075,.075,c=OLD*1.15,bev=.010,rough=.004,ups=(0,0,1))
    beam('f0',[bx+sx*.44,F+.30,bz-.97],[bx+sx*.44,F+.30,bz+.97],.045,.15,c=OLD*1.15)
for z,y in ((-.97,.30),(.97,.30),(-.97,.58),(-.97,.76),(.97,.45)): beam('f0',[bx-.44,F+y,bz+z],[bx+.44,F+y,bz+z],.04,.12 if y<.4 else .09,c=OLD*1.15)
place('f0','matt',(bx,F+.40,bz));place('f0','pill',(bx,F+.515,bz-.68),rx=-.10);place('f0','blan',(bx,F+.385,bz+.02))
place('f1','table',(.55,F,1.35),s=(.80,1.30,1.02));drop('f1','stool',.28,.72,ry=.12);drop('f1','stool',1.05,2.02,ry=3.0);tb=F+.549*1.30
drop('f1','pot',.92,1.38,y=tb,ry=.5);drop('f1','plate',.30,1.28,y=tb,ry=.8);drop('f1','bowl',.34,1.28,y=tb+.018,ry=.3,s=.95);drop('f1','spoon',.10,1.42,y=tb,ry=.5);drop('f1','candle',.64,1.20,y=tb);drop('f1','urn2',1.14,1.20,y=tb,s=.72,ry=1)
place('f2','chestb',(2.62,F,.52),ry=-.0);PL[('f2l','A')]=prop('chestl')
place('f3','rugm',(.42,F+.004,-.62),ry=np.pi/2+.03)
place('f4','lantern',(-.62,2.60-.60,.35))
# 爐邊：銅鍋掛在鐵條上、水罐、柴
g=place('f5','brass',(1.30,F+.50,-2.13),s=.92);
for s in (-1,1): t=np.linspace(0,1,7);q=tube(np.stack([1.30+s*.155*(1-t),F+.60+t*(ym-.10-F-.60),-2.13+0*t],1),.0045,5,(.1,.5));q.M[:]=.8;q.col(.5);q.norms(60);atl('f5',q,'irn')
drop('f5','urn',2.28,-2.10,ry=.5,s=.9)
for k in range(5): drop('f5','logl',.28+(k%3)*.10-.05*(k//3),-2.05+.0*k,y=F+.095*(k//3),ry=np.pi/2+.05*R.normal(),rx=k,s=(.17,.32,.32),col=(.9,.78,.62))
# 牆上的層架：西牆北段
for y in (1.25,1.66): beam('f6',[-XI+.14,y,-1.85],[-XI+.14,y,-.90],.24,.035,c=OLD*1.1,bev=.004,ups=(0,1,0))
for z in (-1.70,-1.05):
    for y in (1.25,1.66): beam('f6',[-XI+.02,y-.20,z],[-XI+.22,y-.02,z],.035,.04,c=OLD,bev=.004)
yy=1.25+.0175;drop('f6','urn2',-XI+.15,-1.68,y=yy,s=.95);drop('f6','bowl',-XI+.14,-1.42,y=yy);drop('f6','bowl',-XI+.14,-1.42,y=yy+.03,ry=1.2);drop('f6','pot',-XI+.15,-1.12,y=yy,ry=1.5,s=.9);yy=1.66+.0175;drop('f6','plate',-XI+.10,-1.62,y=yy,rz=-1.35,ry=.0);drop('f6','urn2',-XI+.14,-1.32,y=yy,s=.72,ry=2);drop('f6','jar',-XI+.14,-1.03,y=yy,s=.8,ry=2.4)
# 一直在屋裡的：靠在門邊的掃把與鎚子（拿走後不見）
g=prop('broom');g.tf(RZ(.10)@RY(.4),(-2.52,F+.46,2.16));g.tf(RX(0));PL[('tb','A')]=g
g=prop('hammer');g.tf(RY(.7)@RZ(1.5708)@RX(1.57),(0,0,0));g.P+=[-3.285-g.P[:,0].min(),1.22,.62];PL[('th','A')]=g
if __name__=='__main__':
    t=0
    for (n,m),g in PL.items():
        if g.N is None: g.norms(45)
        t+=len(g.T)
    print('合計',t,len(PL),'組');pickle.dump({k:(g.P,g.N,g.U,g.T,g.C,g.M) for k,g in PL.items()},open('out/house1.pkl','wb'))
    for (n,m),g in PL.items(): print(n,m,len(g.P),len(g.T),end='｜')
