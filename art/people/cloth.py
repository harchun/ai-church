# 衣服：平面打版→套在人身上→布料模擬
import bpy,numpy as np,time
from body import *
from prev import reset,mesh,shot
def topf(P,J,nk=.105):
    """肩線：T 字姿勢時身體上緣的高度"""
    from scipy.ndimage import gaussian_filter1d
    B0=P[:13380];m=B0[:,1]<J['neck01____head'][1]+.10;xs=np.arange(0,.86,.01);t=np.array([max([-9]+list(B0[m&(abs(abs(B0[:,0])-x)<.012),1])) for x in xs]);i0=int(nk/.01);t[:i0]=t[i0];g=np.where(t>0)[0][-1];t[g:]=t[g];t=np.maximum(t,gaussian_filter1d(t,2));return lambda x:float(np.interp(abs(x),xs,t))+.022
def tunic(J,top,hem=.07,W=.72,hb=.40,flare=1.25,open_=.27,d=.20,neck=(.115,.10,.045),dx=.0165,ridge=.095):
    """回傳 頂點(y向上)、面、紋理座標、列資訊。J：關節（公尺）"""
    sh=J['upperarm01.L____head'];Y=top(.11);N=int(W/dx);nb=int(hb/dx);R=int((Y-hem)/dx);ro=int(open_/dx);z0=sh[2]
    V=[];U=[];idx={}
    def v(side,i,r):
        k=(side,i,r)
        if r==0 or (r>=ro and abs(i)==nb) or (r==ro and abs(i)>nb): k=(0,i,r)
        if k in idx: return idx[k]
        x=i*dx;s=r*dx;Yr=top(x);y=Yr-s if r<ro else Y-s
        if r<ro: y=Yr+(Y-ro*dx-Yr)*(r/ro)
        if r>=ro:
            y=Y-s;t=(r-ro)/max(1,R-ro);f=1+(flare-1)*t;z=d*np.sqrt(max(0,1-(i/nb)**2))*(1+.25*t);x*=f
        else:
            g=np.sin(min(1,s/.17)*np.pi/2);tz=d*np.sqrt(max(0,1-(i/nb)**2))*g if abs(i)<nb else 0;sl=.105*np.sin(np.pi*r/ro)**.6;z=max(tz,sl) if abs(i)>nb*.55 else tz;y-=0
        if side==1: z=-z
        idx[k]=len(V);V.append([x,y,z0+z*(1 if side==0 else 1)]);U.append([(x/dx/ (f if r>=ro else 1))*dx+(0 if side==0 else 2.0),-s]);return idx[k]
    F=[];nk=lambda side,i,r:(abs((i+.5)*dx)<neck[0]*np.sqrt(max(0,1-((r+.5)*dx/(neck[1] if side==0 else neck[2]))**2))) if (r+.5)*dx<(neck[1] if side==0 else neck[2]) else False
    FU=[]
    for side in (0,1):
        for r in range(R):
            w=N if r<ro else nb
            for i in range(-w,w):
                if nk(side,i,r): continue
                q=[(i,r),(i+1,r),(i+1,r+1),(i,r+1)]
                a=[v(side,*k) for k in q]
                uv=[[k[0]*dx,-k[1]*dx] for k in q]
                if side==0: a=a[::-1];uv=uv[::-1]
                F.append(a);FU.append([[u[0]+(0 if side==0 else 2.),u[1]] for u in uv])
    return np.array(V),F,np.array(FU),dict(dx=dx,Y=Y,z0=z0)
def sheet(w,l,dx,f):
    nx,ny=int(w/dx),int(l/dx);V=[];F=[];U=[]
    for j in range(ny+1):
        for i in range(nx+1): V.append(f((i/nx-.5)*w,j/ny*l))
    for j in range(ny):
        for i in range(nx):
            a=j*(nx+1)+i;F.append([a,a+1,a+nx+2,a+nx+1]);U.append([[(k/nx-.5)*w,-m/ny*l] for k,m in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))])
    return np.array(V),F,np.array(U),(nx,ny)
def bl(V): return np.c_[V[:,0],-V[:,2],V[:,1]]
def ub(X): return np.c_[X[:,0],X[:,2],-X[:,1]]
def collider(name,P,F,frames=None,thick=.004):
    o=mesh(name,P[0],F)
    if len(P)>1:
        o.shape_key_add(name='b');n=len(P)
        for i in range(1,n):
            k=o.shape_key_add(name=f'k{i}');k.data.foreach_set('co',bl(P[i]).astype(np.float32).ravel());t=[frames[0]+(frames[1]-frames[0])*j/(n-1) for j in range(n)]
            k.value=0;k.keyframe_insert('value',frame=t[i-1]);k.value=1;k.keyframe_insert('value',frame=t[i])
            if i<n-1: k.value=0;k.keyframe_insert('value',frame=t[i+1])
        an=o.data.shape_keys.animation_data.action
        try: cv=an.fcurves
        except Exception:
            cv=[c for l in an.layers for st in l.strips for b in st.channelbags for c in b.fcurves]
        for c in cv:
            for q in c.keyframe_points: q.interpolation='LINEAR'
    m=o.modifiers.new('c','COLLISION');s=o.collision;s.thickness_outer=thick;s.thickness_inner=.02;s.cloth_friction=12;s.damping=.4;s.use_culling=True;return o
def simulate(name,V,F,end,pins=None,belt=None,shrink=.5,bend=.06,mass=.035,self_=True,grav=1.,q=6,dist=.005,log=20,sew=None,vel=None):
    o=mesh(name,V,F);md=o.modifiers.new('cl','CLOTH');c=md.settings;c.quality=q;c.mass=mass;c.air_damping=1.2;c.tension_stiffness=40;c.compression_stiffness=30;c.shear_stiffness=8;c.bending_stiffness=bend;c.tension_damping=8;c.compression_damping=8;c.shear_damping=5;c.bending_damping=.2;c.effector_weights.gravity=grav
    k=md.collision_settings;k.use_collision=True;k.collision_quality=4;k.distance_min=dist;k.use_self_collision=self_;k.self_distance_min=dist*.8;k.self_friction=4
    if pins is not None: g=o.vertex_groups.new(name='pin');[g.add([int(i)],float(w),'REPLACE') for i,w in pins];c.vertex_group_mass='pin';c.pin_stiffness=1.
    if belt is not None: g=o.vertex_groups.new(name='belt');[g.add([int(i)],float(w),'REPLACE') for i,w in belt];c.vertex_group_shrink='belt';c.shrink_min=0;c.shrink_max=shrink
    s=bpy.context.scene;s.frame_start=1;s.frame_end=end;md.point_cache.frame_start=1;md.point_cache.frame_end=end;t=time.time()
    for f in range(1,end+1):
        s.frame_set(f)
        if f%log==0: print(name,f,round(time.time()-t,1),'s',flush=True)
    dg=bpy.context.evaluated_depsgraph_get();m=o.evaluated_get(dg).to_mesh();X=np.zeros(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',X);return o,ub(X.reshape(-1,3).astype(float))
