import numpy as np,cv2,sys
sys.path.insert(0,'/home/claude/relief')
from rel import zbuf,aomap,ry,rx
def shade(V,F,yaw=0.,pitch=0.,H=900,box=None,W=None,ao=1,L=(-.55,.62,.56)):
    V=np.asarray(V,float)@ry(yaw).T@rx(pitch).T
    if box is None: box=(V[:,0].min()-.05,V[:,0].max()+.05,V[:,1].min()-.05,V[:,1].max()+.05)
    x0,x1,y0,y1=box;s=H/(y1-y0);W=W or int((x1-x0)*s);cx=(x0+x1)/2
    P=np.c_[(V[:,0]-cx)*s+W/2,(y1-V[:,1])*s,V[:,2]*s];z=zbuf(P[F],W,H);m=z>-1e8;zz=np.where(m,z,z[m].min()-4)
    gx=cv2.Sobel(zz,cv2.CV_32F,1,0,ksize=3)/8;gy=cv2.Sobel(zz,cv2.CV_32F,0,1,ksize=3)/8;n=np.dstack([-gx,gy,np.ones_like(gx)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
    l=np.array(L)/np.linalg.norm(L);d=np.clip(n@l,0,1);sky=.5+.5*n[...,1];a=aomap(zz,H*.05) if ao else 1.;c=(.80*d+.30*sky)*(.25+.75*a);c=np.clip(c,0,1)**(1/2.2);c=np.where(m,c,.28);return (c*255).astype(np.uint8)
def sheetv(V,F,out,yaws=(0,.7,-.7),H=900,box=None,**k):
    im=[shade(V,F,y,H=H,box=box,**k) for y in yaws];cv2.imwrite(out,np.hstack(im),[cv2.IMWRITE_JPEG_QUALITY,88])
