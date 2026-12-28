from gbg import *
import time
ALL=np.ones((H,W),bool);RS=np.random.RandomState
BR=('#b07a42','#74481f','#3c2110');WH=('#f8f3e6','#d6cfbf','#857e72');GY=('#dcd8d0','#a29c92','#5a544c');BK=('#7a5234','#46291a','#22130c')
def hpos(A,at,ht,yaw=0,flip=False,sx=1.,h0=1.80,dy=-.125):
    v=np.asarray(A['top'])@ry(yaw).T;return at[0]+(-1 if flip else 1)*v[0]*sx*ht/h0,at[1]+(v[1]+dy)*ht/h0
def fig(g,n,at,ht,pal,hair=BR,hal=None,items={},yaw=0.,flip=False,sx=.90,drop=(),**k):
    P,A=load(n);P=[p for p in P if p[0] not in drop]
    if hal: halo(g,hpos(A,at,ht,yaw,flip,sx),hal.pop('r',.150)*ht/1.4,**hal)
    figure(g,P,at,ht,pal,yaw=yaw,A=A,hair=hair,items=items,flip=flip,sx=sx,**k);return P,A
def per(g,n,ps,at,ht,pal,hair=BR,hal=None,items={},yaw=0.,flip=False,sx=.95,extra=None,**k):
    P,A,T=gperson(n,ps)
    if hal: halo(g,hpos(A,at,ht,yaw,flip,sx,dy=-.10),hal.pop('r',.150)*ht/1.4,**hal)
    ex=[]
    for c,(v,f) in (extra(A) if extra else []): N=np.zeros_like(v);cr=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);[np.add.at(N,f[:,i],cr) for i in range(3)];N=nrm(N);ex.append((c,v.astype(np.float32),f.astype(np.int32),np.where((N[:,2:]<0)&(c!='x_staff'),-N,N).astype(np.float32)))
    figure(g,P,at,ht,pal,yaw=yaw,A=A,hair=hair,items=items,flip=flip,sx=sx,tex=T,extra=ex,**k);return P,A
def tubem(P,r,n=12): return RL.tube(P,r,n)
def holydove(g,c,s,rot=0.,feat=('#ffffff','#eef3fd','#dfe8fa','#fff6dc')):
    rs=RS(4);poly=[];col=[]
    for q in(-1,1):
        C=RL.spl([(0,0,0),(q*.20,.17,0),(q*.46,.22,0),(q*.76,.08,0)],40)
        for n,u0,u1,l0,l1,w,a0,a1 in((11,.16,1.,.60,.52,.085,-2.92,-1.98),(12,.02,.95,.32,.26,.070,-3.2,-2.15),(12,.02,.95,.16,.13,.055,-3.1,-2.2)):
            for i in range(n):
                u=u0+(u1-u0)*i/(n-1);p=C[int(u*39)];l=l0+(l1-l0)*i/(n-1);a=(a0+(a1-a0)*i/(n-1))*q;d=np.array([-np.sin(a),np.cos(a)]);poly.append(leaf_px(c[0]+p[0]*s,c[1]+p[1]*s,l*s,w*s*.62,np.arctan2(d[1],d[0])));col.append(hx(feat[rs.randint(4)])*rs.uniform(.95,1.03))
    for i in range(9): t=(i-4)/4;a=np.pi/2-t*.60;poly.append(leaf_px(c[0]+t*.02*s,c[1]+.10*s,.40*s*(1.05-.1*abs(t)),.030*s,a));col.append(hx(feat[rs.randint(3)]))
    stamp(g,poly,col,vein=.55,var=.5);m=RL.animal('dovef')[:2];V=m[0]-np.median(m[0],0)
    q=np.abs(V[:,0])<.075;f=m[1][q[m[1]].all(1)];solid(g,(V,f),(c[0],c[1]+.03*s),1.75*s,0,('#ffffff','#f2f5fd','#c3cce4'),pitch=1.22,lo=.70,ink=.6,var=.3)
def bird(g,x,y,s,f=1,up=.5):
    c=[hx('#ffffff'),hx('#eef2fc'),hx('#dde6f8')];L=[];K=[]
    for i in range(6): L.append(leaf_px(x+f*.02*s,y+.02*s,s*(.62-.05*i),s*.075,(np.pi/2+f*(.75-.20*i)) if f>0 else (np.pi/2-.75+.20*i)));K.append(c[1+i%2]*.95)
    for a in(-.18,0,.18): L.append(leaf_px(x-f*.24*s,y-.02*s,s*.34,s*.05,(np.pi if f>0 else 0)+a+f*.12));K.append(c[1])
    L.append(leaf_px(x-f*.30*s,y-.03*s,s*.74,s*.13,(0 if f>0 else np.pi)+f*.16));K.append(c[0])
    for i in range(6): L.append(leaf_px(x+f*.03*s,y+.03*s,s*(.66-.055*i),s*.080,(np.pi/2+f*(1.25-.24*i)*1.) if f>0 else (np.pi/2-1.25+.24*i)));K.append(c[i%3])
    stamp(g,L,K,vein=.45,var=.4,lw=.62);hx_=x+f*.40*s;hy=y+.085*s;stamp(g,[leaf_px(hx_,hy-.012*s,s*.12,s*.022,(0 if f>0 else np.pi))],[hx('#f2a63a')],vein=0,lw=.5);M=(np.hypot(UU-hx_+f*.02*s,VV-hy)<s*.082)&INN;g.lay(M,np.ones((H,W),np.int32),c[0],None,(.95*(np.hypot(UU-hx_-f*.015*s,VV-hy-.018*s)<s*.016)).astype(np.float32),var=.3,lw=.55)
def flame(g,x,y,s,cc=(('#ff7a1e','#ff9a34'),('#ffd84e','#ffe98a'))):
    for k,(w,h_) in enumerate(((.30,1.),(.16,.62))):
        t=np.clip((VV-y)/(s*h_),0,1);r=s*w*np.sin(np.pi*t**.62)**.9*(1-.25*t);cx=x+s*.10*np.sin(t*4.4)*t;M=(np.abs(UU-cx)<r)&(VV>y)&(VV<y+s*h_)&INN;g.lay(M,np.ones((H,W),np.int32),hx(cc[k][0])*(1-t[...,None])+hx(cc[k][1])*t[...,None],var=.3)
def polyp(g,pts,pal,lab=None,T=None,ink=None,seed=1,obj=None,var=.8,lw=1.):
    """多邊形（可給片號場）"""
    p=np.array(pts,float);m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.round(np.c_[p[:,0]*W,H-p[:,1]*W]*16).astype(np.int32)],1,cv2.LINE_8,4);M=(m>0)&INN;l=np.ones((H,W),np.int32) if lab is None else uniq(lab);g.lay(M,l,pick(g,l,pal,.05,seed),T,ink,obj=obj,var=var,lw=lw);return M
def beam(g,a,b,w,pal=('#a4703a','#8a5a2b','#b98248'),cut=.17,seed=1):
    a,b=np.array(a,float),np.array(b,float);d=b-a;L=np.hypot(*d);d/=L;n=np.array([-d[1],d[0]]);u=(UU-a[0])*d[0]+(VV-a[1])*d[1];v=(UU-a[0])*n[0]+(VV-a[1])*n[1];gr=.45*ss(.10,.02,np.abs(np.sin(v*W/3.4+np.sin(u*26)*1.3+field(seed+2,.05)*2)));polyp(g,[a+n*w/2,b+n*w/2,b-n*w/2,a-n*w/2],pal,np.floor(u/cut),(1.05-.35*ss(.2,.5,-v/w)).astype(np.float32),gr.astype(np.float32),seed)
def city(g,x0,x1,y,h,seed=2,pal=('#f3dcae','#e4c188','#d7ae74','#f8e8c6'),n=9):
    rs=RS(seed);X=np.linspace(x0,x1,n)
    for i in rs.permutation(n):
        w=(x1-x0)/n*rs.uniform(.9,1.5);hh=h*rs.uniform(.45,1.);x=X[i];polyp(g,[(x-w/2,y-.05),(x-w/2,y+hh),(x+w/2,y+hh),(x+w/2,y-.05)],pal,np.floor((VV-y)/(h*.45)),seed=int(i)+seed)
        if rs.rand()<.35: a=np.linspace(0,np.pi,20);polyp(g,np.c_[x+np.cos(a)*w*.42,y+hh+np.sin(a)*w*.46],('#c98d4a','#b97a3a'),seed=int(i))
        elif rs.rand()<.5: polyp(g,[(x-w*.55,y+hh),(x,y+hh+w*.45),(x+w*.55,y+hh)],('#b4553a','#c96a45'),seed=int(i))
        for j in range(2): polyp(g,[(x-w*.12+j*w*.3-.004,y+hh*.55),(x-w*.12+j*w*.3-.004,y+hh*.55+h*.12),(x-w*.12+j*w*.3+.008,y+hh*.55+h*.12),(x-w*.12+j*w*.3+.008,y+hh*.55)],('#4a3524',),seed=1)
def flowers(g,L,seed=3,pal=('#f25d6b','#ffffff','#ffd34d','#b58cf0','#ff9ac0')):
    rs=RS(seed)
    for x,y,s in L:
        s=s*2.1;y=max(y,.205+s*1.5);stamp(g,[leaf_px(x,y-s*1.35,s*.8,s*.13,np.pi/2+a) for a in(.8,-.8)]+[leaf_px(x,y-s*1.5,s*1.5,s*.045,np.pi/2)],[hx('#3f9a4c'),hx('#2f8240'),hx('#2f7a3a')],vein=.3,lw=.55)
        c=pal[rs.randint(len(pal))];stamp(g,[leaf_px(x,y,s*.62,s*.22,a+rs.uniform(-.1,.1)) for a in np.arange(5)*P2/5],[hx(c)*rs.uniform(.9,1.05) for _ in range(5)],vein=.4,var=.4,lw=.55);M=np.hypot(UU-x,VV-y)<s*.17;g.lay(M&INN,np.ones((H,W),np.int32),hx('#ffcf3f'),var=.3,lw=.55)
def lily(g,x,y,h_,seed=1,flip=1):
    beam(g,(x,y),(x+.02*flip,y+h_),.010,('#2f8a44','#3f9a50'),cut=.12,seed=seed);rs=RS(seed);stamp(g,[leaf_px(x+.002*flip,y+h_*t,.13,.016,np.pi/2+a) for t,a in((.05,.7),(.12,-.7),(.28,.6),(.36,-.6),(.5,.55))],[hx('#4aa656')*rs.uniform(.85,1.1) for _ in range(5)])
    for dx,dy,a,s in((.02,1.,np.pi/2,.11),(-.055,.84,np.pi/2+.9,.095),(.085,.80,np.pi/2-.95,.095)):
        cx,cy=x+dx*flip,y+h_*dy;stamp(g,[leaf_px(cx,cy,s,s*.21,a+b) for b in(-.85,.85,-.45,.45,0)],[hx('#fffdf4')*q for q in(.86,.88,.95,.97,1.)],vein=.45,var=.3);stamp(g,[leaf_px(cx,cy,s*.42,s*.05,a+b) for b in(-.2,.15)],[hx('#ffc83a')]*2,vein=0)
def done(g,t,b=('ruby','blue'),bp=('#7a1f2c','#93283a','#5d1522')): base(g,bp);inscribe(g,t);border(g,*b);g.finish()
GRS=('#4a9a50','#2f7d42','#79b45a','#3c8c48','#97c265');HIL=('#6d9b5a','#4f8648','#86ad62','#3f7440','#a3c07a')
def w0():
    g=Glass(10);quarry(g,ALL,('#1c3f9e','#23499f','#16307e','#2a55b8','#1a3890'),.110,2);rays(g,(np.hypot(UU-.5,VV-2.44)<.40+.03*np.sin(np.arctan2(VV-2.44,UU-.5)*24)),(.5,2.44),24,('#ffe9a8','#ffd766','#fff6d8'),('#ffc24a','#ffe28c'),rings=(.15,.30),seed=2)
    rs=RS(5)
    for i in range(26):
        x,y=rs.uniform(.1,.9),rs.uniform(1.86,2.9)
        if np.hypot(x-.5,y-2.44)>.46 and np.hypot(x-.22,y-2.02)>.16 and np.hypot(x-.78,y-2.02)>.15: star(g,x,y,rs.choice([.020,.028,.036]),6)
    M=(VV<1.86);rays(g,M,(.5,2.44),26,('#8fc4f4','#6aa8ec','#b4dbfa'),('#5a98e4','#9acdf6'),rings=(.8,1.05,1.3),seed=6);disc(g,.225,2.03,.075,('#ffe27a','#ffd24e'),ring=(16,.135,('#ffb63c','#ff9c2e','#ffd870')));moon(g,.775,2.03,.085)
    clouds(g,bank(rs,.02,.98,1.80,.085,12)+bank(rs,.05,.95,1.735,.062,13,.02));land(g,[(0,1.42),(.2,1.50),(.42,1.40),(.7,1.52),(1,1.43)],('#7f8fc8','#6b7cb8','#98a8d8','#8f7fc0'),seed=31,kind='rock');water(g,(VV<1.405)&(VV>.85),step=.050)
    for x,y,s,f in((.27,1.26,.17,1),(.66,1.19,.20,-1),(.42,1.06,.15,-1),(.82,1.03,.14,1)): m=PR.fish(1.);solid(g,(m[0]*np.array([f,1,1]),m[1]),(x,y),s,0,('#ffd07a','#ef8a34','#9a3f14') if f>0 else ('#ffe49a','#e8b03a','#8f5a12'),ink=.9)
    for x,y,s,f in((.25,1.585,.17,1),(.735,1.60,.18,-1),(.50,1.565,.14,1)): bird(g,x,y,s,f)
    land(g,[(0,.98),(.3,.86),(.62,.90),(1,1.02)],GRS,seed=32);branch(g,[([(.155,.62),(.165,.9),(.15,1.18)],.050,.030),([(.155,1.05),(.10,1.22)],.022,.012),([(.155,1.05),(.22,1.24)],.022,.012)]);crown(g,[(.16,1.36,.115),(.10,1.26,.075),(.235,1.28,.075)],150,.062,('#3f9a4c','#2a7a3c','#6cb858','#1e6536'),fruit='#e0392c',nf=7,fr=.015)
    beast(g,'elephant',(.72,.66),.155,-.8,flip=False);beast(g,'giraffe',(.90,.60),.135,-1.0);beast(g,'lion',(.35,.42),.225,.9,{'neck1':(-.1,0,0)});beast(g,'deer',(.60,.40),.235,-.9);beast(g,'sheep',(.17,.30),.25,.9);pea(g,(.865,.33),.165,1);beast(g,'rabbit',(.47,.27),.42,.8);flowers(g,[(.10,.62,.026),(.335,.30,.024),(.62,.30,.026),(.92,.52,.024),(.72,.28,.022)])
    holydove(g,(.5,2.46),.30);done(g,'起初神創造天地');return g
def w1():
    g=Glass(11);rays(g,ALL,(.5,2.02),36,('#bfe0fa','#8fc6f2','#dff0fc'),('#ffe9a8','#ffdc7a','#fff4cf'),seed=3);clouds(g,bank(RS(3),.02,.98,2.90,.09,9)+bank(RS(4),.0,.22,2.62,.06,4)+bank(RS(5),.78,1.,2.60,.06,4));land(g,[(0,1.16),(.25,1.28),(.5,1.14),(.8,1.30),(1,1.18)],HIL,seed=11);land(g,[(0,.98),(.5,.90),(1,1.0)],GRS,seed=12)
    # 四道河
    for i,(a,b,c) in enumerate(((.10,.035,.10),(.355,.07,.12),(.645,.07,.12),(.90,.035,.10))):
        t=np.clip((.80-VV)/.60,0,1);cx=.5+(a-.5)*t**1.15+.018*np.sin(t*9+i);w=b*.30+(c)*t**1.2*.62;water(g,(np.abs(UU-cx)<w)&(VV<.80)&(VV>.2),seed=20+i,step=.040,k=7,amp=.007,cut=.4)
    branch(g,[([(.5,.72),(.485,1.0),(.51,1.3),(.50,1.62)],.115,.075),([(.42,.70),(.47,.86)],.05,.07),([(.58,.70),(.53,.86)],.05,.07),([(.50,1.35),(.36,1.62),(.27,1.86)],.055,.022),([(.50,1.35),(.65,1.62),(.74,1.88)],.055,.022),([(.50,1.5),(.47,1.9),(.42,2.3)],.05,.02),([(.50,1.5),(.55,1.9),(.61,2.3)],.05,.02)])
    crown(g,[(.5,2.10,.24),(.28,1.93,.19),(.72,1.93,.19),(.38,2.36,.18),(.62,2.36,.18),(.5,2.50,.16),(.17,1.76,.10),(.83,1.76,.10),(.5,1.78,.14)],560,.078,('#3f9a4c','#2a7a3c','#6cb858','#1e6536','#92c95c'),fruit='#f5b52c',nf=22,fr=.021)
    bird(g,.24,1.50,.18,1);bird(g,.76,1.44,.18,-1);beast(g,'lion',(.245,.52),.27,.95,{'neck1':(-.1,0,0)});beast(g,'sheep',(.17,.30),.27,.9);beast(g,'deer',(.76,.56),.28,-.95);pea(g,(.865,.33),.170,1);beast(g,'rabbit',(.50,.28),.42,.8);flowers(g,[(.10,.72,.028),(.385,.62,.026),(.62,.60,.026),(.92,.68,.028),(.36,.30,.024),(.645,.30,.024),(.90,.46,.022)]);done(g,'園子當中又有生命樹',('green','ruby'),('#1f5a34','#2a6e40','#174527'));return g
def w2():
    g=Glass(12);rays(g,ALL,(.5,2.42),34,('#5f97e6','#3f78d8','#8fc0f4'),('#b9dcfa','#dcecfb','#9acdf6'),seed=4)
    for i,c in enumerate(('#8a4fc4','#4a58d0','#2f8fe0','#36a862','#f2d13c','#f08a2c','#dc3038')):
        r0=.262+i*.0235;d=np.hypot(UU-.5,VV-1.76);M=(d>=r0)&(d<r0+.0235)&(VV>1.45)&INN;lab=uniq(np.floor(np.arctan2(VV-1.76,UU-.5)/.33+i*.37));g.lay(M,lab,pick(g,lab,(c,),.07,i),obj=77)
    clouds(g,bank(RS(3),.02,.98,2.86,.10,9)+bank(RS(4),.02,.26,1.70,.06,5,.02)+bank(RS(8),.80,.98,1.70,.06,4,.02));land(g,[(0,1.30),(.16,1.46),(.30,1.66),(.40,1.745),(.70,1.745),(.82,1.60),(1,1.34)],('#8f86a8','#766d94','#a79fc0','#5f577e','#9a8f7c'),seed=21,kind='rock',cut=.13)
    m=PR.arkship();solid(g,m,(.545,1.715),.60,0,('#e8b878','#b0763a','#5a3214'),ink=1.,seg=False,lines=(.0006,.0026));land(g,[(0,1.05),(.3,1.12),(.7,1.10),(1,1.04)],HIL,seed=22);land(g,[(0,.80),(.5,.74),(1,.82)],GRS,seed=23)
    beast(g,'giraffe',(.13,.72),.165,.95);beast(g,'giraffe',(.235,.70),.155,.95);beast(g,'elephant',(.80,.70),.165,-.85);beast(g,'camel',(.90,.52),.16,-.95)
    fig(g,'noah',(.455,.42),.98,dict(cloth0='green',cloth1='brown',cloth2='brown'),WH,dict(ring=None,r=.14));beast(g,'lion',(.24,.36),.25,.9,{'neck1':(-.1,0,0)});beast(g,'lioness',(.20,.27),.25,.9);beast(g,'sheep',(.77,.36),.25,-.9);beast(g,'sheep',(.87,.27),.25,-.9);beast(g,'rabbit',(.55,.26),.40,-.8);beast(g,'rabbit',(.42,.25),.38,.8);holydove(g,(.5,2.47),.34)
    stamp(g,[leaf_px(.512+.016*i*s,2.335-.018*i,.062,.013,-1.2+s*.8) for i in range(3) for s in(-1,1)],[hx('#5aa04a')]*6,lw=.6);done(g,'我把虹放在雲彩中',('blue','ruby'),('#1b3a86','#234a9e','#142c68'));return g
def w3():
    g=Glass(13);shards(g,ALL,('#101f5c','#17307c','#0d1a4c','#1e3c94','#2a2468','#142868'),.15,3,1.5);rs=RS(9);L=[]
    while len(L)<64:
        x,y=rs.uniform(.09,.91),rs.uniform(1.35,2.9);r=rs.choice([.018,.024,.032,.046,.062],p=[.34,.30,.2,.11,.05])
        if all(np.hypot(x-a,y-b)>(r+c)*1.15 for a,b,c in L) and np.hypot(x-.5,VV[0,0]*0+y-2.5)<.62: L.append((x,y,r))
    for x,y,r in L: star(g,x,y,r,8 if r>.04 else 6,rs.choice(['#fff6d0','#ffe9a0','#f4f7ff']),rs.uniform(0,.6))
    land(g,[(0,1.20),(.25,1.32),(.55,1.18),(.8,1.30),(1,1.22)],('#4a4a90','#3b3a7a','#5f5ea8','#2c2a60'),seed=24,kind='rock');land(g,[(0,1.02),(.4,.96),(1,1.06)],('#6f6a3c','#8a8448','#59562e','#a39a56'),seed=25)
    # 帳棚
    for k,(a,b) in enumerate(((.565,.64),(.64,.715),(.715,.79),(.79,.865),(.865,.94))): polyp(g,[(a,.70),(b,.70),(.752+(b-.752)*.18,1.30),(.752+(a-.752)*.18,1.30)],(('#c23a3a','#a82a30') if k%2==0 else ('#f0dcae','#e2c588')),np.floor((VV-.02*np.sin(UU*40))/.16),seed=k)
    polyp(g,[(.715,.70),(.79,.70),(.762,1.02),(.742,1.02)],('#1c1430',));beam(g,(.752,1.24),(.752,1.36),.012);land(g,[(0,.76),(.5,.70),(1,.74)],('#b99a56','#a08242','#cfb06a','#8a6c34'),seed=26)
    beast(g,'camel',(.17,.86),.15,.9);beast(g,'camel',(.30,.90),.13,.9);fig(g,'elijah',(.49,.38),1.40,dict(cloth0='ivory',cloth1='purple',cloth2='purple'),WH,dict(ring=None,r=.145),dict(item0='brown'));beast(g,'sheep',(.77,.44),.27,-.9);beast(g,'sheep',(.88,.32),.27,-.9);beast(g,'goat',(.16,.33),.25,.9);flowers(g,[(.66,.29,.022),(.27,.28,.022)]);done(g,'向天觀看數算眾星',('blue','purple'),('#2a2464','#383080','#1e1a4c'));return g
def w4():
    g=Glass(14);rays(g,ALL,(.5,2.46),34,('#ffd24e','#ffb63c','#ffe9a0'),('#d8323a','#b8202e','#f0702c'),seed=5);disc(g,.5,2.46,.10,('#fffbe6','#fff2c4'),ring=(24,.19,('#ffe28c','#fff6d8')));clouds(g,bank(RS(3),.02,.34,2.30,.085,6)+bank(RS(6),.66,.98,2.30,.085,6)+bank(RS(7),.02,.98,2.02,.075,12),('#b9aad6','#9a8ac4','#d2c6e8','#8676b4'),shade='#4f3f8a')
    for s in(-1,1): polyp(g,[(.5+s*.22,2.10),(.5+s*.29,1.92),(.5+s*.255,1.93),(.5+s*.345,1.70),(.5+s*.275,1.885),(.5+s*.31,1.872),(.5+s*.255,2.09)],('#fff6c0','#ffe880'),np.floor(VV/.12))
    land(g,[(0,1.34),(.18,1.62),(.30,1.84),(.52,1.95),(.70,1.80),(.84,1.56),(1,1.38)],('#8a5a8c','#6e4478','#a5749e','#553262','#94685c'),seed=27,kind='rock',cut=.13,step=.06);land(g,[(0,1.02),(.3,.94),(.7,1.0),(1,1.06)],('#a8683e','#8c5230','#c0804c','#6f3f26'),seed=28,kind='rock',cut=.14)
    crown(g,[(.17,.72,.10),(.12,.62,.07),(.23,.62,.07)],90,.058,('#3f9a4c','#2a7a3c','#6cb858'),seed=4)
    for x,y,s in((.105,.66,.20),(.165,.74,.26),(.225,.66,.21),(.14,.58,.15),(.20,.57,.15)): flame(g,x,y,s)
    fig(g,'moses',(.52,.38),1.47,dict(cloth0='blue',cloth1='ruby',cloth2='ruby'),WH,dict(ring='gold',r=.150),dict(item0='brown',item1='white'),plain=('item1',));tab(g,(.52,.38),1.47);land(g,[(0,.40),(.3,.34),(.7,.33),(1,.42)],('#8c5230','#6f3f26','#a8683e'),seed=29,kind='rock',cut=.12);done(g,'我是耶和華你的神',('ruby','purple'),('#5a2a5e','#6e3672','#431c48'));return g
def tab(g,at,ht,sx=.90,h0=1.80):
    """法版上的十誡：一到十"""
    f='/home/claude/glass/tab.npz'
    if not os.path.exists(f):
        cwd=os.getcwd();sys.path.insert(0,'/home/claude/statue');import all8 as A8;os.chdir(cwd);D=pickle.load(open('/home/claude/statue/moses_d.pkl','rb'));Hd=A8.Head(D);it=A8.CF['moses'][1](D,Hd)[1][1];B=np.asarray(A8.PR.tablets()[0],float);V=np.asarray(it[0],float);M=np.linalg.lstsq(np.c_[B,np.ones(len(B))],V,rcond=None)[0];np.savez(f,M=M,lo=B.min(0),hi=B.max(0))
    q=np.load(f);M,lo,hi=q['M'],q['lo'],q['hi'];print('tab',lo,hi);k=ht*W/h0;n=600;w,h=hi[0]-lo[0],hi[1]-lo[1];im=Image.new('L',(int(n*w/h),n),0);d=ImageDraw.Draw(im);PW,PH=im.size
    for s in(0,1):
        for i in range(5): d.text((PW*(.25+.5*s),PH*(.225+.160*i)),'一二三四五六七八九十'[i+5*s],font=F_(int(n*.150)),fill=255,anchor='mm')
    pt=lambda u,v:(np.r_[lo[0]+w*u,hi[1]-h*v,hi[2],1.]@M);S=np.float32([[0,0],[PW,0],[0,PH]]);P=[pt(0,0),pt(1,0),pt(0,1)];T=np.float32([[at[0]*W+p[0]*sx*k,H-at[1]*W-p[1]*k] for p in P]);ik=cv2.warpAffine(np.asarray(im,np.float32)/255,cv2.getAffineTransform(S,T),(W,H));g.ink=np.maximum(g.ink,ik*.92)
def w5():
    g=Glass(15);rays(g,ALL,(.23,2.46),36,('#bfe0fa','#8fc6f2','#dff0fc'),('#ffe28c','#ffd05a','#fff0be'),seed=6);disc(g,.23,2.46,.085,('#ffe27a','#ffd24e'),ring=(18,.150,('#ffb63c','#ff9c2e')));clouds(g,bank(RS(3),.45,.98,2.62,.075,8)+bank(RS(9),.02,.45,2.05,.062,7)+bank(RS(5),.62,.98,2.14,.060,6));land(g,[(0,1.36),(.3,1.50),(.62,1.42),(.82,1.52),(1,1.46)],('#8fa8c8','#7690b8','#a9bdd8','#8c84b8'),seed=34,kind='rock');land(g,[(0,1.22),(.4,1.30),(.75,1.40),(1,1.34)],HIL,seed=35);city(g,.62,.93,1.36,.115,3)
    land(g,[(0,1.06),(.5,1.02),(1,1.14)],GRS,seed=36);t=np.clip((1.05-VV)/.80,0,1);water(g,(np.abs(UU-(.83-.62*t+.06*np.sin(t*7)))<.022+.075*t)&(VV<1.05)&(VV>.2),seed=37,k=7,amp=.007,step=.038,cut=.35)
    branch(g,[([(.86,.80),(.845,1.2),(.87,1.60)],.055,.032),([(.855,1.4),(.78,1.66)],.024,.012)]);crown(g,[(.86,1.84,.13),(.76,1.74,.085),(.92,1.70,.08)],170,.064,('#4aa04c','#2f7a3a','#7cba58','#235f30'),fruit='#c9402c',nf=6,fr=.014)
    beast(g,'sheep',(.17,.84),.17,.9);beast(g,'sheep',(.30,.90),.14,.8);beast(g,'sheep',(.70,.92),.14,-.9);fig(g,'david',(.46,.38),1.44,dict(cloth0='ruby',cloth1='blue',cloth2='blue'),BR,dict(ring=None,r=.150),dict(item0='gold',item1='gold'));beast(g,'sheep',(.80,.42),.29,-.9);beast(g,'sheep',(.155,.40),.28,.9);beast(g,'lamb' if 0 else 'sheep',(.87,.28),.19,-.9);flowers(g,[(.64,.31,.026),(.28,.29,.024),(.72,.27,.022),(.10,.62,.024)]);done(g,'耶和華是我的牧者',('green','blue'),('#1f5a34','#2a6e40','#174527'));return g
def w6():
    g=Glass(16);shards(g,ALL,('#14286e','#1c3890','#10205a','#274bb0','#2c2a74'),.14,5,1.4);M=(np.abs(UU-.5)<.030+(2.55-VV)*.115)&(VV<2.55)&(VV>1.5);lab=uniq(np.floor((UU-.5)/(.020+(2.55-VV)*.035)),np.floor(VV/.21));g.lay(M&INN,lab,pick(g,lab,('#fff3c0','#ffe58c','#ffd966','#fffbe4'),.03,2));rs=RS(6)
    for i in range(30):
        x,y=rs.uniform(.1,.9),rs.uniform(2.1,2.92)
        if abs(x-.5)>.13: star(g,x,y,rs.choice([.016,.022,.030]),6)
    star(g,.5,2.56,.215,8,'#fff8d8',0,.22);star(g,.5,2.56,.11,8,'#ffffff',P2/16,.36)
    # 馬棚
    polyp(g,[(.135,.70),(.135,1.47),(.5,1.80),(.865,1.47),(.865,.70)],('#5c3a22','#6e4628','#4a2d1a','#7a5030'),np.floor(UU/.062)+np.floor((VV+np.floor(UU/.062)*.13)/.42)*50,seed=3);ang=np.arctan2(VV-.98,UU-.5);M2=(np.hypot(UU-.5,(VV-.98)*1.)<.40)&(VV>.70)&(VV<1.80-np.abs(UU-.5)*.90)&(np.abs(UU-.5)<.365);lab=uniq(np.floor(ang/P2*26),np.hypot(UU-.5,VV-.98)>.23);g.lay(M2&INN,lab,pick(g,lab,('#ffd766','#ffc24a','#ffe9a8','#e89a34'),.05,4),obj=5)
    beam(g,(.085,1.44),(.505,1.835),.050,seed=2);beam(g,(.915,1.44),(.495,1.835),.050,seed=3);beam(g,(.12,1.45),(.88,1.45),.036,seed=4);beam(g,(.142,.55),(.142,1.45),.042,seed=5);beam(g,(.858,.55),(.858,1.45),.042,seed=6)
    for s in(-1,1): angel_(g,(.5+s*.285,1.93),.55,s)
    land(g,[(0,.76),(.5,.70),(1,.76)],('#b98f4a','#a07838','#d0a860','#8a6630'),seed=38);beast(g,'ox',(.325,.72),.235,.9,{'neck1':(.25,0,0),'head':(.15,0,0)});beast(g,'donkey',(.70,.72),.25,-.9,{'neck1':(.35,0,0),'head':(.2,0,0)})
    per(g,'pilgrim2',RL.pose('stand',FRu=(-.85,0,-.05),FRl=(-1.0,0,0),FLu=(-.3,0,.05),FLl=(-.7,0,-.2),neck=(.16,0,0),head=(.16,0,0)),(.775,.44),1.13,dict(cloth0='purple',cloth1='brown',cloth2='gold'),GY,dict(ring=None,r=.15),dict(item0='gold',x_staff='brown'),yaw=-.75,extra=lambda A:[('x_staff',tubem([A['JM']['FRl'][:3,:3]@np.array([0,-.27,.02])+A['J']['FRl']+np.array([0,-1.02,.03]),A['JM']['FRl'][:3,:3]@np.array([0,-.27,.02])+A['J']['FRl']+np.array([0,.62,.03])],.018))])
    # 馬槽與聖嬰
    per(g,'pilgrim3',RL.pose('kneel',fold=1),(.215,.345),1.12,dict(cloth0='ruby',cloth1='blue'),BR,dict(ring='gold',r=.155),yaw=.80);per(g,'pilgrim4',RL.pose('kneel',fold=1),(.865,.262),.86,dict(cloth0='olive',item0='brown'),BK,None,yaw=-1.0)
    mx=.545;solid(g,cat_([RL.box((0,.10,.05),(.34,.022,.10)),RL.box((0,.066,.05),(.32,.022,.10)),RL.box((0,.035,.05),(.30,.022,.10)),tubem([(-.17,.13,.09),(-.10,-.05,.10)],.012),tubem([(-.10,.13,.10),(-.17,-.05,.09)],.012),tubem([(.17,.13,.09),(.10,-.05,.10)],.012),tubem([(.10,.13,.10),(.17,-.05,.09)],.012)]),(mx,.47),.92,0,('#d09a5a','#95602f','#4e2c12'));solid(g,PR.hay(4,.36,.05,240,.08),(mx,.575),.92,0,('#ffe58c','#e2b544','#9a7220'),ink=1.);halo(g,(mx-.080,.690),.092,cross=True,n=14,ring='gold');sw=PR.swaddle();sw=(sw[0][:-(25*13)],sw[1][(sw[1]<len(sw[0])-25*13).all(1)]);solid(g,sw,(mx-.036,.640),.60,0,('#ffffff','#eceff8','#b6bdd4'),pitch=.1);baby(g,(mx-.086,.672),.150)
    beast(g,'sheep',(.57,.28),.24,-.9);flowers(g,[(.42,.27,.020)]);done(g,'為你們生了救主',('blue','ruby'),('#1b3a86','#234a9e','#142c68'));return g
cat_=RL.cat
def pea(g,at,s,f=-1):
    """孔雀：拖著長尾羽"""
    x,y=at;rs=RS(2);L=[];K=[];E=[]
    for i in range(13):
        t=i/12;a=(-.62+.50*t);l=s*(1.55-.35*abs(t-.4));p=(x-f*s*.05,y+s*.60);L.append(leaf_px(p[0],p[1],l,s*.085,(np.pi-a if f>0 else a)-0));K.append(hx(['#2f9a6a','#1f7f5c','#58b06a'][i%3]));e=np.array([np.cos(np.pi-a if f>0 else a),np.sin(np.pi-a if f>0 else a)])*l*.80;E.append((p[0]+e[0],p[1]+e[1]))
    o=rs.permutation(13);stamp(g,[L[i] for i in o],[K[i] for i in o],vein=.4,lw=.6)
    for i in o:
        for r_,c in((.066,'#f2c24a'),(.046,'#2fb8c4'),(.027,'#1b2f9a')): M=(np.hypot(UU-E[i][0],VV-E[i][1])<s*r_)&INN;g.col[M]=hx(c);g.ink[M]=0;g.T[M]=1.
    beast(g,'peacock',(x+f*s*.0,y),s*1.55,f*.95)
def baby(g,at,s):
    """側臥的聖嬰：頭朝左，臉朝外"""
    P,A,T=gperson('pilgrim5');hd=A['head'][:3,3];ps=[];R=rz(np.pi/2*.86)@ry(.30)
    for c,V,F,N,U in P:
        if c in('skin','eye','hair'):
            k=V[:,1]>hd[1]+.030;f=F[k[F].all(1)]
            if len(f): ps.append((c,((V-hd-np.array([0,.09,0]))@R.T).astype(np.float32),f,(N@R.T).astype(np.float32),U))
    Hm=np.eye(4);Hm[:3,:3]=R;o=np.array([0,.09,0]);A2=dict(head=Hm,eL=R@(A['eL']-hd-o),eR=R@(A['eR']-hd-o),top=R@(A['top']-hd-o));figure(g,ps,at,s,{},A=A2,tex=T,hair=BR,h0=.25)
def angel_(g,at,ht,s):
    ps=RL.pose('stand',fold=1)
    def ex(A): b=A['JM']['body'];w=RL.put(PR.wings(.9,1.05),1.,b[:3,:3],b[:3,:3]@np.array([0,1.40-RL.HY,-.11])+b[:3,3]);return [('x_wing',w)]
    per(g,'pilgrim3',ps,at,ht,dict(cloth0=('#ffffff','#f6f2ea','#c9c4dc'),cloth1='gold'),('#e8c070','#b8863c','#6e4818'),dict(ring=None,r=.16),dict(x_wing=('#ffffff','#e6ecfb','#a8b6dc')),yaw=-.45*s,extra=ex,tone=1.22)
def w7():
    g=Glass(17);rays(g,ALL,(.5,1.80),36,('#6aa8ec','#4a86dc','#9acdf6'),('#ffe9a8','#ffd766','#fff6d8'),seed=7);clouds(g,bank(RS(3),.02,.98,2.80,.095,9)+bank(RS(4),.02,.26,2.30,.060,5)+bank(RS(5),.74,.98,2.26,.060,5));land(g,[(0,1.34),(.25,1.48),(.5,1.36),(.8,1.50),(1,1.38)],('#8c84b8','#7690b8','#a9a0d0','#6f68a0'),seed=40,kind='rock');water(g,(VV<1.35)&(VV>1.0),step=.036,k=6,amp=.008);land(g,[(0,1.16),(.3,1.08),(.7,1.10),(1,1.17)],HIL,seed=41)
    rs=RS(3)
    for i,(x,y,k,p,yw) in enumerate(((.115,1.00,'pilgrim2','brown',.6),(.20,.95,'pilgrim3','teal',.6),(.285,1.00,'pilgrim5','orange',.5),(.72,1.00,'pilgrim4','rose',-.5),(.80,.95,'pilgrim3','gold',-.6),(.885,1.00,'pilgrim','olive',-.6))): per(g,k,RL.pose('stand',fold=1 if i%2 else 0),(x,y-.10),.50,dict(cloth0=p,cloth1='ivory',cloth2='white',item0='brown'),BK,None,yaw=yw)
    land(g,[(0,.86),(.5,.80),(1,.86)],GRS,seed=42);P,A=load('bless');at=(.5,.44);ht=1.42;hp=hpos(A,at,ht,sx=.9);halo(g,hp,.155,cross=True);fig(g,'bless',at,ht,dict(cloth0='white',cloth1='ruby',cloth2='ruby'),BR);o=np.asarray(A['hL'][0]);loaf(g,(at[0]+o[0]*.9*ht/1.8,at[1]+(o[1]+.035)*ht/1.8),.050)
    per(g,'pilgrim5',RL.pose('stand',FRu=(-.95,0,.15),FRl=(-.75,0,.3),FLu=(-.95,0,-.15),FLl=(-.75,0,-.3),neck=(-.15,0,0),head=(-.25,0,0)),(.845,.36),.98,dict(cloth0='gold'),BK,None,yaw=-.85);basket(g,(.215,.335),.30);done(g,'你們給他們吃吧',('ruby','blue'));return g
def loaf(g,at,r,pal=('#ffe2a4','#dca050','#8a5220')):
    a=RL.sph((0,0,0),(1,.55,.8),30);solid(g,a,at,r,0,pal,pitch=.35);[beam(g,(at[0]+r*(i*.42-.30),at[1]+r*.12),(at[0]+r*(i*.42-.12),at[1]+r*.40),.006,('#fff2cc',),cut=9) for i in range(3)]
def basket(g,at,s):
    x,y=at;m=RL.lathe([(.36,0),(.42,.06),(.50,.30),(.53,.34),(.50,.36),(.44,.30)],40);solid(g,m,(x,y),s,0,('#eec27c','#b8823c','#6a431a'),pitch=.32,ink=.6)
    for dx,dy in((-.055,.120),(.050,.125),(.0,.150),(-.10,.108),(.10,.110)): loaf(g,(x+dx,y+dy),.056)
    for dx,dy,r in((-.02,.192,.25),(.045,.200,-.20)): m=PR.fish(1.);solid(g,m,(x+dx,y+dy),.155,0,('#e6f0fa','#8fb2d4','#3c5a82'),roll=r,ink=.9)
    # 編紋：再蓋一圈籃子的前緣
    M=(np.abs(UU-x)<.150)&(VV>y+.0)&(VV<y+.115-.030*np.cos(np.clip((UU-x)/.150,-1,1)*np.pi/2))&(np.abs(UU-x)<.105+(VV-y)*.40);a=(UU-x)/(.105+(VV-y)*.40);i=np.floor(np.arcsin(np.clip(a,-1,1))/np.pi*14);j=np.floor((VV-y+.012*(1-a*a))/.021);lab=uniq(i,j);q=((i+j)%2==0);C=np.where(q[...,None],hx('#dda857'),hx('#a87430'));g.lay(M&INN,lab*0+1,C,(.72+.40*np.sqrt(np.clip(1-a*a,0,1))).astype(np.float32),(.55*ss(.16,.04,np.abs(((VV-y+.012*(1-a*a))/.021)%1-.5)*-1+.5)+.5*ss(.10,.02,np.abs((np.arcsin(np.clip(a,-1,1))/np.pi*14)%1-.0))).astype(np.float32))
def w8():
    g=Glass(18);rays(g,ALL,(.5,1.76),38,('#ffd24e','#ffe9a0','#ffb63c'),('#ff9a5a','#f4b0c4','#c99af0','#ffd0a0'),seed=8);clouds(g,bank(RS(3),.02,.98,2.84,.09,9)+bank(RS(4),.02,.30,2.36,.060,5)+bank(RS(5),.70,.98,2.34,.060,5),('#fff2ea','#ffe0dc','#f6d4ea','#fffaf0'),shade='#c08ac0');land(g,[(0,1.30),(.3,1.44),(.6,1.32),(.85,1.46),(1,1.36)],('#8c84b8','#a9a0d0','#7690b8'),seed=43,kind='rock');land(g,[(0,1.14),(.4,1.22),(1,1.12)],HIL,seed=44)
    for x,y,h_ in((.13,1.02,.52),(.215,1.06,.40),(.88,1.02,.50),(.80,1.06,.36)): u=np.linspace(0,1,24);w=.060*np.sin(np.pi*(.10+u*.90))**.75;polyp(g,np.r_[np.c_[x-w,y+h_*u],np.c_[(x+w)[::-1],(y+h_*u)[::-1]]],('#1f5f36','#2a7044','#174a2a'),np.floor(VV/.07)+100*(UU>x));crown(g,[(x,y+h_*t,.052*np.sin(np.pi*(.16+t*.78))**.8) for t in np.linspace(.10,.90,10)],170,.040,('#2f7a44','#1f5f36','#4f9a52'),seed=int(x*100))
    land(g,[(0,.96),(.5,.90),(1,.98)],GRS,seed=45);t=np.clip((.93-VV)/.70,0,1);water(g,(np.abs(UU-(.62+.30*t+.05*np.sin(t*7)))<.016+.080*t)&(VV<.93)&(VV>.2),seed=46,k=7,amp=.007,step=.036,cut=.35)
    beast(g,'sheep',(.155,.80),.19,.9);beast(g,'sheep',(.30,.86),.15,.9);beast(g,'sheep',(.69,.84),.15,-.9);beast(g,'sheep',(.85,.78),.18,-.9);P,A=load('shep');at=(.5,.37);ht=1.46;halo(g,hpos(A,at,ht,sx=.9),.160,cross=True);beam(g,(.80,.33),(.765,1.86),.020,('#a4703a','#8a5a2b'),cut=.22);cu=[(.765+.045*(1-np.cos(a))-.0,1.86+.050*np.sin(a)) for a in np.linspace(0,3.7,16)];branch(g,[(cu,.020,.015)],('#a4703a','#8a5a2b'))
    lamb(g,A,at,ht);fig(g,'shep',at,ht,dict(cloth0='ivory',cloth1='blue',cloth2='blue'),BR);beast(g,'sheep',(.20,.40),.29,.9);beast(g,'sheep',(.80,.34),.28,-.9);beast(g,'sheep',(.115,.27),.22,.9);flowers(g,[(.355,.30,.026),(.64,.28,.024),(.92,.60,.024),(.30,.26,.020)]);done(g,'我是好牧人',('green','ruby'),('#1f5a34','#2a6e40','#174527'));return g
def lamb(g,A,at,ht):
    k=ht/1.8;m=RL.animal('sheep',{'neck1':(-.30,0,0),'head':(.15,-.45,0),'humL':(1.2,0,0),'humR':(1.2,0,0),'femL':(-1.1,0,0),'femR':(-1.1,0,0)},curl=1);y=at[1]+(float(A['eL'][1])-.135)*k;V=np.asarray(m[0]);c=(V.min(0)+V.max(0))/2;solid(g,(V-c,m[1]),(at[0]-.005,y),.70*k,1.30,ANI['lamb'],pitch=.05,lo=.60)
def legs_(g,A,at,ht):
    """羊腿從肩上垂到牧人手裡"""
    k=ht/1.8
    for s,h in((-1,'hR'),(1,'hL')):
        o=np.asarray(A[h][0]);hx0=at[0]+o[0]*.9*k;hy=at[1]+o[1]*k
        for d in(1,0):
            x=hx0+s*(.004+.024*d);y0=hy-.045*k;y1=hy-(.155+.02*d)*k;q=.013
            polyp(g,[(x-q,y0),(x+q,y0),(x+q*.62-s*.004,(y0+y1)/2),(x+q*.80-s*.008,y1),(x-q*.80-s*.008,y1),(x-q*.62-s*.004,(y0+y1)/2)],('#fffaf0',),var=.2,lw=.5);polyp(g,[(x-q*.85-s*.008,y1+.002),(x+q*.85-s*.008,y1+.002),(x+q*1.0-s*.010,y1-.016),(x-q*1.0-s*.010,y1-.016)],('#6a5240',),var=.2,lw=.5)
def w9():
    g=Glass(19);c=(.5,2.02);rays(g,ALL,c,40,('#c01f34','#8e1430','#e0483a'),('#5a2a86','#7a3aa0','#d8622c','#3c1c62'),seed=9);clouds(g,bank(RS(3),.02,.98,2.88,.09,9)+bank(RS(4),.0,.20,2.36,.055,4)+bank(RS(5),.80,1.,2.36,.055,4),('#8a7ab0','#6a5a94','#a698c8','#584a80'),shade='#2a1c50');d=np.hypot(UU-c[0],VV-c[1]);disc(g,.235,2.60,.055,('#e0702c','#c8501e'),ring=(14,.095,('#a8341c','#d8622c')));moon(g,.765,2.60,.062,('#d9c8c0','#b8a4b0'))
    rays(g,d<.305+.018*np.sin(np.arctan2(VV-c[1],UU-c[0])*32),c,32,('#ffe9a8','#ffd766','#fff6d8'),('#ffc24a','#ffe28c'),rings=(.16,.24),seed=2);land(g,[(0,1.02),(.2,1.10),(.5,1.02),(.8,1.12),(1,1.04)],('#5a3a72','#4a2c60','#70508a'),seed=47,kind='rock');city(g,.10,.36,1.06,.15,5,('#d9a86a','#c08a4c','#e8c48c'),8);city(g,.64,.92,1.07,.15,8,('#d9a86a','#c08a4c','#e8c48c'),8)
    land(g,[(0,.72),(.25,.82),(.5,.90),(.75,.82),(1,.74)],('#8a5a3c','#6f4430','#a87452','#5a3426'),seed=48,kind='rock',cut=.13);beam(g,(.5,.62),(.5,2.56),.074,cut=.23,seed=2);beam(g,(.145,2.02),(.855,2.02),.070,cut=.19,seed=5)
    # 白布
    for s in(-1,1):
        x=np.linspace(0,1,24);top=2.02+.058-.05*np.sin(np.pi*x)*.6;P=[];n=6
        for i in range(n):
            a0,a1=i/n,(i+1)/n;xa,xb=.5+s*(.045+.235*a0),.5+s*(.045+.235*a1);ya=2.075-.085*np.sin(np.pi*a0);yb=2.075-.085*np.sin(np.pi*a1);la,lb=.10+.30*a0**1.5+.02*np.sin(a0*9),.10+.30*a1**1.5+.02*np.sin(a1*9);polyp(g,[(xa,ya),(xb,yb),(xb-s*.012,yb-lb),(xa-s*.010,ya-la)],(('#ffffff','#f4f6fc') if i%2 else ('#dfe4f2','#cdd4e8')),np.floor((VV+.03*np.sin(UU*50))/.17),(1.03-.22*ss(.2,.9,np.abs(((UU-xa)/(xb-xa+1e-6))%1-.5)*2)).astype(np.float32),seed=i+3,var=.35)
    rs=RS(3)
    for k in range(3): a=np.linspace(0,P2*.985,40);branch(g,[(np.c_[c[0]+np.cos(a+k*2)*(.074+.007*np.sin(a*5+k*2.1)),c[1]+np.sin(a+k*2)*(.074+.007*np.cos(a*6+k))],.013,.012)],('#5a4a24','#6e5a2c','#463a1c'),seed=k)
    stamp(g,[leaf_px(c[0]+np.cos(a)*.074,c[1]+np.sin(a)*.074,.030,.0042,a+rs.uniform(-.7,.7)) for a in np.linspace(0,P2,26)],[hx('#4a3c1c')]*26,vein=0)
    polyp(g,[(.405,2.30),(.405,2.385),(.595,2.385),(.595,2.30)],('#f6e6bc',),ink=txt('猶太人的王',(.5,2.3425),.040));per(g,'pilgrim3',RL.pose('stand',fold=1),(.235,.40),1.20,dict(cloth0='purple',cloth1='blue'),BR,dict(ring='gold',r=.150),yaw=.55);fig(g,'john',(.765,.40),1.24,dict(cloth0='green',cloth1='ruby',cloth2='ruby'),('#d09a50','#94602c','#4e2c14'),dict(ring='gold',r=.145),drop=('item0','item1'),flip=True,yaw=.25);land(g,[(0,.42),(.5,.36),(1,.42)],('#6f4430','#8a5a3c','#5a3426'),seed=49,kind='rock',cut=.12);lily(g,.45,.30,.23,3,1);lily(g,.57,.29,.19,5,-1);done(g,'神愛世人',('ruby','purple'),('#5a1426','#741d34','#430c1a'));return g
def txt(t,c,px):
    im=Image.new('L',(W,H),0);ImageDraw.Draw(im).text((c[0]*W,H-c[1]*W),t,font=F_(int(px*W)),fill=255,anchor='mm');return np.asarray(im,np.float32)/255*.95
def w10():
    g=Glass(20);quarry(g,ALL,('#1c3f9e','#23499f','#16307e','#2a55b8','#3a2a80'),.110,2);rs=RS(8)
    for i in range(34):
        x,y=rs.uniform(.09,.91),rs.uniform(1.5,2.9)
        if ((x-.5)/.45)**2+((y-1.55)/1.0)**2>1.: star(g,x,y,rs.choice([.020,.028,.038]),6)
    c=(.5,1.52);e=lambda a,b:np.hypot((UU-c[0])/a,(VV-c[1])/b);th=np.arctan2((VV-c[1])/.86,(UU-c[0])/.40)
    fl=e(.405,.90)+.050*np.abs(np.sin(th*17));lab=uniq(np.floor(th/P2*34));M=(fl<1.045)&INN;g.lay(M,lab,pick(g,lab,('#e0483a','#f08a2c','#c8282e','#ffb63c'),.05,3));M=(e(.362,.835)<1)&INN;lab=uniq(np.floor(th/P2*44));C=pick(g,lab,('#ffffff','#f4e6b8'),.02,4);g.lay(M,lab,C);rays(g,(e(.335,.800)<1)&INN,(.5,1.62),44,('#fff6d8','#ffe9a8','#ffffff'),('#ffd766','#ffe28c','#ffc24a'),rings=(.2,.36,.54,.75),seed=10)
    land(g,[(0,.98),(.2,1.04),(.36,.86),(.64,.86),(.8,1.02),(1,.96)],GRS,seed=50);t=np.arctan2(VV-.30,(UU-.5)*1.3);rk=(np.hypot((UU-.5)/.34,(VV-.24)/.56)+.05*field(9,.08)<1)&(VV>.2);lab=uniq(np.floor(t/np.pi*11),np.hypot((UU-.5)/.34,(VV-.24)/.56)>.72);g.lay(rk&INN,lab,pick(g,lab,('#a59ab4','#8c80a0','#bcb2c8','#7a6e8e'),.05,5),(1-.2*ss(-.1,.5,field(7,.04))).astype(np.float32),(.4*ss(.10,.02,np.abs(field(12,.035,3)))).astype(np.float32));op=(np.hypot((UU-.46)/.175,(VV-.22)/.40)<1)&(VV>.2);lab=uniq(np.floor(np.arctan2(VV-.22,UU-.46)/np.pi*7));g.lay(op&INN,lab,pick(g,lab,('#ffe9a8','#ffd766','#fff6d8'),.03,6));op2=(np.hypot((UU-.46)/.145,(VV-.22)/.355)<1)&(VV>.2);lab=uniq(np.floor(VV/.12));g.lay(op2&INN,lab,pick(g,lab,('#2a1c4a','#3a2860','#1e1438'),.05,7))
    disc(g,.735,.375,.165,('#c9c0d4','#b0a6c0','#9c92ae'));clouds(g,bank(RS(4),.28,.72,.78,.070,8,.02)+bank(RS(6),.33,.67,.735,.050,7,.012),('#ffffff','#eef1fb','#f8eef6'));P,A=load('risen');at=(.5,.80);ht=1.17;halo(g,hpos(A,at,ht,sx=.9),.150,cross=True);fig(g,'risen',at,ht,dict(cloth0='white',cloth1='gold',cloth2='gold'),BR);clouds(g,bank(RS(9),.32,.68,.775,.046,8,.01),('#ffffff','#f2f4fc','#f8eef6'))
    for x,y,h_,s,f in((.13,.30,.50,1,1),(.20,.27,.36,2,-1),(.885,.29,.46,3,-1),(.82,.26,.30,4,1),(.33,.25,.26,5,1),(.63,.25,.24,6,-1)): lily(g,x,y,h_,s,f)
    done(g,'他已經復活了',('blue','ruby'),('#1b3a86','#234a9e','#142c68'));return g
def w11():
    g=Glass(21);rays(g,ALL,(.5,2.38),40,('#e0303a','#b81c30','#f0602c'),('#ffd24e','#ff9c2e','#ffe9a0','#d8323a'),seed=11);d=np.hypot(UU-.5,VV-2.38);rays(g,d<.36+.02*np.sin(np.arctan2(VV-2.38,UU-.5)*28),(.5,2.38),28,('#ffffff','#fff6d8'),('#ffe9a8','#ffd766'),rings=(.14,.25),seed=3);holydove(g,(.5,2.42),.42)
    polyp(g,[(.06,.2),(.06,1.10),(.94,1.10),(.94,.2)],('#5a2a6e','#6e3a86','#4a2060','#7a4694'),np.floor(UU/.11)+np.floor((VV+np.floor(UU/.11)*.07)/.19)*40,seed=2);polyp(g,[(.06,.2),(.06,.42),(.94,.42),(.94,.2)],('#d8b070','#c0945a','#e8c890'),np.floor(UU/.145+VV)+np.floor(VV/.075)*30,seed=3)
    L=[('isaiah',(.185,.80),1.02,dict(cloth0='green',cloth1='gold',cloth2='gold'),WH,0),('paul',(.40,.86),1.02,dict(cloth0='orange',cloth1='green',cloth2='green'),BK,0),('elijah',(.605,.86),1.02,dict(cloth0='white',cloth1='purple',cloth2='purple'),GY,1),('andrew',(.815,.80),1.02,dict(cloth0='teal',cloth1='brown',cloth2='brown'),BR,1),
       ('peter',(.235,.40),1.14,dict(cloth0='blue',cloth1='gold',cloth2='gold'),GY,0),('john',(.775,.40),1.14,dict(cloth0='green',cloth1='ruby',cloth2='ruby'),('#d09a50','#94602c','#4e2c14'),1)]
    for n,at,ht,p,hr,f in L[:4]: P,A=load(n);hp=hpos(A,at,ht,flip=bool(f),sx=.9);halo(g,hp,.100,ring=None,n=14);fig(g,n,at,ht,p,hr,flip=bool(f),drop=('item0','item1','item2'));flame(g,hp[0],hp[1]+.115,.115)
    ps=RL.pose('stand',fold=1);P,A,T=gperson('pilgrim3',ps);at=(.5,.50);hp=hpos(A,at,1.12,sx=.95,dy=-.10);halo(g,hp,.112,ring='gold',n=16);per(g,'pilgrim3',ps,at,1.12,dict(cloth0='ruby',cloth1='blue'),BR);flame(g,hp[0],hp[1]+.125,.125)
    for n,at,ht,p,hr,f in L[4:]: P,A=load(n);hp=hpos(A,at,ht,flip=bool(f),sx=.9);halo(g,hp,.110,ring=None,n=16);fig(g,n,at,ht,p,hr,flip=bool(f),drop=('item0','item1','item2'));flame(g,hp[0],hp[1]+.125,.125)
    done(g,'都被聖靈充滿',('ruby','gold'));return g
def w12():
    """門面正中的大窗：凡勞苦擔重擔的人可以到我這裏來"""
    g=Glass(30);c=(.5,.885);rays(g,ALL,c,46,('#5f97e6','#3f78d8','#8fc0f4'),('#ffe9a8','#ffd766','#fff6d8','#b9dcfa'),rings=(.13,.21,.30,.40,.52),seed=12);clouds(g,bank(RS(3),.10,.90,1.135,.040,16,.012)+bank(RS(4),.03,.26,.88,.026,7,.010)+bank(RS(5),.74,.97,.87,.026,7,.010));land(g,[(0,.60),(.14,.665),(.30,.60),(.70,.60),(.86,.67),(1,.61)],('#8c84b8','#7690b8','#a9a0d0','#6f68a0'),seed=61,kind='rock',step=.026,cut=.09,amp=.008);city(g,.105,.27,.635,.060,3,n=9);city(g,.74,.91,.635,.060,6,n=9)
    land(g,[(0,.565),(.3,.545),(.7,.545),(1,.57)],HIL,seed=62,step=.024,cut=.085,amp=.006);water(g,(VV<.500+.008*np.sin(UU*14))&(VV>.44)&((UU<.36)|(UU>.64)),seed=63,step=.017,k=9,amp=.004,cut=.10);land(g,[(0,.455),(.5,.47),(1,.455)],GRS,seed=64,step=.024,cut=.085,amp=.006)
    for x,h_,s_ in((.085,.30,1),(.925,.31,2)):
        branch(g,[([(x,.40),(x+.004,.52),(x,.40+h_*.72)],.022,.013),([(x,.56),(x-.030,.40+h_*.75)],.010,.006),([(x,.56),(x+.030,.40+h_*.75)],.010,.006)],seed=s_);crown(g,[(x,.40+h_*.95,.052),(x-.035,.40+h_*.80,.034),(x+.035,.40+h_*.80,.034)],130,.028,('#3f9a4c','#2a7a3c','#6cb858','#1e6536'),fruit='#e0392c',nf=8,fr=.0068,seed=s_)
    PO=RL.pose;st=lambda A:[('x_staff',tubem([A['JM']['FRl'][:3,:3]@np.array([0,-.27,.02])+A['J']['FRl']+np.array([0,-.95,.03]),A['JM']['FRl'][:3,:3]@np.array([0,-.27,.02])+A['J']['FRl']+np.array([0,.45,.03])],.018))]
    grip=dict(FRu=(-.75,0,-.05),FRl=(-1.0,0,0),FLu=(-.3,0,.05),FLl=(-.7,0,-.2),neck=(.05,0,0),head=(.0,0,0))
    # 後排
    for k,x,y,h_,p,hr,yw,ps in(('pilgrim2',.150,.305,.485,dict(cloth0='olive',cloth1='brown',cloth2='ivory',item0='gold'),WH,.75,PO('stand',**grip)),('pilgrim3',.248,.292,.440,dict(cloth0='teal',cloth1='white'),BK,.70,PO('stand',fold=1)),('pilgrim4',.765,.300,.470,dict(cloth0='orange',item0='brown'),BK,-.70,PO('stand',fold=1)),('pilgrim3',.862,.295,.455,dict(cloth0='purple',cloth1='gold'),BR,-.75,PO('stand',fold=1))): per(g,k,ps,(x,y),h_,p,hr,None,yaw=yw,items=dict(item0='brown',x_staff='brown'),extra=st if k=='pilgrim2' else None,tone=1.08)
    land(g,[(0,.345),(.5,.325),(1,.345)],('#4a9a50','#2f7d42','#79b45a','#3c8c48','#97c265'),seed=65,step=.026,cut=.09,amp=.006);P,A=load('risen');at=(.5,.205);ht=.735;halo(g,hpos(A,at,ht,sx=.92),.092,cross=True,n=22);figure(g,P,at,ht,dict(cloth0='white',cloth1='ruby',cloth2='ruby'),A=A,hair=BR,sx=.92)
    # 前排：跪著的、孩子、羊
    per(g,'pilgrim3',PO('kneel',fold=1),(.235,.155),.50,dict(cloth0='blue',cloth1='rose'),BR,None,yaw=.95,tone=1.05);per(g,'pilgrim5',PO('walk',FRu=(-.9,0,.1),FRl=(-.5,0,0),head=(-.18,0,0)),(.365,.185),.335,dict(cloth0='gold'),BK,None,yaw=.85,tone=1.05);per(g,'pilgrim4',PO('kneel',fold=1),(.775,.155),.50,dict(cloth0='green',item0='brown'),GY,None,yaw=-.95,tone=1.05);per(g,'pilgrim5',PO('stand',FLu=(-.8,0,-.1),FLl=(-.5,0,0),head=(-.18,0,0)),(.640,.185),.335,dict(cloth0='teal'),BR,None,yaw=-.85,tone=1.05);beast(g,'sheep',(.115,.170),.115,.9);beast(g,'sheep',(.893,.165),.115,-.9);flowers(g,[(.325,.17,.0095),(.455,.165,.009),(.560,.168,.0095),(.70,.165,.009),(.165,.165,.0085),(.835,.163,.0085)])
    for x,y,s,f in((.225,.985,.066,1),(.315,1.045,.058,1),(.785,.975,.066,-1),(.690,1.045,.058,-1)): bird(g,x,y,s,f)
    M=INN&(VV<.130);lab=uniq(np.floor(UU/.05));g.lay(M,lab,pick(g,lab,('#1b3a86','#234a9e','#142c68'),.05,2),obj=9050);inscribe(g,'凡勞苦擔重擔的人可以到我這裏來',(.052,.122),x=(.060,.940),cells=8);border(g,'ruby','blue');g.finish();return g
WN=[w0,w1,w2,w3,w4,w5,w6,w7,w8,w9,w10,w11,w12]
if __name__=='__main__':
    for i in map(int,sys.argv[1:]):
        t=time.time()
        try: g=WN[i]();im=g.save(f'g{i}.png');g.save(f'g{i}.webp',84);cv2.imwrite(f'g{i}_s.jpg',cv2.resize(im[...,::-1],(576,1728),interpolation=cv2.INTER_AREA),[1,88]);print(i,round(time.time()-t,1),flush=True)
        except Exception: import traceback;print('ERR',i);traceback.print_exc()
