"""小屋與園子的素材：讀掃描模型、減面、拼圖集"""
import bpy,numpy as np,glob,os,json,sys
from PIL import Image
DL='/home/claude/dl/'
SRC={}
for r in os.listdir(DL):
    if r.startswith('p_models') and os.path.isdir(DL+r):
        for k in os.listdir(DL+r):
            if os.path.isdir(f'{DL}{r}/{k}/1k'): SRC[k]=f'{DL}{r}/{k}/1k'
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def load(k):
    """匯入一個模型，回傳物件清單"""
    f=glob.glob(SRC[k]+'/*.gltf')[0];a=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f)
    L=[o for o in bpy.data.objects if o not in a and o.type=='MESH']
    bpy.context.view_layer.update()
    import bmesh
    for o in L: # glTF 匯入會在接縫把點拆開，先併回來，減面才不會裂
        b=bmesh.new();b.from_mesh(o.data);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5*max(1,max(o.dimensions)*2));b.to_mesh(o.data);b.free()
        try: o.data.normals_split_custom_set([(0,0,0)]*len(o.data.loops))
        except Exception as e: print(e)
    return L
def arr(o,drop=()):
    """物件 -> 三角形角點：位置(世界、y 朝上)、法線、uv"""
    d=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(d);m=e.to_mesh();m.calc_loop_triangles()
    n=len(m.loops);P=np.empty(n*3);vi=np.empty(n,int);m.loops.foreach_get('vertex_index',vi)
    V=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',V);V=V.reshape(-1,3)
    N=np.empty(n*3);m.corner_normals.foreach_get('vector',N);N=N.reshape(-1,3)
    U=np.empty(n*2);m.uv_layers.active.data.foreach_get('uv',U);U=U.reshape(-1,2)
    T=np.empty(len(m.loop_triangles)*3,int);m.loop_triangles.foreach_get('loops',T);T=T.reshape(-1,3)
    W=np.array(o.matrix_world);P=V@W[:3,:3].T+W[:3,3];NM=np.linalg.inv(W[:3,:3]).T;N=N@NM.T;N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
    z=lambda A:np.stack([A[:,0],A[:,2],-A[:,1]],1)
    if drop:
        mi=np.empty(len(m.polygons),int);m.polygons.foreach_get('material_index',mi);tp=np.empty(len(m.loop_triangles),int);m.loop_triangles.foreach_get('polygon_index',tp);bad=[i for i,q in enumerate(o.material_slots) if any(d_ in q.material.name for d_ in drop)];T=T[~np.isin(mi[tp],bad)]
    r=(z(P)[vi],z(N),U.copy(),T.copy());e.to_mesh_clear();return r
def join(L):
    P=[];N=[];U=[];T=[];o=0
    for p,n,u,t in L: P.append(p);N.append(n);U.append(u);T.append(t+o);o+=len(p)
    return np.concatenate(P),np.concatenate(N),np.concatenate(U),np.concatenate(T)
def weld(P,N,U,T,ep=1e-4,en=.02,eu=5e-4,X=None):
    """合併相同的角點"""
    K=np.concatenate([np.round(P/ep),np.round(N/en),np.round(U/eu)]+([np.round(X/.004)] if X is not None else []),1).astype(np.int64)
    _,i,j=np.unique(K,axis=0,return_index=True,return_inverse=True);j=j.reshape(-1);T=j[T];T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
    return (P[i],N[i],U[i],T)+((X[i],) if X is not None else ())
def deci(o,tris):
    m=o.data;m.calc_loop_triangles();n=len(m.loop_triangles)
    if n<=tris: return
    bpy.context.view_layer.objects.active=o;q=o.modifiers.new('d','DECIMATE');q.ratio=tris/n;q.use_collapse_triangulate=True
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.modifier_apply(modifier='d')
def texf(k,kind):
    f=glob.glob(f'{SRC[k]}/textures/*_{kind}_1k.jpg');return f
