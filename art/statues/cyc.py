import bpy,numpy as np,sys,math,time
from mathutils import Vector
def arg(k,d):
    a=[x for x in sys.argv if x.startswith(k+'=')];return type(d)(a[0].split('=',1)[1]) if a else d
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.render.threads_mode='AUTO';return s
def mesh(n,V,F,mat,smooth=True,conv=True,ang=None):
    V=np.asarray(V,np.float32);F=np.asarray(F,np.int32)
    if conv: V=np.stack([V[:,0],-V[:,2],V[:,1]],1)
    m=bpy.data.meshes.new(n);k=F.shape[1];m.vertices.add(len(V));m.vertices.foreach_set('co',V.ravel());m.loops.add(F.size);m.loops.foreach_set('vertex_index',F.ravel());m.polygons.add(len(F));m.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32));m.update(calc_edges=True);m.validate()
    m.polygons.foreach_set('use_smooth',np.full(len(m.polygons),bool(smooth)))
    o=bpy.data.objects.new(n,m);bpy.context.scene.collection.objects.link(o);m.materials.append(mat)
    if ang is not None:
        bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang));o.select_set(False)
    return o
def nodes(n):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes.get('Principled BSDF');return m,t,b
def marble(col=(.78,.73,.66),dirt=(.17,.13,.095),rough=.42,vein=.5,scale=1.,dist=.06):
    m,t,b=nodes('marble');N=t.nodes;L=t.links
    tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(scale,)*3;L.new(tc.outputs['Object'],mp.inputs['Vector'])
    w=N.new('ShaderNodeTexNoise');w.inputs['Scale'].default_value=3.1;w.inputs['Detail'].default_value=9;w.inputs['Roughness'].default_value=.62;w.inputs['Distortion'].default_value=1.7;L.new(mp.outputs[0],w.inputs['Vector'])
    r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.46;e[0].color=(1,1,1,1);e[1].position=.54;e[1].color=(1,1,1,1);k=r.color_ramp.elements.new(.5);k.color=(1-vein*.55,1-vein*.52,1-vein*.46,1);L.new(w.outputs['Fac'] if 'Fac' in w.outputs else w.outputs[0],r.inputs[0])
    c=N.new('ShaderNodeMix');c.data_type='RGBA';c.blend_type='MULTIPLY';c.inputs[0].default_value=1;c.inputs[6].default_value=(*col,1);L.new(r.outputs[0],c.inputs[7])
    ao=N.new('ShaderNodeAmbientOcclusion');ao.samples=3;ao.inputs['Distance'].default_value=dist
    g=N.new('ShaderNodeMath');g.operation='POWER';g.inputs[1].default_value=1.7;L.new(ao.outputs['AO'],g.inputs[0])
    d=N.new('ShaderNodeMix');d.data_type='RGBA';d.inputs[6].default_value=(*dirt,1);L.new(g.outputs[0],d.inputs[0]);L.new(c.outputs[2],d.inputs[7]);L.new(d.outputs[2],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=rough;b.inputs['Subsurface Weight'].default_value=.18;b.inputs['Subsurface Radius'].default_value=(1.,.62,.38);b.inputs['Subsurface Scale'].default_value=.012;b.inputs['Specular IOR Level'].default_value=.5
    f=N.new('ShaderNodeTexNoise');f.inputs['Scale'].default_value=120;f.inputs['Detail'].default_value=4;L.new(mp.outputs[0],f.inputs['Vector']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.10;bp.inputs['Distance'].default_value=.004;L.new(f.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    return m
def gold(col=(1.,.70,.29),rough=.26,dirt=(.10,.05,.02),dist=.03,name='gold',bump=.12):
    m,t,b=nodes(name);N=t.nodes;L=t.links;b.inputs['Metallic'].default_value=1
    tc=N.new('ShaderNodeTexCoord');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=26;n.inputs['Detail'].default_value=7;L.new(tc.outputs['Object'],n.inputs['Vector'])
    mr=N.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=.3;mr.inputs['From Max'].default_value=.7;mr.inputs['To Min'].default_value=rough*.7;mr.inputs['To Max'].default_value=rough*1.6;L.new(n.outputs[0],mr.inputs[0]);L.new(mr.outputs[0],b.inputs['Roughness'])
    ao=N.new('ShaderNodeAmbientOcclusion');ao.samples=3;ao.inputs['Distance'].default_value=dist;g=N.new('ShaderNodeMath');g.operation='POWER';g.inputs[1].default_value=1.5;L.new(ao.outputs['AO'],g.inputs[0])
    d=N.new('ShaderNodeMix');d.data_type='RGBA';d.inputs[6].default_value=(*dirt,1);d.inputs[7].default_value=(*col,1);L.new(g.outputs[0],d.inputs[0]);L.new(d.outputs[2],b.inputs['Base Color'])
    f=N.new('ShaderNodeTexNoise');f.inputs['Scale'].default_value=60;f.inputs['Detail'].default_value=5;L.new(tc.outputs['Object'],f.inputs['Vector']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.003;L.new(f.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    return m
def area(loc,to,size,power,col=(1,1,1),size_y=None):
    d=bpy.data.lights.new('a','AREA');d.energy=power;d.color=col;d.size=size
    if size_y: d.shape='RECTANGLE';d.size_y=size_y
    o=bpy.data.objects.new('a',d);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def world(col=(.02,.022,.03),s=1.):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(*col,1);b.inputs[1].default_value=s;return w
def camera(loc,to,lens=85,sx=36,shift=(0,0),dof=None):
    c=bpy.data.cameras.new('c');c.lens=lens;c.sensor_width=sx;c.shift_x,c.shift_y=shift;o=bpy.data.objects.new('c',c);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();bpy.context.scene.camera=o
    if dof: c.dof.use_dof=True;c.dof.focus_distance=dof[0];c.dof.aperture_fstop=dof[1]
    return o
def render(out,W,H,spp=64,transparent=True,look='AgX - Medium High Contrast',exposure=0.,bounces=6):
    s=bpy.context.scene;r=s.render;r.resolution_x=W;r.resolution_y=H;r.resolution_percentage=100;r.film_transparent=transparent;c=s.cycles;c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.02;c.max_bounces=bounces;c.diffuse_bounces=3;c.glossy_bounces=4;c.transmission_bounces=4;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=4
    try: c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE'
    except Exception as e: print('denoise',e)
    s.view_settings.view_transform='AgX'
    try: s.view_settings.look=look
    except Exception as e: print(e)
    s.view_settings.exposure=exposure;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA' if transparent else 'RGB';r.filepath=out;t=time.time();bpy.ops.render.render(write_still=True);print(out,W,H,spp,'%.0fs'%(time.time()-t),flush=True)
