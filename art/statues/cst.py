import sys;sys.path.insert(0,'/home/claude/statue')
from cyc import *
def statue(n,gold_items=(),mat=None):
    BZ=gold(col=(.34,.235,.150),rough=.36,dirt=(.012,.010,.009),dist=.09,name='bronze',bump=.25)
    Z=np.load(f'/home/claude/statue/hi_{n}.npz');M=mat or marble();G=gold();E,_,_=nodes('eye');E.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.62,.58,.52,1)
    for k in sorted({q[:-2] for q in Z.files}):
        V,F=Z[k+'_v'],Z[k+'_f'];m=G if k in gold_items else (E if k=='eyes' else M);mesh(k,V,F,(BZ if n=='andrew' and k=='item0' else m),ang=None if k.startswith(('cloth','hair','skin','eyes')) else 34)
if __name__=='__main__':
    n=sys.argv[1];reset();mt=arg('M','m');GI=dict(moses=(),peter=('item0','item1'),paul=('item0',),david=('item0','item1'),elijah=('item0',),isaiah=(),john=('item1',),andrew=())[n]
    R_=math.radians(arg('yaw',14.));A0=area
    def area(loc,to,*a,**k):
        x,y,z=loc;c,q=math.cos(R_*.75),math.sin(R_*.75);return A0((x*c-y*q,x*q+y*c,z),to,*a,**k)
    statue(n,GI,mat=marble(col=(.60,.555,.49),dirt=(.055,.038,.026),dist=.10,vein=.7,rough=.36) if mt=='m' else gold(col=(.34,.235,.150),rough=.34,dirt=(.012,.010,.009),dist=.09,name='bronze',bump=.25))
    pre=arg('L','a')
    if pre=='a':
        world((.012,.014,.02),1.)
        area((-3.4,-1.5,3.3),(0,0,1.5),.9,420,(1.,.84,.62));area((2.7,2.3,2.7),(0,0,1.4),1.3,900,(.55,.72,1.));area((-2.3,2.7,2.3),(0,0,1.4),1.1,900,(1.,.62,.26));area((1.2,-4.6,1.5),(0,0,1.4),1.6,24,(.75,.84,1.))
    if pre=='b':
        world((.010,.012,.018),1.)
        area((-3.5,-.55,3.0),(0,0,1.45),.8,520,(1.,.80,.56));area((2.6,1.9,2.6),(0,0,1.4),1.0,1150,(.50,.68,1.));area((-1.9,2.9,2.7),(0,0,1.5),1.0,1100,(1.,.58,.22));area((1.0,-4.6,1.9),(0,0,1.5),1.4,20,(.80,.86,1.))
    if pre=='c':
        world((.010,.012,.018),1.)
        area((-3.0,-1.9,3.6),(0,0,1.6),.6,360,(1.,.82,.60));area((2.6,1.6,2.4),(0,0,1.4),.9,1300,(.48,.66,1.));area((-2.4,2.6,2.3),(0,0,1.5),.9,1500,(1.,.55,.20));area((1.6,-4.4,1.2),(0,0,1.5),1.4,10,(.80,.86,1.))
    if pre=='d':
        world((.008,.010,.016),1.)
        area((-3.3,-1.0,3.3),(0,0,1.55),.45,400,(1.,.80,.56));area((2.5,1.7,2.3),(0,0,1.4),.8,1500,(.46,.66,1.));area((-2.2,2.7,2.5),(0,0,1.5),.8,1900,(1.,.52,.17));area((.8,-4.4,1.8),(0,0,1.6),1.2,17,(.86,.88,1.))
    W,H,S=arg('W',560),arg('H',860),arg('S',48);yaw=math.radians(arg('yaw',14.));d=9.;cx,cz=arg('cx',0.),arg('cz',1.10);h=arg('h',2.35)
    camera((cx+math.sin(yaw)*d,-math.cos(yaw)*d,cz-.35),(cx,0,cz),lens=36*d/(h*W/H),sx=36);bpy.context.scene.camera.data.sensor_fit='HORIZONTAL'
    render(arg('out',f'/tmp/lk/c_{n}.png'),W,H,S,exposure=arg('ex',0.),look=arg('look','AgX - High Contrast'))
