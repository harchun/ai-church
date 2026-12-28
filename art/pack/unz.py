# 讀 a/<name>.json（{"z":base64(zlib)}）：回傳 (header, blob)
import json,zlib,base64
def load(n):
    raw=zlib.decompress(base64.b64decode(json.load(open(f'/home/claude/church/a/{n}.json'))['z']));k=int.from_bytes(raw[:4],'little');return json.loads(raw[4:4+k]),raw[4+k:]
import numpy as np
def un(v,blob,dt):
    """還原差分＋zigzag＋位元組分層"""
    if isinstance(v,str): return np.frombuffer(base64.b64decode(v),dt)
    p,n,w,c=v['$'];U=np.frombuffer(blob,np.uint8)[p:p+n]
    if not w: return np.frombuffer(U.tobytes(),dt)
    m=n//w;z=np.zeros(m,np.uint64)
    for k in range(w): z|=U[k*m:(k+1)*m].astype(np.uint64)<<np.uint64(8*k)
    z=z.astype(np.int64);d=(z>>1)^-(z&1);k=m//c;d=d.reshape(c,k);a=np.cumsum(d,1).T.reshape(-1);return a.astype({1:np.uint8,2:np.uint16,4:np.uint32}[w]).view({1:np.uint8,2:np.uint16,4:np.uint32}[w]).astype(dt) if dt not in(np.int8,) else a.astype(np.uint8).view(np.int8)
def mesh(m,blob):
    P=un(m['p'],blob,np.uint16).reshape(-1,3).astype(float)/65535*np.array(m['e'])+np.array(m['lo'])
    U=un(m['u'],blob,np.uint16).reshape(-1,2).astype(float)/65535*np.array(m['ue'])+np.array(m['ul']) if 'u' in m else None
    I=un(m['i'],blob,np.uint32 if m['w']==4 else np.uint16).reshape(-1,3);return P,U,I
