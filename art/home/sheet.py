"""道具總覽"""
import sys;sys.path.insert(0,'/home/claude/farm')
import pickle,bpy
from geo import *
from pv import *
D=pickle.load(open('out/props.pkl','rb'))['P'];names=sys.argv[2:] or sorted(D)
bpy.ops.wm.read_factory_settings(use_empty=True);n=len(names);C=int(np.ceil(np.sqrt(n*1.8)));R=-(-n//C);W=1800;setup(W,int(W*R/C),40,sky=1.0,se=3.5);m=mat('a','/home/claude/farm/out/farm.png','/home/claude/farm/out/farm_n.png')
for i,k in enumerate(names):
    P,N,U,T,c,M=D[k];g=G(P,U,T,c,M,N);a,b=P.min(0),P.max(0);s=.86/max(np.ptp(P,0));g.P=(g.P-(a+b)/2);g.tf(RX(.42)@RY(.6),(0,0,0),s);g.P+=[i%C,-(i//C),0];mesh(k,g,m)
import math
s=bpy.context.scene;c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=C;o=bpy.data.objects.new('c',c);s.collection.objects.link(o);o.location=((C-1)/2,-20,-(R-1)/2);o.rotation_euler=(math.pi/2,0,0);s.camera=o;s.render.filepath=sys.argv[1];s.render.image_settings.file_format='JPEG';bpy.ops.render.render(write_still=True);print(names,C)
