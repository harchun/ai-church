import sys;sys.path.insert(0,'/home/claude/farm')
import pickle,bpy
from geo import *
import pv
from pv import *
O='/home/claude/farm/out/'
def wallmat():
    M=mat('S',O+'h_stone.webp',O+'h_stone_n.webp');N=M.node_tree.nodes;L=M.node_tree.links;b=N['Principled BSDF'];src=b.inputs['Base Color'].links[0].from_socket
    M2=N.new('ShaderNodeTexImage');M2.image=bpy.data.images.load(O+'h_plas.webp');a=[n for n in N if n.type=='VERTEX_COLOR' and n.layer_name=='Col'][0];k=[n for n in N if n.type=='VERTEX_COLOR' and n.layer_name=='Met'][0]
    for l in list(b.inputs['Metallic'].links): L.remove(l)
    b.inputs['Metallic'].default_value=0
    x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;L.new(M2.outputs[0],x.inputs[6]);x.inputs[7].default_value=(1.25,1.10,.86,1);x.clamp_result=False
    y=N.new('ShaderNodeMix');y.data_type='RGBA';y.blend_type='MULTIPLY';y.inputs[0].default_value=1;L.new(x.outputs[2],y.inputs[6]);L.new(a.outputs[0],y.inputs[7])
    n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=7;n.inputs['Detail'].default_value=6;g=N.new('ShaderNodeNewGeometry');L.new(g.outputs['Position'],n.inputs['Vector'])
    m=N.new('ShaderNodeMath');m.operation='MULTIPLY_ADD';L.new(n.outputs[0],m.inputs[0]);m.inputs[1].default_value=.9;m.inputs[2].default_value=-.45;s=N.new('ShaderNodeMath');s.operation='ADD';L.new(m.outputs[0],s.inputs[0]);L.new(k.outputs[0],s.inputs[1]);r=N.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';L.new(s.outputs[0],r.inputs[0]);r.inputs[1].default_value=.47;r.inputs[2].default_value=.53
    z=N.new('ShaderNodeMix');z.data_type='RGBA';L.new(r.outputs[0],z.inputs[0]);L.new(src,z.inputs[6]);L.new(y.outputs[2],z.inputs[7]);L.new(z.outputs[2],b.inputs['Base Color']);return M
def scene(files,skip=(),w=1280,h=720,spp=48,**k):
    bpy.ops.wm.read_factory_settings(use_empty=True);setup(w,h,spp,**k);MT={'S':wallmat(),'F':mat('F',O+'h_floor.webp',O+'h_floor_n.webp'),'W':mat('W',O+'h_wood.webp',O+'h_wood_n.webp'),'A':mat('A',O+'farm.png',O+'farm_n.png')};MT['til']=MT['A'];RC=pickle.load(open(O+'props.pkl','rb'))['R']
    for f in files:
        for (n,m),(P,Nn,U,T,C,M) in pickle.load(open(O+f,'rb')).items():
            if n in skip: continue
            g=G(P,U,T,C,M,Nn)
            if m=='til': g.uv(RC['til'])
            mesh(n,g,MT[m])
    mesh('g',ground(0,(.20,.17,.10),30),mat('gr'));return MT
if __name__=='__main__':
    LOC='df,dg,dk,sh,sn,dp,f2l'.split(',');MESS='j0,j1,j2,j3,j4,j5,hc,rb,tb,th'.split(',');TIDY='f0,f1,f2,f3,f4,f5,f6,hl,rn,tn'.split(',')
    v=sys.argv[1];st=sys.argv[2];scene(['house1.pkl'],LOC+(TIDY if st=='mess' else MESS),sun=(-.68,.63,.374),sky=.8 if v=='out' else 1.6,se=4 if v=='out' else 7,spp=40)
    if st!='mess':
        l=bpy.data.lights.new('f','POINT');l.energy=60;l.color=(1,.5,.2);l.shadow_soft_size=.12;o=bpy.data.objects.new('f',l);o.location=(1.3,1.95,.45);bpy.context.scene.collection.objects.link(o)
    C={'out':((-5.5,1.9,9.5),(-.2,1.7,0),52),'out2':((6.5,2.4,-8.5),(.2,1.9,0),52),'in':((-1.6,1.75,2.3),(.7,1.15,-1.6),80),'in2':((1.9,1.78,-1.8),(-1.9,1.3,1.7),82),'in3':((-2.9,1.75,1.9),(2.4,.9,-1.2),80)}[v]
    shot(*C[:2],f'/tmp/h_{v}_{st}.jpg',C[2])
