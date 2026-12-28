import numpy as np,json,base64,sys,meshoptimizer as mo
from PIL import Image
from asm import BN,PA
O='/home/claude/church/a/';b64=lambda a:base64.b64encode(a.tobytes()).decode();D={}
def lod(f):
    d=np.load(f);V,N,U,T,C,W,P=[d[k] for k in 'VNUTCWP'];I=np.ascontiguousarray(T.ravel().astype(np.uint32));o=np.zeros_like(I);mo.optimize_vertex_cache(o,I,len(I),len(V));seen=-np.ones(len(V),int);order=[]
    for i in o:
        if seen[i]<0: seen[i]=len(order);order.append(i)
    q=np.array(order);I=seen[o];V,N,U,C,W,P=V[q],N[q],U[q],C[q],W[q],P[q];lo=V.min(0);e=np.ptp(V,axis=0);k=np.argsort(-W,axis=1)[:,:4];w=np.take_along_axis(W,k,1);w=w/w.sum(1,keepdims=True);wq=np.round(w*255).astype(int);wq[:,0]+=255-wq.sum(1);assert len(V)<65536
    ao=np.clip(C[:,0]*160,0,255) if C.ndim>1 else C*160;c=np.where(P==6,ao,255).astype(np.uint8);shell=(P==6)&(abs(C[:,0]-1)<1e-6);c[shell]=255
    return dict(lo=lo.round(5).tolist(),e=e.round(5).tolist(),p=b64(np.round((V-lo)/e*65535).astype(np.uint16)),n=b64(np.round(np.nan_to_num(N)*127).clip(-127,127).astype(np.int8)),u=b64(np.round(np.clip(U,0,1)*65535).astype(np.uint16)),ul=[0,0],ue=[1,1],c=b64(c),a=b64(P.astype(np.uint8)),s=b64(k.astype(np.uint8)),w4=b64(wq.astype(np.uint8)),i=b64(I.astype(np.uint16)))
for n in ('pilgrim','pilgrim2','pilgrim3','pilgrim4','pilgrim5'):
    b=json.load(open(f'{n}_b.json'));D[n]=dict(l=[lod(f'{n}_m.npz'),lod(f'{n}_m1.npz')],b=[dict(p=b[k],k=PA[i]) for i,k in enumerate(BN)],m={k:i for i,k in enumerate(BN)})
    Image.open(f'{n}_c.png').save(O+n+'.webp',quality=88,method=6,exact=True);Image.open(f'{n}_n.png').convert('RGB').save(O+n+'_n.webp',quality=84,method=6)
json.dump(D,open(O+'people.json','w'),separators=(',',':'))
A=json.load(open(O+'animals.json'))
if 'pilgrim' in A: [A.pop(k) for k in list(A) if k.startswith('pilgrim')];json.dump(A,open(O+'animals.json','w'),separators=(',',':'))
