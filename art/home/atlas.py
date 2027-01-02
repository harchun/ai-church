import numpy as np
from PIL import Image
lin=lambda s:np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)
srgb=lambda l:np.where(l<=.0031308,l*12.92,1.055*np.clip(l,0,None)**(1/2.4)-.055)
def im(f): return np.asarray(Image.open(f).convert('RGB'),np.float32)/255
def rs(a,w,h):
    if a.ndim==2: a=a[...,None]
    if a.shape[1]==w and a.shape[0]==h: return a
    o=[np.asarray(Image.fromarray(a[...,i].astype(np.float32),'F').resize((w,h),Image.LANCZOS if w<a.shape[1] else Image.BICUBIC)) for i in range(a.shape[2])];return np.stack(o,-1)
class Atlas:
    """圖集。每格是 64 的倍數；顏色存 sRGB（已乘上縫隙陰影）、法線 xy＋粗糙度，植物那張多一個透明度"""
    def __init__(s,size,cell=64): s.S=size;s.c=cell;s.L={}
    def add(s,n,col,nor=None,rough=.8,alpha=None,w=256,h=256): s.L[n]=dict(c=col,n=nor,r=rough,a=alpha,w=w,h=h)
    def pack(s):
        k=s.S//s.c;O=np.zeros((k,k),bool);s.R={}
        for n in sorted(s.L,key=lambda n:(-max(s.L[n]['w'],s.L[n]['h']),-s.L[n]['w']*s.L[n]['h'],n)):
            q=s.L[n];w,h=-(-q['w']//s.c),-(-q['h']//s.c);ok=None
            for y in range(k-h+1):
                for x in range(k-w+1):
                    if not O[y:y+h,x:x+w].any(): ok=(x,y);break
                if ok: break
            if not ok: raise Exception('圖集放不下 '+n)
            x,y=ok;O[y:y+h,x:x+w]=1;s.R[n]=(x*s.c,y*s.c,q['w'],q['h'])
        print('圖集用掉',round(O.mean()*100),'%');return s
    def rect(s,n,m=1.5): # uv：左下為原點，四邊往內縮一點，免得吃到隔壁
        x,y,w,h=s.R[n];return ((x+m)/s.S,1-(y+h-m)/s.S,(x+w-m)/s.S,1-(y+m)/s.S)
    def images(s,alpha=False):
        C=np.zeros((s.S,s.S,3),np.float32)+.25;N=np.zeros((s.S,s.S,3),np.float32);N[...,:2]=.5;N[...,2]=.8;A=np.zeros((s.S,s.S),np.float32)
        for n,(x,y,w,h) in s.R.items():
            q=s.L[n];c=rs(lin(q['c']),w,h);C[y:y+h,x:x+w]=c;r=q['r'];r=rs(r,w,h)[...,0] if isinstance(r,np.ndarray) else np.full((h,w),r)
            if q['n'] is not None: v=rs(q['n'][...,:3]*2-1,w,h);v/=np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-6);N[y:y+h,x:x+w,:2]=v[...,:2]*.5+.5
            N[y:y+h,x:x+w,2]=r
            A[y:y+h,x:x+w]=1 if q['a'] is None else rs(q['a'],w,h)[...,0]
        return srgb(np.clip(C,0,1)),N,np.clip(A,0,1)
def nfromh(H,k=1.):
    """高度 -> 法線（x 往右、y 往上）"""
    gx=(np.roll(H,-1,1)-np.roll(H,1,1))*.5*k;gy=(np.roll(H,-1,0)-np.roll(H,1,0))*.5*k;v=np.stack([-gx,gy,np.ones_like(H)],-1);v/=np.linalg.norm(v,axis=-1,keepdims=True);return v*.5+.5
def fbm(w,h,f,o=5,seed=0,px=True,py=True):
    """可以接起來的雜訊 -1..1"""
    r=np.random.default_rng(seed);A=np.zeros((h,w));a=1;s=0
    for k in range(o):
        fx=max(1,int(round(f*2**k)));fy=max(1,int(round(f*2**k*h/w)));g=r.random((fy,fx))*2-1
        x=np.arange(w)/w*fx;y=np.arange(h)/h*fy;i=np.floor(x).astype(int);j=np.floor(y).astype(int);u=x-i;v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);v=v[:,None]
        A+=a*((g[j%fy][:,i%fx]*(1-u)+g[j%fy][:,(i+1)%fx]*u)*(1-v)+(g[(j+1)%fy][:,i%fx]*(1-u)+g[(j+1)%fy][:,(i+1)%fx]*u)*v);s+=a;a*=.5
    return A/s
