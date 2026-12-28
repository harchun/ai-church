from props import *
# 門楣山花：鴿子與光、兩位天使、雲（11.6 x 3.0 公尺，三角形）
TW,TH=2320,600;TP=200.
def tymp():
    P=Panel(TW,TH,TP);P.tilt=-.10;P.h[:]=.02;X,Y=P.XY();P.h+=nfield(TH,TW,70,5,4)*.006;P.add(rays(P,0,1.42,72,.055,.20,5.2,seed=3))
    P.el(cloud([(-.95,.42,.34),(-.45,.30,.36),(0,.24,.38),(.45,.30,.36),(.95,.42,.34),(-1.45,.24,.34),(1.45,.24,.34),(-2.0,.16,.34),(2.0,.16,.34),(-2.6,.10,.30),(2.6,.10,.30),(-3.3,.04,.30),(3.3,.04,.30),(-4.0,.0,.26),(4.0,.0,.26),(-4.7,-.05,.24),(4.7,-.05,.24)]),(0,0),1,pitch=0,base=.05,rel=.16,sg=.25,rnd=.02,clampd=.06,fine=.03)
    for s in(-1,1):
        ps=pose('kneel',FLu=(-.95,0,.05),FLl=(-1.15,0,-.35),FRu=(-.95,0,-.05),FRl=(-1.15,0,.35),neck=(-.10,0,0),head=(-.18,0,0));P.el(angel('pilgrim3',ps,open_=.95,sw=1.15),(s*2.05,.30),1.18,yaw=-s*1.0,base=.10,rel=.30,det=.75,sg=.12,rnd=.015,clampd=.05,fine=.03)
        o,f,J,M=person('pilgrim5',*pose('kneel',fold=1));P.el(angel('pilgrim5',pose('kneel',fold=1),open_=.9,sw=.85),(s*3.55,.12),.86,yaw=-s*1.1,base=.09,rel=.20,det=.75,sg=.10,rnd=.012,clampd=.04,fine=.025)
    for s in(-1,1):
        L=[];C=spl([(0,0,0),(s*.20,.20,0),(s*.46,.26,-.02),(s*.78,.10,-.05)],40);L.append(tube(C,np.linspace(.05,.018,40),10))
        for (n,u0,u1,l0,l1,w,a0,a1,z) in((11,.22,1.,.62,.56,.075,-2.95,-2.05,.0),(8,.0,.45,.44,.56,.075,-3.3,-2.95,.006),(12,.05,.97,.30,.26,.06,-3.2,-2.15,.030),(12,.05,.95,.15,.13,.045,-3.1,-2.2,.050)):
            for i in range(n):u=u0+(u1-u0)*i/(n-1);p=C[int(u*39)];l=l0+(l1-l0)*i/(n-1);a=a0+(a1-a0)*i/(n-1);mm=leaf(7,1,1.,.05,.30);L.append(put((mm[0]*np.array([w,l,l*.6]),mm[1]),1.,rz(s*a)@rx(-.05),p+np.array([0,0,z+.002*i])))
        P.el(cat(L),(s*.09,1.52),1.15,pitch=0,base=.10,rel=.14,det=.8,sg=.08,rnd=.012,clampd=.05,fine=.03)
    from sc3 import dovedesc;dovedesc(P,0,1.40,3.1,.16,.24,det=.7,sg=.12,rnd=.015,clampd=.05,fine=.03);return P
# 門框的葡萄藤飾帶，上下可以接（.46 x 1.84 公尺）
FW,FH=320,1280;FP=FW/.46
def frieze():
    P=Panel(FW,FH,FP);P.h[:]=.004;P.h+=nfield(FH,FW,40,6,3)*.0008;t=np.linspace(-.25,1.25,240);Q=lambda t:np.c_[.105*np.sin(t*2*np.pi*2),t*1.84,0*t];C=Q(t);P.el(tube(C,.0125*(1+.10*np.sin(np.arange(240)*1.3)),10),(0,0),1,pitch=0,base=.008,rel=.018,rnd=.003)
    for k in range(-1,6):
        for i in range(2):
            u=(k+.25+.5*i)/2;u=(k*2+i+.5)/4.
            if u<-.2 or u>1.2:continue
            s=1 if i==0 else -1;s=np.sign(np.sin(u*2*np.pi*2)) or 1;p=Q(np.array([u]))[0]
            P.el(put(vleaf(.105),1,rz(s*.75)@rx(-.15)),(p[0]-s*.135,p[1]+.02),1,pitch=0,base=.014,rel=.018,det=.9,sg=.03,rnd=.002,clampd=.02);P.el(put(vleaf(.075),1,rz(-s*.9)@rx(-.15)),(p[0]+s*.045,p[1]+.085),1,pitch=0,base=.014,rel=.016,det=.9,sg=.03,rnd=.002,clampd=.02)
            P.el(grapes(3+int(u*8)%4,.17,.0145),(p[0]-s*.06,p[1]-.055),1,pitch=0,base=.013,rel=.030,rnd=.0015,sg=.03);a=np.linspace(0,4.5*np.pi,60);P.el(tube(np.c_[s*(.06+np.cos(a)*(.034-.024*a/a[-1])),np.sin(a)*(.034-.024*a/a[-1]),0*a],.0042,6),(p[0]+s*.02,p[1]-.09),1,pitch=0,base=.010,rel=.010,rnd=.001)
    X,Y=P.XY();d=.23-np.abs(X);P.h=np.where(d<.014,.020*np.clip(d/.004,.5,1),P.h).astype(np.float32);return P
