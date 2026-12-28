import sys;sys.path[:0]=['/home/claude/cg']
from mk1 import *
from tx import plaster
def light():
    v=plaster();H,W=v.shape;base=np.array([226,223,219])*(1-v[...,None])+np.array([249,248,246])*v[...,None]
    a=cv2.imread('/home/claude/seq_d/024.png').astype(np.float32);g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)/255;g=cv2.resize(g,(1300,731))
    g=(g-blur(g,40))*1.0+.5;e=np.clip((.62-g)*1.5,0,1)
    L=np.zeros((H,W),np.float32);x0=W-1230;hh=min(H,731);w=W-x0;L[:hh,x0:]=e[:hh,:w]
    Y,X=np.mgrid[0:H,0:W].astype(np.float32);m=np.clip((X-W*.50)/(W*.20),0,1)*np.clip((H*.60-Y)/(H*.24),0,1)*np.clip((Y+40)/160,0,1);m=m*m*(3-2*m)
    out=base*(1-(L*m*.26)[...,None]);sv(Image.fromarray(np.clip(out,0,255).astype(np.uint8)),'u/light.webp',80)
if __name__=='__main__':
    for n in sys.argv[1].split(','): globals()[n]()
