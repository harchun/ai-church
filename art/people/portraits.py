"""九位村民的人像：python3 portraits.py → site/a/face.webp（每張 160×160，左到右照 83g-village.js 裡 VLG 的順序）"""
import bpy,numpy as np,math,sys
from mathutils import Vector
from PIL import Image
from prev import reset
from prevm import load
O='/home/claude/ai-church/site/a/';Z=160
L=(('naomi',.34),('pilgrim4',-.34),('pilgrim2',.3),('jesse',-.3),('susanna',.36),('abigail',-.36),('asaph',.3),('simeon',-.32),('pilgrim5',.3))
def area(s,at,eye,e,size,col):
    l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=size;l.color=col;o=bpy.data.objects.new('a',l);p=Vector((eye[0],-eye[2],eye[1]));o.location=p;o.rotation_euler=(Vector((at[0],-at[2],at[1]))-p).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(o)
def one(n,a,f):
    s=reset();s.cycles.samples=64;s.render.film_transparent=True;[bpy.data.objects.remove(o) for o in list(s.objects)];s.view_settings.view_transform='Standard'
    b=s.world.node_tree.nodes['Background'];b.inputs[0].default_value=(.62,.72,1,1);b.inputs[1].default_value=.42
    o,V=load(n);h=V[:,1].max();at=(0,h-.155,.03);k=math.copysign(1,a)
    area(s,at,(k*-1.3,h+.35,1.5),46,.9,(1,.86,.68));area(s,at,(k*1.5,h-.1,1.2),14,1.2,(.8,.88,1));area(s,at,(k*1.2,h+.5,-1.3),44,.7,(1,.9,.75))
    c=bpy.data.cameras.new('c');c.lens=150;q=bpy.data.objects.new('c',c);s.collection.objects.link(q);e=(math.sin(a)*1.62,h-.1,math.cos(a)*1.62);p=Vector((e[0],-e[2],e[1]));q.location=p;q.rotation_euler=(Vector((at[0],-at[2],at[1]))-p).to_track_quat('-Z','Y').to_euler();s.camera=q
    s.render.resolution_x=s.render.resolution_y=480;s.render.filepath=f;s.render.image_settings.color_mode='RGBA';bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    yy,xx=np.mgrid[0:480,0:480]/479.;r=np.clip(np.hypot(xx-.5,yy-.42)/.75,0,1)[...,None];bg=np.array((104,92,86))*(1-r)+np.array((28,34,66))*r;B=Image.fromarray(bg.astype(np.uint8)).convert('RGBA');W=Image.new('RGB',(Z*len(L),Z))
    for i,(n,a) in enumerate(L):
        if n not in sys.argv[1:] and len(sys.argv)>1: pass
        else: one(n,a,f'pt_{n}.png')
        q=B.copy();q.alpha_composite(Image.open(f'pt_{n}.png').convert('RGBA'));W.paste(q.convert('RGB').resize((Z,Z),Image.LANCZOS),(i*Z,0))
    W.save(O+'face.webp',quality=84,method=6);W.save('/tmp/face.png')
