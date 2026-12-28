# 孔雀尾羽：256x1024，v 0..0.70 為羽軸與鬆散的羽枝，0.70..1 為眼斑
import numpy as np,cv2
from PIL import Image
S=2;W,H=256*S,1024*S;R=np.random.RandomState(3)
col=np.zeros((H,W,3),np.float32);al=np.zeros((H,W),np.float32)
def line(p0,p1,p2,c,a,w0,w1,n=14):
    """二次曲線細羽枝"""
    t=np.linspace(0,1,n)[:,None];P=(1-t)**2*np.array(p0)+2*t*(1-t)*np.array(p1)+t*t*np.array(p2);t=t[:,0]
    for i in range(n-1):
        w=max(w0*(1-t[i])+w1*t[i],.6);q=tuple(np.round(P[i]*16).astype(int));r=tuple(np.round(P[i+1]*16).astype(int));cc=c(t[i]);cv2.line(col,q,r,tuple(float(x) for x in cc),max(int(round(w)),1),cv2.LINE_AA,4);cv2.line(al,q,r,float(a),max(int(round(w)),1),cv2.LINE_AA,4)
mixc=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t
Y=lambda v:H*(1-v)
cx=W/2
# 底色：讓抗鋸齒邊緣不變黑
col[:]=(78,92,44)
v=.0
rows=[]
while v<.950:
    rows.append(v);v+=.0026
for v in rows:
    for s in(-1,1):
        L=(.30+.70*np.clip((v-.03)/.45,0,1)**.8)*(.98 if v<.90 else .98-(v-.90)*9)*(1+R.uniform(-.10,.08))*W*.5;L=max(L,8);ang=np.radians(38-14*np.clip((v-.6)/.4,0,1)+R.uniform(-5,5));y0=Y(v)+R.uniform(-2,2);p0=(cx,y0);dx=np.cos(ang)*L;dy=np.sin(ang)*L*.9;p2=(cx+s*min(dx,W*.49),y0-dy);p1=(cx+s*dx*.55,y0-dy*.28)
        h=R.uniform(0,1);c0=mixc((70,92,40),(128,122,52),h);c1=mixc((130,100,46),(96,132,60),R.uniform(0,1))
        line(p0,p1,p2,lambda t:mixc(c0,c1,t),1.,2.6*S/2,1.2*S/2)
# 眼斑
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);yc=Y(.846);u=(xx-cx)/(W*.5);w=(yc-yy)/(W*.5)
from core import noise
P=np.stack([u.ravel()*3,w.ravel()*3,np.zeros(u.size)],1);n1=noise(P,2.2,3).reshape(u.shape)-.5;r=np.sqrt((u/.80)**2+((w)/.93)**2)*(1+.05*n1)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
barb=.5+.5*np.sin((w*1.0-np.abs(u)*.75)*W*.5/ (2.2*S)*2*np.pi/2.0+n1*4);barb2=.5+.5*np.sin((w*1.0-np.abs(u)*.75)*W*.5/(7.*S)*2*np.pi+n1*6)
E=np.zeros((H,W,3),np.float32);E[:]=(118,134,58)
def lay(c,m):
    global E
    E=E*(1-m[...,None])+np.array(c,np.float32)*m[...,None]
lay((140,140,62),ss(.90,.85,r));lay((82,104,46),ss(.84,.80,r));lay((140,102,44),ss(.75,.71,r));lay((172,134,60),ss(.62,.58,r)*ss(.50,.54,r)*.55);lay((114,76,36),ss(.56,.53,r))
r2=np.sqrt((u/.80)**2+((w-.025)/.86)**2);lay((14,122,134),ss(.45,.42,r2));lay((34,168,160),ss(.44,.40,r2)*ss(.33,.38,r2)*.5)
# 心形的深藍
hy=w-.0625;hr=np.sqrt((u/.25)**2+(hy/.225)**2);notch=np.sqrt((u/.0875)**2+((hy+.225)/.142)**2);hm=ss(1.05,.97,hr)*ss(.92,1.08,notch);lay((22,20,96),hm);lay((44,36,140),hm*ss(.8,.2,hr)*.6)
E*=(.84+.24*barb+.10*barb2)[...,None]
m=ss(1.0,.90,r+(barb2-.5)*.14+(barb-.5)*.07);m=m*(yy<Y(.60));col=col*(1-m[...,None])+E*m[...,None];al=np.maximum(al,m)
# 羽軸
for y in range(H):
    v=1-y/H
    if v>.90:continue
    w_=(2.6*(1-v*.62))*S;k=np.clip(w_/2+.5-np.abs(xx[y]-cx),0,1);cc=mixc((226,214,190),(150,122,80),np.clip(v*1.1,0,1));col[y]=col[y]*(1-k[:,None])+cc*k[:,None]*(1-.18*np.abs(xx[y]-cx)[:,None]/w_);al[y]=np.maximum(al[y],k)
o=np.dstack([np.clip(col,0,255),np.clip(al,0,1)*255]);o=cv2.resize(o,(256,1024),interpolation=cv2.INTER_AREA)
# 透明處的顏色往外擴，避免 mip 變黑
a=o[...,3:]/255;b=o[...,:3]*a;bl=cv2.GaussianBlur(b,(0,0),6);ba=cv2.GaussianBlur(a,(0,0),6)[...,None];f=bl/np.maximum(ba,1e-3);rgb=np.where(a>.02,o[...,:3],f)
im=np.dstack([np.clip(rgb,0,255),o[...,3]]).astype(np.uint8);Image.fromarray(im).save('/home/claude/church/a/z_plume.webp',quality=86,alpha_quality=90,method=6)
import os;print(os.path.getsize('/home/claude/church/a/z_plume.webp'))
bg=np.full((1024,256,3),(96,120,86),np.float32);a=im[...,3:]/255.;p=im[...,:3]*a+bg*(1-a);p=np.hstack([p[:512],np.full((512,20,3),255.),p[512:],np.full((512,20,3),255.),cv2.resize(p[0:256],(512,512))]);Image.fromarray(p.astype(np.uint8)).save('cg.jpg',quality=92)
