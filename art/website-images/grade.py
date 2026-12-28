# 橫幅調色：壓低飽和、暖褐影、亮部偏金、暗角、從光源散出的光束、顆粒
import sys;sys.path[:0]=['/home/claude/cg']
from hm import *;import os
P='/home/claude/pub/s/';T='/home/claude/t/'
def load(f): return cv2.imread(f,1)[...,::-1].astype(np.float32)/255
def sv(a,f,q=82):
    im=Image.fromarray(np.clip(a*255+.5,0,255).astype(np.uint8));im.save(P+f,quality=q,method=6);print(f,im.size,os.path.getsize(P+f)//1024,'KB',flush=True)
def lum(a): return a@np.array([.2126,.7152,.0722],np.float32)
def grade(a,sat=.62,ex=.86,con=1.22,sh=(.62,.50,.40),hi=(1.06,.985,.86),mid=(1.02,.98,.93),vig=.55,vc=(.62,.45),seed=1,grain=.018,bloom=.22,piv=.36):
    H,W=a.shape[:2];a=a*ex;L=lum(a)[...,None];a=L+(a-L)*sat
    t=np.clip(L,0,1);w0=(1-t)**2.2;w2=t**1.6;w1=np.clip(1-w0-w2,0,1);tint=w0*np.array(sh)+w1*np.array(mid)+w2*np.array(hi);tint=tint/np.array([1,1,1]);a=a*(.35+.65*tint/np.maximum(tint@np.array([.2126,.7152,.0722]),.3)[...,None]*(.55+.45*(tint@np.array([.2126,.7152,.0722]))[...,None])) if 0 else a*tint
    a=np.clip(a,0,4);a=piv*(a/piv)**con
    if bloom:
        s=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA);b=np.maximum(s-.55,0);b=cv2.GaussianBlur(b,(0,0),W/4*.012)*.6+cv2.GaussianBlur(b,(0,0),W/4*.045)*.8;a=a+cv2.resize(b,(W,H))*bloom*np.array([1.1,.92,.66])
    Y,X=np.mgrid[0:H,0:W].astype(np.float32);d=np.hypot((X/W-vc[0])/.72,(Y/H-vc[1])/.86);a=a*(1-vig*np.clip(d-.25,0,1)**1.35)[...,None]
    a=1-np.exp(-a*1.28);a=a/ (1-np.exp(-1.28))
    if grain: g=np.random.RandomState(seed).randn(H,W).astype(np.float32);g=cv2.GaussianBlur(g,(0,0),.7);a=a+(g/g.std()*grain*(.35+.65*(1-np.clip(lum(a),0,1))))[...,None]*.6
    return a.astype(np.float32)
def rays(a,src,n=5,k=.55,th=.5,tint=(1.,.80,.50),L=.62):
    """從 src（0..1）往外拉的光束：對亮部做放射模糊"""
    H,W=a.shape[:2];s=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA);b=np.maximum(lum(s)-th,0);h,w=b.shape;cx,cy=src[0]*w,src[1]*h;o=b.copy()
    for i in range(n):
        z=1+L*2.0**-(i+1) ;M=np.float32([[1/z,0,cx-cx/z],[0,1/z,cy-cy/z]]);o=(o+cv2.warpAffine(o,cv2.invertAffineTransform(M) if 0 else np.float32([[z,0,cx-cx*z],[0,z,cy-cy*z]]),(w,h)))/2
    o=cv2.GaussianBlur(o,(0,0),2.2);return a+cv2.resize(o,(W,H))[...,None]*k*np.array(tint,np.float32)
def over(a,png,x,y,h,shade=1.,ex=1.,warm=None,edge=None):
    """把去背的 Cycles 圖疊上去：h 為畫面高度的比例，x、y 是左上角（比例）"""
    H,W=a.shape[:2];i=np.asarray(Image.open(png).convert('RGBA')).astype(np.float32)/255;hh=int(h*H);ww=int(i.shape[1]*hh/i.shape[0]);al=i[...,3:];i=np.dstack([i[...,:3]*al,al]);i=cv2.resize(i,(ww,hh),interpolation=cv2.INTER_AREA);x0,y0=int(x*W),int(y*H);X0,Y0=max(0,x0),max(0,y0);X1,Y1=min(W,x0+ww),min(H,y0+hh);s=i[Y0-y0:Y1-y0,X0-x0:X1-x0];c=s[...,:3]*ex
    if warm is not None: c=c*np.array(warm,np.float32)
    a=a.copy();a[Y0:Y1,X0:X1]=a[Y0:Y1,X0:X1]*(1-s[...,3:])+c*shade;return a
def main():
    a=load(T+'nf_main.png');a=rays(a,(.02,.36),k=.0) if 0 else a;sv(grade(a,sat=.64,ex=.60,con=1.52,vig=.80,vc=(.70,.42),hi=(1.10,.98,.80),bloom=.55),'b/main.webp')
def sea(): sv(grade(load(T+'nf_sea.png'),sat=.58,ex=.60,con=1.45,hi=(1.03,.99,.90),sh=(.58,.54,.48),vig=.76,vc=(.64,.5),bloom=.35),'b/sea.webp')
def ark(): sv(grade(load(T+'nf_ark.png'),sat=.62,ex=.60,con=1.50,vig=.78,vc=(.80,.48),hi=(1.08,.98,.82),bloom=.4),'b/ark.webp')
def wall(): sv(grade(load(T+'nf_wall.png'),sat=.66,ex=.80,con=1.28,sh=(.62,.55,.53),hi=(1.10,.96,.76),vig=.70,vc=(.68,.55),bloom=.8),'b/wall.webp')
def glass(): sv(grade(load(T+'nf_glass.png'),sat=.88,ex=.50,con=1.62,vig=.84,vc=(.68,.44),bloom=.75,hi=(1.10,.97,.76)),'b/glass.webp')
def tent():
    a=load('/home/claude/cg/ark_banner.png');H,W=a.shape[:2];Y,X=np.mgrid[0:H,0:W].astype(np.float32)
    # 從上方落下的光柱與光圈
    s=np.zeros((H//4,W//4),np.float32);h,w=s.shape;yy,xx=np.mgrid[0:h,0:w].astype(np.float32);cx=.705*w
    for dx,wd,k in ((0,.10,1.),(-.06,.03,.6),(.055,.035,.55),(.015,.018,.7)):
        c=cx+dx*w+(yy-h*.0)*(.10*dx*8);s+=k*np.exp(-((xx-c)/(wd*w*(.45+.55*yy/h)))**2)*np.clip(1.05-yy/h*.95,0,1)**1.2
    s=cv2.GaussianBlur(s,(0,0),3);gl=np.exp(-(((xx-cx)/(.13*w))**2+((yy-.30*h)/(.30*h))**2))
    a=a+cv2.resize(s*.115+gl*.10,(W,H))[...,None]*np.array([1.,.74,.42],np.float32)
    r=np.random.RandomState(4);d=np.zeros((H,W),np.float32)
    for i in range(420):
        x,y=r.normal(.705,.10)*W,r.rand()*H;q=r.rand()**3*2.6+.7;cv2.circle(d,(int(x),int(y)),int(q),float(r.rand()**2*.8+.1),-1,cv2.LINE_AA)
    a=a+(cv2.GaussianBlur(d,(0,0),1.1)+cv2.GaussianBlur(d,(0,0),4)*1.2)[...,None]*np.array([1.,.80,.50],np.float32)*.8
    sv(grade(a,sat=.95,ex=1.0,con=1.10,sh=(.80,.72,.66),hi=(1.03,.99,.93),mid=(1,1,1),vig=.40,vc=(.70,.46),bloom=.30),'b/tent.webp')
def law():
    a=load(T+'nf_law2.png' if '2' in sys.argv[-1] else T+'nf_law.png');a=cv2.GaussianBlur(a,(0,0),3.2);a=grade(a,sat=.55,ex=.62,con=1.35,vig=.5,vc=(.62,.42),grain=0)
    a=over(a,'/home/claude/cg/st_moses.png',.505,-.17,1.80,ex=.60,warm=(1.02,.97,.90));sv(grade(a,sat=.92,ex=1.05,con=1.08,sh=(.92,.88,.84),hi=(1.02,1,.96),mid=(1,1,1),vig=.30,vc=(.72,.4)),'b/law.webp')
def nave():
    a=load(T+'nf_nave.png');b=cv2.GaussianBlur(a,(0,0),4.5);a=b;sv(grade(a,sat=.60,ex=.62,con=1.42,vig=.60,vc=(.5,.46),bloom=.6,hi=(1.08,.98,.82)),'b/nave.webp',76)
if __name__=='__main__':
    for n in sys.argv[1].split(','): globals()[n]()
