import sys;sys.path.insert(0,'/home/claude/farm')
from hands import *
from scipy.optimize import minimize
ax=np.stack([X,Y,PN],1);g=np.load('out/grip.npy');cy,cz=g[0]*.01,g[1]*.01;C=[g[2+3*i:5+3*i] for i in range(4)];RC=.0155
def chain(M):
    o=[(M['finger1-1.R']@np.r_[hd('finger1-1.R'),1])[:3]]+[(M[f'finger1-{q}.R']@np.r_[tl(f'finger1-{q}.R'),1])[:3] for q in (1,2,3)];return (np.array(o)-W)@ax*.1
P0=chain(posed(C,(([0,1,0],0),([1,0,0],0),([1,0,0],0)))[1]);print('thumb rest',np.round(P0*1000))
def R3(v): a=np.linalg.norm(v);return ((v/a).tolist() if a>1e-6 else [1,0,0],a)
def th(p): return tuple(R3(p[3*i:3*i+3]) for i in range(3))
def err(p):
    P=chain(posed(C,th(p))[1]);tip=np.array([-.012,cy+.001,cz+RC+.0105]);e=((P[3]-tip)*100)**2@[.6,1,1.5]
    for a,b,r in ((P[1],P[2],.0115),(P[2],P[3],.0095)):
        t=np.clip(((np.array([cy,cz])-a[1:])@(b-a)[1:])/((b-a)[1:]@(b-a)[1:]),0,1);d=np.hypot(*((a+(b-a)*t)[1:]-[cy,cz]));e+=(max(0,RC+r-d)*100)**2*4
    return e+np.sum((p/[40,40,40,30,15,15,30,10,10])**2)*.02
r=minimize(err,np.r_[0,-10,0,10,0,0,15,0,0],method='Powell',options=dict(maxiter=20,maxfev=5000));print(r.fun,np.round(r.x,1),np.round(chain(posed(C,th(r.x))[1])*1000));np.save('out/thumb.npy',r.x)
import bpy;from pv import *
g1=hand(posed(C,th(r.x))[0]);bpy.ops.wm.read_factory_settings(use_empty=True);setup(1400,700,24);g1.norms(60);g1.col([.75,.5,.38]);mm=mat('s')
for i,a in enumerate((0,np.pi/2,np.pi,np.pi*1.5)):
    mesh('a',g1.cp().tf(RY(a),(.28*i,0,0)),mm);c=tube([[x,cy,cz] for x in np.linspace(-.12,.10,8)],RC,14);c.norms();c.col([.35,.22,.12]);mesh('c',c.tf(RY(a),(.28*i,0,0)),mm)
shot((.42,.07,1.05),(.42,.05,0),'/tmp/hand.jpg',48)
