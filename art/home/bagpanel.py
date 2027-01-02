"""背包打開的樣子：一塊皮，上面一排放工具，下面三排放東西（bag.webp，1280×916）。格子的位置和 page.html 的 #bagP 對齊"""
import sys;sys.path.insert(0,'/home/claude/farm')
import bpy,math,os
from geo import *
from pv import *
from icons import leather,brassm,LED
from mathutils import Vector
W,H=1.280,.916;S=.168;X=[.064+.084+i*.192+.012 for i in range(6)];X=[.064+.084+i*(W-.128-.168)/5 for i in range(6)];Y=[.064+.084]+[.300+.084+j*.192 for j in range(3)] # y 由上往下
sd=lambda x,y,cx,cy,hw,hh,r:(lambda a,b:np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r)(np.abs(x-cx)-(hw-r),np.abs(y-cy)-(hh-r))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
rng=np.random.default_rng(3)
def noise(x,y,f,seed):
    r=np.random.default_rng(seed);L=r.random((64,64));a,b=x*f,y*f;i,j=np.floor(a).astype(int),np.floor(b).astype(int);u,v=a-i,b-j;u,v=u*u*(3-2*u),v*v*(3-2*v);g=lambda p,q:L[p%64,q%64];return (g(i,j)*(1-u)+g(i+1,j)*u)*(1-v)+(g(i,j+1)*(1-u)+g(i+1,j+1)*u)*v
fb=lambda x,y,f,s:sum(noise(x,y,f*2**k,s+k)*.5**k for k in range(4))/1.875
SL=[(x,y) for y in Y for x in X]
def dslot(x,y): return np.min([sd(x,y,a,b,S/2,S/2,.022) for a,b in SL],0)
def hgt(x,y):
    do=sd(x,y,W/2,H/2,W/2,H/2,.046);d=dslot(x,y);h=.0045*(fb(x,y,5,11)-.5)+.0016*(fb(x,y,24,31)-.5)
    h=h+.0042*np.exp(-((d-.008)/.008)**2)-.0190*ss(.001,-.014,d)+.0020*(fb(x,y,9,51)-.5)*(d<0)*6*ss(0,-.02,d)*.4
    h=h-.0016*np.exp(-((do+.033)/.0036)**2)-.0011*np.exp(-((d-.0150)/.0026)**2)+.006*ss(-.020,-.002,do)
    return h
nx,ny=900,644
def sheet(u,v):
    x,y=u*W,v*H;return np.stack([x,hgt(x,y),y],1),np.stack([u*6,v*4.3],1)
g=grid(nx,ny,sheet,flip=True);x,y=g.P[:,0],g.P[:,2];d=dslot(x,y);do=sd(x,y,W/2,H/2,W/2,H/2,.046)
c=np.array([[.170,.064,.021]])*(.80+.45*fb(x,y,3.2,71))[:,None];c*=(1+.55*np.exp(-((d-.006)/.006)**2)*(.5+fb(x,y,14,91)))[:,None];c*=(1-.50*ss(.001,-.012,d))[:,None];c*=(1-.38*ss(-.16,-.0,do))[:,None];g.C=np.clip(c,0,2)
# 一格裡面的布：顏色深一點、灰一點
k=ss(-.002,-.014,d)[:,None];g.C=g.C*(1-k)+np.array([[.060,.027,.012]])*(.85+.3*fb(x,y,40,17))[:,None]*k
L=[('l',g)]
def rr(cx,cy,hw,hh,r,step):
    p=[]
    for (sx,sy,a0) in ((1,-1,-np.pi/2),(1,1,0),(-1,1,np.pi/2),(-1,-1,np.pi)):
        for a in np.linspace(a0,a0+np.pi/2,14): p.append((cx+sx*(hw-r)+np.cos(a)*r,cy+sy*(hh-r)+np.sin(a)*r))
    p=np.array(p+[p[0]]);l=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];n=int(l[-1]/step);s=np.linspace(0,l[-1],n,endpoint=False);f=lambda t:np.stack([np.interp(t%l[-1],l,p[:,0]),np.interp(t%l[-1],l,p[:,1])],1);return f,s
def stitch(f,s,ln,r,c,up=.0012):
    o=G()
    for q in s:
        t=q+np.linspace(-.5,.5,5)*ln;p=f(t);h=hgt(p[:,0],p[:,1]);z=h.max()+up*np.array([-.9,.35,.75,.35,-.9]);o.add(tube(np.stack([p[:,0],z,p[:,1]],1),np.array([.55,1,1.05,1,.55])*r,6,(1,1)))
    o.col(c);return o
T=(.74,.52,.26);f,s=rr(W/2,H/2,W/2-.033,H/2-.033,.030,.0205);L.append(('v',stitch(f,s,.0150,.00235,T)))
T2=(.46,.28,.115)
for a,b in SL: f,s=rr(a,b,S/2+.0150,S/2+.0150,.035,.0172);L.append(('v',stitch(f,s,.0118,.0016,T2,.0008)))
# 外圍的滾邊
f,s=rr(W/2,H/2,W/2-.0085,H/2-.0085,.0395,.01);t=np.linspace(0,1,400)*(s[-1]+.01);p=f(t);L.append(('l',tube(np.stack([p[:,0],0*t+.007,p[:,1]],1),.0078,12,(1,60),cap=False).col((.115,.042,.015))))
# 中間一條皮帶：把工具和東西分開
yb=.266;n=200
def strap(u,v):
    x=.020+u*(W-.040);e=np.abs(v*2-1);return np.stack([x,.0115-.0045*e**6+.0005*np.sin(x*40),yb+(v*2-1)*.0155],1),np.stack([u*30,v],1)
g=grid(n,14,strap,flip=True);g.C[:]=np.array([.092,.033,.012]);L.append(('l',g))
for dy in (-1,1):
    o=G()
    for x in np.arange(.040,W-.036,.0165): o.add(tube([[x-.0055,.0098,yb+dy*.0108],[x,.0118,yb+dy*.0108],[x+.0055,.0098,yb+dy*.0108]],[.0007,.0013,.0007],6))
    L.append(('v',o.col(T)))
def rivet(x,z,r=.0078):
    q=lathe([[1e-4,.0050],[r*.45,.0046],[r*.80,.0028],[r,.0000],[r*1.02,-.004]][::-1],26);q.P+=[x,.0125,z];return q.col((.88,.60,.25))
for x in (.050,.446,.834,W-.050): L.append(('b',rivet(x,yb)))
a=np.linspace(0,2*np.pi,65);q=lambda t:np.sign(t)*np.abs(t)**.40;L.append(('b',tube(np.stack([W/2+q(np.cos(a))*.0300,0*a+.0165,yb+q(np.sin(a))*.0235],1),.0042,12,(1,8),cap=False).col((.88,.60,.25))));L.append(('b',tube([[W/2-.0300,.0190,yb],[W/2,.0200,yb],[W/2+.0310,.0185,yb]],.0032,10).col((.92,.66,.30))))
if __name__=='__main__':
    for _,g in L: g.norms(60) if len(g.P)<60000 else None
    bpy.ops.wm.read_factory_settings(use_empty=True);px=int(sys.argv[1]) if len(sys.argv)>1 else 1280;s=setup(px,round(px*H/W),int(sys.argv[2]) if len(sys.argv)>2 else 96,sun=(-.42,.80,-.62),sky=.55,se=3.3);s.view_settings.view_transform='Standard';bpy.data.lights['sun'].angle=.16
    M={'l':leather(),'b':brassm(),'v':mat('v',rough=.7)}
    for j,(m,g) in enumerate(L): mesh(f'm{j}',g,M[m])
    cm=bpy.data.cameras.new('c');cm.type='ORTHO';cm.ortho_scale=W;co=bpy.data.objects.new('c',cm);s.collection.objects.link(co);co.location=(W/2,-H/2,2);co.rotation_euler=(0,0,0);s.camera=co;s.render.filepath='/home/claude/farm/out/bag.png';s.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True)
    from PIL import Image
    im=Image.open('/home/claude/farm/out/bag.png').convert('RGB');im.save('/home/claude/farm/out/bag.webp',quality=84,method=6);print(im.size,os.path.getsize('/home/claude/farm/out/bag.webp')//1024,'KB')
