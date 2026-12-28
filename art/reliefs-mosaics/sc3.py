from props import *
SW,SH=1024,1312;SP=SW/2.5
def new(seed=1):
    P=Panel(SW,SH,SP);P.tilt=.12;P.h[:]=.010;P.h+=nfield(SH,SW,60,seed+30,4)*.0016;return P
def ell(n,rx_,ry_,cx=0,cy=1.6,a0=0,a1=2*np.pi):a=np.linspace(a0,a1,n);return np.c_[cx+np.cos(a)*rx_,cy+np.sin(a)*ry_,np.zeros(n)]
def wreath(P,seed=1,rx_=1.02,ry_=1.34,cy=1.6,base=.020,rel=.050):
    """月桂冠：從下方兩邊往上長"""
    q=rs_(seed);L=[]
    for s in(-1,1):
        a=np.linspace(-np.pi/2+.10*s,np.pi/2-.05*s if s>0 else -np.pi*1.5+.05,58) if s>0 else np.linspace(-np.pi/2-.10,-np.pi*1.5+.05,58);C=np.c_[np.cos(a)*rx_,cy+np.sin(a)*ry_,0*a];T_=np.gradient(C,axis=0);T_/=np.linalg.norm(T_,axis=1,keepdims=True);L.append(tube(C,np.linspace(.030,.014,58),8))
        for i in range(1,58):
            t=T_[i];nn=np.array([-t[1],t[0],0])
            for k,(sd,lf) in enumerate(((-1,.27),(1,.27),(0,.24))):
                d=t*.86+nn*sd*(.55+q.uniform(-.08,.08))+np.array([0,0,.10+.10*(k==2)]);d/=np.linalg.norm(d);z=np.array([0,0,1.])-d*d[2];z/=np.linalg.norm(z);x=np.cross(d,z);L.append(put(leaf(7,.17,1,.10,.45),lf*q.uniform(.9,1.08),np.c_[x,d,z],C[i]+np.array([0,0,.012+.016*(k==2)])))
            if i%4==2:sd=1 if i%8==2 else -1;L.append(sph(C[i]+nn*sd*.085+np.array([0,0,.06]),.024,16))
    # 緞帶
    b=np.array([0,cy-ry_,.05])
    for s in(-1,1):
        Pp=spl([b,b+np.array([s*.16,.10,.03]),b+np.array([s*.26,.0,.03]),b+np.array([s*.12,-.05,.02]),b],30);w=np.linspace(-.035,.035,5);L.append(grid(np.stack([Pp+np.array([0,k,.012*np.cos(k*40)]) for k in w])));Pp=spl([b,b+np.array([s*.14,-.10,.0]),b+np.array([s*.24,-.07,.0]),b+np.array([s*.42,-.17,.0])],26);L.append(grid(np.stack([Pp+np.array([k*.4,k,.0]) for k in w])))
    L.append(sph(b,(.06,.055,.05),20));P.el(cat(L),(0,0),1,pitch=0,base=base,rel=rel,det=.8,sg=.05,rnd=.004,clampd=.04)
def rosette(P,x,y,r,base=.014,rel=.045):
    L=[]
    for n,l,w,e,o in((8,1.,.34,.15,0),(8,.72,.32,.5,np.pi/8),(6,.42,.36,.95,0)):
        for i in range(n):a=i/n*2*np.pi+o;d=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)]);z=np.array([0,0,1.])-d*d[2];z/=np.linalg.norm(z);xx=np.cross(d,z);L.append(put(leaf(9,w,1,-.12,.35),r*l,np.c_[xx,d,z],(0,0,.0)))
    L.append(sph((0,0,r*.28),r*.16,20));P.el(cat(L),(x,y),1,pitch=0,base=base,rel=rel,det=.8,sg=.03,rnd=.003,clampd=.03)
def corners(P,seed):
    for s in(-1,1):
        for y in(.24,2.96):
            rosette(P,s*1.02,y,.17)
            for k in range(3):
                v=1 if y<1 else -1;L=[];Q=spl([(0,0,0),(-s*.18,v*.03,0),(-s*.34,v*.10,0),(-s*.40,v*.02,0),(-s*.34,-v*.02,0)] if k==0 else [(0,0,0),(-s*.02,v*.18,0),(-s*.08,v*.36,0),(0,v*.42,0),(s*.03,v*.36,0)],30)
                if k<2:
                    L.append(tube(Q,np.linspace(.016,.006,30),8));t=np.gradient(Q,axis=0)
                    for i in range(6,28,5):d=t[i]/np.linalg.norm(t[i]);e=np.array([-d[1],d[0],0])*(1 if i%2 else -1);u=d*.7+e*.7;L.append(put(leaf(5,.24,1,.1,.4),.11,np.c_[np.cross(u,[0,0,1]),u,[0,0,1]],Q[i]))
                    P.el(cat(L),(s*1.02-(s*.14 if k==0 else 0),y+(v*.14 if k==1 else 0)),1,pitch=0,base=.013,rel=.026,det=.8,sg=.03,rnd=.003)
def border(P):# 聯珠邊
    X,Y=P.XY();dx=np.minimum(np.abs(X-1.25),np.abs(X+1.25));dy=np.minimum(Y,3.2-Y);d=np.minimum(dx,dy);P.h=np.where(d<.045,.030*np.clip(d/.006,.6,1),P.h);P.h=np.where((d>=.045)&(d<.052),.010,P.h).astype(np.float32);L=[]
    for i in range(44):
        for s in(-1,1):L.append(sph((s*1.178,.072+i*.0711,0),.026,14))
    for i in range(33):
        for y in(.072,3.128):L.append(sph((-1.138+i*.0711,y,0),.026,14))
    P.el(cat(L),(0,0),1,pitch=0,base=.012,rel=.026,rnd=.003)
def base(seed):P=new(seed);P.h+=rays(P,0,1.6,56,.006,.10,1.05,seed=seed);corners(P,seed);wreath(P,seed);border(P);return P
def dovedesc(P,x,y,s,base,rel,**k):
    m=animal('dovef');V,F=m[:2];V=V@rx(1.22).T;L=[(V,F)]
    for i in range(9):t=(i-4)/4;L.append(put(leaf(7,.17,1,.05,.35),.155+.012*(1-abs(t)),rz(-t*.55),(t*.012,.060,.035+.004*(1-abs(t)))))
    for i in range(7):t=(i-3)/3;L.append(put(leaf(7,.20,1,.05,.35),.085,rz(-t*.55),(t*.010,.055,.052)))
    P.el(cat(L),(x,y),s,yaw=0,pitch=0,base=base,rel=rel,**k)
def y1():# 羔羊與旌旗
    P=base(1);X,Y=P.XY();d=np.hypot(X-.38,Y-1.93);P.h=np.where((d<.30)&(d>.255),.030,np.where(d<.255,.016+np.where((np.abs(X-.38)<.035)|(np.abs(Y-1.93)<.035),.010,0),P.h)).astype(np.float32)
    P.el(tube([(0,0,0),(.0,1.62,0)],.022,12),(-.10,.78),1,pitch=0,roll=.06,base=.020,rel=.024);T=np.linspace(0,1,30);w=np.linspace(-1,1,10);fl=np.stack([np.c_[-.05-.62*T,k*.17*(1-.05*np.sin(T*9))-.06*T+.03*np.sin(T*8),.03*np.sin(T*10)+0*T] for k in w]);P.el(grid(fl),(-.15,2.16),.86,pitch=0,base=.022,rel=.030,sg=.04)
    for a,b in(((-.12,0),(.12,0)),((0,-.11),(0,.11))):P.el(tube([(a[0],a[1],0),(b[0],b[1],0)],.022,10),(-.41,2.13),.86,pitch=0,base=.048,rel=.010)
    m=animal('sheep',{'humR':(-.55,0,0),'radR':(.5,0,0),'neck1':(-.18,0,0),'neck2':(-.12,0,0),'head':(.15,-.5,0)},curl=1);P.el(m[:2],(.00,.98),1.16,yaw=1.12,base=.030,rel=.105,det=.6,sg=.09,clampd=.03)
    return P
def y2():# 鴿子與橄欖枝
    P=base(2);P.add(rays(P,0,1.75,48,.010,.16,.95,seed=3));
    for s in(-1,1):# 翅膀
        L=[];C=spl([(0,0,0),(s*.20,.20,0),(s*.46,.26,-.02),(s*.78,.10,-.05)],40);L.append(tube(C,np.linspace(.05,.018,40),10))
        for (n,u0,u1,l0,l1,w,a0,a1,z) in((11,.22,1.,.62,.56,.075,-2.95,-2.05,.0),(8,.0,.45,.44,.56,.075,-3.3,-2.95,.006),(12,.05,.97,.30,.26,.06,-3.2,-2.15,.030),(12,.05,.95,.15,.13,.045,-3.1,-2.2,.050)):
            for i in range(n):u=u0+(u1-u0)*i/(n-1);p=C[int(u*39)];l=l0+(l1-l0)*i/(n-1);a=a0+(a1-a0)*i/(n-1);mm=leaf(7,1,1.,.05,.30);L.append(put((mm[0]*np.array([w,l,l*.6]),mm[1]),1.,rz(s*a)@rx(-.05),p+np.array([0,0,z+.002*i])))
        P.el(cat(L),(s*.07,1.80),.84,pitch=0,base=.024,rel=.055,det=.8,sg=.05,rnd=.004,clampd=.03)
    dovedesc(P,0,1.72,2.30,.046,.085,det=.7,sg=.07,clampd=.03)
    L=[];C=spl([(0,0,0),(.10,-.12,0),(.30,-.20,0),(.52,-.18,0)],40);L.append(tube(C,np.linspace(.012,.006,40),8));q=rs_(4)
    for i in range(4,40,3):
        for s in(-1,1):t=C[i]-C[i-1];t/=np.linalg.norm(t);e=np.array([-t[1],t[0],0])*s;d=t*.6+e*.8;L.append(put(leaf(7,.20,1,.1,.4),.16,np.c_[np.cross(d,[0,0,1]),d,[0,0,1]],C[i]))
        if i%6==4:L.append(sph(C[i]+np.array([0,-.05,.02]),(.022,.03,.022),14))
    P.el(cat(L),(.02,1.12),1,pitch=0,base=.034,rel=.040,det=.8,sg=.03,rnd=.003);return P
def y3():# 葡萄
    P=base(3);q=rs_(8);C=spl([(-.10,.55,0),(.10,.95,0),(-.12,1.4,0),(.12,1.85,0),(-.05,2.3,0),(.12,2.55,0)],80);P.el(tube(C,np.linspace(.055,.022,80)*(1+.10*np.sin(np.arange(80)*1.7)),14),(0,0),1,pitch=0,base=.020,rel=.036,sg=.03)
    for i,(u,s) in enumerate(((.10,-1),(.24,1),(.38,-1),(.52,1),(.66,-1),(.80,1),(.92,-1))):
        p=C[int(u*79)];Q=spl([p,p+np.array([s*.16,.12,0]),p+np.array([s*.34,.10,0]),p+np.array([s*.44,-.02,0])],24);P.el(tube(Q,np.linspace(.018,.008,24),8),(0,0),1,pitch=0,base=.022,rel=.020)
        P.el(put(grapes(i+3,.44,.040),1),(p[0]+s*.40,p[1]+.02),1,pitch=0,base=.028,rel=.060,det=.7,sg=.05,rnd=.003,clampd=.03)
        for k,(dx,dy,sc,a) in enumerate(((.20,.17,.24,-.5),(.42,.12,.20,-1.1),(.06,.02,.17,.6))):P.el(put(vleaf(sc),1,rz(-s*a)@rx(-.25)),(p[0]+s*dx,p[1]+dy),1,pitch=0,base=.040,rel=.030,det=.9,sg=.04,rnd=.003,clampd=.03)
        a=np.linspace(0,5*np.pi,60);P.el(tube(np.c_[np.cos(a)*(.05-.03*a/a[-1])+s*.02*a,np.sin(a)*(.05-.03*a/a[-1])+.004*a,0*a],.006,6),(p[0]-s*.08,p[1]+.05),1,pitch=0,base=.024,rel=.012,rnd=.002)
    return P
def y4():# 麥穗與餅
    P=base(4);q=rs_(9)
    for i in range(27):
        t=(i-13)/13;a=t*.40;R=rz(-a);l=1.18+.20*np.cos(t*1.4)+q.uniform(-.06,.06);C=spl([(0,-.75,0),(0,0,0),(t*.05,l*.55,0),(t*.10,l,0)],40);L=[tube(C,.010,6)];T_=np.gradient(C,axis=0);T_/=np.linalg.norm(T_,axis=1,keepdims=True)
        for k in range(28,40):
            for s in(-1,1,0):t_=T_[k];e=np.array([-t_[1],t_[0],0])*s;d=t_*.86+e*.5+np.array([0,0,.2*(s==0)]);d/=np.linalg.norm(d);z=np.array([0,0,1.])-d*d[2];z/=np.linalg.norm(z);L.append(put(leaf(7,.26,1,.05,-.9),.105,np.c_[np.cross(d,z),d,z],C[k]+e*.012));L.append(tube([C[k]+d*.09,C[k]+d*.24],.0028,4)) if s else 0
        V,F=cat(L);P.el((V@R.T,F),(t*.05,1.30),1,pitch=0,base=.022+.010*(1-abs(t)),rel=.030,det=.8,sg=.03,rnd=.003)
    for k in range(3):P.el(tube(spl([(-.20,-.04+.05*k,0),(-.07,-.07+.05*k,.05),(.07,-.02+.05*k,.05),(.20,-.05+.05*k,0)],24),.020,8),(0,1.32),1,pitch=0,base=.040,rel=.024)
    for x,y,r in((-.36,.60,.19),(.36,.60,.19),(0,.54,.23)):
        V,F=sph((0,0,0),(r,r*.62,r*.5),60);P.el((V,F),(x,y),1,pitch=0,base=.034,rel=.055,sg=.08)
        for a in(-.5,0,.5):P.el(tube(spl([(-r*.5,.03+a*r*.5,0),(0,.05+a*r*.5,0),(r*.5,.03+a*r*.5,0)],16),.010,6),(x,y),1,pitch=0,base=.084,rel=.008)
    return P
def y5():# 金燈臺
    P=base(5);b=[(.0,0),(.30,.0),(.30,.05),(.22,.08),(.20,.14),(.09,.20),(.05,.26),(.045,.40),(.075,.44),(.045,.48),(.04,.70),(.075,.75),(.045,.80),(.04,1.02),(.075,1.07),(.045,1.12),(.04,1.44),(.07,1.48),(.09,1.56),(.10,1.60),(0,1.60)];P.el(lathe(b,60),(0,.62),1,pitch=.10,base=.026,rel=.070,sg=.06)
    for j,(r,y) in enumerate(((.26,1.05),(.50,.78),(.74,.51))):
        for s in(-1,1):
            a=np.linspace(0,np.pi/2,40);C=np.c_[s*np.sin(a)*r,y+.0+(1-np.cos(a))*(1.44-y)*1.0,0*a];L=[tube(C,.030,12)]
            for u in(.35,.68):p=C[int(u*39)];t=C[int(u*39)+1]-p;t/=np.linalg.norm(t);R=np.c_[np.cross(t,[0,0,1]),t,[0,0,1]];L.append(put(lathe([(.030,-.05),(.055,-.02),(.065,.02),(.050,.05),(.030,.06)],24),1,R,p))
            L.append(put(lathe([(.03,0),(.065,.03),(.085,.11),(.09,.15),(0,.15)],30),1,None,(s*r,1.44,0)));P.el(cat(L),(0,.62),1,pitch=.05,base=.026,rel=.048,sg=.04)
    for x in(-.74,-.50,-.26,0,.26,.50,.74):
        h=lathe([(0,0),(.030,.03),(.040,.08),(.026,.15),(.010,.21),(0,.24)],20);P.el(h,(x,2.24 if x==0 else 2.22),1,pitch=0,base=.030,rel=.030);P.add(np.where(P.h<.030,rays(P,x,2.34,16,.006,.05,.15,seed=2),0))
    return P
def y6():# 五餅二魚
    P=base(6);q=rs_(3)
    # 籃子
    a=np.linspace(np.pi,2*np.pi,60);n=9
    for j in range(n):
        v=j/(n-1);r=.46+.22*v;y=.80+.46*v;x=np.linspace(-r,r,90);z=.30*np.sqrt(np.maximum(0,1-(x/r)**2));w=.018*np.sin(x*60+np.pi*(j%2));P.el(tube(np.c_[x,np.full(90,0.)-.10*np.sqrt(np.maximum(0,1-(x/r)**2)),z+w],.034,10),(0,y),1,pitch=0,base=.026,rel=.050,sg=.05,rnd=.004)
    x=np.linspace(-.70,.70,120);z=.32*np.sqrt(np.maximum(0,1-(x/.70)**2))
    for k in(0,np.pi):P.el(tube(np.c_[x,-.105*np.sqrt(np.maximum(0,1-(x/.70)**2))+.022*np.sin(x*34+k),z+.022*np.cos(x*34+k)],.030,10),(0,1.30),1,pitch=0,base=.030,rel=.056,rnd=.004)
    for x,y,r,b in((-.36,1.42,.21,.022),(.36,1.42,.21,.022),(0,1.46,.23,.026),(-.19,1.60,.20,.020),(.20,1.60,.20,.020)):
        y0=y;V,F=sph((0,0,0),(r,r*.66,r*.5),50);sv=P.h.copy();P.el((V,F),(x,y),1,pitch=0,base=b,rel=.050,sg=.08);m=(P.XY()[1]<1.30-.105*np.sqrt(np.clip(1-(P.XY()[0]/.70)**2,0,1)))&(np.abs(P.XY()[0])<.72);P.h=np.where(m,sv,P.h).astype(np.float32)
    for s,y,a in((1,2.05,.16),(-1,2.35,.16)):
        V,F=fish(1.16);V=V@(ry(np.pi) if s>0 else np.eye(3)).T@rz(s*a).T;P.el((V,F),(0,y),1,pitch=0,base=.026,rel=.070,det=.7,sg=.08);X,Y=P.XY()
        u=(X*np.cos(s*a)+(Y-y)*np.sin(s*a))*(-s);v=-X*np.sin(s*a)+(Y-y)*np.cos(s*a);M=(np.abs(u)<.36)&(np.abs(v)<.19)&(P.h>.05);c=np.hypot(((u*17+.5*(np.floor(v*22)%2))%1)-.5,((v*22)%1)-.25);P.h=np.where(M,P.h+.005*np.clip(1-np.abs(c-.5)*6,0,1),P.h).astype(np.float32)
    return P
def y7():# 錨
    P=base(7)
    L=[tube([(0,-.72,0),(0,.70,0)],np.array([.070,.050]),14),tube([(-.36,.46,0),(.36,.46,0)],.040,12),sph((-.38,.46,0),.065,20),sph((.38,.46,0),.065,20)];a=np.linspace(0,2*np.pi,50);L.append(tube(np.c_[np.cos(a)*.13,.84+np.sin(a)*.13,0*a],.030,12));P.el(cat(L),(0,1.62),1,pitch=0,base=.030,rel=.055,sg=.05)
    for s in(-1,1):
        C=spl([(0,-.78,0),(s*.30,-.72,0),(s*.54,-.50,0),(s*.64,-.20,0)],40);P.el(tube(C,np.linspace(.080,.040,40),14),(0,1.62),1,pitch=0,base=.030,rel=.050,sg=.05);P.el((np.array([[s*.40,-.30,0],[s*.80,-.30,0],[s*.66,.10,0],[s*.62,-.24,.09]]),np.array([[0,1,3],[1,2,3],[2,0,3]])),(0,1.62),1,pitch=0,base=.034,rel=.050)
    t=np.linspace(0,1,260);C=np.c_[.20*np.sin(t*14)*(1-.15*t)+.04,.78-1.5*t,.10*np.cos(t*14)];r=.030;tw=t*150
    for k in range(3):P.el(tube(C+np.c_[np.cos(tw+k*2.09)*r*.55,np.zeros(260),np.sin(tw+k*2.09)*r*.55],r*.62,7),(0,1.62),1,pitch=0,base=.040,rel=.060,sg=.06,rnd=.003)
    X,Y=P.XY();q=((X/1.02)**2+((Y-1.6)/1.34)**2)<.62
    for i in range(5):y0=.86-.075*i;w=np.clip(1-np.abs((Y-(y0+.030*np.sin(X*13+i*1.4)))/.022),0,1);P.h=np.where(q&(P.h<.034),P.h+.012*w,P.h).astype(np.float32)
    return P
def y8():# 十架與光
    P=base(8);P.add(rays(P,0,1.86,60,.013,.10,1.0,seed=8));w=.10
    for (cx,cy,sx,sy) in((0,1.62,.17,1.70),(0,1.98,.98,.17)):P.el(cat([box((0,0,0),(sx,sy,.10)),box((0,0,.05),(sx*.62 if sx<sy else sx*.97,sy*.62 if sy<sx else sy*.97,.05))]),(cx,cy),1,pitch=0,base=.030,rel=.040,rnd=.006,sg=.03,flat=.7)
    for x,y in((0,2.47),(0,.77),(-.49,1.98),(.49,1.98)):
        for a in(0,2.094,4.189):P.el(sph((0,0,0),(.065,.065,.05),24),(x+np.sin(a+ (0 if y>2.2 else np.pi if y<1 else (-1 if x<0 else 1)*np.pi/2))*.075,y+np.cos(a+(0 if y>2.2 else np.pi if y<1 else (-1 if x<0 else 1)*np.pi/2))*.075),1,pitch=0,base=.032,rel=.034)
    q=rs_(5);t=np.linspace(0,1,120);C=np.c_[.17*np.sin(t*13+.6),.80+1.05*t,.11*np.cos(t*13+.6)];P.el(tube(C,np.linspace(.024,.010,120),8),(0,0),1,pitch=0,base=.050,rel=.050,rnd=.003)
    for i in range(6,118,9):
        s=np.sign(C[i,0]) or 1;P.el(put(vleaf(.11),1,rz(-s*1.0)@rx(-.2)),(C[i,0]+s*.10,C[i,1]),1,pitch=0,base=.060,rel=.026,det=.9,sg=.03,rnd=.003)
        if i%27==6:P.el(grapes(i,.22,.022),(C[i,0]-s*.02,C[i,1]-.04),1,pitch=0,base=.064,rel=.034,rnd=.003)
    return P
