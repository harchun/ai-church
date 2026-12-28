import sys;sys.path[:0]=['/home/claude/statue','/home/claude/cg']
from cyc import *
def grid(z,m,w,h,mat,tag=None,n='g',loc=(0,0,0),rz=0.,back=True,rx=0.):
    """高度圖 → 直立的板子（寬 w、高 h 公尺，面向 -y）"""
    H,W=z.shape;Y,X=np.mgrid[0:H,0:W];x=(X/(W-1)-.5)*w;zz=(1-Y/(H-1))*h;V=np.stack([x,-z,zz],-1).reshape(-1,3).astype(np.float32);i=np.arange(H*W).reshape(H,W);F=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
    if m is not None: F=F[(m.reshape(-1)[F]>.5).all(1)]
    o=mesh(n,V,F,mat,conv=False)
    if tag is not None: a=o.data.attributes.new('T','FLOAT','POINT');a.data.foreach_set('value',tag.astype(np.float32).ravel())
    o.location=loc;o.rotation_euler=(rx,0,rz);return o
def stone(col=(.34,.30,.26),letter=(1.,.62,.22)):
    m,t,b=nodes('stone');N=t.nodes;L=t.links;tc=N.new('ShaderNodeTexCoord');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=11;n.inputs['Detail'].default_value=10;n.inputs['Roughness'].default_value=.66;L.new(tc.outputs['Object'],n.inputs['Vector']);r=N.new('ShaderNodeMix');r.data_type='RGBA';r.inputs[6].default_value=(*[c*.45 for c in col],1);r.inputs[7].default_value=(*[c*1.5 for c in col],1);L.new(n.outputs[0],r.inputs[0])
    ao=N.new('ShaderNodeAmbientOcclusion');ao.samples=4;ao.inputs['Distance'].default_value=.03;d=N.new('ShaderNodeMix');d.data_type='RGBA';d.inputs[6].default_value=(.03,.02,.014,1);L.new(ao.outputs['AO'],d.inputs[0]);L.new(r.outputs[2],d.inputs[7])
    a=N.new('ShaderNodeAttribute');a.attribute_name='T';e=N.new('ShaderNodeMix');e.data_type='RGBA';e.inputs[7].default_value=(*letter,1);L.new(a.outputs['Fac'],e.inputs[0]);L.new(d.outputs[2],e.inputs[6]);L.new(e.outputs[2],b.inputs['Base Color']);L.new(a.outputs['Fac'],b.inputs['Metallic'])
    ro=N.new('ShaderNodeMapRange');ro.inputs[3].default_value=.74;ro.inputs[4].default_value=.28;L.new(a.outputs['Fac'],ro.inputs[0]);L.new(ro.outputs[0],b.inputs['Roughness']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.35;bp.inputs['Distance'].default_value=.004;f=N.new('ShaderNodeTexNoise');f.inputs['Scale'].default_value=90;f.inputs['Detail'].default_value=6;L.new(tc.outputs['Object'],f.inputs['Vector']);L.new(f.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);return m
def lathe(pr,n=64):
    P=np.array(pr,float);k=len(P);a=np.arange(n)/n*2*np.pi;V=np.stack([np.outer(P[:,0],np.cos(a)),np.outer(P[:,0],np.sin(a)),np.outer(P[:,1],np.ones(n))],-1).reshape(-1,3);i=np.arange(k*n).reshape(k,n);j=np.roll(i,-1,1);return V,np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4)
def smooth(pr,n=8):
    from scipy.interpolate import CubicSpline
    P=np.array(pr,float);t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];s=np.linspace(0,t[-1],n*len(P));return np.c_[np.interp(s,t,P[:,0]),np.interp(s,t,P[:,1])] if n==1 else CubicSpline(t,P)(s)
def tube(P,r,mat,n=20):
    c=bpy.data.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=6;c.resolution_u=12;s=c.splines.new('NURBS');s.points.add(len(P)-1);[setattr(q,'co',(*p,1)) for q,p in zip(s.points,P)];s.use_endpoint_u=True;s.order_u=4;o=bpy.data.objects.new('t',c);bpy.context.scene.collection.objects.link(o);c.materials.append(mat);return o
def flame(loc,s,power=2.2,col=(1.,.50,.13)):
    m,t,b=nodes('fl');t.nodes.remove(b);e=t.nodes.new('ShaderNodeEmission');o=t.nodes['Material Output'];lw=t.nodes.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.35;x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.inputs[6].default_value=(1.,.70,.24,1);x.inputs[7].default_value=(1.,.20,.012,1);t.links.new(lw.outputs['Facing'],x.inputs[0]);t.links.new(x.outputs[2],e.inputs[0]);e.inputs[1].default_value=7;t.links.new(e.outputs[0],o.inputs[0])
    V,F=lathe(smooth([(.0001,0),(.30,.14),(.36,.40),(.24,.78),(.10,1.12),(.0001,1.42)]),32);V=V*np.array([s*.8,s*.8,s*1.35]);V[:,0]+=np.sin(V[:,2]/s*2.1)*s*.05;q=mesh('fl',V,F,m,conv=False);q.location=loc;q.visible_shadow=False
    d=bpy.data.lights.new('p','POINT');d.energy=power;d.color=col;d.shadow_soft_size=s*.35;p=bpy.data.objects.new('p',d);bpy.context.scene.collection.objects.link(p);p.location=(loc[0],loc[1]-s*.1,loc[2]+s*.9)
def rig(k=1.):
    world((.028,.027,.032),1.)
    area((-1.7,-2.6,2.9),(0,0,.4),1.1,150*k,(1.,.90,.74));area((2.1,1.7,2.0),(0,0,.4),.9,230*k,(.62,.76,1.));area((-2.0,2.0,1.7),(0,0,.4),.9,220*k,(1.,.60,.26));area((2.6,-2.4,.8),(0,0,.4),1.6,26*k,(1.,.94,.86))
def shoot(loc,to,h,W,H,S,out,ex=.2):
    d=(Vector(loc)-Vector(to)).length;camera(loc,to,lens=36*d/(h*W/H),sx=36);bpy.context.scene.camera.data.sensor_fit='HORIZONTAL';render(out,W,H,S,look='AgX - High Contrast',exposure=ex)
S=arg('S',40);sc=arg('sc',1.);O=arg('out','/home/claude/cg/')
def tablets():
    reset();Z=np.load('/home/claude/cg/tab.npz');m=stone();st=1 if sc>.6 else 2
    for k,x,rz in (('b',-.235,.10),('a',.235,-.13)): grid(Z[k+'h'][::st,::st],Z[k+'m'][::st,::st],.42,.653,m,Z[k+'t'][::st,::st],loc=(x,.02 if k=='b' else 0,0),rz=rz,rx=-.10)
    rig(1.25);shoot((-.75,-4.2,.95),(0,0,.325),.86,int(1000*sc),int(840*sc),S,O+'o_tab.png')
def book():
    reset();Z=np.load('/home/claude/cg/book.npz');h,g=Z['h'],Z['g'];st=1 if sc>.6 else 2;G=gold(col=(1.,.70,.29),rough=.22,dirt=(.07,.03,.01),dist=.012,bump=.05)
    N=G.node_tree.nodes;L=G.node_tree.links;b=N['Principled BSDF'];a=N.new('ShaderNodeAttribute');a.attribute_name='T';old=b.inputs['Base Color'].links[0].from_socket;x=N.new('ShaderNodeMix');x.data_type='RGBA';x.inputs[7].default_value=(.42,.012,.020,1);L.new(a.outputs['Fac'],x.inputs[0]);L.new(old,x.inputs[6]);L.new(x.outputs[2],b.inputs['Base Color']);iv=N.new('ShaderNodeMath');iv.operation='SUBTRACT';iv.inputs[0].default_value=1;L.new(a.outputs['Fac'],iv.inputs[1]);L.new(iv.outputs[0],b.inputs['Metallic']);b.inputs['Coat Weight'].default_value=.6
    e=bpy.data.objects.new('bk',None);bpy.context.scene.collection.objects.link(e)
    f=grid(h[::st,::st]*.0062,None,.30,.408,G,g[::st,::st]);f.location=(0,-.046,0);f.parent=e
    def bx(cx,cy,cz,sx,sy,sz,mat,bv=.003):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(cx,cy,cz));o=bpy.context.object;o.scale=(sx,sy,sz);bpy.ops.object.transform_apply(location=False,scale=True);q=o.modifiers.new('b','BEVEL');q.width=bv;q.segments=3;o.data.materials.append(mat);o.parent=e;return o
    pg,t,pb=nodes('pg');n=t.nodes.new('ShaderNodeTexNoise');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(3,900,3);tc=t.nodes.new('ShaderNodeTexCoord');t.links.new(tc.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],n.inputs['Vector']);r=t.nodes.new('ShaderNodeMix');r.data_type='RGBA';r.inputs[6].default_value=(.34,.20,.08,1);r.inputs[7].default_value=(.92,.74,.44,1);t.links.new(n.outputs[0],r.inputs[0]);t.links.new(r.outputs[2],pb.inputs['Base Color']);pb.inputs['Roughness'].default_value=.5;pb.inputs['Metallic'].default_value=.35
    lt,t2,lb=nodes('lt');lb.inputs['Base Color'].default_value=(.10,.022,.014,1);lb.inputs['Roughness'].default_value=.5
    bx(0,-.040,.204,.300,.012,.408,lt);bx(0,.040,.204,.300,.012,.408,lt);bx(.004,0,.204,.280,.070,.390,pg,.001)
    bpy.ops.mesh.primitive_cylinder_add(radius=.047,depth=.408,location=(-.142,0,.204),vertices=64);o=bpy.context.object;o.scale=(.42,1,1);o.data.materials.append(lt);o.parent=e;bpy.ops.object.shade_smooth()
    for z in (.06,.13,.204,.278,.348):
        bpy.ops.mesh.primitive_torus_add(major_radius=.047,minor_radius=.0045,location=(-.142,0,z));o=bpy.context.object;o.scale=(.47,1.02,1.);o.data.materials.append(G);o.parent=e
    for z in (.10,.308): bx(.146,0,z,.012,.098,.030,G,.004)
    e.rotation_euler=(0,0,-.50);rig(.60)
    shoot((.10,-2.2,.62),(0.0,0,.204),.52,int(760*sc),int(840*sc),S,O+'o_book.png')
def menorah():
    reset();G=gold(col=(1.,.68,.26),rough=.20,dirt=(.08,.035,.01),dist=.05,bump=.08);k=1.
    # 一塊金子錘出來的：座、幹、六個枝子，枝上有杯、球、花
    V,F=lathe(smooth([(.0001,.0),(.30,.0),(.305,.03),(.27,.05),(.255,.085),(.19,.10),(.17,.14),(.10,.165),(.06,.22),(.038,.28),(.034,.36)],10));mesh('base',V,F,G,conv=False)
    for a in range(3):
        t=a/3*2*math.pi+math.pi/2;tube([(math.cos(t)*r,math.sin(t)*r,z) for r,z in ((.20,.09),(.30,.10),(.36,.05),(.37,-.02))],.026,G);bpy.ops.mesh.primitive_uv_sphere_add(radius=.040,location=(math.cos(t)*.37,math.sin(t)*.37,-.03),segments=32,ring_count=16);bpy.context.object.data.materials.append(G);bpy.ops.object.shade_smooth()
    tube([(0,0,.3),(0,0,.6),(0,0,.9),(0,0,1.40)],.024,G)
    cup=smooth([(.0245,-.002),(.034,.008),(.040,.022),(.030,.034),(.030,.040),(.052,.075),(.066,.105),(.062,.107),(.030,.080),(.0245,.078)],6);ball=smooth([(.0245,-.030),(.042,-.018),(.047,0),(.042,.018),(.0245,.030)],6)
    def put(p,d,pr,s=1.):
        V,F=lathe(pr,40);z=Vector(d).normalized();q=z.to_track_quat('Z','Y').to_matrix();V=(V*s)@np.array(q).T+np.array(p);mesh('c',V,F,G,conv=False)
    TOP=1.40
    def lamp(x):
        V,F=lathe(smooth([(.0001,0),(.03,.0),(.036,.02),(.030,.035),(.052,.058),(.070,.085),(.066,.090),(.045,.070),(.0001,.068)],8),44);V=V+np.array([x,0,TOP]);mesh('l',V,F,G,conv=False);flame((x,0,TOP+.070),.040,1.2)
    lamp(0)
    for i,r in enumerate((.20,.40,.60)):
        zc=TOP-.02;y=[(math.sin(t)*r,zc-math.cos(t)*r) for t in np.linspace(0,math.pi/2,9)]
        for s in (1,-1):
            tube([(s*a,0,b) for a,b in y]+[(s*r,0,TOP)],.019,G);lamp(s*r)
            for q in ((.45,.66,.86) if r>.3 else (.55,.84)):
                t=q*math.pi/2;put((s*math.sin(t)*r,0,zc-math.cos(t)*r),(s*math.cos(t),0,math.sin(t)),cup,.80)
        put((0,0,zc-r),(0,0,1),ball,1.05)
    for z in (.44,.58,1.10,1.26): put((0,0,z),(0,0,1),cup,1.)
    world((.03,.028,.03),1.);area((-1.9,-3.4,3.2),(0,0,.9),1.1,170,(1.,.88,.68));area((2.4,2.2,2.4),(0,0,.9),.9,300,(.58,.74,1.));area((-2.4,2.2,1.9),(0,0,.9),.9,300,(1.,.58,.24));area((2.8,-3.2,.9),(0,0,.8),1.8,44,(1.,.92,.82))
    shoot((.55,-6.6,1.75),(0,0,.72),1.80,int(980*sc),int(1060*sc),S,O+'o_men.png',.1)
def lamp():
    reset();G=gold(col=(.72,.45,.22),rough=.30,dirt=(.03,.016,.009),dist=.03,name='bz',bump=.16)
    # 小油燈：圓身、燈嘴、提把、高腳
    V,F=lathe(smooth([(.0001,0),(.03,0),(.06,0),(.082,.0),(.088,.005),(.086,.012),(.070,.018),(.045,.026),(.026,.045),(.020,.075),(.030,.10),(.070,.118),(.112,.145),(.122,.172),(.108,.196),(.070,.206),(.066,.214),(.050,.214),(.046,.198),(.0001,.194)],10),96)
    a=np.arctan2(V[:,1],V[:,0]);r=np.hypot(V[:,0],V[:,1]);k=((V[:,2]>.118)&(V[:,2]<.196)&(r>.06));V[:,:2]*=(1+.022*np.cos(a*24)*k)[:,None];nz=np.exp(-((a)/.33)**2)*np.clip((V[:,2]-.11)/.05,0,1)*np.clip((r-.05)/.05,0,1);V[:,0]+=nz*.125;V[:,1]*=1-nz*.35;V[:,2]+=nz*.012;mesh('b',V,F,G,conv=False)
    tube([(-.10,0,.185),(-.17,0,.205),(-.215,0,.262),(-.19,0,.318),(-.135,0,.305),(-.122,0,.268)],.0105,G);tube([(-.10,0,.150),(-.16,0,.150),(-.205,0,.20),(-.215,0,.262)],.0085,G)
    s,cc=None,None
    for a_ in range(-2,3): 
        t=math.pi+a_*.5;tube([(-.135,0,.305),(-.135+math.cos(t)*.03,math.sin(t)*.012,.325),(-.135+math.cos(t)*.055,math.sin(t)*.03,.335+abs(a_)*-.008)],.006,G)
    flame((.232,0,.196),.046,2.2);rig(.30);shoot((.55,-2.3,.55),(.02,0,.165),.50,int(900*sc),int(840*sc),S,O+'o_lamp.png',.1)
for n in sys.argv[1].split(','): globals()[n]()
