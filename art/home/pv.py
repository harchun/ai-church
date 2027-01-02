"""用 Cycles 看看做出來的樣子"""
import bpy,numpy as np,sys
sys.path.insert(0,'/home/claude/farm')
Z=lambda P:np.stack([P[:,0],-P[:,2],P[:,1]],1)
def mesh(name,g,mat):
    m=bpy.data.meshes.new(name);P=Z(g.P);n=len(P);t=g.T
    m.vertices.add(n);m.vertices.foreach_set('co',P.reshape(-1).astype(np.float32));m.loops.add(len(t)*3);m.loops.foreach_set('vertex_index',t.reshape(-1).astype(np.int32));m.polygons.add(len(t));m.polygons.foreach_set('loop_start',np.arange(0,len(t)*3,3,dtype=np.int32));m.polygons.foreach_set('loop_total',np.full(len(t),3,np.int32));m.update(calc_edges=True);bad=m.validate(verbose=False)
    u=m.uv_layers.new(name='UVMap');u.data.foreach_set('uv',g.U[t.reshape(-1)].reshape(-1).astype(np.float32))
    c=m.color_attributes.new('Col','FLOAT_COLOR','POINT');c.data.foreach_set('color',np.c_[g.C,np.ones(n)].reshape(-1).astype(np.float32))
    c=m.color_attributes.new('Met','FLOAT_COLOR','POINT');c.data.foreach_set('color',np.c_[g.M,g.M,g.M,np.ones(n)].reshape(-1).astype(np.float32))
    m.polygons.foreach_set('use_smooth',np.ones(len(t),bool))
    if g.N is not None: m.normals_split_custom_set_from_vertices(Z(g.N).tolist())
    m.materials.append(mat);o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o);return o
def mat(name,col=None,nr=None,mul=1.,alpha=False,rough=.8,sss=0):
    M=bpy.data.materials.new(name);M.use_nodes=True;N=M.node_tree.nodes;L=M.node_tree.links;b=N['Principled BSDF'];a=N.new('ShaderNodeVertexColor');a.layer_name='Col'
    if col:
        i=N.new('ShaderNodeTexImage');i.image=bpy.data.images.load(col,check_existing=True);x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;L.new(i.outputs[0],x.inputs[6]);L.new(a.outputs[0],x.inputs[7]);c=x.outputs[2]
        if mul!=1:
            y=N.new('ShaderNodeMix');y.data_type='RGBA';y.blend_type='MULTIPLY';y.clamp_result=False;y.inputs[0].default_value=1;L.new(c,y.inputs[6]);y.inputs[7].default_value=(mul,mul,mul,1);c=y.outputs[2]
        L.new(c,b.inputs['Base Color'])
        if alpha: L.new(i.outputs[1],b.inputs['Alpha'])
    else: L.new(a.outputs[0],b.inputs['Base Color'])
    if nr:
        i=N.new('ShaderNodeTexImage');i.image=bpy.data.images.load(nr,check_existing=True);i.image.colorspace_settings.name='Non-Color';s=N.new('ShaderNodeSeparateColor');L.new(i.outputs[0],s.inputs[0]);q=N.new('ShaderNodeCombineColor');L.new(s.outputs[0],q.inputs[0]);L.new(s.outputs[1],q.inputs[1]);q.inputs[2].default_value=.9;n=N.new('ShaderNodeNormalMap');L.new(q.outputs[0],n.inputs['Color']);L.new(n.outputs[0],b.inputs['Normal']);L.new(s.outputs[2],b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value=rough
    k=N.new('ShaderNodeVertexColor');k.layer_name='Met';L.new(k.outputs[0],b.inputs['Metallic'])
    return M
def setup(w=960,h=640,spp=32,sun=(.5,.55,.6),sky=.9,se=3.2):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=spp;s.cycles.use_denoising=True
    try: s.cycles.denoiser='OPENIMAGEDENOISE'
    except Exception: pass
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.threads_mode='AUTO';s.view_settings.view_transform='AgX'
    W=bpy.data.worlds.new('w');s.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.62,.74,1,1);W.node_tree.nodes['Background'].inputs[1].default_value=sky
    l=bpy.data.lights.new('sun','SUN');l.energy=se;l.angle=.01;l.color=(1,.9,.75);o=bpy.data.objects.new('sun',l);s.collection.objects.link(o)
    from mathutils import Vector
    d=Vector((sun[0],-sun[2],sun[1]));o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return s
def shot(cam,to,f,fov=45):
    from mathutils import Vector
    import math
    s=bpy.context.scene;c=bpy.data.cameras.new('c');c.angle=math.radians(fov);c.clip_start=.01;o=bpy.data.objects.new('c',c);s.collection.objects.link(o);a=Vector((cam[0],-cam[2],cam[1]));b=Vector((to[0],-to[2],to[1]));o.location=a;o.rotation_euler=(b-a).to_track_quat('-Z','Y').to_euler();s.camera=o
    s.render.filepath=f;s.render.image_settings.file_format='JPEG' if f.endswith('jpg') else 'PNG';bpy.ops.render.render(write_still=True)
def ground(y=0,c=(.35,.32,.26),r=20):
    from geo import G
    return G([[-r,y,-r],[r,y,-r],[r,y,r],[-r,y,r]],[[0,0]]*4,[[0,2,1],[0,3,2]],c)
