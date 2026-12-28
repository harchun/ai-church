import sys,importlib;from props import *
mod,names=sys.argv[1],sys.argv[2:];M=importlib.import_module(mod)
for n in names:
    P=getattr(M,n)();np.save(f'{n}.npy',P.h);c,_,_=shade(P.h,P.k);cv2.imwrite(f'{n}.jpg',c[...,::-1]);print(n,P.h.min(),P.h.max())
