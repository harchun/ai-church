import json,glob,base64,numpy as np,os,sys
from PIL import Image
import meshoptimizer as mo
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
A='../church/a/';rng=np.random.default_rng(3)
def load(m):
    f=glob.glob(f'p_{m}/1k/*.gltf')[0];d=os.path.dirname(f);g=json.load(open(f));B=[open(d+'/'+b['uri'],'rb').read() for b in g['buffers']]
    def acc(i):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];t={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}[a['componentType']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        o=v.get('byteOffset',0)+a.get('byteOffset',0);x=np.frombuffer(B[v['buffer']],t,a['count']*n,o);return x.reshape(-1,n) if n>1 else x
    out=[]
    for n in g['nodes']:
        if 'mesh' not in n: continue
        q=np.array(n.get('rotation',[0,0,0,1.]));x,y,z,w=q;R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
        s=np.array(n.get('scale',[1,1,1.]));t=np.array(n.get('translation',[0,0,0.]))
        for p in g['meshes'][n['mesh']]['primitives']:
            at=p['attributes'];mat=g['materials'][p['material']]
            out.append(dict(name=n['name'],mat=mat['name'],p=((acc(at['POSITION'])*s)@R.T).astype(np.float32),t=t,n=(acc(at['NORMAL'])@R.T).astype(np.float32),u=acc(at['TEXCOORD_0']).astype(np.float32).copy(),i=acc(p['indices']).astype(np.uint32).copy()))
    return out
def compact(m,idx=None):
    i=m['i'] if idx is None else idx;u,inv=np.unique(i,return_inverse=True);return dict(m,p=m['p'][u],n=m['n'][u],u=m['u'][u],i=inv.astype(np.uint32).ravel())
def simp(m,tris,sloppy=False):
    if len(m['i'])//3<=tris: return compact(m)
    # weld by position so seams do not block the simplifier
    dst=np.zeros_like(m['i']);f=mo.simplify_sloppy if sloppy else mo.simplify
    k=f(dst,m['i'],np.ascontiguousarray(m['p']),target_index_count=tris*3,target_error=1.0 if not sloppy else 1.0);return compact(m,dst[:k].copy())
def join(ms):
    o=0;I=[]
    for m in ms: I.append(m['i']+o);o+=len(m['p'])
    return dict(ms[0],p=np.concatenate([m['p'] for m in ms]),n=np.concatenate([m['n'] for m in ms]),u=np.concatenate([m['u'] for m in ms]),i=np.concatenate(I).astype(np.uint32))
def comps(m):
    n=len(m['p']);t=m['i'].reshape(-1,3);r=np.r_[t[:,0],t[:,1]];c=np.r_[t[:,1],t[:,2]]
    _,L=connected_components(coo_matrix((np.ones(len(r),np.int8),(r,c)),(n,n)),directed=False);return L
PACK={}
def put(name,m):
    lo=m['p'].min(0);hi=m['p'].max(0);e=np.maximum(hi-lo,1e-6);b=lambda a:base64.b64encode(a.tobytes()).decode()
    ul=m['u'].min(0);uh=m['u'].max(0);ue=np.maximum(uh-ul,1e-6);n=m['n']/np.maximum(np.linalg.norm(m['n'],axis=1,keepdims=True),1e-6)
    I=m['i'].astype(np.uint16 if len(m['p'])<65536 else np.uint32)
    PACK[name]=dict(lo=lo.round(5).tolist(),e=e.round(5).tolist(),ul=ul.round(5).tolist(),ue=ue.round(5).tolist(),w=I.itemsize,p=b(np.round((m['p']-lo)/e*65535).astype(np.uint16)),n=b(np.round(n*127).astype(np.int8)),u=b(np.round((m['u']-ul)/ue*65535).astype(np.uint16)),i=b(I))
    print(name,len(m['i'])//3,'tris',len(m['p']),'v')
def tex(src,dst,s=1024,q=82):
    im=Image.open(src).convert('RGB');im=im if im.width==s else im.resize((s,s),Image.LANCZOS);im.save(A+dst+'.webp',quality=q,method=5)
def img(m,suf): return [f for f in glob.glob(f'p_{m}/1k/textures/*{suf}_1k.jpg')][0]
trees={'t1':'models-nature-2/island_tree_01','t2':'models-nature-2/island_tree_02','t3':'models-nature-5/tree_small_02'}
R={}
for k,m in trees.items():
    ms=load(m);lv=[x for x in ms if 'leaves' in x['mat']][0];br=[x for x in ms if 'branch' in x['mat']][0];tk=[x for x in ms if x is not lv and x is not br][0]
    base=tk['p'][tk['p'][:,1]<.15].mean(0);sh=np.array([base[0],0,base[2]],np.float32)
    for x in (lv,br,tk): x['p']=x['p']-sh
    put(k+'_trunk',simp(tk,4200));put(k+'_trunkf',simp(tk,260,True))
    L=comps(lv);nc=L.max()+1;cnt=np.bincount(L);C=np.stack([np.bincount(L,lv['p'][:,a])/cnt for a in range(3)],1).astype(np.float32);tl=L[lv['i'][::3]];tc=np.bincount(tl,minlength=nc);print(k,'leaves',nc,'tris/leaf',np.median(tc))
    # near foliage: fewer, slightly larger real leaves
    keep=rng.random(nc)<5600/nc;s=1.75;sel=np.repeat(keep[tl],3);x=dict(lv);x['p']=C[L]+(lv['p']-C[L])*s;x=simp(compact(x,lv['i'][sel]),24000);print('real leaves',keep.sum());put(k+'_leaf',x)
    B=comps(br);bc=np.bincount(B);ext=np.zeros(B.max()+1)
    for a in range(3):
        o=np.full(B.max()+1,1e9);h=-o;np.minimum.at(o,B,br['p'][:,a]);np.maximum.at(h,B,br['p'][:,a]);ext=np.maximum(ext,h-o)
    big=ext>np.quantile(ext,.80);x=compact(br,br['i'][np.repeat(big[B[br['i'][::3]]],3)]);put(k+'_branch',simp(x,7000,True))
    # far foliage: cell centres that hold leaves
    cs=.62;key=np.floor(C/cs).astype(int);u,inv,n=np.unique(key,axis=0,return_inverse=True,return_counts=True);inv=inv.ravel();cen=np.stack([np.bincount(inv,C[:,a])/n for a in range(3)],1);o=np.argsort(-n);o=o[n[o]>n.max()*.10][:84]
    R[k]=dict(cells=[[round(float(v),3) for v in cen[j]]+[round(float(min(1,(n[j]/n.max())**.35)),2)] for j in o],mid=[round(float(v),3) for v in C.mean(0)],top=round(float(lv['p'][:,1].max()),2),fruit=[[round(float(v),2) for v in C[j]] for j in rng.choice(nc,60,replace=False)]);print('cells',len(o))
    # sprigs to photograph: 4 dense cells
    sp=[]
    for j in o[[0,3,7,12]]:
        c=cen[j];r=.42;a=np.linalg.norm(C-c,axis=1)<r;xl=compact(lv,lv['i'][np.repeat(a[tl],3)]);bt=np.linalg.norm(br['p'][br['i'][::3]]-c,axis=1)<r;xb=compact(br,br['i'][np.repeat(bt,3)])
        sp.append([[(x['p']-c).round(4).ravel().tolist(),x['n'].round(2).ravel().tolist(),x['u'].round(4).ravel().tolist(),x['i'].tolist()] for x in (xl,xb)])
    json.dump(sp,open(f'tmp/{k}.json','w'))
    lt=[f for f in glob.glob(f'p_{m}/1k/textures/*leaves_diff*')][0];bt=[f for f in glob.glob(f'p_{m}/1k/textures/*branch*_diff*')][0];tt=[f for f in glob.glob(f'p_{m}/1k/textures/*_diff*') if 'leaves' not in f and 'branch' not in f][0]
    for a,b in((lt,'l'),(bt,'b')): Image.open(a).convert('RGB').save(f'tmp/{k}_{b}.jpg',quality=92)
    tex(lt,k+'_leaf',512);tex(tt,k+'_bark');tex(tt.replace('_diff_','_nor_gl_'),k+'_barkn',1024,84);tex(bt,k+'_branch',256)
def simple(name,m,tris,pick=None,s=1024,nrm=True,each=False):
    ms=load(m);ms=[x for x in ms if pick is None or any(p in x['name']+x['mat'] for p in pick)]
    return ms
def model(name,m,tris,s=1024,sel=None):
    ms=load(m)
    if sel: ms=[x for x in ms if sel(x)]
    put(name,simp(join(ms),tris));tex(img(m,'diff'),name,s);tex(img(m,'nor_gl'),name+'_n',s,84)
ms=load('models-decor-and-art/gothic_statue');x=join(ms);lo,hi=x['p'].min(0),x['p'].max(0);x['p']=x['p']-np.array([(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2],np.float32);put('statue',simp(x,2600))
model('chand','models-lighting/Chandelier_03',12000,1024)
model('pit','models-architecture/stone_fire_pit',3900)
model('boulder','models-nature-3/namaqualand_boulder_03',1100)
model('rock','models-nature-5/rock_moss_set_01',900,1024,lambda x:x['name'].endswith('rock04'))
d=load('models-architecture/large_castle_door')
for x in d:
    k=x['name'].split('_')[-1];x['p']=x['p']+(x['t'] if k=='frame' else 0);put('door_'+k,simp(x,4500));print(k,x['t'])
tex(img('models-architecture/large_castle_door','diff'),'door');tex(img('models-architecture/large_castle_door','nor_gl'),'door_n',1024,84)
c=[x for x in load('models-lighting/brass_candleholders') if x['name'].endswith('03')];put('candle',simp(c[0],9000));tex('p_models-lighting/brass_candleholders/1k/textures/brass_candleholders_03_diff_1k.jpg','candle',512);tex('p_models-lighting/brass_candleholders/1k/textures/brass_candleholders_03_nor_gl_1k.jpg','candle_n',512)
def plants(name,m,sel,tris,s=1024):
    for x in load(m):
        for j,q in enumerate(sel):
            if q in x['name']: x['p']=x['p']-np.array([(x['p'][:,0].min()+x['p'][:,0].max())/2,x['p'][:,1].min(),(x['p'][:,2].min()+x['p'][:,2].max())/2],np.float32);put(f'{name}{j}',simp(x,tris))
    im=Image.open(img(m,'diff')).convert('RGB').resize((s,s),Image.LANCZOS);v=np.asarray(im).astype(float).max(2);from scipy.ndimage import distance_transform_edt as edt;a=np.clip((v-14)*14,0,255).astype(np.uint8);q=edt(a<220,return_distances=False,return_indices=True);Image.fromarray(np.dstack([np.asarray(im)[q[0],q[1]],a])).save(A+name+'.webp',quality=85,alpha_quality=80,method=5,exact=True)
plants('gaz','models-nature-2/flower_gazania',['_c_','_d_','_e_'],900,512);plants('peri','models-nature-3/periwinkle_plant',['_04','_06'],1700);plants('grs','models-nature-2/grass_medium_01',['tall_a','tall_b','mid_b'],420)
json.dump(dict(m=PACK,t=R),open(A+'models.json','w'),separators=(',',':'))
for n,r,t in [('turf','textures-ground-and-terrain-3','leafy_grass'),('path','textures-ground-and-terrain','dirt_floor'),('sand','textures-ground-and-terrain-5','sand_01'),('ivory','textures-stone-2','marble_01'),('pave','textures-stone-2','large_grey_tiles'),('cliff','textures-stone-3','rock_face_03'),('slab','textures-stone-3','rock_boulder_dry'),('slate','textures-stone-4','roof_slates_03'),('ashlar','textures-stone-4','stone_tile_wall'),('plank','textures-wood-3','weathered_brown_planks'),('oak','textures-wood-4','wood_table_001'),('bark','textures-wood','bark_brown_02')]:
    g=lambda k:glob.glob(f'p_{r}/{t}/1k/{t}_{k}_1k.jpg')[0];im=Image.open(g('diff')).convert('RGB').resize((1024,1024));im.save(A+n+'.webp',quality=84,method=5)
    nn=Image.open(g('nor_gl')).convert('RGB').resize((1024,1024)).split();ro=Image.open(g('rough')).convert('L').resize((1024,1024));Image.merge('RGB',(nn[0],nn[1],ro)).save(A+n+'_n.webp',quality=86,method=5);print(n,(np.asarray(im)/255).mean((0,1)).round(2))
