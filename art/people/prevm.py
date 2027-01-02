import bpy,numpy as np,sys
from prev import reset,shot
from PIL import Image
def load(n,dx=0):
    d=np.load(f'{n}_m.npz');V=d['V'];X=np.c_[V[:,0]+dx,-V[:,2],V[:,1]];m=bpy.data.meshes.new(n);m.from_pydata(X.tolist(),[],d['T'].tolist());m.update();U=m.uv_layers.new();u=d['U'][d['T'].ravel()].copy();u[:,1]=1-u[:,1];U.data.foreach_set('uv',u.astype(np.float32).ravel());c=m.color_attributes.new('c','FLOAT_COLOR','POINT');c.data.foreach_set('color',np.c_[d['C'],np.ones(len(V))].astype(np.float32).ravel());m.polygons.foreach_set('use_smooth',[True]*len(m.polygons));N=d['N'];m.normals_split_custom_set_from_vertices(np.c_[N[:,0],-N[:,2],N[:,1]].tolist())
    mt=bpy.data.materials.new(n);mt.use_nodes=True;nt=mt.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.75;t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f'{n}_c.png' if 0 else __import__('os').path.abspath(f'{n}_c.png'));a=nt.nodes.new('ShaderNodeVertexColor');a.layer_name='c';mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;nt.links.new(t.outputs[0],mx.inputs[6]);nt.links.new(a.outputs[0],mx.inputs[7]);nt.links.new(mx.outputs[2],b.inputs['Base Color']);mth=nt.nodes.new('ShaderNodeMath');mth.operation='GREATER_THAN';mth.inputs[1].default_value=.45;nt.links.new(t.outputs[1],mth.inputs[0]);nt.links.new(mth.outputs[0],b.inputs['Alpha'])
    k=nt.nodes.new('ShaderNodeTexImage');k.image=bpy.data.images.load(__import__('os').path.abspath(f'{n}_n.png'));k.image.colorspace_settings.name='Non-Color';q=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(k.outputs[0],q.inputs[1]);nt.links.new(q.outputs[0],b.inputs['Normal']);m.materials.append(mt);o=bpy.data.objects.new(n,m);bpy.context.scene.collection.objects.link(o);return o,V
def face(ns,out):
    H=[]
    for n in ns:
        reset();bpy.context.scene.cycles.samples=32;o,V=load(n);h=V[:,1].max();P=[]
        for i,e in enumerate(((.0,h-.12,.95),(.62,h-.10,.72),(-.95,h-.05,.05))): shot(f'q{i}.png',(0,h-.15,.05),e,560,640,75);P.append(Image.open(f'q{i}.png').convert('RGB'))
        r=Image.new('RGB',(1680,640));[r.paste(p,(i*560,0)) for i,p in enumerate(P)];H.append(r)
    o=Image.new('RGB',(1680,640*len(H)));[o.paste(r,(0,i*640)) for i,r in enumerate(H)];o.save(out,quality=90) # FACE
def chest(n,out):
    reset();bpy.context.scene.cycles.samples=24;o,V=load(n);h=1.62;P=[]
    for i,e in enumerate(((.0,h-.10,1.35),(.9,h+.10,.95),(-.9,h+.15,-1.0))): shot(f'q{i}.png',(0,h-.22,.02),e,620,620,60);P.append(Image.open(f'q{i}.png').convert('RGB'))
    r=Image.new('RGB',(1860,620));[r.paste(p,(i*620,0)) for i,p in enumerate(P)];r.save(out,quality=92) # --chest
def go(ns,out):
    H=[]
    for n in ns:
        reset();bpy.context.scene.cycles.samples=24;o,V=load(n);h=V[:,1].max();P=[]
        for i,(at,e,w,hh,f) in enumerate(((( 0,h*.5,0),(.0,1.35,4.4),380,760,66),((0,h*.5,0),(2.9,1.4,3.1),380,760,66),((0,h*.5,0),(-1.8,1.5,-3.9),380,760,66),((0,h-.17,.05),(.38,h-.12,1.25),560,760,70))): shot(f'q{i}.png',at,e,w,hh,f);P.append(Image.open(f'q{i}.png').convert('RGB'))
        r=Image.new('RGB',(sum(p.width for p in P),760));x=0
        for p in P: r.paste(p,(x,0));x+=p.width
        H.append(r)
    o=Image.new('RGB',(H[0].width,760*len(H)));[o.paste(r,(0,i*760)) for i,r in enumerate(H)];o.save(out,quality=90)
if __name__=='__main__': chest(sys.argv[2],'/tmp/chest.jpg') if sys.argv[1]=='chest' else (face if sys.argv[1][0]=='f' else go)(sys.argv[2:],sys.argv[1])
