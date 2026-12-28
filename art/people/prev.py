import bpy,numpy as np,math
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=14;s.cycles.use_denoising=False;s.view_settings.view_transform='AgX' if 'AgX' in [v.name for v in s.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8
    l=bpy.data.lights.new('s','SUN');l.energy=3.2;l.angle=.05;o=bpy.data.objects.new('s',l);o.rotation_euler=(math.radians(48),0,math.radians(-38));s.collection.objects.link(o);return s
def mesh(name,V,F,col=(.8,.8,.8),uv=None,img=None,smooth=True,rough=.8):
    """V 為 y 向上的公尺座標"""
    m=bpy.data.meshes.new(name);X=np.c_[V[:,0],-V[:,2],V[:,1]];m.from_pydata(X.tolist(),[],[list(map(int,f)) for f in F]);m.update()
    if smooth: m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    mt=bpy.data.materials.new(name);mt.use_nodes=True;b=mt.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough
    if uv is not None and img is not None:
        U=m.uv_layers.new();U.data.foreach_set('uv',np.asarray(uv,np.float32).ravel());t=mt.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(img);mt.node_tree.links.new(t.outputs[0],b.inputs['Base Color'])
    m.materials.append(mt);o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o);return o
def shot(path,at,eye,w=500,h=700,f=50):
    from mathutils import Vector
    s=bpy.context.scene;c=bpy.data.cameras.new('c');c.lens=f;o=bpy.data.objects.new('c',c);s.collection.objects.link(o);e=Vector((eye[0],-eye[2],eye[1]));a=Vector((at[0],-at[2],at[1]));o.location=e;o.rotation_euler=(a-e).to_track_quat('-Z','Y').to_euler();s.camera=o;s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=path;bpy.ops.render.render(write_still=True);bpy.data.objects.remove(o)
