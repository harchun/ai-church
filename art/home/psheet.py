import sys;sys.path.insert(0,'/home/claude/farm')
import pickle,bpy
from geo import *
from pv import *
D=pickle.load(open('out/plants.pkl','rb'))['P'];names=sys.argv[2].split(',');C=int(sys.argv[3]);n=len(names);RW=-(-n//C)
bpy.ops.wm.read_factory_settings(use_empty=True);W=1800;setup(W,int(W*.62*RW/C*1.6),48,sky=.9,se=3.5,sun=(-.5,.7,.55));m=mat('a','/home/claude/farm/out/plant.png','/home/claude/farm/out/plant_n.png',alpha=True);so=mat('s','/home/claude/farm/out/h_soil.webp',None);
for i,k in enumerate(names):
    P,N,U,T,c,M=D[k];g=G(P,U,T,np.minimum(c,2),M*0,N);g.P=g.P+[(i%C)*1.5,0,(i//C)*2.6];mesh(k,g,m)
g=ground(0,(.5,.36,.22),40);g.U=g.P[:,[0,2]]/1.4;mesh('g',g,so)
import math
from mathutils import Vector
s=bpy.context.scene;c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=C*1.5;o=bpy.data.objects.new('c',c);s.collection.objects.link(o);ct=Vector(((C-1)*.75,-(RW-1)*1.3-.0,.35));d=Vector((0,-1,.62)).normalized();o.location=ct+d*12;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();s.camera=o;s.render.filepath=sys.argv[1];s.render.image_settings.file_format='JPEG';bpy.ops.render.render(write_still=True)
