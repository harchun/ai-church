import sys;sys.path.insert(0,'/home/claude/farm')
from hands import *
from scipy.optimize import minimize
ax=np.stack([X,Y,PN],1)
def fj(M,f):
    o=[]
    for q in range(1,4):
        k=f'finger{f}-{q}.R'
        if q==1: o.append((M[k]@np.r_[hd(k),1])[:3])
        o.append((M[k]@np.r_[tl(k),1])[:3])
    return (np.array(o)-W)@ax*.1
RC=.0155;TH=[.0095,.0085,.0075]
def err(p,full=0):
    cy,cz=p[0]*.01,p[1]*.01;c=[p[2+3*i:5+3*i] for i in range(4)];M=posed(c,(([0,1,0],0),([1,0,0],0),([1,0,0],0)))[1];e=0;D=[]
    for f in range(2,6):
        P=fj(M,f)[:,1:];d=[]
        for q in range(3):
            a,b=P[q],P[q+1];t=np.clip(((np.array([cy,cz])-a)@(b-a))/((b-a)@(b-a)),0,1);d.append(np.hypot(*(a+(b-a)*t-[cy,cz])))
        D.append(d);e+=sum(((d[q]-(RC+TH[q]))*100)**2*(1 if q else .6) for q in range(3))
    e+=sum(max(0,x-95)**2+max(0,10-x)**2 for x in p[2:])*.01+sum((p[2+3*i+1]-p[2+3*i+2]*1.5)**2 for i in range(4))*2e-5
    return (e,D) if full else e
x0=np.r_[8.3,2.6,np.tile([45,65,45],4)];r=minimize(err,x0,method='Powell',options=dict(maxiter=12,maxfev=6000,xtol=.05,ftol=1e-4))
print(r.fun,np.round(r.x,1));print(np.round(np.array(err(r.x,1)[1])*1000,1));np.save('out/grip.npy',r.x)
