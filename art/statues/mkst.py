# 石像 → stat.json（中、遠兩級）與 statn.json（近看那級）
import pickle,json,base64,sys,numpy as np,meshoptimizer as mo
OUT='/home/claude/church/a/';N=['peter','paul','moses','david','isaiah','elijah','john','andrew'];b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def lod(q):
    V,F,Nn,a=q;I=np.ascontiguousarray(F.ravel().astype(np.uint32));o=np.zeros_like(I);mo.optimize_vertex_cache(o,I,len(I),len(V));u,inv=np.unique(o,return_inverse=True);first=np.full(len(u),len(o));np.minimum.at(first,inv,np.arange(len(o)));od=np.argsort(first);rk=np.empty_like(od);rk[od]=np.arange(len(od));q=u[od];I=rk[inv];V=V[q];lo=V.min(0);e=np.ptp(V,axis=0);n=Nn[q];n=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
    assert len(V)<65536
    return dict(lo=lo.round(4).tolist(),e=e.round(4).tolist(),p=b64(np.round((V-lo)/e*65535).astype(np.uint16)),n=b64(np.round(n*127).clip(-127,127).astype(np.int8)),c=b64(np.round(np.clip(a[q],0,1)*255).astype(np.uint8)),i=b64(I.astype(np.uint16)))
A={};B={}
for n in (sys.argv[1:] or N):
    try: L=pickle.load(open('/home/claude/statue/'+n+'.st','rb'))
    except FileNotFoundError: print('missing',n);continue
    B[n]=lod(L[0]);A[n]=[lod(L[1]),lod(L[2])];print(n,[len(x[1]) for x in L],[len(x[0]) for x in L],L[0][0].min(0).round(2),L[0][0].max(0).round(2))
json.dump(A,open(OUT+'stat.json','w'),separators=(',',':'));json.dump(B,open(OUT+'statn.json','w'),separators=(',',':'))
