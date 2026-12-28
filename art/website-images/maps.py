import sys;sys.path[:0]=['/home/claude/cg']
from grade import *
os.makedirs(P+'m4',exist_ok=True)
def fix(a):
    # 遠處海的盡頭以外是黑的：用旁邊海面的顏色補滿，再柔和地接上
    H,W=a.shape[:2];m=(a.max(2)<.045).astype(np.uint8);m[int(H*.20):]=0;m=cv2.dilate(m,np.ones((9,9),np.uint8))
    if m.sum()<50: return a
    n=cv2.connectedComponents(m)[1];keep=np.zeros_like(m)
    for l in np.unique(n[0]):
        if l: keep|=(n==l).astype(np.uint8)
    s=cv2.resize((a*255).astype(np.uint8),(W//4,H//4));mk=cv2.resize(keep,(W//4,H//4),interpolation=cv2.INTER_NEAREST);s=cv2.inpaint(s,mk,9,cv2.INPAINT_TELEA);s=cv2.GaussianBlur(s,(0,0),3);w=cv2.GaussianBlur(keep.astype(np.float32),(0,0),2)[...,None];return a*(1-w)+cv2.resize(s,(W,H)).astype(np.float32)/255*w
for k,o in dict(morning=dict(sat=.72,ex=.80,con=1.22,hi=(1.03,.99,.92)),noon=dict(sat=.74,ex=.80,con=1.20,hi=(1.02,1.,.95)),dusk=dict(sat=.72,ex=.84,con=1.24,hi=(1.08,.97,.82)),night=dict(sat=.72,ex=1.25,con=1.12,sh=(.62,.62,.70),mid=(.96,.98,1.04),hi=(1.06,.98,.84),bloom=.6)).items():
    f=T+'nm_'+k+'.png'
    if os.path.exists(f): a=fix(load(f));sv(grade(a,vig=.34,vc=(.5,.5),grain=0,**{**dict(sh=(.66,.60,.55)),**o}),'m4/'+k+'.webp',80)
