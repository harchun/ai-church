import bpy,numpy as np,math,bmesh
from mathutils import Matrix,Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/home/claude/dl/p_models-decor-and-art/marble_bust_01/1k/marble_bust_01_1k.gltf')
o=[o for o in bpy.data.objects if o.type=='MESH'][0]
o.data.transform(o.matrix_world);o.matrix_world=Matrix()
bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,.20),plane_no=(0,0,1),clear_inner=True)
bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0)
c=Vector((0,0,.335)) 
import sys
v=np.array([p.co for p in bm.verts]);h=v[v[:,2]>.36];print('head box',h.min(0),h.max(0))
cx,cy=(h[:,0].min()+h[:,0].max())/2,(h[:,1].min()+h[:,1].max())/2
s=.375
M=Matrix.Translation((0,.004,.337))@Matrix.Rotation(math.radians(-24),4,'X')@Matrix.Scale(s,4)@Matrix.Rotation(math.radians(180-14),4,'Z')@Matrix.Translation((-cx,-cy,-.335))
bm.transform(M)
bmesh.ops.triangulate(bm,faces=bm.faces)
bm.to_mesh(o.data)
V=np.array([p.co for p in o.data.vertices],np.float32);F=np.array([p.vertices for p in o.data.polygons],np.int32);print(len(F),V.min(0),V.max(0))
np.savez('head.npz',v=V,f=F)
