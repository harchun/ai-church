import json,zlib,base64,numpy as np
A='/home/claude/church/a/'
def load(name):
    r=zlib.decompress(base64.b64decode(json.load(open(A+name+'.json'))['z']));h=int.from_bytes(r[:4],'little');H=json.loads(r[4:4+h]);B=r[4+h:]
    def one(q):
        o,l,w,c=q;b=B[o:o+l]
        if not w:return b
        T={1:np.uint8,2:np.uint16,4:np.uint32}[w];p=np.frombuffer(b,np.uint8).reshape(w,-1);z=np.zeros(p.shape[1],np.uint64)
        for k in range(w): z|=p[k].astype(np.uint64)<<np.uint64(8*k)
        z=z.reshape(c,-1).T.astype(np.int64);d=(z>>1)^-(z&1);return np.cumsum(d,0).astype(T).tobytes()
    def walk(v):
        if isinstance(v,dict):return one(v['$']) if set(v)=={'$'} else {k:walk(x) for k,x in v.items()}
        if isinstance(v,list):return [walk(x) for x in v]
        return v
    return walk(H)
if __name__=='__main__':
    import sys
    def show(v,p='',d=0):
        if isinstance(v,dict):
            for k,x in v.items(): show(x,p+'.'+str(k),d+1)
        elif isinstance(v,bytes):print(p,'bytes',len(v))
        elif isinstance(v,list):print(p,'list',len(v),str(v)[:90])
        else:print(p,str(v)[:90])
    show(load(sys.argv[1]))
