import numpy as np,cv2,os
from PIL import Image
OUT='/home/claude/church/a/';N=1024
def fn(seed,ax,ay,beta,lo=0,hi=1e9):
    """可無縫接的雜訊；ax, ay 越小那個方向越長"""
    r=np.random.RandomState(seed);w=np.fft.fft2(r.normal(size=(N,N)));fy=np.fft.fftfreq(N)[:,None]*N;fx=np.fft.fftfreq(N)[None]*N;k=np.hypot(fx/ax,fy/ay);k[0,0]=1e9;A=k**(-beta/2)*(k>lo)*np.exp(-(k/hi)**2);A[0,0]=0;o=np.fft.ifft2(w*A).real;return (o/o.std()).astype(np.float32)
def warp(a,dx,dy):
    y,x=np.mgrid[0:N,0:N].astype(np.float32);p=np.pad(a,64,mode='wrap');return cv2.remap(p,((x+dx)%N+64).astype(np.float32),((y+dy)%N+64).astype(np.float32),cv2.INTER_LINEAR)
def nrm(h,s,b):
    g=lambda a,ax:(np.roll(a,-1,ax)-np.roll(a,1,ax))/2;x=-g(h,1)*s;y=g(h,0)*s;l=np.sqrt(x*x+y*y+1);return np.dstack([(x/l*.5+.5),(y/l*.5+.5),b])
L3=lambda c:c*c*(c*.305+.682)+c*.0125
def save(n,c,m,q=84,qn=86):
    c=np.clip(c,0,1);Image.fromarray((c*255+.5).astype(np.uint8)).save(OUT+n+'.webp',quality=q,method=6);Image.fromarray((np.clip(m,0,1)*255+.5).astype(np.uint8)).save(OUT+n+'_n.webp',quality=qn,method=6);print(n,L3(c).reshape(-1,3).mean(0).round(4).tolist(),os.path.getsize(OUT+n+'.webp'),os.path.getsize(OUT+n+'_n.webp'))
sm=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def hexc(h):return np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
def trav():
    wy=fn(1,1.2,1.,3.2,0,9)*9+fn(2,3.,1.5,2.4,0,30)*2.2;b=warp(fn(3,.045,1.,1.7,5,150),0*wy,wy);b2=warp(fn(4,.10,1.,1.5,24,320),0*wy,wy*1.1);big=fn(5,.35,1.,2.6,0,12);t=np.clip(.5+.17*b+.09*b2+.10*big,0,1);P=np.array([hexc(x) for x in('#a98a5e','#c2a67a','#d3bd96','#dfcfae','#eadfc6')]);i=np.clip((t*4).astype(int),0,3);u=(t*4-i)[...,None];c=P[i]*(1-u)+P[np.minimum(i+1,4)]*u
    por=sm(.05,1.1,warp(fn(6,.06,1.,1.9,4,60),0*wy,wy));q=warp(fn(7,.24,1.,1.25,26,210),0*wy,wy);pit=sm(1.55,2.15,q+por*.95-.35);q2=warp(fn(8,.40,1.,1.0,90,400),0*wy,wy);pt2=sm(2.1,2.7,q2+por*.7-.25)*.7;p=np.maximum(pit,pt2);gr=fn(9,1,1,.9,60,400);rim=np.clip(cv2.GaussianBlur(p,(0,0),2.4)-p,0,1)
    c=c*(1+.022*gr)[...,None];c=c*(1-.62*p[...,None]*np.array([.78,1.,1.22]))*(1+.16*rim)[...,None];st=np.clip(warp(fn(10,.12,1.,1.4,8,70),0*wy,wy)-1.2,0,2);c=c*(1-.10*st[...,None]*np.array([.3,.8,1.6]))
    h=-p*4.2+b*.18+b2*.16+gr*.07;save('trav',c,nrm(cv2.GaussianBlur(h,(0,0),.7),.55,np.clip(.80+.18*p-.05*(b>1),0,1)))
def carr():
    wx=fn(21,1,1,3.0,0,10)*34+fn(22,1,1,2.4,4,40)*9;wy=fn(23,1,1,3.0,0,10)*34+fn(24,1,1,2.4,4,40)*9;v=np.zeros((N,N),np.float32)
    for k,(sd,lo,hi,w,a) in enumerate(((31,1,6,.030,1.),(32,2,10,.022,.72),(33,4,18,.030,.45),(34,8,34,.05,.26))):
        n=warp(fn(sd,1.0,1.7,2.6,lo,hi),wx*(1-.15*k),wy*(1-.15*k));m=.35+.65*sm(-.6,1.1,fn(sd+20,1,1,3,0,8));v=np.maximum(v,a*np.exp(-np.abs(n)/w)*m);v=np.maximum(v,a*.34*np.exp(-np.abs(n)/(w*7))*m)
    cl=warp(fn(41,1,1.5,3.0,0,14),wx*.6,wy*.6);gr=fn(42,1,1,.6,120,500);c=np.array([.905,.893,.868])*(1+.030*cl+.007*gr)[...,None];g=np.array([.47,.475,.50]);c=c*(1-.48*v[...,None])+g*(.48*v[...,None]);wm=sm(.6,1.8,warp(fn(43,1,1,2.8,1,16),wx,wy));c=c*(1-.026*wm[...,None]*np.array([.05,.55,1.7]));h=cl*.02+gr*.012-v*.10;save('carr',c,nrm(h,.5,np.clip(.42+.10*v+.03*cl,0,1)),86,80)
if __name__=='__main__':
    trav();carr();o=Image.new('RGB',(1640,820))
    for i,n in enumerate(('trav','trav_n','carr','carr_n')):o.paste(Image.open(OUT+n+'.webp').convert('RGB').resize((815,815)).crop((0,0,815,815)) if 0 else Image.open(OUT+n+'.webp').convert('RGB').crop((0,0,810,405)),((i%2)*820,(i//2)*410))
    o.save('m.jpg',quality=90)
