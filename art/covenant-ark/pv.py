import bpy,sys,math,numpy as np
from mathutils import Vector
def go(meshes,out,views,res=(560,600),c=(0,0,.2),lens=70,samples=20,gold=True):
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
    m=bpy.data.materials.new('g');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(1,.70,.28,1);b.inputs['Metallic'].default_value=.75 if gold else 0;b.inputs['Roughness'].default_value=.34
    for v,f in meshes:
        me=bpy.data.meshes.new('m');me.vertices.add(len(v));me.vertices.foreach_set('co',np.asarray(v,np.float32).ravel());me.loops.add(len(f)*3);me.loops.foreach_set('vertex_index',np.asarray(f,np.int32).ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,len(f)*3,3,dtype=np.int32));me.update();me.validate();me.shade_smooth()
        o=bpy.data.objects.new('m',me);me.materials.append(m);sc.collection.objects.link(o)
    sc.render.engine='CYCLES';sc.cycles.samples=samples;sc.render.resolution_x,sc.render.resolution_y=res;sc.view_settings.view_transform='Standard'
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;nt=w.node_tree;g=nt.nodes.new('ShaderNodeTexGradient');tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,1.5708,0);cr=nt.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=(1.1,1.0,.85,1);cr.color_ramp.elements[1].color=(.05,.035,.02,1)
    mp.inputs['Location'].default_value=(.5,0,0);nt.links.new(tc.outputs['Generated'],mp.inputs[0]);nt.links.new(mp.outputs[0],g.inputs[0]);nt.links.new(g.outputs[0],cr.inputs[0]);nt.links.new(cr.outputs[0],nt.nodes['Background'].inputs[0])
    l=bpy.data.objects.new('l',bpy.data.lights.new('l','AREA'));l.data.energy=9;l.data.size=.5;l.location=(.9,.6,1.2);l.rotation_euler=(Vector(c)-l.location).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(l)
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.lens=lens;cam.data.clip_start=.01
    from PIL import Image
    ims=[]
    for i,(p,t) in enumerate(views):
        cam.location=p;cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'/tmp/pv{i}.png';bpy.ops.render.render(write_still=True);ims.append(Image.open(f'/tmp/pv{i}.png').convert('RGB'))
    W=Image.new('RGB',(sum(i.width for i in ims),ims[0].height));x=0
    for i in ims: W.paste(i,(x,0));x+=i.width
    W.save(out)
