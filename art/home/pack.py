"""把模型收成 farm.json（位置、貼圖座標 16 位元，法線、顏色、光 8 位元），貼圖轉 webp"""
import sys,pickle,json,zlib,base64,os;sys.path.insert(0,'/home/claude/farm');sys.path.insert(0,'/home/claude/t')
import numpy as np
from PIL import Image
from binpack import filt
from geo import G
O='/home/claude/farm/out/';SITE='/home/claude/ai-church/site/a/'
H=pickle.load(open(O+'house1.pkl','rb'));L=pickle.load(open(O+'light.pkl','rb'));Y=pickle.load(open(O+'yard.pkl','rb'));P=pickle.load(open(O+'props.pkl','rb'));V=pickle.load(open(O+'plants.pkl','rb'));RC=P['R']
blob=[];off=[0]
def arr(a):
    b=a.tobytes();best=(len(zlib.compress(b,6)),0,0,b)
    for w in (1,2,4):
        for c in (1,2,3,4):
            f=filt(b,w,c)
            if f is None: continue
            q=len(zlib.compress(f,6))
            if q<best[0]*.985: best=(q,w,c,f)
    q,w,c,f=best;r=[off[0],len(b),w,c];blob.append(f);off[0]+=len(f);return {'$':r}
def q16(a): 
    lo=a.min(0);s=np.maximum(np.ptp(a,0).max(),1e-6);return [*[round(float(v),5) for v in lo],round(float(s),6)],np.round((a-lo)/s*65535).astype(np.uint16)
ST={}
def enc(name,g,light=None,uvr=None):
    P_,N,U,T,C,M=g;U=U.copy()
    if uvr is not None: U=np.stack([uvr[0]+U[:,0]*(uvr[2]-uvr[0]),uvr[1]+U[:,1]*(uvr[3]-uvr[1])],1)
    # 併點、依三角形順序重排（壓得比較小，也畫得快）
    c=np.c_[np.clip(C*127.5,0,255),np.clip(M*255,0,255)].round().astype(np.uint8);n=np.clip(np.round(N*127),-127,127).astype(np.int8);l=None if light is None else np.clip(np.sqrt(np.clip(light/[1.3,1.3,3.],0,1))*255,0,255).round().astype(np.uint8)
    bp,p=q16(P_);bu,u=q16(U);K=np.concatenate([p.astype(np.int64),u.astype(np.int64),n.astype(np.int64),c.astype(np.int64)]+([l.astype(np.int64)] if l is not None else []),1);_,i,j=np.unique(K,axis=0,return_index=True,return_inverse=True);j=j.reshape(-1);T=j[T];T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
    f=T.reshape(-1);_,first=np.unique(f,return_index=True);o=f[np.sort(first)];r=np.full(len(i),-1);r[o]=np.arange(len(o));T=r[T];k=i[o];ix=T.astype(np.uint16 if len(k)<65536 else np.uint32);d={'n':len(k),'p':bp,'u':bu,'P':arr(p[k]),'N':arr(n[k]),'U':arr(u[k]),'C':arr(c[k]),'I':arr(ix)}
    if l is not None: d['L']=arr(l[k])
    ST[name]=(len(k),len(T));return d
out={'h':{},'y':{},'p':{},'v':{},'r':{k:[round(v,5) for v in RC[k]] for k in ('stn','til','hnd','wht')},'rv':{k:[round(v,5) for v in V['R'][k]] for k in ('lit','lit2','web','flo','gra')}}
MAT={'S':'S','F':'F','W':'W','A':'A','til':'A','G':'G'}
for (n,m),g in H.items():
    if m=='X': out.setdefault('x',{})[n]=[round(float(v),3) for v in g[0][g[3]].reshape(-1)];continue
    if m=='til': g=(*g[:4],g[4]*np.array([.80,.80,.80])*(.86+.14*np.array([1,1.02,1.06])),g[5])
    out['h'].setdefault(n,{})[MAT[m]]=enc('h/'+n+m,g,L[(n,m)],RC['til'] if m=='til' else None)
for (n,m),g in Y.items():
    if m=='W': g=(*g[:4],g[4]*np.array([.80,.745,.67]),g[5])
    out['y'].setdefault(n,{})[MAT[m]]=enc('y/'+n+m,g)
def merge(*a):
    o=None
    for (g,t) in a:
        P_,N,U,T,C,M=g;P_=P_+np.array(t)
        o=(P_,N,U,T,C,M) if o is None else tuple(np.concatenate([x,y+(len(o[0]) if i==3 else 0)]) for i,(x,y) in enumerate(zip(o,(P_,N,U,T,C,M))))
    return o
pp=P['P'];Z=(0,0,0);PR={'hoe':merge((pp['hoe_h'],Z),(pp['hoe_i'],Z)),'sic':merge((pp['sic_h'],Z),(pp['sic_i'],Z)),'wicker':merge((pp['wicker'],Z),(pp['hoop'],Z)),'sack':merge((pp['sackb'],Z),(pp['sackg'],Z))}
for k in 'jar hammer broom hgrip hopen hpick sleeve bucket well welli stump rocka rockb log logl bra brb brc rope bp4 urn2 bund'.split(): PR[k]=pp[k]
for k,g in PR.items(): out['p'][k]=enc('p/'+k,g)
for k,g in V['P'].items(): out['v'][k]=enc('v/'+k,g)
h=json.dumps(out,separators=(',',':')).encode();raw=len(h).to_bytes(4,'little')+h+b''.join(blob);z=zlib.compress(raw,9);open(SITE+'farm.json','w').write('{"z":"'+base64.b64encode(z).decode()+'"}')
print('farm.json',len(raw)//1024,'->',os.path.getsize(SITE+'farm.json')//1024,'KB  點',sum(v[0] for v in ST.values()),'面',sum(v[1] for v in ST.values()))
if '-t' in sys.argv:
    for a,b,q in (('farm.png','farm.webp',84),('farm_n.png','farm_n.webp',88),('plant.png','plant.webp',84),('plant_n.png','plant_n.webp',84)): Image.open(O+a).save(SITE+b,quality=q,method=6,**({'alpha_quality':80} if 'plant.w' in b else {}));print(b,os.path.getsize(SITE+b)//1024,'KB')
    for n in ('stone','plas','floor','wood','soil'):
        for s in ('','_n'): d=open(O+f'h_{n}{s}.webp','rb').read();open(SITE+f'h_{n}{s}.webp','wb').write(d)
if '-s' in sys.argv:
    for k,v in sorted(ST.items(),key=lambda q:-q[1][0])[:34]: print(k,v,end='｜')
