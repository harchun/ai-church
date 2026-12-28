import numpy as np,json,base64,cv2
from PIL import Image
d=np.load('final.npz');P={};b=lambda a:base64.b64encode(a.tobytes()).decode()
def put(n,V,F,U,K,a):
    # blender (x,y,z 上) -> three (x,z,-y)
    V=np.c_[V[:,0],V[:,2],-V[:,1]];lo=V.min(0);e=V.max(0)-lo
    # 丟掉退化三角形
    F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
    P[n]=dict(lo=lo.round(6).tolist(),e=e.round(6).tolist(),p=b(np.round((V-lo)/e*65535).astype('<u2')),u=b(np.round(np.clip(U/4,0,1)*65535).astype('<u2')),k=b(K.astype(np.uint8)),a=b(np.round(np.clip(a,0,1)*255).astype(np.uint8)),w=2 if len(V)<65536 else 4,i=b(F.astype('<u2' if len(V)<65536 else '<u4')))
    print(n,len(F),len(V))
put('cher',d['V'],d['F'],np.maximum(d['U'],0),d['K'],d['a'])
V,F=d['cV'],d['cF'];N=len(V);cut=60000
own=F.max(1);s=np.where(own<cut)[0]
def part(n,sel):
    f=F[sel];u,inv=np.unique(f,return_inverse=True);put(n,V[u],inv.reshape(-1,3),d['cU'][u],d['cK'][u],d['ca'][u])
part('c0',own<cut);part('c1',own>=cut)
json.dump({'m':P},open('../../church/a/ark.json','w'),separators=(',',':'))
r=np.load('rel.npz');T=np.zeros((1684,2048),np.float32)
def nm(h,pm):
    h=h-.72*cv2.GaussianBlur(h,(0,0),7*pm/2);gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8*pm;gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8*pm;n=np.stack([-gx,-gy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
    cav=np.clip(1+.62*np.minimum(h-cv2.GaussianBlur(h,(0,0),3.2*pm/2),0),0,1);return n[...,0],n[...,1],cav
X=np.zeros((1684,2048),np.float32);Y=X.copy();Cv=np.ones_like(X)
for h,x,y,w,hh,pm in ((r['a'],2,2,2036,836,2),(r['b'],2,846,1116,836,2),(r['c'],1128,846,916,548,.802)):
    q=cv2.resize(h,(w,hh),interpolation=cv2.INTER_AREA);a,b_,c=nm(q,pm);X[y:y+hh,x:x+w]=a;Y[y:y+hh,x:x+w]=b_;Cv[y:y+hh,x:x+w]=c
im=np.concatenate([X*.5+.5,Y*.5+.5,Cv]);Image.fromarray(np.round(im*255).astype(np.uint8)).save('../../church/a/ark_n.webp',quality=90,method=6)
