import cairocffi as C,numpy as np,math,random
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import binary_dilation,gaussian_filter
W,H=512,1536;A='../church/a/'
def rgb(h): return tuple(int(h[i:i+2],16)/255 for i in(1,3,5))
class S:
    def __init__(s,w=W,h=H):
        s.w,s.h=w,h;s.sf=C.ImageSurface(C.FORMAT_ARGB32,w,h);s.c=C.Context(s.sf);s.c.set_antialias(C.ANTIALIAS_NONE);s.df=C.ImageSurface(C.FORMAT_ARGB32,w,h);s.d=C.Context(s.df);s.d.set_line_cap(1);s.d.set_line_join(1)
    def fill(s,col): s.c.set_source_rgb(*rgb(col));s.c.fill()
    def poly(s,p,col):
        s.c.move_to(*p[0]);[s.c.line_to(*q) for q in p[1:]];s.c.close_path();s.fill(col)
    def path(s,m,cs,col):
        s.c.move_to(*m);[s.c.curve_to(*q) if len(q)==6 else s.c.line_to(*q) for q in cs];s.c.close_path();s.fill(col)
    def circ(s,x,y,r,col,ry=None):
        s.c.save();s.c.translate(x,y);s.c.scale(r,ry or r);s.c.arc(0,0,1,0,7);s.c.restore();s.fill(col)
    def ring(s,x,y,r,w,col): s.c.set_source_rgb(*rgb(col));s.c.set_line_width(w);s.c.arc(x,y,r,0,6.2832);s.c.stroke()
    def line(s,p,w,col='#1a1430',a=.8):
        s.d.set_source_rgba(*rgb(col),a);s.d.set_line_width(w);s.d.move_to(*p[0])
        for q in p[1:]: s.d.curve_to(*q) if len(q)==6 else s.d.line_to(*q)
        s.d.stroke()
    def dot(s,x,y,r,col='#1a1430',a=1): s.d.set_source_rgba(*rgb(col),a);s.d.arc(x,y,r,0,7);s.d.fill()
    def rays(s,cx,cy,cols,n=36,rings=(130,300,520,800,1700)):
        r0=0
        for k,r1 in enumerate(rings):
            for i in range(n):
                a,b=i*2*math.pi/n+k*.08,(i+1)*2*math.pi/n+k*.08;s.c.arc(cx,cy,r1,a,b);s.c.arc_negative(cx,cy,r0,b,a);s.c.close_path();s.fill(cols[(i*(1+k%2)+k)%len(cols)])
            r0=r1
        s.circ(cx,cy,58,'#ffd97a');s.star(cx,cy,50,22,12,'#fff6d0')
    def star(s,x,y,R,r,n,col): s.poly([(x+math.sin(j*math.pi/n)*(r if j%2 else R),y-math.cos(j*math.pi/n)*(r if j%2 else R)) for j in range(2*n)],col)
    def person(s,x,y,h,robe,mantle,arms='down',halo='#ffd34d',hair='#4a2a1a',beard=True,skin='#e9b98c',f=1,veil=None):
        u=h/8.;hy=y-h+u*1.0;P=lambda a,b:(x+a*u*f,y-h+b*u)
        if halo: s.circ(x,hy,u*1.25,halo);s.ring(x,hy,u*1.12,u*.14,'#fff2b0')
        s.path(P(-.9,1.75),[P(-1.7,3)+P(-1.7,5.5)+P(-2.0,8),P(2.0,8),P(1.6,5.5)+P(1.7,3)+P(.9,1.75)],robe)
        s.path(P(-.95,1.7),[P(-1.9,3)+P(-2.1,6)+P(-1.9,8),P(-.6,8),P(-.5,6)+P(.4,4.4)+P(1.25,2.9),P(.9,1.75)],mantle)
        s.path(P(-.55,8),[P(-.4,6)+P(.5,4.6)+P(1.3,3.1),P(1.5,3.9)+P(.7,5.2)+P(.35,8)],'#f3e4c0' if robe!='#f7f1dc' else '#e7c25a')
        def arm(a,b,c,col):
            q=[P(*a),P(*b),P(*c)]
            s.c.set_source_rgb(*rgb(col));s.c.set_line_width(u*.8);s.c.set_line_cap(1);s.c.set_line_join(1);s.c.move_to(*q[0]);s.c.line_to(*q[1]);s.c.line_to(*q[2]);s.c.stroke();dx,dy=q[2][0]-q[1][0],q[2][1]-q[1][1];l=math.hypot(dx,dy);s.circ(q[2][0]+dx/l*u*.35,q[2][1]+dy/l*u*.35,u*.33,skin)
        J={'down':[((-1.1,2.2),(-1.5,3.4),(-1.3,4.6)),((1.1,2.2),(1.5,3.4),(1.3,4.6))],'up':[((-1.1,2.2),(-2.1,1.9),(-2.5,.5)),((1.1,2.2),(2.1,1.9),(2.5,.5))],'out':[((-1.1,2.2),(-2.1,3.1),(-3.1,2.7)),((1.1,2.2),(2.1,3.1),(3.1,2.7))],'pray':[((-1.1,2.2),(-1.4,3.6),(-.25,3.1)),((1.1,2.2),(1.4,3.6),(.25,3.1))],'bless':[((-1.1,2.2),(-1.5,3.5),(-.5,4.0)),((1.1,2.2),(2.0,2.5),(2.1,.9))],'hold':[((-1.1,2.2),(-1.6,3.5),(-.6,3.9)),((1.1,2.2),(1.6,3.5),(.6,3.9))]}[arms]
        for q,c in zip(J,(mantle,robe)): arm(*q,c)
        if veil: s.path((x-u*.85,hy+u*1.1),[(x-u*1.1,hy-u*1.3,x+u*1.1,hy-u*1.3,x+u*.85,hy+u*1.1)],veil)
        else: s.path((x-u*.68,hy+u*.75),[(x-u*1.0,hy-u*1.15,x+u*1.0,hy-u*1.15,x+u*.68,hy+u*.75)],hair)
        s.circ(x,hy,u*.55,skin,u*.72)
        if beard and not veil: s.path((x-u*.5,hy+u*.15),[(x-u*.45,hy+u*1.25,x+u*.45,hy+u*1.25,x+u*.5,hy+u*.15),(x+u*.2,hy+u*.42,x-u*.2,hy+u*.42,x-u*.5,hy+u*.15)],hair)
        w=max(1.6,u*.07)
        for e in(-1,1):
            s.line([(x+e*u*.34,hy-u*.13),(x+e*u*.27,hy-u*.22,x+e*u*.15,hy-u*.22,x+e*u*.1,hy-u*.1)],w*1.3);s.dot(x+e*u*.22,hy-u*.08,u*.065);s.line([(x+e*u*.38,hy-u*.27),(x+e*u*.28,hy-u*.36,x+e*u*.15,hy-u*.34,x+e*u*.09,hy-u*.27)],w)
        s.line([(x+u*.04,hy-u*.08),(x+u*.1,hy+u*.17),(x-u*.02,hy+u*.19)],w*.8,a=.6);s.line([(x-u*.14,hy+u*.36),(x-u*.05,hy+u*.4,x+u*.05,hy+u*.4,x+u*.14,hy+u*.36)],w,'#8c2f2a')
        for i,a in enumerate((-1.5,-1.05,-.1,.95,1.35)): s.line([P(a*.6,2.6+i%2*.5),P(a*.8,4.5)+P(a*1.1,6)+P(a*1.15,7.85)],w*1.2,a=.5)
        return u,hy
    def sheep(s,x,y,k,f=1,col='#fbf6e6'):
        for a in(-.5,-.25,.3,.52): s.poly([(x+a*k,y-.35*k),(x+a*k+.09*k,y-.35*k),(x+a*k+.09*k,y),(x+a*k,y)],'#5b4a44')
        for a,b,r in((-.45,-.55,.27),(-.15,-.66,.31),(.2,-.64,.3),(.46,-.52,.25),(0,-.42,.33)): s.circ(x+a*k,y+b*k,r*k,col)
        s.circ(x+f*.78*k,y-.74*k,.2*k,'#6a5148',.15*k);s.circ(x+f*.62*k,y-.84*k,.14*k,col);s.dot(x+f*.8*k,y-.77*k,.028*k,'#ffffff')
    def dove(s,x,y,k,col='#ffffff'):
        s.path((x-1.0*k,y-.9*k),[(x-.7*k,y-.2*k,x-.4*k,y+.0*k,x-.12*k,y+.05*k),(x+.12*k,y+.05*k),(x+.4*k,y,x+.7*k,y-.2*k,x+1.0*k,y-.9*k),(x+.75*k,y+.3*k,x+.4*k,y+.35*k,x+.2*k,y+.42*k),(x+.35*k,y+1.0*k),(x-.35*k,y+1.0*k),(x-.2*k,y+.42*k),(x-.4*k,y+.35*k,x-.75*k,y+.3*k,x-1.0*k,y-.9*k)],col);s.circ(x,y-.12*k,.17*k,col)
        for i in range(4):
            for e in(-1,1): s.line([(x+e*(.3+i*.15)*k,y+(.25-i*.1)*k),(x+e*(.42+i*.16)*k,y-(.1+i*.17)*k)],max(1.5,k*.02),'#5a6fae',.7)
        s.poly([(x-.05*k,y-.26*k),(x+.05*k,y-.26*k),(x,y-.36*k)],'#f2a33a')
    def hills(s,y,col,a=40,ph=0): s.poly([(0,s.h)]+[(q,y+math.sin(q/s.w*5+ph)*a) for q in range(0,s.w+17,16)]+[(s.w,s.h)],col)
    def waves(s,y0,y1,cols):
        i=0;y=y0
        while y<y1:
            s.poly([(0,y1)]+[(q,y+math.sin(q/42+i*1.3)*13) for q in range(0,s.w+9,8)]+[(s.w,y1)],cols[i%len(cols)]);y+=38;i+=1
    def finish(s,name,seed=1,n=760,border=True,round_=False,q=88):
        w,h=s.w,s.h;b=np.frombuffer(s.sf.get_data(),np.uint8).reshape(h,w,4)[...,2::-1].astype(np.int32)
        if border:
            m=30;B=b.copy();r=w/2;Y,X=np.mgrid[:h,:w];ins=np.where(Y<r,np.hypot(X-r,Y-r),np.abs(X-r));e=(ins>r-m)|(Y>h-m);t=((X+Y)//34)%3;pal=np.array([[178,30,44],[240,184,52],[30,74,176]]);B[e]=pal[t][e];b=B;edge2=(np.abs(ins-(r-m))<3)|((np.abs(Y-(h-m))<3)&(ins<r-m))
        key=b[...,0]*65536+b[...,1]*256+b[...,2];g=np.random.default_rng(seed);pts=g.random((n,2))*[h,w];Y,X=np.mgrid[:h,:w];wob=gaussian_filter(g.normal(size=(h,w)),14)*60
        lab=cKDTree(pts).query(np.c_[(Y+wob).ravel(),(X+wob[::-1]).ravel()])[1].reshape(h,w)
        def ed(k): e=np.zeros((h,w),bool);e[:-1]|=k[:-1]!=k[1:];e[:,:-1]|=k[:,:-1]!=k[:,1:];return e
        big=ed(key);sm=ed(lab)
        # light parts (skin, faces) keep larger panes
        skin=(b[...,0]>205)&(b[...,1]>150)&(b[...,1]<200)&(b[...,2]>110)&(b[...,2]<165);sm&=~skin
        j=g.normal(1,.13,(n,))[lab]*(1+.10*np.sin(key%97));hue=g.normal(0,9,(n,3))[lab];x=np.clip(b*j[...,None]+hue,0,255)
        tex=gaussian_filter(g.normal(size=(h,w)),1.2)*16+gaussian_filter(g.normal(size=(h,w)),9)*130;x=x*(1+tex[...,None]/255)
        lead=binary_dilation(big,iterations=2)|binary_dilation(sm,iterations=1)
        if border: lead|=edge2
        sh=gaussian_filter(lead.astype(float),5);x=x*(1.12-.55*np.clip(sh,0,1))[...,None];hi=np.clip(x/255,0,1);x=255*hi**.86
        x[lead]=[22,20,34];rim=np.roll(lead,(-1,-1),(0,1))&~lead;x[rim]=x[rim]*.7+60
        d=np.frombuffer(s.df.get_data(),np.uint8).reshape(h,w,4).astype(float);a=d[...,3:]/255;x=x*(1-a)+d[...,2::-1]
        im=Image.fromarray(np.clip(x,0,255).astype(np.uint8));im.save(A+name+'.webp',quality=q,method=5);return im
B1=['#1d3f9e','#2a56c4','#1a3384','#3568d8','#24489f'];DW=['#f7b548','#ef8a4a','#e8645a','#c94f7c','#f5cc6a','#8a4fa8'];NT=['#131f5e','#1b2c7c','#22368f','#0f1a4e','#2b45a6'];GN=['#2f7a4a','#3f9a58','#246040','#57ab62'];SEA=['#1f6fb0','#2f8cc8','#1a5a9c','#49a6d8']
im=[]
s=S();s.rays(256,470,B1+['#4d7fe6','#6a5fd0']);s.circ(256,470,120,'#ffcf3f');s.star(256,470,205,128,16,'#ff9f2e');s.circ(256,470,112,'#ffe88a');s.circ(110,250,50,'#eef2ff');s.circ(130,238,42,'#24489f')
for x,y,r in((390,210,22),(330,130,16),(210,150,18),(80,420,16),(440,380,18),(70,620,14),(450,600,16)): s.star(x,y,r,r*.4,5,'#fff3b8')
s.dove(256,760,95);s.waves(960,1536,SEA);s.hills(1290,'#2f7a4a',50,1)
for x,y,k in((130,1090,1),(360,1150,-1),(210,1210,1)): s.path((x-60*k,y),[(x-20*k,y-44,x+30*k,y-30,x+48*k,y),(x+30*k,y+30,x-20*k,y+44,x-60*k,y)],'#ff9a4a');s.poly([(x-50*k,y),(x-92*k,y-30),(x-92*k,y+30)],'#f06a3a');s.dot(x+26*k,y-8,5)
for x in(70,170,300,420): s.path((x,1536),[(x-12,1420,x+10,1400,x,1340),(x+30,1400,x+22,1450,x+16,1536)],'#7cc05a')
im.append(s.finish('g0',1))
s=S();s.rays(256,560,['#f7cf62','#f3b04a','#8fc3e8','#6faee0','#f9e09a','#5a97d4']);s.hills(1180,'#3f9a58',30);s.path((215,1300),[(240,1100,232,900,170,740),(236,800),(256,640),(280,800),(342,740),(280,900,276,1100,305,1300)],'#7a4a2a')
for i in range(26): a=i*2.4;r=46*math.sqrt(i);s.circ(256+math.cos(a)*r*.86,560+math.sin(a)*r,62,GN[i%4])
for i in range(13): a=i*2.4+.6;r=60*math.sqrt(i+.6);s.circ(256+math.cos(a)*r*.86,570+math.sin(a)*r,22,'#d8262e')
s.c.set_source_rgb(*rgb('#c9d23a'));s.c.set_line_width(30);s.c.set_line_cap(1);s.c.move_to(330,1240);s.c.curve_to(150,1200,170,1120,290,1090);s.c.curve_to(370,1060,170,1010,215,950);s.c.curve_to(250,900,340,930,330,870);s.c.stroke();s.circ(338,858,26,'#dfe65a');s.dot(346,852,5);s.line([(360,866),(386,872)],3,'#b01c2a')
s.waves(1390,1536,SEA);s.sheep(110,1350,110);s.sheep(410,1370,100,-1)
for x in(60,180,330,460): s.star(x,1250+x%3*25,24,10,6,'#ffb3c7')
im.append(s.finish('g1',2))
s=S();s.rays(256,900,['#5a86d6','#7fa6e6','#9fc0f0','#466fc4','#b9d0f4'])
for i,c in enumerate(['#d8323a','#f0813a','#f7cf4a','#4aa65a','#3a7ad0','#6a4ab8']): s.ring(256,720,390-i*28,29,c)
s.waves(1130,1536,SEA);s.path((40,960),[(70,1200,440,1200,472,960),(400,1010,110,1010,40,960)],'#8a5630');s.poly([(116,985),(396,985),(396,860),(116,860)],'#a86f3e');s.poly([(90,866),(422,866),(256,760)],'#b8433a')
for x in(150,230,310): s.poly([(x,960),(x+44,960),(x+44,895),(x,895)],'#ffd97a')
s.person(256,880,250,'#7a4fb0','#c98a3a','up');s.dove(256,330,100);s.line([(256,300),(300,270),(340,280)],5,'#2f7a4a',1);[s.dot(300+i*13,272+(i%2)*12,7,'#57ab62') for i in range(4)];s.waves(1190,1536,SEA)
im.append(s.finish('g2',3))
s=S();s.rays(256,260,NT,40)
for i in range(46): x,y=30+(i*137)%452,60+(i*211)%720;s.star(x,y,10+i*7%17,4+i%4,5 if i%2 else 4,'#fff0a8' if i%3 else '#ffffff')
s.hills(1000,'#6a4a8a',40);s.hills(1120,'#c98a4a',34,2);s.hills(1290,'#e0ac5e',22,4);s.poly([(300,1190),(400,960),(505,1190)],'#d8c08a');s.poly([(372,1190),(400,1040),(430,1190)],'#5b3a2a');s.person(175,1400,560,'#b8433a','#e3b04a','up',hair='#e9e4da');s.line([(300,860),(306,1390)],11,'#6a4426',1)
im.append(s.finish('g3',4))
s=S();s.rays(256,200,DW+['#ffe9a6','#5a4fb8'],34);s.poly([(0,1100),(130,560),(230,720),(330,470),(512,1080),(512,1536),(0,1536)],'#5a4a78');s.poly([(330,470),(420,760),(330,1000),(260,700)],'#75629a');s.hills(1240,'#8a6a4a',26)
for q in([(90,60),(140,190),(108,200),(170,340)],[(430,80),(380,210),(415,215),(350,360)]): s.poly(q+[(a+16,b-6) for a,b in q[::-1]],'#fff6c0')
s.person(256,1420,720,'#b1263a','#2a56c4','hold',hair='#f0ece2')
for e in(0,1): x=170+e*92;s.path((x,1000),[(x,860),(x,800,x+82,800,x+82,860),(x+82,1000)],'#cfd2dc');[s.line([(x+16,868+i*23),(x+66,868+i*23)],4,'#3a3a55',.9) for i in range(5)]
im.append(s.finish('g4',5))
s=S();s.rays(400,330,['#8fc3e8','#a9d4f0','#6faee0','#cfe6f5','#f7e2a0']);s.circ(400,330,70,'#ffe27a');s.hills(860,'#7ab86a',46);s.hills(1000,'#4f9a52',36,2);s.hills(1200,'#3a7f46',26,4);s.path((512,960),[(300,1040,420,1130,150,1210),(60,1240,60,1300,0,1310),(0,1380),(200,1350,420,1200,512,1110)],'#3f97d4')
s.person(215,1330,620,'#d8a03a','#a8323c','hold',hair='#8a4a22',beard=False,halo='#fff0b0');s.path((250,1080),[(330,1060,372,960,350,850),(326,846),(330,930,300,1010,246,1030)],'#f2c14e');[s.line([(268+i*17,1052-i*9),(268+i*19,905-i*13)],2.4,'#fff6d0',.95) for i in range(5)]
s.sheep(400,1290,120,-1);s.sheep(90,1420,125);s.sheep(330,1450,115,-1);s.sheep(450,1080,70,-1)
im.append(s.finish('g5',6))
s=S();s.rays(256,250,NT+['#3a55c0'],36);s.poly([(236,250),(276,250),(300,860),(212,860)],'#fbe9a0');s.star(256,240,120,34,8,'#ffe27a');s.star(256,240,62,24,8,'#ffffff');s.poly([(0,760),(256,560),(512,760),(512,810),(256,620),(0,810)],'#9a6236');s.poly([(30,790),(74,760),(74,1430),(30,1430)],'#7a4a2a');s.poly([(438,760),(482,790),(482,1430),(438,1430)],'#7a4a2a');s.hills(1370,'#b98a4a',10)
s.person(150,1400,520,'#2f62cf','#4a86e8','pray',veil='#dfe9ff',beard=False);s.person(370,1400,580,'#8a5a34','#3f8a52','pray');s.poly([(176,1390),(346,1390),(318,1280),(204,1280)],'#8a5630')
for i in range(9): s.poly([(180+i*18,1284),(196+i*18,1284),(174+i*22,1236)],'#f2cc5a')
s.circ(262,1232,50,'#ffe88a');s.path((205,1268),[(220,1215,310,1215,330,1262),(290,1290,240,1290,205,1268)],'#fbf6e6');s.circ(232,1234,24,'#f0c49c');s.dot(226,1232,2.5);s.dot(238,1232,2.5)
im.append(s.finish('g6',7))
s=S();s.rays(256,420,['#7fb4e6','#5a97dc','#a9cdf0','#f3d27a','#4a80c8'],32);s.hills(930,'#6aa85a',30);s.hills(1080,'#4a8a4a',24,2)
for x,y,h,a,b in((70,1090,250,'#b8433a','#e3b04a'),(442,1090,250,'#3f8a52','#c9d8ea'),(150,1060,220,'#7a4fb0','#f0a04a'),(370,1060,220,'#e08a3a','#2f62cf')): s.person(x,y,h,a,b,'pray',halo=None)
s.person(256,1290,700,'#f7f1dc','#b1263a','out');s.path((96,1330),[(130,1480,382,1480,416,1330)],'#a8703a');[s.line([(110+i*30,1345),(130+i*26,1455)],4,'#5b3a1e',.8) for i in range(11)]
for x in(140,205,270,335,384): s.circ(x,1318,36,'#e8a94e',25);s.line([(x-16,1312),(x,1304),(x+16,1312)],3,'#7a4a1e')
for x,y,k in((170,1270,1),(330,1268,-1)): s.path((x-66*k,y),[(x-20*k,y-34,x+30*k,y-28,x+56*k,y),(x+30*k,y+28,x-20*k,y+32,x-66*k,y)],'#a9c8dc');s.poly([(x-56*k,y),(x-92*k,y-24),(x-92*k,y+24)],'#7fa8c4');s.dot(x+34*k,y-6,5)
im.append(s.finish('g7',8))
s=S();s.rays(256,430,DW+['#ffe9a6'],36);s.hills(980,'#6aa85a',34);s.hills(1160,'#3f8a4a',24,3);u,hy=s.person(256,1420,860,'#f7f1dc','#2a56c4','hold')
s.path((100,hy+u*1.35),[(120,hy+u*.5,380,hy+u*.4,415,hy+u*1.3),(380,hy+u*2.0,140,hy+u*2.1,100,hy+u*1.35)],'#fbf6e6');s.circ(430,hy+u*1.05,46,'#fbf6e6');s.circ(446,hy+u*1.15,30,'#6a5148',24);s.dot(450,hy+u*1.1,5,'#ffffff');[s.line([(140+i*38,hy+u*1.1),(150+i*38,hy+u*1.35),(170+i*38,hy+u*1.15)],3,'#9a8f7a',.8) for i in range(7)]
s.circ(256,hy,u*1.25,'#ffd34d');s.path((256-u*.68,hy+u*.75),[(256-u*1.0,hy-u*1.15,256+u*1.0,hy-u*1.15,256+u*.68,hy+u*.75)],'#4a2a1a');s.circ(256,hy,u*.55,'#e9b98c',u*.72);s.path((256-u*.5,hy+u*.15),[(256-u*.45,hy+u*1.25,256+u*.45,hy+u*1.25,256+u*.5,hy+u*.15),(256+u*.2,hy+u*.42,256-u*.2,hy+u*.42,256-u*.5,hy+u*.15)],'#4a2a1a');s.line([(430,640),(430,1400)],12,'#6a4426',1);s.sheep(90,1450,130);s.sheep(400,1470,110,-1)
im.append(s.finish('g8',9))
s=S();s.rays(256,560,['#8c1f3f','#c23a4a','#e8744a','#f5a94e','#5a2a6e','#a02f5a'],36);s.circ(256,560,190,'#f9cf5a');s.circ(256,560,140,'#ffe9a0');s.hills(1130,'#4a3560',50,1);s.hills(1260,'#6a4a3a',26,3);s.poly([(222,210),(290,210),(290,1240),(222,1240)],'#7a4a2a');s.poly([(66,470),(446,470),(446,545),(66,545)],'#7a4a2a');s.poly([(222,470),(290,470),(290,545),(222,545)],'#94602f')
for i in range(7): s.line([(236+i*8,230),(238+i*8,1220)],2,'#3a1f12',.35)
s.path((80,545),[(110,640,190,650,222,560),(222,545)],'#f7f1dc');s.path((432,545),[(402,680,330,650,290,560),(290,545)],'#f7f1dc');s.person(120,1440,400,'#2f62cf','#4a86e8','pray',veil='#dfe9ff',beard=False);s.person(396,1440,430,'#b1263a','#3f8a52','pray',beard=False)
im.append(s.finish('g9',10))
s=S();s.rays(256,560,['#ffe9a6','#fbd05a','#fff6d8','#f5a94e','#ffdf80'],32);s.poly([(0,900),(110,560),(200,470),(320,470),(410,570),(512,880),(512,1536),(0,1536)],'#7a6a8a');s.path((110,1340),[(100,700,412,700,402,1340)],'#2a1f4a');s.circ(256,820,210,'#fbd05a',330);s.circ(256,820,160,'#fff2b8',280);s.circ(440,1240,125,'#a59ab0');s.ring(440,1240,86,14,'#8a7f98');s.hills(1370,'#4f9a52',18);s.person(256,1330,740,'#ffffff','#f7e3a0','up')
for x in(50,110,190,330,460): s.path((x,1500),[(x-4,1450),(x-30,1420,x-20,1390,x-22,1380),(x,1400),(x+22,1380),(x+20,1390,x+30,1420,x+6,1450),(x+8,1500)],'#fdf4ea')
im.append(s.finish('g10',11))
s=S();s.rays(256,330,['#f7b548','#e8544a','#ffd97a','#c93a5a','#ef8a4a','#fff0b8'],40);s.circ(256,330,170,'#fff2b8');s.dove(256,340,150)
for i,(x,y,h,a,b) in enumerate([(100,1180,440,'#2f62cf','#e3b04a'),(412,1180,440,'#3f8a52','#b1263a'),(256,1150,470,'#4a86e8','#dfe9ff'),(60,1440,480,'#b1263a','#f0a04a'),(190,1460,500,'#7a4fb0','#c9d23a'),(330,1460,500,'#e08a3a','#2a56c4'),(456,1440,480,'#2a8a8a','#f3e4c0')]):
    s.person(x,y,h,a,b,'pray',halo='#ffd34d',veil='#dfe9ff' if i==2 else None,beard=i%2==0,hair=['#4a2a1a','#8a4a22','#2a1a14','#d8d2c6'][i%4]);t=y-h-26;s.path((x,t-74),[(x+34,t-30,x+24,t,x,t+2),(x-24,t,x-30,t-30,x,t-74)],'#ff5a2a');s.path((x,t-44),[(x+16,t-18,x+12,t-2,x,t),(x-12,t-2,x-14,t-18,x,t-44)],'#ffe27a')
im.append(s.finish('g11',12))
R=1536;s=S(R,R);c=R/2;s.c.set_source_rgb(*rgb('#16245f'));s.c.paint()
def pt(a,r): return c+math.sin(a)*r,c-math.cos(a)*r
for i in range(48): a=i*math.pi/24;s.poly([pt(a,770),pt(a+math.pi/24,770),pt(a+math.pi/24,640),pt(a,640)],['#b1263a','#2a56c4','#f0b834'][i%3])
for i in range(24): x,y=pt(i*math.pi/12,662);s.circ(x,y,62,'#f0c04a');s.circ(x,y,50,['#2f62cf','#c23a4a','#3f8a52','#7a4fb0'][i%4]);s.star(x,y,36,15,6,'#fff3c4')
for i in range(12):
    a=i*math.pi/6;f=lambda r,o:pt(a+o,r);s.path(pt(a,235),[f(330,.30)+f(500,.26)+pt(a,600),f(500,-.26)+f(330,-.30)+pt(a,235)],'#f7d06a');s.path(pt(a,262),[f(345,.245)+f(480,.21)+pt(a,570),f(480,-.21)+f(345,-.245)+pt(a,262)],['#a8263e','#23479f'][i%2]);x,y=pt(a,440);s.circ(x,y,66,['#ffb84a','#ffe08a'][i%2])
    if i%3==0: s.dove(x,y,44)
    elif i%3==1: s.path((x,y-50),[(x+34,y,x+22,y+36,x,y+42),(x-22,y+36,x-30,y,x,y-50)],'#e8442a');s.path((x,y-14),[(x+14,y+10,x+10,y+30,x,y+34),(x-10,y+30,x-12,y+10,x,y-14)],'#ffe27a')
    else: s.poly([(x-7,y-46),(x+7,y-46),(x+7,y+46),(x-7,y+46)],'#8c1f3f');s.poly([(x-32,y-20),(x+32,y-20),(x+32,y-7),(x-32,y-7)],'#8c1f3f')
    x,y=pt(a+math.pi/12,560);s.circ(x,y,42,'#4a86e8');s.star(x,y,32,12,4,'#ffffff')
s.circ(c,c,240,'#f0b834');s.star(c,c,232,170,24,'#fff0b0');s.circ(c,c,172,'#2a56c4');s.circ(c,c+4,140,'#ffd97a');s.poly([(c-70,c+92),(c-60,c+92),(c-60,c-120),(c-70,c-120)],'#8a5630');s.poly([(c-60,c-120),(c+26,c-104),(c-60,c-62)],'#fbf6e6');s.poly([(c-34,c-112),(c-26,c-111),(c-26,c-70),(c-34,c-73)],'#c21f34');s.sheep(c,c+92,130)
rs=s.finish('rose',20,1500,False)
o=Image.new('RGB',(12*170+510,510))
for i,m in enumerate(im): o.paste(m.resize((168,504)),(i*170,0))
o.paste(rs.resize((508,508)),(2040,0));o.save('prev4.png')
