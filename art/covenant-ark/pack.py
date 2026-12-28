import bpy,numpy as np,json,base64,cv2
from PIL import Image
def mk(v,f,n='m'):
    me=bpy.data.meshes.new(n);me.vertices.add(len(v));me.vertices.foreach_set('co',np.asarray(v,np.float32).ravel());me.loops.add(len(f)*3);me.loops.foreach_set('vertex_index',np.asarray(f,np.int32).ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,len(f)*3,3,dtype=np.int32));me.update();o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);return o
def arr(o):
    me=o.data;v=np.zeros(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);me.calc_loop_triangles();f=np.zeros(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('vertices',f);return v.reshape(-1,3),f.reshape(-1,3)
bpy.ops.wm.read_factory_settings(use_empty=True)
b=np.load('body.npz');h=np.load('head.npz');w=np.load('wing.npz');c=np.load('chest.npz')
o=mk(np.r_[b['v'],h['v']],np.r_[b['f'][:,::-1],h['f']+len(b['v'])]);bpy.context.view_layer.objects.active=o;o.select_set(True)
m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.00085;m.adaptivity=0
bpy.ops.object.modifier_apply(modifier='r');print('remesh',len(o.data.polygons))
m=o.modifiers.new('s','SMOOTH');m.factor=.4;m.iterations=2;bpy.ops.object.modifier_apply(modifier='s')
m=o.modifiers.new('t','TRIANGULATE');bpy.ops.object.modifier_apply(modifier='t');m=o.modifiers.new('d','DECIMATE');m.ratio=min(1,46000/len(o.data.polygons));bpy.ops.object.modifier_apply(modifier='d')
bv,bf=arr(o);print('body',len(bf),len(bv));bpy.data.objects.remove(o)
V=np.r_[bv,w['v']];F=np.r_[bf,w['f']+len(bv)];U=np.r_[np.zeros((len(bv),2),np.float32),w['u']];K=np.r_[np.zeros(len(bv),np.int8),np.where(w['u'][:,1]<0,0,2)]
# 羽毛刻紋的 v 收在 0..4
# AO
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=96;W=bpy.data.worlds.new('w');sc.world=W;W.light_settings.distance=.22
A=mk(V*[1,1,1]+[0,-.40,.7565],F,'A');B=mk(V*[-1,-1,1]+[0,.40,.7565],F,'B');C=mk(c['v'],c['f'],'C');fl=mk([[-3,-3,0],[3,-3,0],[3,3,0],[-3,3,0]],[[0,1,2],[0,2,3]],'fl')
mt=bpy.data.materials.new('m');mt.use_nodes=True
def ao(o):
    o.data.materials.append(mt);ca=o.data.color_attributes.new('ao','FLOAT_COLOR','POINT');o.data.color_attributes.active_color=ca
    for x in bpy.data.objects: x.select_set(False)
    o.select_set(True);bpy.context.view_layer.objects.active=o;o.data.shade_smooth();sc.render.bake.target='VERTEX_COLORS';bpy.ops.object.bake(type='AO',target='VERTEX_COLORS');q=np.zeros(len(o.data.vertices)*4,np.float32);ca.data.foreach_get('color',q);return q.reshape(-1,4)[:,0]
aA=ao(A);aC=ao(C);print('ao',aA.mean(),aA.min(),aC.mean(),aC.min())
np.savez('final.npz',V=V,F=F,U=U,K=K,a=aA,cV=c['v'],cF=c['f'],cU=c['u'],cK=c['k'],ca=aC)
