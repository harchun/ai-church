# 黏土預覽：shot(V,F,views,...) -> image
import numpy as np,ctypes as ct,cv2,os
R=ct.CDLL('/home/claude/zoo/ras.so');fp=ct.POINTER(ct.c_float);ip=ct.POINTER(ct.c_int)
def P(a):return a.ctypes.data_as(fp)
def vn(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=np.zeros_like(V)
    for k in range(3):
        for c in range(3):N[:,c]+=np.bincount(F[:,k],n[:,c],len(V))
    return (N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-20)).astype(np.float32)
def view(V,F,N=None,C=None,UV=None,tex=None,az=0,el=0,at=(0,0,0),d=4,fov=30,W=600,H=500,ss=2,key=(-.45,.75,.55),bg=(.80,.83,.86),clay=True,ortho=False,flat=False):
    V=np.ascontiguousarray(V,np.float32);F=np.ascontiguousarray(F,np.int32);N=vn(V,F) if N is None else np.ascontiguousarray(N,np.float32)
    a,e=np.radians(az),np.radians(el);w=np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]) # 從哪裡看
    eye=np.array(at)+w*d;z=-w;x=np.cross(z,[0,1,0]);x/=np.linalg.norm(x);y=np.cross(x,z)
    M=np.stack([np.r_[x,-x@eye],np.r_[y,-y@eye],np.r_[z,-z@eye]]).astype(np.float32).ravel()
    w2,h2=W*ss,H*ss;fo=(h2/2/d/np.tan(np.radians(fov/2))) if ortho else h2/2/np.tan(np.radians(fov/2))
    Z=np.empty(w2*h2,np.float32);O=np.zeros((h2*w2,9),np.float32)
    R.ras(P(V),P(N),P(np.ascontiguousarray(C,np.float32)) if C is not None else None,P(np.ascontiguousarray(UV,np.float32)) if UV is not None else None,F.ctypes.data_as(ip),len(F),P(M),ct.c_float(fo),ct.c_float(w2/2),ct.c_float(h2/2),int(ortho),w2,h2,P(Z),P(O))
    O=O.reshape(h2,w2,9);hit=(Z<1e29).reshape(h2,w2);n=O[...,:3];n=n/(np.linalg.norm(n,axis=2,keepdims=True)+1e-9)
    if flat:
        t=O[...,8].astype(int).clip(0,len(F)-1);fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-20;n=fn[t]
    base=O[...,3:6]
    if tex is not None:
        th,tw=tex.shape[:2];base=cv2.remap(tex.astype(np.float32),(O[...,6]%1*tw).astype(np.float32),((O[...,7])%1*th).astype(np.float32),cv2.INTER_LINEAR)
    # 主光隨鏡頭轉
    kx=x*key[0]+y*key[1]+(-z)*key[2];kx/=np.linalg.norm(kx);k=np.clip(n@kx,0,1);sky=.5+.5*n[...,1];rim=np.clip(1-np.abs(n@(-z)),0,1)**3
    hv=kx-z;hv/=np.linalg.norm(hv);sp=np.clip(n@hv,0,1)**40
    c=base*(k[...,None]*np.array([1.0,.95,.86])*1.05+sky[...,None]*np.array([.36,.42,.50])*.75+.06)+sp[...,None]*.08*(1 if clay else 0)+rim[...,None]*.05
    c=np.where(hit[...,None],c,np.array(bg));c=np.clip(c,0,1)**(1/2.0);im=(c*255).astype(np.uint8)
    return cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA)
def sheet(ims,cols,path,labels=None):
    h,w=ims[0].shape[:2];rows=(len(ims)+cols-1)//cols;S=np.full((rows*h,cols*w,3),220,np.uint8)
    for i,m in enumerate(ims):
        m=m.copy()
        if labels:cv2.putText(m,str(labels[i]),(8,22),cv2.FONT_HERSHEY_SIMPLEX,.6,(30,30,30),1,cv2.LINE_AA)
        S[i//cols*h:(i//cols+1)*h,i%cols*w:(i%cols+1)*w]=m
    cv2.imwrite(path,S[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,90])
