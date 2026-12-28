# 約櫃：遊戲裡的模型，用 Cycles 拍
import sys;sys.path[:0]=['/home/claude/statue','/home/claude/cg']
from cyc import *;from un import load
from PIL import Image
D=load('ark')['m']
def normalmap():
    p='/home/claude/cg/ark_nrm.png'
    import os
    if not os.path.exists(p):
        a=np.asarray(Image.open('/home/claude/church/a/ark_n.webp').convert('L'));h=a.shape[0]//3;x,y,c=a[:h],a[h:2*h],a[2*h:3*h];ex=(x-127.5)/127.5;ey=(y-127.5)/127.5;z=np.sqrt(np.clip(1-ex*ex-ey*ey,.05,1));Image.fromarray(np.dstack([x,y,np.uint8(z*127.5+127.5)]).astype(np.uint8)[::-1]).save(p);Image.fromarray(c[::-1]).save('/home/claude/cg/ark_cav.png')
    return p
def goldmat(kind):
    m,t,b=nodes('ark%d'%kind);N=t.nodes;L=t.links;b.inputs['Metallic'].default_value=1
    tc=N.new('ShaderNodeTexCoord');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=9;n.inputs['Detail'].default_value=8;L.new(tc.outputs['Object'],n.inputs['Vector']);mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=.3;mr.inputs[2].default_value=.7;mr.inputs[3].default_value=.13;mr.inputs[4].default_value=.30;L.new(n.outputs[0],mr.inputs[0]);L.new(mr.outputs[0],b.inputs['Roughness'])
    at=N.new('ShaderNodeAttribute');at.attribute_name='ao';ao=N.new('ShaderNodeAmbientOcclusion');ao.samples=4;ao.inputs['Distance'].default_value=.03;q=N.new('ShaderNodeMath');q.operation='MULTIPLY';L.new(at.outputs['Fac'],q.inputs[0]);L.new(ao.outputs['AO'],q.inputs[1]);w=N.new('ShaderNodeMath');w.operation='POWER';w.inputs[1].default_value=1.5
    uv=N.new('ShaderNodeUVMap');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(4,4,1);L.new(uv.outputs[0],mp.inputs[0])
    if kind==1:
        c=N.new('ShaderNodeTexImage');c.image=bpy.data.images.load('/home/claude/cg/ark_cav.png');c.image.colorspace_settings.name='Non-Color';L.new(mp.outputs[0],c.inputs[0]);e=N.new('ShaderNodeMath');e.operation='MULTIPLY';L.new(q.outputs[0],e.inputs[0]);L.new(c.outputs[0],e.inputs[1]);L.new(e.outputs[0],w.inputs[0])
        i=N.new('ShaderNodeTexImage');i.image=bpy.data.images.load(normalmap());i.image.colorspace_settings.name='Non-Color';L.new(mp.outputs[0],i.inputs[0]);nm=N.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=1.15;L.new(i.outputs[0],nm.inputs['Color']);L.new(nm.outputs[0],b.inputs['Normal'])
    else:
        L.new(q.outputs[0],w.inputs[0])
        if kind==2:
            s=N.new('ShaderNodeSeparateXYZ');L.new(mp.outputs[0],s.inputs[0]);g=lambda op,a,bb=None:(lambda k:(setattr(k,'operation',op),[ (L.new(v,k.inputs[j]) if hasattr(v,'node') else setattr(k.inputs[j],'default_value',v)) for j,v in enumerate((a,bb)) if v is not None],k.outputs[0])[-1])(N.new('ShaderNodeMath'))
            sx=g('ABSOLUTE',g('SUBTRACT',g('MULTIPLY',s.outputs[0],2.),1.));ph=g('MULTIPLY',g('SUBTRACT',g('MULTIPLY',s.outputs[1],100.),g('MULTIPLY',sx,7.)),3.6);h=g('SINE',ph);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.35;bp.inputs['Distance'].default_value=.0016;L.new(h,bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
        else:
            f=N.new('ShaderNodeTexNoise');f.inputs['Scale'].default_value=28;f.inputs['Detail'].default_value=3;L.new(tc.outputs['Object'],f.inputs['Vector']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.10;bp.inputs['Distance'].default_value=.004;L.new(f.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    d=N.new('ShaderNodeMix');d.data_type='RGBA';d.inputs[6].default_value=(.13,.055,.016,1);d.inputs[7].default_value=(1.,.66,.225,1);L.new(w.outputs[0],d.inputs[0]);L.new(d.outputs[2],b.inputs['Base Color']);return m
normalmap();MT={}
def part(n,off=(0,0,0),ry=0.):
    d=D[n];p=np.frombuffer(d['p'],np.uint16).reshape(-1,3)/65535*np.array(d['e'])+np.array(d['lo']);u=np.frombuffer(d['u'],np.uint16).reshape(-1,2)/65535;k=np.frombuffer(d['k'],np.uint8);a=np.frombuffer(d['a'],np.uint8)/255;I=np.frombuffer(d['i'],np.uint32 if d['w']==4 else np.uint16).reshape(-1,3).astype(int)
    if ry: c,s=math.cos(ry),math.sin(ry);p=np.stack([p[:,0]*c+p[:,2]*s,p[:,1],-p[:,0]*s+p[:,2]*c],1)
    p=p+np.array(off)
    # 每一個面依它的種類分開，各自一種材質；相同位置的點合併，平滑照角度
    for kk in range(3):
        f=I[(k[I]==kk).all(1)] if kk else I[(k[I]==0).any(1)]
        if not len(f):continue
        ids,inv=np.unique(f,return_inverse=True);F=inv.reshape(-1,3);V=p[ids];m=MT.setdefault(kk,goldmat(kk));V2=np.stack([V[:,0],-V[:,2],V[:,1]],1).astype(np.float32)
        me=bpy.data.meshes.new(n+str(kk));me.vertices.add(len(V2));me.vertices.foreach_set('co',V2.ravel());me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.ravel().astype(np.int32));me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype=np.int32));me.update(calc_edges=True)
        uvl=me.uv_layers.new(name='UVMap');uvl.data.foreach_set('uv',u[ids][F.ravel()].astype(np.float32).ravel());at=me.attributes.new('ao','FLOAT','POINT');at.data.foreach_set('value',a[ids].astype(np.float32));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
        # 頂點法線（同位置合併計算）
        q=np.unique(np.round(V2*2e4).astype(np.int64),axis=0,return_inverse=True)[1].ravel();fn=np.cross(V2[F[:,1]]-V2[F[:,0]],V2[F[:,2]]-V2[F[:,0]]);vn=np.zeros_like(V2);[np.add.at(vn,F[:,j],fn) for j in range(3)];vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12;me.normals_split_custom_set_from_vertices(vn.tolist())
        o=bpy.data.objects.new(me.name,me);bpy.context.scene.collection.objects.link(o);me.materials.append(m)
def build():
    for n in ('c0','c1'): part(n)
    for s in (1,-1): part('cher',(0,.7565,.40*s),0. if s>0 else math.pi)
def cloth(x,w,h,col,amp=.05,n=26,y0=0.,seed=0):
    U,Vv=np.meshgrid(np.linspace(-w/2,w/2,900),np.linspace(0,h,60));r=np.random.RandomState(seed);ph=U*n/w*2*np.pi;am=.55+.9*(.5+.5*np.sin(U*1.7+np.sin(U*.63)*2.2))*(.5+.5*np.sin(U*.9+2.));d=amp*am*(np.sin(ph+1.9*np.sin(U*1.31+.5)+.7*np.sin(U*4.3))+.42*np.sin(ph*1.7+2.4*np.sin(U*.8)+Vv*.5))*(1-.30*Vv/h);V=np.stack([np.full_like(U,x)+d,Vv+y0,U],-1).reshape(-1,3);i=np.arange(900*60).reshape(60,900);F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    m,t,b=nodes('cloth');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=.9;b.inputs['Sheen Weight'].default_value=.12;return mesh('cloth',V,F,m)
def floor(col=(.05,.042,.036),rough=.32,z=0.,size=30):
    m,t,b=nodes('floor');N=t.nodes;L=t.links;tc=N.new('ShaderNodeTexCoord');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=2.2;n.inputs['Detail'].default_value=11;n.inputs['Roughness'].default_value=.62;L.new(tc.outputs['Object'],n.inputs['Vector']);r=N.new('ShaderNodeMapRange');r.inputs[1].default_value=.35;r.inputs[2].default_value=.65;r.inputs[3].default_value=rough*.55;r.inputs[4].default_value=rough*1.9;L.new(n.outputs[0],r.inputs[0]);L.new(r.outputs[0],b.inputs['Roughness']);c=N.new('ShaderNodeMix');c.data_type='RGBA';c.inputs[6].default_value=(*[q*.5 for q in col],1);c.inputs[7].default_value=(*[q*1.7 for q in col],1);L.new(n.outputs[0],c.inputs[0]);L.new(c.outputs[2],b.inputs['Base Color'])
    br=N.new('ShaderNodeTexBrick');br.inputs['Scale'].default_value=1.;br.inputs['Mortar Size'].default_value=.006;br.inputs['Brick Width'].default_value=1.1;br.inputs['Row Height'].default_value=.62;L.new(tc.outputs['Object'],br.inputs['Vector']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.5;bp.inputs['Distance'].default_value=.01;bp.invert=True;L.new(br.outputs['Fac'],bp.inputs['Height']);b2=N.new('ShaderNodeBump');b2.inputs['Strength'].default_value=.16;b2.inputs['Distance'].default_value=.02;L.new(n.outputs[0],b2.inputs['Height']);L.new(bp.outputs[0],b2.inputs['Normal']);L.new(b2.outputs[0],b.inputs['Normal'])
    bpy.ops.mesh.primitive_plane_add(size=size,location=(0,0,z));o=bpy.context.object;o.data.materials.append(m);return o
if __name__=='__main__':
    md=sys.argv[1];reset();build()
    W,H,S=arg('W',900),arg('H',500),arg('S',24)
    if md=='banner':
        # 模型長邊在 z（Blender 的 -y），正面朝 +x；鏡頭在 +x
        bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,-.09));s=bpy.context.object;s.scale=(1.9,2.3,.18);bv=s.modifiers.new('b','BEVEL');bv.width=.02;bv.segments=3
        f=floor(z=-.18,col=(.016,.0125,.010),rough=.36);s.data.materials.append(f.data.materials[0])
        cloth(-3.4,22,7.,(.030,.010,.016),amp=.11,n=52,y0=-.2);world((.006,.007,.012),1.)
        area((.5,.2,4.6),(0,0,.7),.55,300,(1.,.86,.62));area((2.8,-2.6,2.2),(0,0,.6),.8,60,(1.,.72,.42));area((-1.6,2.6,2.4),(0,0,.8),.8,170,(1.,.58,.24));area((-1.7,-2.4,1.6),(0,0,.7),.7,60,(.50,.66,1.));area((3.4,2.4,.6),(0,0,.5),1.6,14,(.9,.85,1.))
        area((-1.3,.2,4.9),(-3.4,.3,1.0),1.2,60,(1.,.54,.22))
        # 主體放在畫面右側：鏡頭平移
        camera((9.0,-3.4,1.85),(0,0,.66),lens=arg('lens',71.),sx=36,shift=(arg('sx',-.205),arg('sy',.012)),dof=(9.55,arg('fs',.42)));bpy.context.scene.camera.data.sensor_fit='HORIZONTAL'
        render(arg('out','/tmp/lk/ark.png'),W,H,S,transparent=False,look='AgX - High Contrast',exposure=arg('ex',.45))
    else:
        world((.03,.028,.03),1.)
        area((1.5,-2.6,3.0),(0,0,.6),1.1,150,(1.,.88,.70));area((-1.8,2.4,2.2),(0,0,.7),.8,260,(1.,.62,.28));area((-1.4,-2.6,1.4),(0,0,.7),.7,110,(.55,.72,1.));area((3.8,1.6,.8),(0,0,.5),1.8,34,(1.,.95,.9))
        camera((4.4,-2.5,1.75),(0,0,.60),lens=arg('lens',62.),sx=36);bpy.context.scene.camera.data.sensor_fit='HORIZONTAL'
        render(arg('out','/tmp/lk/arkp.png'),W,H,S,look='AgX - High Contrast',exposure=arg('ex',.2))
