import sys;sys.path[:0]=['/home/claude/cg']
from grade import *
def crop(a,cx,cy,w,asp=16/9):
    H,W=a.shape[:2];ww=int(w*W);hh=int(ww/asp);x=int(np.clip(cx*W-ww/2,0,W-ww));y=int(np.clip(cy*H-hh/2,0,H-hh));return a[y:y+hh,x:x+ww]
def fit(a,w=720): return cv2.resize(a,(w,int(a.shape[0]*w/a.shape[1])),interpolation=cv2.INTER_AREA)
def arts():
    a=load('/home/claude/glass/g6.png');sv(np.clip(grade(fit(crop(a,.5,.215,.92)),sat=.95,ex=.95,con=1.12,vig=.35,vc=(.5,.45),grain=0),0,1),'a/0.webp',80)
    a=load(T+'pl_garden.png');sv(grade(fit(crop(a,.52,.56,.92)),sat=.74,ex=.74,con=1.32,vig=.5,vc=(.5,.5)),'a/1.webp',80)
    a=load(T+'nf_wall.png');sv(grade(fit(crop(a,.30,.74,.44)),sat=.85,ex=1.0,con=1.2,sh=(.62,.56,.54),hi=(1.1,.95,.74),vig=.5,vc=(.5,.6),bloom=.9),'a/2.webp',80)
    a=load(T+'pl_verse.png');sv(grade(fit(crop(a,.5,.46,.9)),sat=.74,ex=.74,con=1.34,vig=.5,vc=(.5,.45),bloom=.5),'a/3.webp',80)
def people():
    H,W=700,1244;a=np.zeros((H,W,3),np.float32);t=load('/home/claude/pub/s/u/dark.webp');t=np.tile(t,(1,2,1))[:H,:W];Y,X=np.mgrid[0:H,0:W].astype(np.float32);a=t*(.9)+np.exp(-(((X-W*.5)/(W*.42))**2+((Y-H*.42)/(H*.55))**2))[...,None]*np.array([.16,.085,.035],np.float32)
    for n,x,h,y,e in (('paul',.02,1.42,-.20,.50),('elijah',.60,1.42,-.10,.50),('david',.40,1.66,-.22,.80),('peter',.20,1.62,-.24,.80)): a=over(a,f'/home/claude/cg/st_{n}.png',x,y,h,ex=e)
    a=a*(1-.75*np.clip((Y/H-.72)/.28,0,1))[...,None];sv(grade(a,sat=1.,ex=1.,con=1.05,sh=(.95,.92,.9),hi=(1.02,1,.96),mid=(1,1,1),vig=.3,vc=(.5,.45)),'h/n_people.webp',84)
def bpeople():
    H,W=860,2400;t=load('/home/claude/pub/s/u/dark.webp');t=np.tile(t,(1,3,1))[:H,:W];Y,X=np.mgrid[0:H,0:W].astype(np.float32)
    n=load(T+'nf_nave.png');n=cv2.GaussianBlur(cv2.resize(n,(1529,860)),(0,0),16);bg=np.zeros((H,W,3),np.float32);x0=871;bg[:,x0:x0+1529]=n;m=np.clip((X-900)/700,0,1);m=(m*m*(3-2*m))[...,None]
    a=t*.55*(1-m)+bg*.30*m+np.exp(-(((X-W*.70)/(W*.25))**2+((Y-H*.40)/(H*.60))**2))[...,None]*np.array([.15,.080,.032],np.float32)
    for n_,x,h,y,e in (('paul',.425,1.42,-.17,.44),('elijah',.700,1.42,-.085,.44),('david',.592,1.70,-.21,.74),('peter',.496,1.66,-.235,.76)): a=over(a,f'/home/claude/cg/st_{n_}.png',x,y,h,ex=e)
    a=a*(1-.55*np.clip((Y/H-.74)/.26,0,1))[...,None];sv(grade(a,sat=.95,ex=1.02,con=1.10,sh=(.92,.88,.84),hi=(1.02,1,.95),mid=(1,1,1),vig=.42,vc=(.70,.42)),'b/people.webp',84)
if __name__=='__main__':
    for n in sys.argv[1].split(','): globals()[n]()
