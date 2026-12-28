# a/<name>.json（內含 base64 陣列）→ a/<name>.bin：差分、位元組分層後 deflate
import json,zlib,base64,re,sys,numpy as np
A='/home/claude/church/a/'
def filt(b,w,c):
    """w 位元組寬、c 分量數；回傳差分+zigzag+分層後的位元組"""
    n=len(b)//w
    if n%c or len(b)%w:return None
    T={1:np.uint8,2:np.uint16,4:np.uint32}[w];S={1:np.int8,2:np.int16,4:np.int32}[w];a=np.frombuffer(b,T).reshape(-1,c);d=np.diff(a,axis=0,prepend=np.zeros((1,c),T)).astype(T).view(S);z=((d.astype(np.int64)<<1)^(d.astype(np.int64)>>(8*w-1))).astype(T);z=z.T.ravel()
    return b''.join(((z>>(8*k))&255).astype(np.uint8).tobytes() for k in range(w))
def pack(name,keys32=()):
    o=json.loads(open(A+name+'.json').read());blob=[];off=[0];st={}
    def one(s,k):
        b=base64.b64decode(s);best=(len(zlib.compress(b,6)),0,0,b)
        for w in (1,2,4):
            for c in (1,2,3,4):
                f=filt(b,w,c)
                if f is None:continue
                q=len(zlib.compress(f,6))
                if q<best[0]*.985:best=(q,w,c,f)
        q,w,c,f=best;r=[off[0],len(b),w,c];blob.append(f);off[0]+=len(f);t=st.setdefault(k,[0,0]);t[0]+=len(b);t[1]+=q;return {'$':r}
    def walk(v,k):
        if isinstance(v,dict):return {a:walk(b,a) for a,b in v.items()}
        if isinstance(v,list):return [walk(x,k) for x in v]
        if isinstance(v,str) and len(v)>200 and len(v)%4==0 and re.fullmatch(r'[A-Za-z0-9+/]+=*',v):return one(v,k)
        return v
    h=json.dumps(walk(o,''),separators=(',',':'),ensure_ascii=False).encode();raw=len(h).to_bytes(4,'little')+h+b''.join(blob);z=zlib.compress(raw,9);open(A+name+'.json.new','w').write('{"z":"'+base64.b64encode(z).decode()+'"}');print(name,len(raw),'->',len(z),{k:v for k,v in sorted(st.items(),key=lambda x:-x[1][1])[:7]});return len(z)
if __name__=='__main__':print(sum(pack(n) for n in sys.argv[1:]))
