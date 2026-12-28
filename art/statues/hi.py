# 高精度版（不簡化）→ hi_<name>.npz，給 Blender 用
from all8 import *
import types
def cloth_hi(D,th=(.008,.010,.011),sm_=(2,7,4)):
    X=D['S'].X.astype(float);o=[]
    for i,Q in enumerate(quads_of(D)):
        ids,inv=np.unique(Q,return_inverse=True);q=inv.reshape(Q.shape);V=lap(X[ids],q,sm_[min(i,2)]);V,q=catmull(V,q,2);V,q=solid(V,q,th[min(i,2)]);o.append((V,q))
    return o
def bodyq(D):
    return bodyparts(D)
PL={'paul':(.49,.33,.085),'moses':(.55,.33,.085),'elijah':(.49,.33,.085),'andrew':(.46,.35,.085)}
def hi(n):
    po,it,bd,st,fr=CF[n];D=pickle.load(open(OUT+n+'_d.pkl','rb'));H=Head(D);hs,items=it(D,H);out={}
    def add(k,V,F):
        V=np.asarray(V,np.float32);F=np.asarray(F,np.int32);out[k+'_v']=V;out[k+'_f']=F
    V,F=cat(bodyparts(D));V,F=weld(V,F);add('skin',V,F)
    V,F=cat([(H.world(v),f) for v,f in eyes(H)]);add('eyes',V,F)
    V,F=cat([(H.world(v),f) for v,f in hs+brows(H)]);add('hair',V,F)
    for i,(V,F) in enumerate(cloth_hi(D)): add(f'cloth{i}',V,F)
    for i,(V,F) in enumerate(items): add(f'item{i}',V,F)
    p=PR.plinth(*PL.get(n,(.37,.31,.085)));add('plinth',p[0]-np.array([0,PL.get(n,(.37,.31,.085))[2]-.012,0]),p[1])
    np.savez(OUT+'hi_'+n+'.npz',**out);print(n,{k:v.shape for k,v in out.items() if k.endswith('_f')},flush=True)
for n in sys.argv[1:]: hi(n)
