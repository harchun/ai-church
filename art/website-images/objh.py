# 石版與福音書封面的高度圖
import sys;sys.path[:0]=['/home/claude/cg']
from hm import *
rng=np.random.RandomState(7)
def fbm(H,W,b=2.2,seed=0,lo=1):
    r=np.random.RandomState(seed);f=np.fft.rfft2(r.randn(H,W));ky=np.fft.fftfreq(H)[:,None]*H;kx=np.fft.rfftfreq(W)[None]*W;k=np.hypot(kx,ky);k[0,0]=1e9;f*=k**(-b/2)*(k>=lo);a=np.fft.irfft2(f,(H,W));return ((a-a.mean())/a.std()).astype(np.float32)
# 石版：900x1400 px = .42 x .653 m
def tablet(lines,seed):
    W,H=900,1400;s,c=canvas(W,H);c.set_source_rgba(0,0,0,1);r=430;c.move_to(20,H-20);c.line_to(20,450);c.arc(450,450,r,math.pi,2*math.pi);c.line_to(880,H-20);c.close_path();c.fill();m=arr(s)
    d=dist(m)+blur(fbm(H,W,2.7,seed,3),3)*9+blur(np.maximum(0,fbm(H,W,2.6,seed+1,6)-1.1),4)*-26;d=blur(d,2.5);m=(d>6)&(m>.5);d=np.where(m,d-6,0);h=np.sqrt(np.clip(1-(1-np.clip(d/34,0,1))**2,0,1))
    s0=blur(fbm(H,W,2.7,seed+2,4),2)*.045+blur(fbm(H,W,1.9,seed+3,30),1.4)*.0045;ch=np.clip(fbm(H,W,2.6,seed+4,5)-1.7,0,1)*.10
    T=np.zeros((H,W),np.float32)
    for i,t in enumerate(lines):
        f=ImageFont.truetype('/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf',150);b=f.getbbox(t);im=Image.new('L',(W,220));ImageDraw.Draw(im).text(((W-(b[2]-b[0]))/2-b[0],110-(b[3]+b[1])/2),t,fill=255,font=f);y0=300+i*205;T[y0:y0+220]=np.maximum(T[y0:y0+220],np.asarray(im,np.float32)/255)
    T=blur(cv2.dilate(T,np.ones((5,5))),1.);z=h*.062+s0*.10*h-ch*.10-bevel(T,9,'smooth')*.011
    return z.astype(np.float32),m.astype(np.float32),(T>.45).astype(np.float32)
A=tablet(['אנכי','לא יהיה','לא תשא','זכור את','כבד את'],3);B=tablet(['לא תרצח','לא תנאף','לא תגנב','לא תענה','לא תחמד'],11)
np.savez('tab.npz',ah=A[0],am=A[1],at=A[2],bh=B[0],bm=B[1],bt=B[2])
# 福音書封面 1000x1360 = .30 x .408 m
W,H=1000,1360;Y,X=np.mgrid[0:H,0:W].astype(np.float32);z=np.zeros((H,W),np.float32);G=np.zeros((H,W),np.float32)
def frame(i,w): 
    m=((X>i)&(X<W-i)&(Y>i)&(Y<H-i)&~((X>i+w)&(X<W-i-w)&(Y>i+w)&(Y<H-i-w))).astype(np.float32);return bevel(m,w/2)
z+=frame(14,26)*.9+frame(150,20)*.7+frame(48,8)*.5
def bead(px,py,r,a=1.):
    global z
    x0,x1,y0,y1=int(max(0,px-r-2)),int(min(W,px+r+3)),int(max(0,py-r-2)),int(min(H,py+r+3));d=np.hypot(X[y0:y1,x0:x1]-px,Y[y0:y1,x0:x1]-py)/r;z[y0:y1,x0:x1]=np.maximum(z[y0:y1,x0:x1],np.sqrt(np.clip(1-d*d,0,1))*a)
for i in range(0,39):
    for q in (66,H-66): bead(82+i*22,q,7,.6)
for i in range(0,53):
    for q in (66,W-66): bead(q,100+i*22.3,7,.6)
# 邊框裡的葡萄藤
s,c=canvas(W,H);c.set_source_rgba(0,0,0,1);c.set_line_width(7);c.set_line_cap(1)
def vine(x0,y0,x1,y1,n):
    L=math.hypot(x1-x0,y1-y0);ux,uy=(x1-x0)/L,(y1-y0)/L;nx,ny=-uy,ux;am=17
    P=lambda t:(x0+ux*L*t+nx*am*math.sin(t*n*math.pi),y0+uy*L*t+ny*am*math.sin(t*n*math.pi));c.move_to(*P(0))
    for i in range(1,241): c.line_to(*P(i/240))
    c.stroke();an=math.atan2(uy,ux)
    for i in range(n):
        t=(i+.5)/n;x,y=P(t);sd=1 if i%2 else -1
        for q in (-.7,.0,.7): leaf(c,x,y,an+sd*(math.pi/2)*-1+q,34,19)
vine(170,108,W-170,108,16);vine(170,H-108,W-170,H-108,16);vine(108,170,108,H-170,24);vine(W-108,170,W-108,H-170,24);z=np.maximum(z,bevel(arr(s),8)*.75)
# 十字
s,c=canvas(W,H);c.set_source_rgba(0,0,0,1);cx,cy=500,600
def flare(x0,y0,x1,y1,a,b):
    L=math.hypot(x1-x0,y1-y0);nx,ny=-(y1-y0)/L,(x1-x0)/L;c.move_to(x0+nx*a,y0+ny*a);c.curve_to(x0+(x1-x0)*.6+nx*a,y0+(y1-y0)*.6+ny*a,x1+nx*b*.8,y1+ny*b*.8,x1+nx*b,y1+ny*b);c.line_to(x1-nx*b,y1-ny*b);c.curve_to(x1-nx*b*.8,y1-ny*b*.8,x0+(x1-x0)*.6-nx*a,y0+(y1-y0)*.6-ny*a,x0-nx*a,y0-ny*a);c.close_path();c.fill()
flare(cx,cy,cx,cy-330,42,80);flare(cx,cy,cx,cy+530,42,84);flare(cx,cy,cx-270,cy,42,80);flare(cx,cy,cx+270,cy,42,80);m=arr(s);cr=bevel(m,13)*1.25;inn=bevel((dist(m)>22).astype(np.float32),7)*.45;z=np.maximum(z,cr-inn*.6)
# 放射紋
an=np.arctan2(Y-cy,X-cx);rr=np.hypot(X-cx,Y-cy);ray=(.5+.5*np.cos(an*48))*.22*((X>178)&(X<W-178)&(Y>178)&(Y<H-178));z=np.where(z<.05,ray,z)
gems=[(cx,cy,48),(cx,cy-262,32),(cx-202,cy,32),(cx+202,cy,32),(cx,cy+200,30),(cx,cy+440,34),(108,108,40),(W-108,108,40),(108,H-108,40),(W-108,H-108,40),(300,330,34),(700,330,34),(300,1050,34),(700,1050,34)]
for x,y,r in gems:
    d=np.hypot(X-x,Y-y);z=np.where(d<r*1.55,.35,z);z=np.maximum(z,np.sqrt(np.clip(1-((d-r*1.28)/(r*.24))**2,0,1))*1.15)
    for k in range(14): a=k/14*2*math.pi;bead(x+math.cos(a)*r*1.62,y+math.sin(a)*r*1.62,r*.17,.75)
    dome=np.sqrt(np.clip(1-(d/(r*1.08))**2,0,1));z=np.where(d<r*1.05,.45+dome*1.35,z);G=np.where(d<r*1.04,1,G)
z=blur(z,.9);np.savez('book.npz',h=z,g=G,id=np.zeros(1));cv2.imwrite('/tmp/lk/bk.png',np.clip(z*110,0,255).astype(np.uint8));cv2.imwrite('/tmp/lk/tb.png',np.clip(np.hstack([B[0],A[0]])*3600,0,255).astype(np.uint8))
