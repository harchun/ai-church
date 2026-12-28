import sys;sys.path[:0]=['/home/claude/statue','/home/claude/cg']
from cyc import *
Z=np.load('/home/claude/cg/coin.npz');H,Tm,Om,B=Z['H'],Z['T'],Z['O'],Z['B'];n=H.shape[0];st=arg('st',1)
H=H[::st,::st];Tm=Tm[::st,::st];Om=Om[::st,::st];r=Z['r'][::st,::st];n=H.shape[0]
reset()
Y,X=np.mgrid[0:n,0:n];x=(X+.5)/n*2-1;y=1-(Y+.5)/n*2;k=1.0;edge=np.clip((r-.965)/.035,0,1);z=H*1.0-(edge**2)*.05
V=np.stack([x,y,z],-1).reshape(-1,3);id=np.arange(n*n).reshape(n,n);F=np.stack([id[:-1,:-1],id[1:,:-1],id[1:,1:],id[:-1,1:]],-1).reshape(-1,4);ok=(r.reshape(-1)[F]<1.0).all(1);F=F[ok]
def attr(o,name,v):
    a=o.data.attributes.new(name,'FLOAT','POINT');a.data.foreach_set('value',v.astype(np.float32).ravel())
m,t,b=nodes('coin');N=t.nodes;L=t.links
def at(n): q=N.new('ShaderNodeAttribute');q.attribute_name=n;return q.outputs['Fac']
def mix(f,a,bb,ty='RGBA'):
    q=N.new('ShaderNodeMix');q.data_type=ty;i=(6,7) if ty=='RGBA' else (2,3)
    L.new(f,q.inputs[0]) if not isinstance(f,float) else setattr(q.inputs[0],'default_value',f)
    for s_,v in zip(i,(a,bb)):
        if hasattr(v,'node'): L.new(v,q.inputs[s_])
        else: q.inputs[s_].default_value=v
    return q.outputs[2 if ty=='RGBA' else 0]
ao=N.new('ShaderNodeAmbientOcclusion');ao.samples=6;ao.inputs['Distance'].default_value=.07;pw=N.new('ShaderNodeMath');pw.operation='POWER';pw.inputs[1].default_value=1.8;L.new(ao.outputs['AO'],pw.inputs[0])
tc=N.new('ShaderNodeTexCoord');nz=N.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=7;nz.inputs['Detail'].default_value=9;nz.inputs['Roughness'].default_value=.65;L.new(tc.outputs['Object'],nz.inputs['Vector']);rp=N.new('ShaderNodeMapRange');rp.inputs[1].default_value=.38;rp.inputs[2].default_value=.66;L.new(nz.outputs[0],rp.inputs[0])
# 底：發黑的古銅；花紋：老金；字：亮金（上淺下深）
sep=N.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['Object'],sep.inputs[0]);gr=N.new('ShaderNodeMapRange');gr.inputs[1].default_value=-.62;gr.inputs[2].default_value=.60;L.new(sep.outputs[1],gr.inputs[0])
fld=mix(rp.outputs[0],(.030,.024,.020,1),(.085,.060,.042,1));orn=mix(rp.outputs[0],(.42,.26,.115,1),(.78,.54,.27,1));orn=mix(pw.outputs[0],(.030,.018,.010,1),orn)
txt=mix(gr.outputs[0],(.95,.52,.17,1),(1.,.93,.80,1))
c=mix(at('O'),fld,orn);c=mix(at('T'),c,txt);L.new(c,b.inputs['Base Color']);b.inputs['Metallic'].default_value=1
ro=mix(at('O'),.52,.36,'FLOAT');ro=mix(at('T'),ro,.24,'FLOAT');L.new(ro,b.inputs['Roughness'])
f=N.new('ShaderNodeTexNoise');f.inputs['Scale'].default_value=70;f.inputs['Detail'].default_value=6;L.new(tc.outputs['Object'],f.inputs['Vector']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.22;bp.inputs['Distance'].default_value=.006;sb=N.new('ShaderNodeMath');sb.operation='SUBTRACT';sb.inputs[0].default_value=1;L.new(at('T'),sb.inputs[1]);ml=N.new('ShaderNodeMath');ml.operation='MULTIPLY';L.new(sb.outputs[0],ml.inputs[0]);L.new(f.outputs[0],ml.inputs[1]);L.new(ml.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
o=mesh('coin',V,F,m,conv=False);attr(o,'T',Tm);attr(o,'O',Om)
bpy.ops.mesh.primitive_cylinder_add(radius=.985,depth=.08,location=(0,0,-.075),vertices=200);s=bpy.context.object;s.data.materials.append(m)
world((.05,.05,.06),1.)
def softbox(loc,sx,sy,p,c): area(loc,(0,0,0),sx,p,c,size_y=sy)
softbox((-1.5,2.7,2.6),2.6,.8,150,(1.,.93,.82));softbox((2.9,.6,2.0),.7,2.4,80,(1.,.78,.50));softbox((-3.0,-.4,1.7),.6,2.2,55,(.70,.82,1.));softbox((.3,-3.1,1.5),2.4,.5,46,(1.,.62,.28));softbox((0,0,5.),1.6,1.6,20,(1.,.95,.9))
bpy.ops.object.camera_add(location=(0,0,6));cm=bpy.context.object;cm.data.type='ORTHO';cm.data.ortho_scale=2.06;bpy.context.scene.camera=cm
render(arg('out','/tmp/lk/coin.png'),arg('W',700),arg('W',700),arg('S',48),look='AgX - Medium High Contrast',exposure=arg('ex',.2))
