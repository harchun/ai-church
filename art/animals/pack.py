# 打包：cache/<name>.pkl -> church/a/z_<name>.json + .webp + _n.webp
import sys,pickle,json,zlib,base64,numpy as np,cv2,os,meshoptimizer as mo
from PIL import Image
OUT='/home/claude/church/a/'
def split(a,delta=True):
    """u16 欄：差分後高低位元組分開"""
    a=a.astype(np.uint16)
    if delta:a=np.diff(a,axis=0,prepend=np.zeros((1,)+a.shape[1:],np.uint16)).astype(np.uint16);a=((a<<1)^(np.where(a&0x8000,0xffff,0))).astype(np.uint16) # zigzag
    b=a.T.ravel();return (b&255).astype(np.uint8).tobytes()+(b>>8).astype(np.uint8).tobytes()
def d8(a):
    a=a.astype(np.uint8);return np.diff(a,axis=0,prepend=np.zeros((1,)+a.shape[1:],np.uint8)).astype(np.uint8).T.ravel().tobytes()
def run(name,cs=None,q=84,qn=88,out=None,tex=True):
    G=pickle.load(open(f'cache/{name}.pkl','rb'));V=G['V'].astype(np.float32);n=len(V);assert n<65536
    # 頂點重新排序
    F0=G['L'][0].astype(np.uint32).ravel();o=np.empty_like(F0);mo.optimize_vertex_cache(o,F0,len(F0),n);rm=np.empty(n,np.uint32);k=mo.optimize_vertex_fetch_remap(rm,o,len(o),n);rm=rm.astype(np.int64);miss=np.nonzero(rm>=n)[0];rm[miss]=np.arange(k,k+len(miss));inv=np.empty(n,np.int64);inv[rm]=np.arange(n)
    L=[]
    for q_ in G['L']:
        f=rm[q_].astype(np.uint32).ravel();o2=np.empty_like(f);mo.optimize_vertex_cache(o2,f,len(f),n);L.append(o2.astype(np.uint16))
    V=V[inv];N=G['N'][inv];uv=G['uv'][inv];W=G['W'][inv];fur=G['fur'][inv];cb=G['comb'][inv]
    lo=V.min(0);sc=(V.max(0)-lo).max();P=np.round((V-lo)/sc*65535)
    if W.shape[1]<4:W=np.concatenate([W,np.zeros((n,4-W.shape[1]))],1)
    si=np.argsort(-W,1)[:,:4];sw=np.take_along_axis(W,si,1);sw=sw/sw.sum(1,keepdims=True);w=np.floor(sw*255+.5).astype(int);w[:,0]+=255-w.sum(1);si[w<=0]=0;w=np.clip(w,0,255)
    fm=max(float(fur.max()),1e-4);oc=lambda a:np.round(a/(np.linalg.norm(a,axis=1,keepdims=True)+1e-9)*127).astype(np.int8).astype(np.uint8)
    parts=[('p',split(P)),('n',d8(oc(N))),('u',split(np.round(np.clip(uv,0,1)*65535))),('si',d8(si)),('sw',d8(w)),('f',d8(np.round(fur/fm*255)[:,None])),('c',d8(oc(cb)))]
    for i,f in enumerate(L):parts.append((f'i{i}',split(f[:,None])))
    raw=b''.join(p for _,p in parts);J=G['J'];names=G['names']
    head=dict(b=names,k=[names.index(J[b][0]) if J[b][0] else -1 for b in names],j=[[round(float(x),4) for x in J[b][1]] for b in names],n=n,lo=[float(round(x,5)) for x in lo],sc=float(round(sc,6)),fm=round(fm,4),L=[len(f) for f in L],e=[dict(b=e['lidb'],a=[round(float(x),4) for x in e['ax']]) for e in G['eyes'] if 'ax' in e],m=int(bool(G.get('mirror'))))
    h=json.dumps(head,separators=(',',':')).encode();z=zlib.compress(len(h).to_bytes(4,'little')+h+raw,9);open(OUT+f'z_{name}.json','w').write('{"z":"'+base64.b64encode(z).decode()+'"}');s=[len(z)*4//3]
    if tex:
        col=np.load(f'cache/{name}_col.npy');nm=np.load(f'cache/{name}_nm.npy');r=cs or col.shape[0]
        f=lambda a:a if a.shape[0]==r else cv2.resize(a,(r,r),interpolation=cv2.INTER_AREA)
        # 貼圖列 0 = v 0 → 圖片上下翻
        Image.fromarray(f(col)[::-1]).save(OUT+f'z_{name}.webp',quality=q,method=6);Image.fromarray(f(nm)[::-1]).save(OUT+f'z_{name}_n.webp',quality=qn,method=6);s+=[os.path.getsize(OUT+f'z_{name}.webp'),os.path.getsize(OUT+f'z_{name}_n.webp')]
    print(name,'頂點',n,'三角',[len(f)//3 for f in L],'骨',len(names),'原始',len(raw),'壓縮',len(z),'檔',s)
if __name__=='__main__':
    for a in sys.argv[1:]:
        p=a.split(':');run(p[0],int(p[1]) if len(p)>1 and p[1] else None,qn=int(p[2]) if len(p)>2 else 88)
