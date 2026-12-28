# 掃描岩石 -> a/rocks.json + a/rk_*.webp
import sys,os,json,cv2,numpy as np
os.chdir('/home/claude/dl');src=open('build.py',encoding='utf8').read();src=src[:src.index("trees={'t1'")];exec(src)
ps=open('paint.py',encoding='utf8').read();exec(ps[ps.index('def kuwa'):ps.index('avg={}')])
from PIL import Image
S={'cla':('models-nature-3/namaqualand_cliff_02',9000,1500,1024),'clb':('models-nature-3/namaqualand_cliff_01',5200,900,1024),'bld':('models-nature-3/namaqualand_boulder_04',2400,420,512),'mos':('models-nature-5/rock_moss_set_02',5200,800,1024)}
T={'cla':(1.0,1.0),'clb':(1.0,1.0),'bld':(.55,.92),'mos':(.9,1.0)}
for k,(p,a,b,s) in S.items():
    ms=load(p);J=join([compact(m) for m in ms]);
    if k in('cla','clb'):   # 開口的邊往裡捲，貼上山壁時看不到薄片
        from scipy.spatial import cKDTree
        q=np.round(J['p'],4);_,wid=np.unique(q,axis=0,return_inverse=True);wid=wid.ravel();t=wid[J['i'].reshape(-1,3)];ed=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1);u,c=np.unique(ed,axis=0,return_counts=True);bv=np.unique(u[c==1]);first=np.zeros(wid.max()+1,int);first[wid]=np.arange(len(wid));B=J['p'][first[bv]]
        d,_=cKDTree(B).query(J['p']);R=1.25 if k=='cla' else .7;f=np.clip(d/R,0,1);f=1-f*f*(3-2*f);c0=J['p'].mean(0);J['p']=J['p'].copy();J['p'][:,2]-=f*(2.1 if k=='cla' else 1.3);J['p'][:,:2]-=(J['p'][:,:2]-c0[:2])*(f*.10)[:,None]
        # 重算法線
        fn=np.cross(J['p'][J['i'].reshape(-1,3)[:,1]]-J['p'][J['i'].reshape(-1,3)[:,0]],J['p'][J['i'].reshape(-1,3)[:,2]]-J['p'][J['i'].reshape(-1,3)[:,0]]);N=np.zeros((wid.max()+1,3));[np.add.at(N,t[:,a],fn) for a in range(3)];N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;J['n']=N[wid].astype(np.float32);print('border',len(bv))
    for n,t in ((k,a),(k+'1',b)):
        x=simp(J,t)
        if len(x['i'])//3>t*1.3: x=simp(J,t,True)
        put(n,x)
    im=np.asarray(Image.open(img(p,'_diff')).convert('RGB').resize((1024,1024),Image.LANCZOS)).astype(np.float32)
    sat,g=T[k];L=im.mean(2,keepdims=True);im=np.clip((L+(im-L)*sat)*g,0,255);o=paint(im,3,1.05,.03)
    Image.fromarray(o).resize((s,s),Image.LANCZOS).save(A+f'rk_{k}.webp',quality=84,method=6)
    Image.open(img(p,'_nor_gl')).convert('RGB').resize((s,s),Image.LANCZOS).save(A+f'rk_{k}_n.webp',quality=82,method=6)
    print(k,((o/255.)**2.2).mean((0,1)).round(3),os.path.getsize(A+f'rk_{k}.webp'),os.path.getsize(A+f'rk_{k}_n.webp'))
json.dump(dict(m=PACK),open(A+'rocks.json','w'),separators=(',',':'));print(os.path.getsize(A+'rocks.json'))
for k,v in PACK.items(): print(k,v['lo'],v['e'])
