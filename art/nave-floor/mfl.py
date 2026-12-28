# 大教堂地板：彩色大理石鑲嵌，一個單元 8 公尺，可以無縫接續
import numpy as np,cv2
from PIL import Image
N=2048;M=8.0;P=N/M;rng=np.random.default_rng(11)
def nz(s,o=5,seed=0,sq=(1,1)):
    r=np.random.default_rng(seed);a=np.zeros((N,N),np.float32);A=1;T=0
    for k in range(o):
        n=max(2,int(round(N/s)));g=r.random((max(2,n//sq[0]),max(2,n//sq[1]))).astype(np.float32);g=np.pad(g,2,mode='wrap');h=N/(g.shape[0]-4);w=N/(g.shape[1]-4)
        mx,my=np.meshgrid((np.arange(N,dtype=np.float32)+.5)/w-.5+2,(np.arange(N,dtype=np.float32)+.5)/h-.5+2);a+=A*cv2.remap(g,mx,my,cv2.INTER_CUBIC);T+=A;A*=.52;s/=2.03
    return a/T
yy,xx=np.mgrid[0:N,0:N].astype(np.float32);X=(xx+.5)/P-M/2;Y=(yy+.5)/P-M/2
def vein(seed,s=420,w=.018,warp=150):
    a=nz(s,5,seed);b=nz(s*.8,4,seed+50);mx=(xx+(a-.5)*warp*2)%N;my=(yy+(b-.5)*warp*2)%N;n=cv2.remap(nz(s*.55,4,seed+90),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);v=np.exp(-np.abs(n-.5)/w)+.55*np.exp(-np.abs(n-.42)/(w*.6))+.35*np.exp(-np.abs(n-.6)/(w*.5));return np.clip(v,0,1.3)
def mar(base,vc,seed,s=420,w=.018,va=.6,cl=.22,warp=150):
    c=np.array(base,np.float32)[None,None]*(1+cl*(nz(s*.9,5,seed+7)-.5)*2+.10*(nz(26,3,seed+8)-.5)*2)[...,None];v=(vein(seed,s,w,warp)*va*np.clip((nz(700,3,seed+3)-.30)*2.4,0,1))[...,None];return c*(1-v)+np.array(vc,np.float32)[None,None]*v
L=dict(iv=mar((.66,.58,.46),(.36,.29,.22),1,520,.017,.80,.15),wh=mar((.74,.70,.62),(.34,.33,.33),2,460,.019,.85,.12),ro=mar((.30,.085,.055),(.62,.44,.36),3,300,.014,.70,.36),ve=mar((.060,.115,.080),(.40,.50,.42),4,260,.014,.62,.40),gi=mar((.52,.32,.12),(.26,.10,.05),5,340,.013,.60,.26),gr=mar((.26,.27,.30),(.62,.62,.62),6,380,.017,.75,.28),po=mar((.17,.045,.060),(.50,.36,.36),7,90,.010,.35,.45,40),bk=mar((.022,.021,.023),(.50,.42,.28),8,420,.008,.45,.30))
im=L['iv'].copy();ht=np.zeros((N,N),np.float32)
A=lambda d:np.clip(.5-d*P,0,1)[...,None]
def lay(k,d,vr=0.):
    global im
    m=A(d);c=L[k]
    im=im*(1-m)+c*m
jo=np.zeros((N,N),np.float32)
def joint(d,w=.006):
    global jo
    jo=np.maximum(jo,np.clip(1-(np.abs(d)-w*.35)*P/1.1,0,1))
R=np.hypot(X,Y);box=lambda a,b,w,h:np.maximum(np.abs(a)-w,np.abs(b)-h);dia=(np.abs(X)+np.abs(Y))/np.sqrt(2)
# 底板拼縫
for k in range(-3,4): joint(np.where(np.abs(np.abs(X)-4)<9,X-k*1.333,9));joint(Y-k*1.333)
# 外框
b=np.maximum(np.abs(X),np.abs(Y));lay('gr',3.42-b);lay('wh',3.60-b);lay('bk',np.abs(b-3.60)-.022);lay('bk',np.abs(b-3.42)-.022);lay('ro',np.abs(b-3.80)-.075);joint(b-3.42)
# 斜方
lay('bk',dia-2.40);lay('gi',dia-2.345);lay('bk',dia-2.16);lay('wh',dia-2.115)
# 四角三角裡的小圓
for sx in (-1,1):
    for sy in (-1,1):
        q=np.hypot(X-sx*2.52,Y-sy*2.52);lay('bk',q-.66);lay('wh',q-.625);lay('bk',q-.50);lay('ve',q-.475)
        a=np.arctan2(Y-sy*2.52,X-sx*2.52);st=q*(1+.42*np.cos(a*8))-.30;lay('gi',st);joint(q-.66)
# 菱形四個尖角：深紅圓片
for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
    q=np.hypot(X-dx*2.34,Y-dy*2.34);lay('bk',q-.305);lay('po',q-.275)
# 中央大圓盤
lay('bk',R-1.86);lay('ro',R-1.82);lay('bk',R-1.60);lay('wh',R-1.565)
th=np.arctan2(Y,X);n=24;t=np.abs(((th/(2*np.pi)*n)%1)-.5)*2;wd=t*np.pi/n
ray=np.maximum(np.maximum(1.0-R,R-1.52),(np.abs(t-1)*(-1)+ (R-1.0)/.52)*R*np.pi/n*.75);lay('ve',ray)
t2=np.abs((((th/(2*np.pi)*n)+.5)%1)-.5)*2;ray2=np.maximum(np.maximum(1.0-R,R-1.30),(np.abs(t2-1)*(-1)+(R-1.0)/.30)*R*np.pi/n*.5);lay('gi',ray2)
lay('bk',R-1.0);lay('gi',R-.965);lay('bk',R-.80);lay('wh',R-.765)
st=R*(1+.30*np.cos(th*12))-.60;lay('ro',st);lay('bk',R-.40);lay('po',R-.37)
for r in (1.86,1.60,1.0,.8,.4): joint(R-r,.004)
for k in range(12): joint(np.where((R>1.62)&(R<1.82),np.sin(th-k*np.pi/6)*R,9))
for k in range(-2,3): joint(np.where((dia<2.11)&(R>1.86),((X+Y)/np.sqrt(2))-k*1.05,9));joint(np.where((dia<2.11)&(R>1.86),((X-Y)/np.sqrt(2))-k*1.05,9))
# 外框（四個單元相接處）的格紋
for k in range(-4,5): joint(np.where(b>3.60,X-k*1.0,9));joint(np.where(b>3.60,Y-k*1.0,9))
# 每塊石板深淺略有不同
gx,gy=np.floor((X+4)/1.333),np.floor((Y+4)/1.333);v=(np.sin(gx*127.1+gy*311.7)*43758.5)%1;im*=(.93+.14*v)[...,None]
im*=(1-.62*jo)[...,None];im*=(.95+.10*nz(900,3,77))[...,None]
s=np.where(im<.0031308,im*12.92,1.055*np.clip(im,1e-6,None)**(1/2.4)-.055);o=Image.fromarray((np.clip(s,0,1)*255).astype(np.uint8));o.save('/home/claude/church/a/mfl.webp',quality=80,method=6);import os;print(os.path.getsize('/home/claude/church/a/mfl.webp')//1024,'KB')
t=np.concatenate([np.asarray(o)]*2,1);t=np.concatenate([t]*2,0);Image.fromarray(t).resize((1100,1100),Image.LANCZOS).save('mfl.jpg',quality=88)
