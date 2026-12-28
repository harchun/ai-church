import numpy as np,clay,core,time
def pv(a,out,h=.012,views=((90,4),(40,12),(0,4),(180,8),(270,25),(90,80)),W=620,H=470,at=None,d=None,cols=3,fov=22,lo=None,hi=None,smooth=True,C=None):
    t=time.time();V,F=a.mesh(h,lo,hi);N=a.grad(V,h*.5) if smooth else clay.vn(V,F);c=(V.min(0)+V.max(0))/2 if at is None else np.array(at);s=np.linalg.norm(V.max(0)-V.min(0)) if d is None else d
    A=a.ao(V,N,.25 if h>.006 else .1);col=np.repeat((.30+.45*A)[:,None],3,1) if C is None else C(V,N)*(.4+.6*A[:,None])
    ims=[clay.view(V,F,N,col,az=az,el=el,at=c,d=(s*.5/np.tan(np.radians(fov/2))*.92) if d is None else d,fov=fov,W=W,H=H) for az,el in views]
    clay.sheet(ims,cols,out,[f'{a.name} {v}' for v in views]);print(a.name,len(V),len(F),V.min(0).round(3),V.max(0).round(3),round(time.time()-t,1),'s');return V,F,N
