# 每個人物：身體→長衣→束腰→外袍或頭巾。結果存成 npz
from cloth import *
import sys
def fnorm(V,F): F=np.array(F);return np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
def loops(V,F,i0): pass
def ring_targets(C,idx,cy,a,b,z0,pl=22,amp=.010):
    """把腰間一圈頂點收到腰上，依角度均勻排開"""
    X=C[idx];th=np.arctan2(X[:,2]-z0,X[:,0]);o=np.argsort(th);n=len(o);T=np.zeros((n,3));k=np.arange(n)/n*2*np.pi-np.pi+th[o[0]]*0;t0=k;r=1+amp/((a+b)/2)*np.sin(k*pl);T[o]=np.c_[np.cos(t0)*a*r,np.full(n,cy),z0+np.sin(t0)*b*r];return T
def waist(P,y,tol=.012):
    q=P[:13380];q=q[(abs(q[:,1]-y)<tol)&(abs(q[:,0])<.26)];hx=np.percentile(abs(q[:,0]),97);return min(hx,.20),(q[:,2].max()-q[:,2].min())/2,(q[:,2].max()+q[:,2].min())/2
def stage2(name,C,F,idx,T,end=62,ramp=20,q=8,**k):
    o=mesh(name,C,F);o.shape_key_add(name='b');s=o.shape_key_add(name='t');D=C.copy();D[idx]=T;s.data.foreach_set('co',bl(D).astype(np.float32).ravel());s.value=0;s.keyframe_insert('value',frame=1);s.value=1;s.keyframe_insert('value',frame=ramp);return o
def run(o,end,pins,mass=.03,bend=.05,air=1.4,q=8,dist=.006,self_=True,ten=40,log=30):
    md=o.modifiers.new('cl','CLOTH');c=md.settings;c.quality=q;c.mass=mass;c.air_damping=air;c.tension_stiffness=ten;c.compression_stiffness=ten*.7;c.shear_stiffness=8;c.bending_stiffness=bend;c.tension_damping=8;c.compression_damping=8;c.shear_damping=5;c.bending_damping=.2;k=md.collision_settings;k.collision_quality=4;k.distance_min=dist;k.use_self_collision=self_;k.self_distance_min=dist*.8;k.self_friction=4
    if len(pins): g=o.vertex_groups.new(name='pin');[g.add([int(i)],1.,'REPLACE') for i in pins];c.vertex_group_mass='pin'
    s=bpy.context.scene;s.frame_start=1;s.frame_end=end;md.point_cache.frame_start=1;md.point_cache.frame_end=end;t=time.time()
    for f in range(1,end+1):
        s.frame_set(f)
        if f%log==0: print(o.name,f,round(time.time()-t),'s',flush=True)
    m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();X=np.zeros(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',X);X=ub(X.reshape(-1,3).astype(float));bpy.data.objects.remove(o);return X
GP=(np.array([[-2,0,-2],[2,0,-2],[2,0,2],[-2,0,2.]]),[[3,2,1,0]])
def tone(V,F):
    """讓面朝外：正面片的法線要朝 +z"""
    N=fnorm(V,F);c=V[np.array(F)].mean(1);z=np.median(V[:,2]);return F if (N[:,2]*np.sign(c[:,2]-z)).sum()>0 else [f[::-1] for f in F]
CFG={'pilgrim':dict(tu=dict(W=.72,hb=.40,hem=-.045,flare=1.26),belt=.055,veil=(1.72,1.62),arm=.17),
'pilgrim2':dict(tu=dict(W=.70,hb=.42,hem=-.03,flare=1.22),belt=.05,coat=dict(W=.60,hb=.47,hem=.07,flare=1.18,d=.265,open_=.33),veil=(1.02,1.05),arm=.19),
'pilgrim3':dict(tu=dict(W=.64,hb=.38,hem=-.045,flare=1.32),belt=.09,veil=(1.50,1.45),arm=.15),
'pilgrim4':dict(tu=dict(W=.50,hb=.38,hem=.50,flare=1.18),belt=.04,arm=.20)}
def main(n,dx=.0165):
    c=CFG[n];s=reset();X=norm(shape(**CH[n]));BF=[f for f,g in zip(F0,G0) if g=='body'];J=joints(X);A=np.linspace(1.50,c['arm'],9);P=[pose(X,arms(X,a,.05*(1-k),-.80+.40*(1-k)))[0] for a,k in zip(A,np.linspace(1,0,9))]
    collider('body',P,BF,(6,62),thick=.007);collider('gr',[GP[0]],GP[1],thick=.006);tp=topf(P[0],J);V,F,U,_=tunic(J,tp,dx=dx,**c['tu']);nt=len(V);ntf=len(F);F=tone(V,F)
    if 'coat' in c:
        V2,F2,U2,_=tunic(J,lambda x:tp(x)+.024,dx=dx*1.05,neck=(.125,.16,.05),**c['coat']);z=np.median(V2[:,2]);F2=[f for f in F2]
        # 前襟剪開：正面中線的頂點拆成兩份
        mid=[i for i in range(len(V2)) if abs(V2[i,0])<1e-6 and V2[i,2]>z+.02];mp={i:len(V2)+j for j,i in enumerate(mid)};V2=np.r_[V2,V2[mid]];F3=[]
        for f in F2:
            cx=V2[f][:,0].mean();F3.append([mp.get(i,i) if cx<0 else i for i in f])
        V2=V2.copy();fr=V2[:,2]>z+.02;V2[fr&(abs(V2[:,0])<1e-6),0]=.006;V2[list(mp.values()),0]=-.006;F3=tone(V2,F3);V=np.r_[V,V2];F=list(F)+[[i+nt for i in f] for f in F3];U=np.r_[U,U2+np.array([10,0])]
    o=mesh('tunic',V,F);C=run(o,86,[],q=8,dist=.006)
    # 束腰
    for q in list(bpy.data.objects):
        if q.type=='MESH': bpy.data.objects.remove(q)
    B=P[-1];collider('body',[B],BF,thick=.007);collider('gr',[GP[0]],GP[1],thick=.006);yb=J['spine05____head'][1]+c['belt']+.03;R=V[:nt,1];d0=abs(R-(yb+.0));row=np.unique(np.round(R[d0<dx*.6],6));row=row[np.argmin(abs(row-yb))];idx=[i for i in range(nt) if abs(R[i]-row)<1e-4];a,b,z0=waist(B,yb+.02);print(n,'belt verts',len(idx),'waist',a,b,z0)
    T=ring_targets(C,idx,yb+.028,a+.016,b+.016,z0);o=stage2('belted',C,F,idx,T);C=run(o,70,idx,q=8,dist=.006)
    out=dict(B=B,V=V,C=C,F=np.array(F),U=U,nt=nt,ntf=ntf,belt=np.array(idx),yb=yb,wa=np.array([a,b,z0]))
    if 'veil' in c:
        w,l=c['veil'];collider('cl',[C],[f for f in F],thick=.006);H=B[:13380];H=H[H[:,1]>J['head____head'][1]];yt=H[:,1].max();zc=H[H[:,1]>yt-.02][:,2].mean();zf=zc+.062
        def surf(x,z):
            q=H[(abs(H[:,0]-x)<.016)&(abs(H[:,2]-z)<.016)];return q[:,1].max() if len(q) else yt-.03
        ys={}
        def f(u,v):
            k=round(min(abs(u),.085),2);ys.setdefault(k,surf(k,zf));t=min(1,v/.075);t=t*t*(3-2*t);s=min(1,max(0,(abs(u)-.09)/.05));e=(1-t)*(1-s);return [u,(yt+.014)*(1-e)+(ys[k]+.009)*e,zf-v]
        V3,F3,U3,(nx,ny)=sheet(w,l,dx*1.02,f);pn=[i for i in range(nx+1) if abs(V3[i,0])<.060]+[i+nx+1 for i in range(nx+1) if abs(V3[i,0])<.045];N=fnorm(V3,F3)
        if N[:,1].sum()<0: F3=[q[::-1] for q in F3];U3=U3[:,::-1]
        o=mesh('veil',V3,F3);M=run(o,150,pn,q=8,dist=.006,mass=.03,bend=.02,air=3.2);out.update(M=M,MV=V3,MF=np.array(F3),MU=U3,mw=w,ml=l)
    np.savez(f'{n}.npz',**out);see(n)
def see(n):
    d=np.load(f'{n}.npz');reset();BF=[f for f,g in zip(F0,G0) if g=='body'];mesh('b',d['B'],BF,(.62,.42,.30));F=d['F'];k=int(d['ntf']);mesh('t',d['C'],F[:k],(.80,.76,.66))
    if len(F)>k: mesh('c',d['C'],F[k:],(.42,.27,.16))
    if 'M' in d: mesh('m',d['M'],d['MF'],(.12,.22,.50) if n!='pilgrim2' else (.8,.78,.72))
    for i,(e) in enumerate(((.0,1.3,4.3),(3.2,1.4,2.9),(-1.6,1.6,-4.0))): shot(f'{n}_{i}.png',(0,.92,0),e,430,760,62)
    from PIL import Image
    im=[Image.open(f'{n}_{i}.png').convert('RGB') for i in range(3)];o=Image.new('RGB',(1290,760));[o.paste(m,(i*430,0)) for i,m in enumerate(im)];o.save(f'{n}.jpg',quality=90)
if __name__=='__main__': main(sys.argv[1])
