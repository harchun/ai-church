import numpy as np,cv2
from scipy.ndimage import distance_transform_edt as edt
SS=2;PM=2.0*SS  # px / mm
class Rel:
    def __init__(s,w,h): s.W,s.H=int(round(w*PM)),int(round(h*PM));s.h=np.zeros((s.H,s.W),np.float32)
    def _roi(s,P,pad=6):
        lo=np.floor(P.min(0)).astype(int)-pad;hi=np.ceil(P.max(0)).astype(int)+pad;lo=np.maximum(lo,0);hi=np.minimum(hi,[s.W,s.H]);return lo,hi
    def emb(s,polys,H,r,base=0,mode='max',holes=()):
        """一塊鼓起來的形狀：高度依離邊緣的距離圓起來 (mm)"""
        polys=[np.asarray(p,float)*PM for p in polys];A=np.concatenate(polys);lo,hi=s._roi(A)
        if (hi<=lo).any(): return
        m=np.zeros((hi[1]-lo[1],hi[0]-lo[0]),np.uint8)
        for p in polys: cv2.fillPoly(m,[np.round((p-lo)*16).astype(np.int32)],1,shift=4)
        for p in holes: cv2.fillPoly(m,[np.round((np.asarray(p)*PM-lo)*16).astype(np.int32)],0,shift=4)
        d=edt(m)/PM;t=np.clip(d/r,0,1);z=np.where(m>0,base+H*np.sqrt(1-(1-t)**2),0).astype(np.float32);R=s.h[lo[1]:hi[1],lo[0]:hi[0]]
        if mode=='max': np.maximum(R,z,out=R)
        else: R[m>0]=z[m>0] if mode=='set' else (R+z)[m>0]
    def cut(s,P,w,d):
        P=np.asarray(P,float)*PM;lo,hi=s._roi(P,int(w*PM*2)+4)
        if (hi<=lo).any(): return
        m=np.ones((hi[1]-lo[1],hi[0]-lo[0]),np.uint8);cv2.polylines(m,[np.round((P-lo)*16).astype(np.int32)],False,0,1,shift=4)
        e=edt(m)/PM;s.h[lo[1]:hi[1],lo[0]:hi[0]]-=d*np.exp(-(e/(w*.5))**2)
def leaf(x,y,a,L,w,bend=0,n=26,p=.8,q=1.0):
    t=np.linspace(0,1,n);an=a+bend*t;cx=x+np.r_[0,np.cumsum(np.cos(an[:-1]))]*L/(n-1);cy=y+np.r_[0,np.cumsum(np.sin(an[:-1]))]*L/(n-1)
    k=w*np.sin(np.pi*t**p)**q;nx,ny=-np.sin(an),np.cos(an);return np.r_[np.c_[cx+nx*k,cy+ny*k],np.c_[cx-nx*k,cy-ny*k][::-1]],np.c_[cx,cy]
circ=lambda x,y,r,n=40:np.c_[x+r*np.cos(np.linspace(0,2*np.pi,n)),y+r*np.sin(np.linspace(0,2*np.pi,n))]
def palm(R,x,y,s,rng):
    for i in range(5):  # 根部
        a=np.pi/2+(i-2)*.38;P,_=leaf(x+(i-2)*4*s,y-6*s,a,17*s,3.6*s);R.emb([P],1.6,3)
    H=150*s;w=lambda t:(11-4*t)*s
    for i in range(19):  # 樹幹的鱗片
        t=i/19;yy=y-8*s-H*t;ww=w(t)
        for k in (-1,0,1):
            o=k*ww*.62;P=np.array([[x+o-ww*.45,yy-1*s],[x+o-ww*.5,yy-7.5*s],[x+o,yy-12*s],[x+o+ww*.5,yy-7.5*s],[x+o+ww*.45,yy-1*s],[x+o,yy+2*s]]);R.emb([P],1.3,2.2,base=1.4+(1-abs(k))*1.2,mode='set')
    tx,ty=x,y-8*s-H
    for sd in (-1,1):  # 棗串
        for r in range(6):
            for c in range(3): R.emb([circ(tx+sd*(13+c*4.6-r*.4)*s,ty+(12+r*5.6+c*1.5)*s,2.7*s,16)],1.9,2.4*s,base=.5)
        P,_=leaf(tx+sd*2*s,ty,np.pi/2-sd*1.25,24*s,1.2*s,bend=sd*.9);R.emb([P],1.6,1.2)
    for i in np.argsort([-abs(j-5) for j in range(11)]):  # 羽狀葉
        a0=-np.pi/2+(i-5)*.335;bend=(i-5)*.20;L=(78-abs(i-5)*2.5)*s;_,C=leaf(tx,ty-2*s,a0,L,1,bend,n=30)
        for sd in (-1,1):
            for j in range(4,29):
                d=C[min(j+1,29)]-C[j-1];an=np.arctan2(d[1],d[0]);l=(17*np.sin(np.pi*(j/30)**.75)**.7+3)*s;P,_=leaf(*C[j],an+sd*.72,l,1.75*s,bend=-sd*.25,n=10);R.emb([P],1.1,1.5*s,base=.55+.12*(5-abs(i-5)))
        Q,_=leaf(tx,ty-2*s,a0,L,1.7*s,bend,n=30,p=.55);R.emb([Q],1.0,1.5*s,base=1.5+.12*(5-abs(i-5)))
    R.emb([circ(tx,ty-1*s,6*s)],2.2,6*s,base=1.6)
def rose(R,x,y,r,b=0):
    for n,q,h,o in ((12,1,1.2,0),(12,.74,1.3,.5),(8,.46,1.4,0)):
        for i in range(n):
            a=(i+o)*2*np.pi/n;P,C=leaf(x+np.cos(a)*r*.10,y+np.sin(a)*r*.10,a,r*q*.92,r*q*(.235 if n>8 else .30),p=1.25,q=.75);R.emb([P],h,r*.16,base=b+(1-q)*2.4,mode='set');R.cut(C[4:22],.8,.45)
    R.emb([circ(x,y,r*.17)],1.6,r*.16,base=b+1.9)
    for i in range(9):a=i*.698;R.emb([circ(x+np.cos(a)*r*.10,y+np.sin(a)*r*.10,r*.035,12)],.6,r*.03,base=b+3.2)
def pome(R,x,y,s):
    R.emb([circ(x,y,7.5*s)],3,7*s)
    for k in (-1,0,1): P,_=leaf(x+k*1.5*s,y+6*s,np.pi/2-k*.45,6.5*s,1.5*s);R.emb([P],1.8,1.4)
    P,_=leaf(x,y-7*s,-np.pi/2,8*s,1*s);R.emb([P],1.4,1)
def lily(R,x,y,s,up=-1):
    for k in (-2,2,-1,1,0):
        P,C=leaf(x,y,up*np.pi/2+k*.36,(26-abs(k)*3)*s,4.2*s,bend=k*.30,p=.85);R.emb([P],1.5,3*s,base=.7*(2-abs(k)),mode='set');R.cut(C[3:20],.7,.35)
    R.emb([circ(x,y,3.2*s)],2.4,3*s,base=1)
def guil(R,p,q,w):
    """兩股編紋"""
    p,q=np.array(p,float),np.array(q,float);d=q-p;L=np.hypot(*d);d/=L;n=np.array([-d[1],d[0]]);N=max(2,int(round(L/(w*1.25))));st=L/N;t=np.linspace(0,L,N*24+1);A=w*.29
    off=lambda s_:s_*A*np.cos(np.pi*t/st)
    def band(s_,a,b,base):
        m=(t>=a-1e-6)&(t<=b+1e-6);c=p+np.outer(t[m],d)+np.outer(off(s_)[m],n);g=np.gradient(c,axis=0);g/=np.linalg.norm(g,axis=1,keepdims=True);nn=np.c_[-g[:,1],g[:,0]];ww=w*.115;R.emb([np.r_[c+nn*ww,(c-nn*ww)[::-1]]],1.5,ww,base=base,mode='set' if base>.5 else 'max')
    for s_ in (-1,1): band(s_,0,L,.4)
    for i in range(N): band(1 if i%2 else -1,(i+.12)*st,(i+.88)*st,1.1)
    for i in range(N+1): c=p+d*(i*st);R.emb([circ(*c,w*.10,20)],1.4,w*.09,base=.4)
def frame(R,W,H,m,w):
    for i,(o,r) in enumerate(((m,2.2),(m+w+4.4,2.2))):
        P=np.array([[o,o],[W-o,o],[W-o,H-o],[o,H-o]]);Q=np.array([[o+r*2,o+r*2],[W-o-r*2,o+r*2],[W-o-r*2,H-o-r*2],[o+r*2,H-o-r*2]]);R.emb([P],1.9,r,holes=[Q])
    c=m+4.4+w/2
    guil(R,(c+w,c),(W-c-w,c),w);guil(R,(c+w,H-c),(W-c-w,H-c),w);guil(R,(c,c+w),(c,H-c-w),w);guil(R,(W-c,c+w),(W-c,H-c-w),w)
    for x in (c,W-c):
        for y in (c,H-c): rose(R,x,y,w*.62)
def fin(R):
    h=cv2.resize(R.h,(R.W//SS,R.H//SS),interpolation=cv2.INTER_AREA);rng=np.random.default_rng(2)
    n=cv2.GaussianBlur(rng.standard_normal(h.shape).astype(np.float32),(0,0),7);n2=cv2.GaussianBlur(rng.standard_normal(h.shape).astype(np.float32),(0,0),2.2);h=h+n/n.std()*.05+n2/n2.std()*.018;return cv2.GaussianBlur(h,(0,0),.7)
if __name__=='__main__':
    rng=np.random.default_rng(1)
    A=Rel(1020,420);frame(A,1020,420,3,20);palm(A,510,355,1.32,rng)
    for s in (-1,1):
        palm(A,510+s*330,355,1.12,rng);rose(A,510+s*168,196,44)
        for k in (-1,1): lily(A,510+s*168+k*40,286,1.15);P,_=leaf(510+s*168+k*40,290,np.pi/2,62,1.5,p=.5);A.emb([P],1.3,1.4)
        P,_=leaf(510+s*168,238,np.pi/2,114,2,p=.4);A.emb([P],1.4,1.7);lily(A,510+s*168,138,1.0)
        for k in (-1,1):
            for j in range(3): P,C=leaf(510+s*168,350-j*22,-np.pi/2+k*.95,36,5.5,bend=-k*.5);A.emb([P],1.7,4);A.cut(C[3:22],.8,.4)
    for i in range(27):
        x=60+i*900/26
        if abs(x-510)>105: pome(A,x,55,.62)
    for i in range(121): A.emb([circ(48+i*7.7,366,2.6,14)],1.7,2.5)
    B=Rel(560,420);frame(B,560,420,3,20);palm(B,280,355,1.32,rng)
    for s in (-1,1):
        rose(B,280+s*160,196,38);P,_=leaf(280+s*160,232,np.pi/2,120,2,p=.4);B.emb([P],1.4,1.7);lily(B,280+s*160,146,.95)
        for k in (-1,1):
            for j in range(3): P,C=leaf(280+s*160,350-j*22,-np.pi/2+k*.95,34,5.2,bend=-k*.5);B.emb([P],1.7,4);B.cut(C[3:22],.8,.4)
    for i in range(14):
        x=60+i*440/13
        if abs(x-280)>105: pome(B,x,55,.62)
    for i in range(61): B.emb([circ(48+i*7.73,366,2.6,14)],1.7,2.5)
    C=Rel(1142.5,685.5);frame(C,1142.5,685.5,4,26)
    a,b,c=fin(A),fin(B),fin(C);print(a.shape,b.shape,c.shape,a.max())
    np.savez('rel.npz',a=a,b=b,c=c)
    def nm(h):
        gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8*2;gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8*2;n=np.stack([-gx,gy,np.ones_like(h)],-1);return n/np.linalg.norm(n,axis=-1,keepdims=True)
    n=nm(a);L=np.array([-.5,.6,.62]);L/=np.linalg.norm(L);sh=np.clip(n@L,0,1);cv2.imwrite('ra.png',(sh**.8*255).astype(np.uint8));n=nm(c);cv2.imwrite('rc.png',(np.clip(n@L,0,1)**.8*255).astype(np.uint8)[:500,:900])
