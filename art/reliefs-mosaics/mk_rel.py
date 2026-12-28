import numpy as np,cv2,json,base64,sys,os,meshoptimizer as mo
from rel import aomap,nfield
from PIL import Image
OUT='/home/claude/church/a/'
def height(n,sx):
    h=np.load(n+'.npy').astype(np.float32);return cv2.GaussianBlur(h,(0,0),sx) if sx else h
def bake(h,k,w,H_,mat,seed,R=90):
    """h 高度(公尺) k 像素/公尺 → 法線圖與顏色（縮到 w×H_）"""
    gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8*k;gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8*k;n=np.dstack([-gx,gy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
    a=np.clip(aomap(h*k,R,18,16),0,1);cv=h-cv2.GaussianBlur(h,(0,0),3.2);cv=np.tanh(cv*k*.55);cv2_=h-cv2.GaussianBlur(h,(0,0),14);cv2_=np.tanh(cv2_*k*.10);H,W=h.shape;nz=nfield(H,W,150,seed,5);n2=nfield(H,W,16,seed+5,3)
    if mat=='bz':
        t=np.clip((a-.26)/.60,0,1);t=t*t*(3-2*t);t=np.clip(t*(1+.10*nz)+.05*n2,0,1)[...,None];dk=np.array([.075,.046,.022]);gd=np.array([.72,.44,.135]);hi=np.array([.98,.72,.32]);pt=np.array([.10,.13,.085]);c=dk*(1-t)+gd*t;g=np.clip((.55-a)*2.2,0,1)*np.clip(.5+nz*1.4,0,1);c=c*(1-.55*g[...,None])+pt*(.55*g[...,None])*.8;e=np.clip(cv*.9+cv2_*.35,0,1)[...,None]*t;c=c*(1-e*.75)+hi*e*.75;c=c*(1+.22*np.clip(cv,-1,0)[...,None])*(1+.07*n2[...,None]);dz=np.clip(cv2.GaussianBlur(h,(0,0),6)/np.percentile(h,96),0,1)**.55;c=c*(.58+.46*dz)[...,None]
    else:
        t=np.clip((a-.10)/.80,0,1)[...,None];c=np.array([.80,.74,.62])*(.30+.70*t);c=c*(1-.16*(1-t)*np.array([.4,.8,1.5]));c=c*(1+.05*nz[...,None]+.05*np.clip(cv,-1,1)[...,None])
    f=lambda x:cv2.resize(x.astype(np.float32),(w,H_),interpolation=cv2.INTER_AREA)
    n=f(n);n/=np.linalg.norm(n,axis=2,keepdims=True);c=f(np.clip(c,0,1));c=np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-6)**(1/2.4)-.055);return (n*.5+.5)*255,np.clip(c,0,1)*255
def mesh(h,k,nt,step,W,H):
    """高度場 → 簡化網格"""
    g=cv2.GaussianBlur(h,(0,0),step*.45);hh,ww=g.shape;xs=np.r_[np.arange(0,ww-1,step),ww-1];ys=np.r_[np.arange(0,hh-1,step),hh-1];z=g[np.ix_(ys,xs)];X=(xs/(ww-1)-.5)*W;Y=(1-ys/(hh-1))*H;V=np.stack([np.repeat(X[None],len(ys),0),np.repeat(Y[:,None],len(xs),1),z],-1).reshape(-1,3).astype(np.float32);n=np.arange(len(V)).reshape(len(ys),len(xs));a,b,c,d=n[:-1,:-1].ravel(),n[:-1,1:].ravel(),n[1:,1:].ravel(),n[1:,:-1].ravel();F=np.concatenate([np.c_[a,c,b],np.c_[a,d,c]]).astype(np.uint32).ravel()
    dst=np.empty_like(F);q=V.copy();q[:,2]*=1.6;m=mo.simplify(dst,F,q,target_index_count=nt*3,target_error=1.0,options=mo.SIMPLIFY_LOCK_BORDER);f=dst[:m];o=np.empty_like(f);mo.optimize_vertex_cache(o,f,len(f),len(V));u,inv=np.unique(o,return_inverse=True)
    # 依使用順序重排
    first=np.full(len(u),len(o));np.minimum.at(first,inv,np.arange(len(o)));od=np.argsort(first);rk=np.empty_like(od);rk[od]=np.arange(len(od));return V[u[od]],rk[inv].astype(np.uint16)
b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def run():
    P=[];A=[(1536,2560),(2048,1312),(1536,656)];N=[np.full((h,w,3),(128,128,255),np.float32) for w,h in A];C=[np.zeros((h,w,3),np.float32) for w,h in A]
    J=[(f's{i+1}',0,(i%2)*768,(i//2)*512,768,512,1.86,1.24,'bz',5200,5,.7) for i in range(10)]+[(f'y{i+1}',1,(i%4)*512,(i//4)*656,512,656,2.5,3.2,'bz',5200,5,.6) for i in range(8)]+[('tymp',2,0,0,1536,397,11.6,3.0,'mb',9000,5,.8),('frieze',2,0,400,1024,256,.46,1.84,'bz',2600,5,.6)]
    for (n,a,x,y,w,h,W,H,mat,nt,st,sg) in J:
        q=height(n,sg);k=q.shape[1]/W;V,F=mesh(q,k,nt,st,W,H);nm,cl=bake(q,k,w if n!='frieze' else 256,h if n!='frieze' else 1024,mat,len(P)*7+3,90 if mat=='bz' else 70)
        if n=='frieze':nm=np.rot90(nm).copy();cl=np.rot90(cl).copy()
        N[a][y:y+h,x:x+w]=nm;C[a][y:y+h,x:x+w]=cl;zm=float(V[:,2].max());aw,ah=A[a];p=np.c_[np.round((V[:,0]/W+.5)*65535),np.round(V[:,1]/H*65535),np.round(V[:,2]/zm*65535)].astype(np.uint16)
        P.append(dict(k=n,w=W,h=H,z=round(zm,5),a=a,t=[round(x/aw,6),round(1-(y+h)/ah,6),round((x+w)/aw,6),round(1-y/ah,6)],r=int(n=='frieze'),p=b64(p),i=b64(F)));print(n,len(V),len(F)//3,round(zm,3))
    for i in range(3):
        Image.fromarray(np.clip(np.round(N[i]),0,255).astype(np.uint8)).save(OUT+f'rel{i}_n.webp',quality=86,method=6);Image.fromarray(np.clip(np.round(C[i]),0,255).astype(np.uint8)).save(OUT+f'rel{i}.webp',quality=82,method=6);print(i,os.path.getsize(OUT+f'rel{i}_n.webp'),os.path.getsize(OUT+f'rel{i}.webp'))
    json.dump({'p':P},open(OUT+'rel.json','w'),separators=(',',':'))
if __name__=='__main__':run()
