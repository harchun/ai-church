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
ICO=dict(enumerate([hoe,jar,sic,bas,bro,ham,key,coin,lek,cuk,len_,lambda:ears('bar'),lambda:ears('whe'),mel,wood,stone]));ICO[22]=bag
if __name__=='__main__':
    only=[int(x) for x in sys.argv[1:]] or sorted(ICO);S=128;import os
    os.makedirs('out/ico',exist_ok=True)
    for i in only:
        bpy.ops.wm.read_factory_settings(use_empty=True);s=setup(256,256,72,sun=(-.55,.75,.65),sky=.85,se=3.6);s.render.film_transparent=True;s.view_settings.view_transform='Standard';s.render.image_settings.color_mode='RGBA'
        M={'f':mat('f','/home/claude/farm/out/farm.png','/home/claude/farm/out/farm_n.png'),'p':mat('p','/home/claude/farm/out/plant.png','/home/claude/farm/out/plant_n.png',alpha=True),'v':mat('v',rough=.55)}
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
