"""把光烘到頂點：破屋頂時的天光、修好後的天光、爐火。都除以空曠處的天光，島上乘回當時的光"""
import sys,pickle,time;sys.path.insert(0,'/home/claude/farm')
import bpy
from geo import *
import pv
from pv import mesh,Z
D={k:G(P,U,T,C,M,N) for k,(P,N,U,T,C,M) in pickle.load(open('out/house1.pkl','rb')).items() if k[1]!='X'}
LOC={'df','dg','dk','sh','sn','dp','f2l'};MESS={'j0','j1','j2','j3','j4','j5','hc','tb','th'};FUR={'f0','f1','f2','f3','f4','f5','f6','hl'}
ALB={'S':(.50,.44,.35),'F':(.36,.31,.25),'W':(.20,.15,.11),'A':(.30,.22,.15),'til':(.34,.14,.07)};GA=.24
def eun(N): return .5*(1+N[:,1])+GA*.5*(1-N[:,1])
def run(name,occ,rec,spp,fire=False):
    t0=time.time();bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=spp;s.cycles.use_denoising=False;s.cycles.max_bounces=6;s.cycles.diffuse_bounces=5;s.cycles.sample_clamp_indirect=8
    W=bpy.data.worlds.new('w');s.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);W.node_tree.nodes['Background'].inputs[1].default_value=0 if fire else 1
    MT={}
    for m,c in ALB.items():
        q=bpy.data.materials.new(m);q.use_nodes=True;n=q.node_tree.nodes;n.clear();d=n.new('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(*c,1);o=n.new('ShaderNodeOutputMaterial');q.node_tree.links.new(d.outputs[0],o.inputs[0]);MT[m]=q
    O={}
    for k,g in D.items():
        if k[0] in occ or k[0] in rec:
            o=mesh(k[0]+'_'+k[1],g,MT[k[1]]);a=o.data.color_attributes.new('L','FLOAT_COLOR','POINT');o.data.color_attributes.active_color=a;o.data.attributes.active_color_name='L';O[k]=o
            if k[0] not in occ: o.visible_diffuse=False;o.visible_shadow=False;o.visible_glossy=False
    gq=bpy.data.materials.new('gr');gq.use_nodes=True;n=gq.node_tree.nodes;n.clear();d=n.new('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(GA,GA,GA,1);o=n.new('ShaderNodeOutputMaterial');gq.node_tree.links.new(d.outputs[0],o.inputs[0]);mesh('g',pv.ground(0,(1,1,1),60),gq)
    def wallp(x0,x1,y0,y1,z):  # 關著的後門
        mesh('pl',G([[x0,y0,z],[x1,y0,z],[x1,y1,z],[x0,y1,z]],[[0,0]]*4,[[0,1,2],[0,2,3]]),MT['W'])
    if name=='sky0': wallp(-2.12,-1.08,.14,2.18,-2.74);mesh('pe',G([[3.85,1.1,.5],[3.85,1.1,1.3],[3.85,1.95,1.3],[3.85,1.95,.5]],[[0,0]]*4,[[0,1,2],[0,2,3]]),MT['W'])
    if fire:
        q=bpy.data.materials.new('e');q.use_nodes=True;n=q.node_tree.nodes;n.clear();d=n.new('ShaderNodeEmission');d.inputs[1].default_value=30;o=n.new('ShaderNodeOutputMaterial');q.node_tree.links.new(d.outputs[0],o.inputs[0]);a=np.linspace(0,np.pi,9);f=lathe(np.stack([.13*np.sin(a)**1.2+1e-4,.28-.20*np.cos(a)],1),12);f.P+=[1.30,.14+.02,-2.04];mesh('fire',f,q)
    for k,o in O.items(): o.select_set(k[0] in rec)
    bpy.context.view_layer.objects.active=[o for k,o in O.items() if k[0] in rec][0];s.render.bake.use_pass_direct=True;s.render.bake.use_pass_indirect=True;s.render.bake.use_pass_color=False
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS')
    R={}
    for k,o in O.items():
        if k[0] in rec: n=len(o.data.vertices);a=np.empty(n*4,np.float32);o.data.color_attributes['L'].data.foreach_get('color',a);R[k]=a.reshape(-1,4)[:,0].copy()
    print(name,round(time.time()-t0),'秒',{k[0]+k[1]:round(float(v.mean()),3) for k,v in R.items()});return R
if __name__=='__main__':
    for k,g in D.items():
        if g.N is None: g.norms(45)
    ST={k[0] for k in D}-LOC-MESS-FUR-{'rb','rn','tn','rv'};q=int(sys.argv[1]) if len(sys.argv)>1 else 128
    a=run('sky0',ST|{'rb'},ST|{'rb'}|MESS,q);b=run('sky1',ST|{'rn','tn','rv'}|FUR,ST|{'rn','tn','rv'}|FUR,q);c=run('fire',ST|{'rn','tn','rv'}|FUR,ST|{'rn','tn','rv'}|FUR,q*2,True)
    OUT={}
    for k,g in D.items():
        e=eun(g.N);n=len(g.P);L=np.zeros((n,3));L[:,0]=a[k]/e if k in a else (b[k]/e if k in b else .7);L[:,1]=b[k]/e if k in b else (a[k]/e if k in a else .7);L[:,2]=c[k] if k in c else 0;OUT[k]=L
    pickle.dump(OUT,open('out/light.pkl','wb'));f=np.concatenate([c[k] for k in c]);print('火光 99%',np.percentile(f,[50,90,99,99.9]))
