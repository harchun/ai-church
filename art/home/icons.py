"""畫面上用的小圖示：拿遊戲裡同一批模型打光拍下來，拼成 8×3 一張（farm_ui.webp，每格 128）"""
import sys,pickle;sys.path.insert(0,'/home/claude/farm')
import bpy,math,os
from geo import *
from pv import *
from mathutils import Vector
from PIL import Image,ImageFilter
R=np.random.default_rng(5);D=pickle.load(open('out/props.pkl','rb'));PP,PR=D['P'],D['R'];E=pickle.load(open('out/plants.pkl','rb'));LP,LR=E['P'],E['R']
def rnd(a=0,b=1): return a+(b-a)*R.random()
def P(k): p,n,u,t,c,m=PP[k];return G(p.copy(),u.copy(),t.copy(),np.minimum(c,2),m.copy(),n.copy())
def tl(g,k,ang=45,r=None): # 套上圖集的一格
    g.norms(ang);g.uv((r or PR)[k]);return g
def put(*L):
    o=G()
    for g in L:o.add(g)
    return o
def blade(L,w,lean,curl,n=8,fold=.28,v=(0,1)):
    t=np.linspace(0,1,n+1);a=lean+curl*t**1.4;d=np.stack([np.sin(a),np.cos(a),0*a],1);C=np.concatenate([[[0,0,0]],np.cumsum((d[1:]+d[:-1])/2*(L/n),0)]);W=w*np.clip((1-t**3)*1.15,0,1)**.8;W[-1]=w*.04;nn=np.stack([np.cos(a),-np.sin(a),0*a],1);p=[];u=[]
    for s,q in ((-1,0),(0,.5),(1,1)): p.append(C+np.outer(W*s,[0,0,1])+nn*(np.abs(s)*W*fold)[:,None]);u.append(np.stack([np.full(n+1,q),v[0]+(v[1]-v[0])*t],1))
    m=n+1;T=[]
    for c in range(2):
        for i in range(n): a_=c*m+i;T+=[[a_,a_+1,a_+m+1],[a_,a_+m+1,a_+m]]
    return G(np.concatenate(p),np.concatenate(u),T)
def twine(y,r,turns=3,c=(1.25,.95,.55)):
    t=np.linspace(0,6.283*turns,20*turns);return tl(tube(np.stack([np.cos(t)*r,y+np.linspace(0,.018*turns,len(t))*.5,np.sin(t)*r],1),.0042,6,(.3,2),cap=True).col(c),'lin')
# ---- 各樣東西：回傳 [(材質,模型)]，再加相機的轉角
def hoe():
    a,b=P('hoe_h'),P('hoe_i')
    for g in (a,b): g.P[:,1]-=.0;k=g.P[:,1]>.9;g.P[~k,1]=.9-(.9-g.P[~k,1])*.28 # 柄縮短，圖示才看得清楚
    o=put(a,b);o.P[:,[0,2]]*=1.25;return [('f',o)],(RZ(-.62)@RY(-1.05)),1.04
def jar(): return [('f',P('jar'))],RX(.28)@RY(-.9),.92
def sic(): return [('f',put(P('sic_h'),P('sic_i')))],RZ(.35)@RX(.10)@RY(.25),1.0
def bas(): return [('f',put(P('wicker'),P('hoop')))],RX(.42)@RY(.5),.96
def bro():
    g=P('broom');k=g.P[:,1]>.35;g.P[k,1]=.35+(g.P[k,1]-.35)*.45;g.P[:,[0,2]]*=1.25;return [('f',g)],RZ(-.70)@RY(.3),1.06
def ham():
    g=P('hammer');g.P[:,[0,2]]*=1.2;return [('f',g)],RZ(-.72)@RY(.35),1.02
def key():
    ir=(.50,.44,.38);a=np.linspace(0,6.283,33);ring=tube(np.stack([np.cos(a)*.034,np.sin(a)*.030+.155,0*a],1),.0062,10,(1,3),cap=False)
    sh=tube([[0,y,0] for y in np.linspace(.0,.126,8)],[.0064,.0064,.0062,.006,.006,.006,.0066,.009],10,(1,2));c1=lathe([[.006,.100],[.0105,.103],[.0105,.109],[.006,.112]],14);o=put(ring,sh,c1)
    for x,y,w,h in ((.019,.030,.028,.011),(.019,.010,.028,.011),(.031,.020,.007,.030),(.0125,.020,.016,.008)): b=box(w,h,.0066,.0012);b.P+=[x,y,0];o.add(b)
    o.M[:]=.85;o.col(ir);return [('f',tl(o,'irn',40))],RZ(-.75)@RY(.45),1.05
def coinm(r=.05,th=.0075):
    pr=[[1e-5,-th],[r*.93,-th],[r,-th*.55],[r*1.0,th*.55],[r*.95,th],[r*.88,th*1.02],[r*.86,th*.62],[1e-5,th*.62]];g=lathe(pr,56);o=g
    for i in range(44): # 邊上一圈小珠
        a=i/44*6.283;s=lathe([[1e-5,-.0016],[.0019,-.0004],[.0017,.0011],[1e-5,.0018]],7);s.P+=[np.sin(a)*r*.80,th*.66,np.cos(a)*r*.80];o.add(s)
    def gr(x,z,a,l=.0085,w=.0036): # 麥粒
        t=np.linspace(0,np.pi,7);s=lathe(np.stack([np.sin(t)*w+1e-5,-np.cos(t)*l],1),8);s.P[:,2]*=.6;s.tf(RX(np.pi/2));s.tf(RY(a));s.P+=[x,th*.62,z];return s
    for i in range(5):
        z=.012-i*.0078
        for d in (-1,1): o.add(gr(d*(.0062-.0006*i),z,d*-.45))
    o.add(gr(0,-.030,0));t=np.linspace(.036,-.02,6);o.add(tube([[0,th*.66,z] for z in t],.0014,6))
    for d in (-1,1): o.add(tube([[0,th*.66,.030],[d*.010,th*.66,.021],[d*.021,th*.66,.010],[d*.024,th*.66,-.004]],[.0013,.0026,.0024,.0006],6))
    o.M[:]=.92;return o
def coin():
    c=(1.30,1.02,.60);o=G()
    for i,(x,y,z,a,t) in enumerate(((-.018,-.020,-.030,.4,0),(.0,.0,.0,0,.0))):
        g=coinm();g.tf(RY(a));g.tf(RX(1.10));g.P+=[x-.008+.016*i,y+.006*i,z];o.add(g)
    o.col(c);return [('f',tl(o,'brass',38))],RY(.28),.94
def lek():
    o=G();w=G()
    for i in range(34):
        a=rnd(0,6.28);r=.016*np.sqrt(rnd());b=blade(.34*rnd(.8,1.08),.0062*rnd(.8,1.2),rnd(-.05,.16),rnd(.1,.45),v=(.04,1));b.tf(RY(a),(np.sin(a+1.57)*r,0,np.cos(a+1.57)*r));b.col(rnd(.85,1.25));o.add(b)
    o.norms(70);o.uv(LR['lek']);o.P[:,1]-=.02;return [('p',o),('f',twine(.055,.027))],RZ(-.62)@RY(.2),1.02
def cukf(L,r,bd):
    tt=np.linspace(0,1,22);rr=r*np.sin(np.pi*np.clip(tt*.93+.035,0,1))**.36;g=lathe(np.stack([rr,tt*L],1),22,(1,1));y=g.P[:,1]/L;g.P[:,0]+=bd*np.sin(y*np.pi)
    a=np.arctan2(g.P[:,0]-bd*np.sin(y*np.pi),g.P[:,2]);k=1+.02*np.cos(a*9);g.P[:,2]*=k;g.norms(75);g.uv(LR['csk']);g.C*=1.35;s=tube([[0,L*.985,0],[.002,L+.008,0],[.007,L+.02,.002]],[.0042,.0034,.0038],8,(.3,.4));s.norms(60);s.uv(LR['cer']);s.C=s.C*np.array([.8,1.,.4]);g.add(s);return g
def cuk():
    a=cukf(.185,.0215,.012);a.tf(RZ(-.95),(-.082,-.038,.0));b=cukf(.165,.020,-.010);b.tf(RZ(.72),(.064,-.052,.030));return [('p',put(a,b))],RX(.18),.98
def len_():
    b=P('bowl');b.P*=[1.3,1.05,1.3];o=G();n=0
    for i in range(330):
        a=rnd(0,6.28);r=.071*np.sqrt(rnd());t=np.linspace(0,np.pi,5);g=lathe(np.stack([np.sin(t)*.0088+1e-5,-np.cos(t)*.0036],1),9);g.tf(RX(rnd(-.7,.7))@RZ(rnd(-.7,.7)));g.P+=[np.sin(a)*r,.060+.020*(1-(r/.075)**2)+rnd(-.004,.004),np.cos(a)*r];g.col(np.array([.50,.120,.028])*rnd(.70,1.25));o.add(g)
    o.norms(60);return [('f',b),('v',o)],RX(.62)@RY(.4),.95
def ears(kind):
    o=G();S=G();n=9;z_=np.load(f'out/ear_{kind}.npz');EW,EH=float(z_['w']),float(z_['h']);ce=np.array([1.05,.88,.50])*1.12 if kind=='bar' else np.array([1.30,.98,.47])*1.1
    for i in range(n):
        an=(i-(n-1)/2)*.105+rnd(-.03,.03);h=.20+rnd(-.018,.018)-.0016*(i-(n-1)/2)**2;zz=rnd(-.012,.012);s=tube([[-np.sin(an)*.075,-.075,zz*.3],[0,0,0],[np.sin(an)*h,np.cos(an)*h,zz]],[.0021,.0020,.0015],6,(.3,1));S.add(s)
        for a in (0,1.047,2.094):
            g=card_(EW*1.9,EH*1.5);g.tf(RY(a));g.tf(RZ(-an*1.25),(np.sin(an)*h,np.cos(an)*h-.006,zz));g.col(ce*rnd(.85,1.12));o.add(g)
    o.norms(70);o.N=o.N*.4+np.array([0,.3,.8])*.6;o.N/=np.linalg.norm(o.N,axis=1,keepdims=True);o.uv(LR[kind]);S.norms(60);S.uv(LR['cer']);S.col([1.35,1.0,.5]);return [('p',put(o,S)),('f',twine(-.010,.0105,3))],RZ(-.45),1.04
def card_(w,h): return grid(1,2,lambda u,v:(np.stack([(u-.5)*w,v*h,0*u],1),np.stack([u,v],1)))
def mel():
    r=.13;a=np.linspace(0,np.pi,40);g=lathe(np.stack([np.sin(a)*r+1e-5,-np.cos(a)*r*1.06],1),56,(1,1));g.norms(75);g.uv(LR['rin']);g.C*=1.15;g.tf(RZ(-1.15)@RX(.0));s=tube([[0,.136,0],[.004,.155,.004],[.018,.172,.006],[.036,.176,0]],[.0062,.0048,.0042,.0050],8,(.3,.6));s.norms(60);s.uv(LR['cer']);s.C=s.C*np.array([.75,.9,.35]);s.tf(RZ(-1.15));return [('p',put(g,s))],RX(.22)@RY(-.25),.90
def wood():
    o=G();L=[(-.055,0,0),(.055,.002,.004),(.0,.083,.0)]
    for i,(x,y,z) in enumerate(L):
        t=np.linspace(-.17,.17,8);g=tube(np.stack([0*t,0*t,t],1)+np.c_[R.normal(size=8)*.0015,R.normal(size=8)*.0015,0*t],.050*rnd(.94,1.06),16,(1,1),cap=False,jit=.035,rs=R);g.tf(RZ(rnd(0,6)),(x,y,z));g.norms(40);g.uv(PR['bark']);o.add(g)
        for s in (-1,1): a=np.linspace(0,np.pi*2,25)[:-1];q=np.c_[np.cos(a)*.0495,np.sin(a)*.0495,0*a+s*.169];c=G(np.r_[q,[[0,0,s*.171]]],np.r_[np.c_[.5+.46*np.cos(a),.5+.46*np.sin(a)],[[.5,.5]]],[[24,j,(j+1)%24] if s>0 else [24,(j+1)%24,j] for j in range(24)]);c.P+=[x,y,z];c.C=np.r_[np.tile([.26,.155,.075],(24,1)),[[.52,.34,.17]]];c.norms(30);W_.append(c)
    return [('f',o),('v',put(*W_))],RX(.30)@RY(.62),1.0
W_=[]
def stone():
    a=P('rocka');b=P('rockb');a.P=(a.P-a.P.mean(0))*1.;b.P=(b.P-b.P.mean(0))*.72;a.tf(RY(1.2));b.P+=[.085,-.036,.095];o=put(a,b);o.col([1.55,1.60,1.72]);return [('f',o)],RX(.35),.95
def bag():
    n=72;pr=np.array([[.0001,0],[.055,.000],[.078,.016],[.088,.050],[.083,.088],[.062,.118],[.034,.136],[.026,.142],[.030,.150],[.046,.168],[.056,.182]]);t=np.linspace(0,1,len(pr));tt=np.linspace(0,1,44);pr=np.stack([np.interp(tt,t,pr[:,0]),np.interp(tt,t,pr[:,1])],1);g=lathe(pr,n,(3,3));a=np.arctan2(g.P[:,0],g.P[:,2]);y=g.P[:,1];k=np.clip((y-.075)/.06,0,1);g.P[:,[0,2]]*=(1+(.085*k*np.cos(a*11)+.03*np.sin(a*3+1)*np.clip(1-abs(y-.06)/.06,0,1)))[:,None];g.P[:,1]+=.008*np.cos(a*5)*np.clip((y-.15)/.03,0,1);g.U%=1;g.C*=np.array([1.22,1.06,.80])*(1-.45*np.clip(1-abs(y-.141)/.010,0,1))[:,None];return [('f',tl(g,'lin',70)),('f',twine(.1385,.0285,2,(.85,.55,.30)))],RX(.25)@RY(.3),.92
# ---- 背包：皮面、翻蓋、兩條扣帶，上面綁著一捲毯子
LEA,LED,LEP=(.315,.118,.034),(.115,.040,.014),(.60,.34,.13)
def rucksack():
    W,H,D,e=.300,.315,.158,.60;L=[]
    kw=lambda y:np.interp(y/H,[0,.05,.16,.42,.72,.92,1.],[.72,.90,.985,1.,.965,.90,.80]);kd=lambda y:np.interp(y/H,[0,.05,.16,.40,.72,.92,1.],[.66,.90,1.02,1.06,.96,.82,.62])
    zf=lambda x,y:D/2*kd(y)*np.maximum(0,1-np.minimum(1,np.abs(x/(W/2*kw(y))))**(2/e))**(e/2)
    zc=lambda x,y:D/2*kd(y)*(1-np.minimum(.955,np.abs(x/(W/2*kw(y))))**(2/e))**(e/2)
    def body(u,v):
        a=u*2*np.pi;c,q=np.cos(a),np.sin(a);y=H*v;sg=lambda t:np.sign(t)*np.abs(t)**e;wr=1+.018*np.sin(a*9+v*3)*np.clip((v-.72)/.28,0,1)+.010*np.sin(a*4+v*11)+.008*np.sin(v*23+a*3)
        return np.stack([sg(c)*W/2*kw(y)*wr,y-.006*np.abs(sg(c))**6*np.sin(v*9),-sg(q)*D/2*kd(y)*wr],1),np.stack([u*3,v*3],1)
    g=grid(96,48,body);g.C[:]=LEA;y=g.P[:,1]/H;g.C*=(1-.50*np.clip(1-y/.10,0,1)-.18*np.clip((y-.80)/.2,0,1))[:,None];L.append(('l',g))
    # 縫線：下緣一圈深色的包邊
    a=np.linspace(0,2*np.pi,97);sg=lambda t:np.sign(t)*np.abs(t)**e
    for yy,c in ((.045*H,LED),):
        L.append(('l',tube(np.stack([sg(np.cos(a))*W/2*kw(yy)*1.01,0*a+yy,sg(np.sin(a))*D/2*kd(yy)*1.01],1),.0055,8,(1,30),cap=False).col(c)))
    # 翻蓋：從背後翻過來，蓋住上半面
    bot=lambda u:H*(.385+.16*np.abs(u)**7)
    def flap(off):
        def f(u,v):
            s=u*2-1;t=v;P=np.zeros((len(u),3));k=t<.30;th=np.pi*(1-t/.30);yt=H*.93;x=s*W*.505*np.where(k,.955,.955+.055*(t-.30)/.70)
            z1=np.cos(th)*zc(x*.965,np.full_like(t,yt));y1=yt+np.sin(th)*.040*(1-.35*np.abs(s)**4);tt=np.clip((t-.30)/.70,0,1);y2=yt+(bot(s)-yt)*tt;z2=zc(x*.965,y2)
            P[:,0]=x;P[:,1]=np.where(k,y1+off*np.sin(th),y2);P[:,2]=np.where(k,z1+off*np.cos(th),z2+off+.0035*np.sin(tt*np.pi));return P,np.stack([u*2,v*2],1)
        return f
    g=grid(60,90,flap(.0100));g.C[:]=np.array(LEA)*1.10;L.append(('l',g));L.append(('l',(lambda q:(q.C.__setitem__(slice(None),LED),q)[1])(grid(60,90,flap(.0045),flip=True))))
    s=np.r_[np.zeros(40),np.linspace(0,1,60),np.ones(40)];t=np.r_[np.linspace(.16,1,40),np.ones(60),np.linspace(1,.16,40)];P,_=flap(.0100)(s,t);L.append(('l',tube(P,.0042,8,(1,40),cap=True).col(LEP)))
    # 毯子捲
    ry,R0=H*.93+.040+.050,.054;x=np.linspace(-.195,.195,420);C=np.stack([x,ry-.010*(x/.195)**2,0*x-.004],1);g=tube(C,R0*(1+.02*np.sin(x*70)),40,(1,1),cap=False);ax=np.abs(g.P[:,0]);c=np.array([[.80,.68,.47]])*np.ones((len(ax),1));c[(ax>.128)&(ax<.147)]=(.43,.075,.045);c[(ax>.154)&(ax<.160)]=(.10,.13,.30);g.C[:]=c;L.append(('w',g))
    for sd in (-1,1):
        n=40;rr=np.linspace(1e-4,R0,26);q=lathe(np.stack([rr,0*rr],1),n);rad=np.hypot(q.P[:,0],q.P[:,2]);an=np.arctan2(q.P[:,0],q.P[:,2]);sp=(rad/.0125-an/6.283)%1;q.P[:,1]=.006*np.cos(sp*6.283)+.004;q.C[:]=np.where((sp<.30)[:,None],(.22,.15,.09),(.80,.68,.47));q.tf(RZ(-np.pi/2*sd));q.P+=[sd*.195,ry-.010,-.004];L.append(('w',q))
    # 兩條扣帶：繞過毯子，再順著翻蓋扣到下面
    for sx in (-.078,.078):
        w=.0135
        def ring(u,v): th=v*2*np.pi;r=R0+.0045;return np.stack([sx+(u*2-1)*w,ry-.0016+np.cos(th)*r,-.004+np.sin(th)*r],1),np.stack([u*.2,v*3],1)
        g=grid(3,60,ring,flip=True);g.C[:]=LED;L.append(('l',g))
        y0,y1=H*.975,H*.245
        def band(off,ww):
            def f(u,v):
                q=u*2-1;tip=np.clip((v-.93)/.07,0,1);xx=sx+q*ww*np.sqrt(np.maximum(0,1-tip**2));yy=y0+(y1-y0)*v;fl=np.clip((yy-H*.385)/.018,0,1);return np.stack([xx,yy,zf(xx*.965,np.minimum(yy,H*.93))+.0055+.0095*fl+off*(1-.35*q**4)],1),np.stack([u*.2,v*3],1)
            return f
        g=grid(6,90,band(.0045,w));g.C[:]=LED;L.append(('l',g))
        for yy in (H*.62,): # 銅扣
            z=float(zf(np.array([sx]),np.array([yy]))[0])+.0235;a=np.linspace(0,2*np.pi,49);k=lambda t:np.sign(t)*np.abs(t)**.42;L.append(('b',tube(np.stack([sx+k(np.cos(a))*.0225,yy+k(np.sin(a))*.0185,0*a+z],1),.0036,10,(1,6),cap=False).col((.86,.56,.20))));L.append(('b',tube([[sx-.002,yy+.018,z+.001],[sx,yy,z+.0035],[sx,yy-.0195,z+.0035]],.0027,8).col((.90,.62,.26))))
        for yy in (H*.335,): # 鉚釘
            z=float(zf(np.array([sx]),np.array([yy]))[0])+.0125;q=lathe([[1e-4,.0042],[.0034,.0034],[.0052,.0008],[.0054,-.001]][::-1],16);q.tf(RX(np.pi/2));q.P+=[sx,yy,z];L.append(('b',q.col((.86,.56,.20))))
    # 側袋
    for sd in (-1,1):
        def pk(u,v):
            a=u*2*np.pi;h=.120;q=np.interp(v,[0,.1,.5,.9,1],[.70,.95,1.,.93,.80]);return np.stack([sd*(W/2*.985+.004)+sg(np.cos(a))*.030*q,.028+h*v,-sg(np.sin(a))*.048*q],1),np.stack([u*2,v*1.5],1)
        g=grid(48,20,pk);g.C[:]=np.array(LEA)*.92;L.append(('l',g))
        def pl(u,v):
            a=u*2*np.pi;r=1.10-.0*v;q=np.interp(v,[0,.45,.55,1],[0,.94,1.,1.]);return np.stack([sd*(W/2*.985+.004)+sg(np.cos(a))*.030*r*q*.97,.028+.120+.008*(1-v)-.034*np.clip((v-.5)/.5,0,1),-sg(np.sin(a))*.048*r*q*.97],1),np.stack([u*2,v],1)
        g=grid(48,16,pl,flip=True);g.C[:]=np.array(LEA)*1.12;L.append(('l',g))
    # 背帶
    for sd in (-1,1):
        c=np.array([[sd*W*.24,H*.95,-D*.44],[sd*W*.44,H*.95,-D*.60],[sd*W*.64,H*.74,-D*.72],[sd*W*.70,H*.45,-D*.66],[sd*W*.60,H*.18,-D*.52],[sd*W*.44,H*.06,-D*.40]]);t=np.linspace(0,1,len(c));tt=np.linspace(0,1,50)
        from numpy import polyfit,polyval
        C=np.stack([polyval(polyfit(t,c[:,i],4),tt) for i in range(3)],1);L.append(('l',tube(C,.0125,10,(1,4),sq=(.32,1.)).col(LED)))
    for _,g in L: g.norms(48)
    return L,RX(.20)@RY(-.46),1.0
def leather():
    M=mat('l',rough=.50);N=M.node_tree.nodes;K=M.node_tree.links;b=N['Principled BSDF'];tc=N.new('ShaderNodeTexCoord');v=N.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=170;n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=16;n.inputs['Detail'].default_value=7;K.new(tc.outputs['Object'],v.inputs['Vector']);K.new(tc.outputs['Object'],n.inputs['Vector'])
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.34;bp.inputs['Distance'].default_value=.0016;ad=N.new('ShaderNodeMath');ad.operation='ADD';K.new(v.outputs['Distance'],ad.inputs[0]);m=N.new('ShaderNodeMath');m.operation='MULTIPLY';m.inputs[1].default_value=2.4;K.new(n.outputs[0],m.inputs[0]);K.new(m.outputs[0],ad.inputs[1]);K.new(ad.outputs[0],bp.inputs['Height']);K.new(bp.outputs[0],b.inputs['Normal'])
    r=N.new('ShaderNodeMapRange');r.inputs[1].default_value=.30;r.inputs[2].default_value=.70;r.inputs[3].default_value=.66;r.inputs[4].default_value=1.24;K.new(n.outputs[0],r.inputs[0]);x=N.new('ShaderNodeVectorMath');x.operation='SCALE';src=[l for l in K if l.to_socket==b.inputs['Base Color']][0].from_socket;K.new(src,x.inputs[0]);K.new(r.outputs[0],x.inputs['Scale']);K.new(x.outputs[0],b.inputs['Base Color']);return M
def brassm():
    M=mat('b',rough=.28);M.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1
    for l in list(M.node_tree.links):
        if l.to_socket==M.node_tree.nodes['Principled BSDF'].inputs['Metallic']: M.node_tree.links.remove(l)
    return M
def wool():
    M=mat('w',rough=.95);N=M.node_tree.nodes;K=M.node_tree.links;b=N['Principled BSDF'];tc=N.new('ShaderNodeTexCoord');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=120;n.inputs['Detail'].default_value=5;K.new(tc.outputs['Object'],n.inputs['Vector']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.5;bp.inputs['Distance'].default_value=.003;K.new(n.outputs[0],bp.inputs['Height']);K.new(bp.outputs[0],b.inputs['Normal']);return M
ICO=dict(enumerate([hoe,jar,sic,bas,bro,ham,key,coin,lek,cuk,len_,lambda:ears('bar'),lambda:ears('whe'),mel,wood,stone]));ICO[22]=bag;ICO[23]=rucksack
if __name__=='__main__':
    only=[int(x) for x in sys.argv[1:]] or sorted(ICO);S=128;import os
    os.makedirs('out/ico',exist_ok=True)
    for i in only:
        bpy.ops.wm.read_factory_settings(use_empty=True);s=setup(256,256,72,sun=(-.55,.75,.65),sky=.85,se=3.6);s.render.film_transparent=True;s.view_settings.view_transform='Standard';s.render.image_settings.color_mode='RGBA'
        M={'f':mat('f','/home/claude/farm/out/farm.png','/home/claude/farm/out/farm_n.png'),'p':mat('p','/home/claude/farm/out/plant.png','/home/claude/farm/out/plant_n.png',alpha=True),'v':mat('v',rough=.55),'l':leather(),'b':brassm(),'w':wool()}
        # 後面補一道暖光，邊緣亮起來
        l=bpy.data.lights.new('rim','SUN');l.energy=2.2;l.color=(1,.82,.55);o=bpy.data.objects.new('rim',l);s.collection.objects.link(o);o.rotation_euler=Vector((.7,.55,.45)).to_track_quat('Z','Y').to_euler()
        L,Rm,k=ICO[i]();A=np.concatenate([g.P@Rm.T for _,g in L]);a,b=A.min(0),A.max(0);c=(a+b)/2;z=max((b-a)[:2])
        for j,(m,g) in enumerate(L): g.tf(Rm);g.P-=c;mesh(f'm{j}',g,M[m])
        cm=bpy.data.cameras.new('c');cm.type='ORTHO';cm.ortho_scale=z*1.10/k;co=bpy.data.objects.new('c',cm);s.collection.objects.link(co);co.location=(0,-5,0);co.rotation_euler=(math.pi/2,0,0);s.camera=co;s.render.filepath=f'/home/claude/farm/out/ico/{i}.png';s.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True);print('icon',i)
    W=Image.new('RGBA',(S*8,S*3))
    for i in range(24):
        f=f'out/ico/{i}.png'
        if not os.path.exists(f): continue
        m=Image.open(f).convert('RGBA');q=Image.new('RGBA',(256,256));sh=Image.new('RGBA',(256,256),(10,8,20,255));sh.putalpha(m.getchannel('A').filter(ImageFilter.GaussianBlur(7)).point(lambda v:int(v*.62)));q.alpha_composite(sh,(0,5));q.alpha_composite(m);W.paste(q.resize((S,S),Image.LANCZOS),(i%8*S,i//8*S))
    W.save('out/farm_ui.webp',quality=88,method=6,alpha_quality=92);W.save('/home/claude/ai-church/site/a/farm_ui.webp',quality=88,method=6,alpha_quality=92);print(os.path.getsize('out/farm_ui.webp')//1024,'KB');V=Image.new('RGB',W.size,(70,86,92));V.paste(W,(0,0),W);V.resize((1536,576)).save('/tmp/ico.png')
