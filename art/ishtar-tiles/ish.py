# 伊施他爾門的釉磚：青金石藍磚、獅子浮雕、玫瑰花帶（獅子取自島上的模型壓成淺浮雕）
import json,base64,numpy as np,cv2
from PIL import Image
rng=np.random.default_rng(5);PPM=200
d=json.load(open('/home/claude/church/a/animals.json'))['lion'];U=lambda s,t:np.frombuffer(base64.b64decode(s),t)
P=U(d['p'],np.uint16).reshape(-1,3)/65535*np.array(d['e'])+np.array(d['lo']);C=U(d['c'],np.uint8).reshape(-1,3)/255.;I=U(d['i'],np.uint16);I=I[:len(I)//3*3].reshape(-1,3).astype(int)
print('lion size',P.min(0),P.max(0),len(I))
def noise(h,w,s,o=4):
    r=np.zeros((h,w),np.float32);a=1;t=0
    for k in range(o):
        n=rng.random((max(2,int(h/s)+3),max(2,int(w/s)+3)),np.float32);r+=a*cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC);t+=a;a*=.5;s=max(2,s/2.1)
    return r/t
def bricks(W,H,wrap=False):
    w,h=int(W*PPM),int(H*PPM);bh=PPM*.1;bw=PPM*.32
    if wrap: rows=round(h/bh);cols=round(w/bw);bh=h/rows;bw=w/cols
    y,x=np.mgrid[0:h,0:w].astype(np.float32);r=np.floor(y/bh);cx=x/bw+.5*(r%2);c=np.floor(cx)
    if wrap: c=c%cols
    R=lambda a,b,k:(np.sin((r*a+c*b+k)*12.9898)*43758.5453)%1
    fy=np.minimum(y%bh,bh-y%bh);fx=np.minimum(cx%1,1-cx%1)*bw;e=np.minimum(fy,fx);j=1-np.clip((e-.35)/1.15,0,1)
    r1,r2,r3=R(1.7,3.1,1),R(2.3,1.3,7),R(5.1,.7,3);base=np.stack([.030+.030*r1,.085+.075*r1,.30+.20*r1],2)
    t=(r2>.90)[...,None];base=np.where(t,np.stack([.035+.02*r1,.20+.08*r1,.34+.1*r1],2),base);dk=(r2<.10)[...,None];base=np.where(dk,base*.55,base)
    n=noise(h,w,90)[...,None] if not wrap else .5;n2=noise(h,w,7,3)[...,None];col=base*(.62+.76*n)*(.84+.32*n2)
    ch=(r3>.93)[...,None]*np.clip((noise(h,w,9,3)[...,None]-.50)*9,0,1);col=col*(1-ch)+np.array([.36,.27,.18])*ch
    hg=(1-j)*(1.0+.9*(r1-.5))+(.5*(x%bw/bw-.5)*(r2-.5)+.7*(y%bh/bh-.5)*(r3-.5))+.18*n2[...,0]-ch[...,0]*.5
    return col.astype(np.float32),hg.astype(np.float32),j.astype(np.float32)
def lion(L,flip):
    """長 L 公尺，回傳顏色、高度、遮罩"""
    z,y,x=P[:,2],P[:,1],P[:,0];s=L*PPM/(z.max()-z.min());w=int(L*PPM)+8;h=int((y.max()-y.min())*s)+8;u=(z-z.min())*s+4;v=h-4-(y-y.min())*s;D=np.full((h,w),-9.,np.float32);K=np.zeros((h,w,3),np.float32)
    for t in I:
        a,b,c=t
        if (x[a]+x[b]+x[c])<0: continue
        x0,x1=int(min(u[t])),int(max(u[t]))+1;y0,y1=int(min(v[t])),int(max(v[t]))+1;yy,xx=np.mgrid[y0:y1+1,x0:x1+1];de=(v[b]-v[c])*(u[a]-u[c])+(u[c]-u[b])*(v[a]-v[c])
        if abs(de)<1e-6: continue
        A=((v[b]-v[c])*(xx-u[c])+(u[c]-u[b])*(yy-v[c]))/de;B=((v[c]-v[a])*(xx-u[c])+(u[a]-u[c])*(yy-v[c]))/de;G=1-A-B;m=(A>=-.01)&(B>=-.01)&(G>=-.01)&(yy>=0)&(yy<h)&(xx>=0)&(xx<w)
        if not m.any(): continue
        q=A*x[a]+B*x[b]+G*x[c];Y,X=yy[m],xx[m];o=q[m]>D[Y,X];Y,X=Y[o],X[o];D[Y,X]=q[m][o];K[Y,X]=(A[m][o][:,None]*C[a]+B[m][o][:,None]*C[b]+G[m][o][:,None]*C[c])
    M=(D>-5).astype(np.uint8);M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8));D=np.where(D>-5,D,0);D=cv2.GaussianBlur(D,(0,0),.7)
    if flip: D,K,M=D[:,::-1],K[:,::-1],M[:,::-1]
    return D/max(D.max(),1e-3),K,M.astype(np.float32)
def ros(n,r,R0=16):
    """玫瑰花飾：白瓣黃心"""
    y,x=np.mgrid[0:n,0:n].astype(np.float32);x=(x-n/2+.5)/PPM/r;y=(y-n/2+.5)/PPM/r;d=np.hypot(x,y);a=np.arctan2(y,x);p=np.abs(((a/(2*np.pi)*R0)%1)-.5)*2
    pet=(d<1-.13*p**3)&(d>.34);cen=d<.27;hp=np.clip((1-p**2)*np.clip((d-.3)/.2,0,1)*np.clip((1.02-d)/.2,0,1),0,1);hc=np.sqrt(np.clip(1-(d/.27)**2,0,1));return pet.astype(np.float32),cen.astype(np.float32),hp*pet+hc*cen
def put(col,hg,cx,cy,r):
    n=int(r*PPM*2)+4;p,c,h=ros(n,r);y0,x0=int(cy*PPM-n/2),int(cx*PPM-n/2);S=np.s_[max(0,y0):y0+n,max(0,x0):x0+n];H,W=col[S].shape[:2];a=max(0,-y0);b=max(0,-x0);p,c,h=[q[a:a+H,b:b+W] for q in (p,c,h)];col[S]=col[S]*(1-p[...,None]-c[...,None])+np.array([.80,.74,.60])*p[...,None]*(.6+.45*h[...,None])+np.array([.80,.42,.07])*c[...,None];hg[S]=np.where(p+c>0,1.2+h*3,hg[S])
def band(col,hg,y0,y1,c,j):
    a,b=int(y0*PPM),int(y1*PPM);k=np.array(c)*(.8+.4*noise(b-a,col.shape[1],14,3)[...,None]);col[a:b]=k*(1-.55*j[a:b,:,None])
def fin(n,col,hg,j,wrap=False,q=86,st=1.1):
    col=col*(1-.62*j[...,None]);m='wrap' if wrap else 'edge';g=np.pad(hg,1,mode=m);dx=(g[1:-1,2:]-g[1:-1,:-2])*st;dy=(g[2:,1:-1]-g[:-2,1:-1])*st;N=np.stack([-dx,dy,np.ones_like(dx)*2.2],2);N/=np.linalg.norm(N,axis=2,keepdims=True)
    s=np.where(col<.0031308,col*12.92,1.055*np.clip(col,1e-6,None)**(1/2.4)-.055);Image.fromarray((np.clip(s,0,1)*255).astype(np.uint8)).save(f'/home/claude/church/a/{n}.webp',quality=q,method=6);Image.fromarray((np.clip(N*.5+.5,0,1)*255).astype(np.uint8)).save(f'/home/claude/church/a/{n}_n.webp',quality=82,method=6);return s
def tower(W=5.2,H=12.8):
    col,hg,j=bricks(W,H);Lh=2.15
    for r in range(4):
        yb=H-1.95-r*Lh                                   # 獅腳所在的高度（由上往下算）
        for k in range(2):
            D,K,M=lion(2.02,flip=(r%2==0));h,w=M.shape;x0=int((.40+k*2.36)*PPM);y0=int(yb*PPM)-h;S=np.s_[y0:y0+h,x0:x0+w];L=K@np.array([.3,.59,.11]);mane=np.clip((.42-L)*7,0,1)[...,None];sh=(.60+.55*D)[...,None];body=np.array([.80,.72,.54])*(1-mane)+np.array([.74,.37,.06])*mane
            if r%2: body=np.array([.78,.44,.10])*(1-mane)+np.array([.80,.72,.54])*mane
            m=M[...,None];col[S]=col[S]*(1-m)+body*sh*m;hg[S]=np.where(M>0,1.6+D*11,hg[S])
            ed=cv2.morphologyEx(M,cv2.MORPH_GRADIENT,np.ones((3,3)));col[S]*=1-.35*ed[...,None]
    for y in (.62,H-.92):
        for a,b,c in ((y-.38,y-.32,(.80,.46,.08)),(y-.32,y-.28,(.02,.02,.03)),(y+.28,y+.32,(.02,.02,.03)),(y+.32,y+.38,(.80,.46,.08))): band(col,hg,a,b,c,j)
        for i in range(10): put(col,hg,.26+i*.52,y,.205)
    for a,b,c in ((H-.36,H-.30,(.75,.70,.58)),(1.22,1.28,(.10,.34,.40)),(H-1.60,H-1.54,(.10,.34,.40))): band(col,hg,a,b,c,j)
    return fin('ish',col,hg,j)
def tile():
    col,hg,j=bricks(2.56,2.56,True);return fin('glz',col,hg,j,True)
def strip(W=1.04,H=1.04):
    col,hg,j=bricks(W,H,True)
    for a,b,c in ((0,.09,(.80,.46,.08)),(.09,.13,(.02,.02,.03)),(.91,.95,(.02,.02,.03)),(.95,1.04,(.80,.46,.08))): band(col,hg,a,b,c,j)
    for x in (.26,.78): put(col,hg,x,.52,.235)
    for x in (0,.52,1.04): put(col,hg,x,.27,.07);put(col,hg,x,.77,.07)
    return fin('rosb',col,hg,j,False)
a=tower();b=tile();c=strip()
h=900;im=np.concatenate([cv2.resize(a.astype(np.float32),(int(a.shape[1]*h/a.shape[0]),h),interpolation=cv2.INTER_AREA),a[1100:2000,:].astype(np.float32),cv2.resize(b.astype(np.float32),(h,h)),cv2.resize(c.astype(np.float32),(h,h))],1);Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).save('ish.jpg',quality=88)
