"""麥穗：先做成一粒粒的模型，再從正面拍成貼圖（顏色、法線、透明）"""
import sys;sys.path.insert(0,'/home/claude/farm')
import bpy,math
from geo import *
from pv import mesh
from PIL import Image
R=np.random.default_rng(5)
def grain(L,w,tip): 
    t=np.linspace(0,1,8);r=w*np.sin(np.pi*np.clip(t*.94+.04,0,1))**.72*(1-.28*t);g=lathe(np.stack([np.maximum(r,1e-5),t*L],1),9);return g
def ear(kind):
    g=G();n=20 if kind=='whe' else 24;H=.088 if kind=='whe' else .080
    for i in range(n):
        s=1 if i%2 else -1;y=H*i/n*.94;k=.72+.28*np.sin(np.pi*min(1,i/n*1.15+.08));tw=.18*np.sin(i*.9)
        for j,(a,b) in enumerate(((.34,0),(.30,.9),(.30,-.9),(.22,1.55*s),(.22,-1.55*s)) if kind=='whe' else ((.17,0),(.17,1.05),(.17,-1.05),(.13,1.57*s),(.13,-1.57*s))):
            L=(.0125 if kind=='whe' else .0115)*k;q=grain(L,(.0026 if kind=='whe' else .0024)*k,0);q.P[:,0]*=1.15;q.col(np.array([1.,.86,.60])*(.78+.36*R.random())*(1-.25*(q.P[:,1:2]/L<.25)))
            if kind=='whe': aw=tube([[0,L*.96,0],[0,L*1.25,.0004],[.0005,L*(1.5+.5*R.random()),.0008]],[.00045,.0003,.0001],4);aw.col([1.,.84,.55]);q.add(aw)
            else: l=.075+.045*R.random();c=.05*R.normal()+s*a*.55;aw=tube([[0,L*.95,0],[c*l*.45,L+l*.5,.001],[c*l,L+l,.002]],[.00055,.0004,.00012],4);aw.col([1.,.82,.50]);q.add(aw)
            q.tf(RY(-b*s+tw if j>2 else b*s*.55+tw)@RZ(-s*a)@RX(0 if j>2 else .28*b),(s*.0026*(0 if j>2 else 1),y+(.0022 if j>2 else 0),0));g.add(q)
    g.add(tube([[0,-.012,0],[0,H,0]],.0012,6).col([.9,.8,.5]));return g.norms(70)
def rend(kind,w,h,y0,hh):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=64;s.render.film_transparent=True;s.render.resolution_x=w;s.render.resolution_y=h;s.view_settings.view_transform='Raw';s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='32';s.render.image_settings.color_mode='RGBA'
    W=bpy.data.worlds.new('w');s.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
    g=ear(kind);print(kind,len(g.T));m=bpy.data.materials.new('m');m.use_nodes=True;n=m.node_tree.nodes;n.clear();L=m.node_tree.links;a=n.new('ShaderNodeVertexColor');a.layer_name='Col';d=n.new('ShaderNodeBsdfDiffuse');o=n.new('ShaderNodeOutputMaterial');L.new(a.outputs[0],d.inputs[0]);L.new(d.outputs[0],o.inputs[0]);ob=mesh('e',g,m)
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=max(hh,hh*w/h);q=bpy.data.objects.new('c',c);s.collection.objects.link(q);q.location=(0,-1,y0+hh/2);q.rotation_euler=(math.pi/2,0,0);s.camera=q
    def go(f): s.render.filepath=f;bpy.ops.render.render(write_still=True);im=bpy.data.images.load(f);im.colorspace_settings.name='Non-Color';p=np.array(im.pixels[:]).reshape(h,w,4)[::-1];return p
    A=go('/tmp/e1.exr');n.clear();ge=n.new('ShaderNodeNewGeometry');vt=n.new('ShaderNodeVectorTransform');vt.vector_type='NORMAL';vt.convert_from='WORLD';vt.convert_to='CAMERA';ma=n.new('ShaderNodeVectorMath');ma.operation='MULTIPLY_ADD';ma.inputs[1].default_value=(.5,.5,-.5);ma.inputs[2].default_value=(.5,.5,.5);em=n.new('ShaderNodeEmission');o=n.new('ShaderNodeOutputMaterial');L=m.node_tree.links;L.new(ge.outputs['Normal'],vt.inputs[0]);L.new(vt.outputs[0],ma.inputs[0]);L.new(ma.outputs[0],em.inputs[0]);L.new(em.outputs[0],o.inputs[0]);B=go('/tmp/e2.exr');return A,B
if __name__=='__main__':
    for k,w,h,y0,hh in (('whe',160,448,-.008,.118),('bar',224,640,-.008,.215)):
        A,B=rend(k,w,h,y0,hh);al=A[...,3:4];c=A[...,:3]/np.maximum(al,1e-3);n=B[...,:3]/np.maximum(al,1e-3);print(c[al[...,0]>.5].mean(0),n[al[...,0]>.5].mean(0));np.savez(f'out/ear_{k}.npz',c=c,n=n,a=al[...,0],w=hh*w/h,h=hh,y0=y0)
        im=Image.fromarray((np.clip(c*.8,0,1)**.45*255).astype(np.uint8)).convert('RGBA');im.putalpha(Image.fromarray((np.clip(al[...,0],0,1)*255).astype(np.uint8)));bg=Image.new('RGB',(w*2,h),(70,90,120));bg.paste(im,(0,0),im);bg.paste(Image.fromarray((np.clip(n,0,1)*255).astype(np.uint8)),(w,0));bg.save(f'/tmp/ear_{k}.png')
