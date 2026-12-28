# 手裡的器物（公尺；原點與方向見各函式）
import sys;sys.path.insert(0,'/home/claude/relief')
from rel import cat,box,tube,sph,lathe,grid,spl,put,rx,ry,rz
import numpy as np
def book(w=.17,h=.235,t=.050):
    """原點在書中心；x=寬(書口在 +x) y=高 z=厚"""
    L=[box((0,0,z),(w,h,.007)) for z in(-t/2,t/2)];a=np.linspace(np.pi/2,3*np.pi/2,9);sp=np.array([[[-w/2+np.cos(b)*t*.42,y,np.sin(b)*(t/2+.0035)] for b in a] for y in(-h/2,h/2)]);L.append(grid(sp))
    pg=np.array([[[x,y,z] for z in np.linspace(-t/2+.004,t/2-.004,14)] for x,y in((-w/2,h/2-.006),(w/2-.008,h/2-.006),(w/2-.008,-h/2+.006),(-w/2,-h/2+.006))]);pg[1:3,::2,0]-=.0016;L.append(grid(pg));
    for y in(-h*.36,-h*.12,h*.12,h*.36): L.append(tube([[-w/2-.0*1+np.cos(b)*t*.46,y,np.sin(b)*(t/2+.005)] for b in a],.0045,8))
    for z in(-t/2-.004,t/2+.004):
        L+=[box((0,0,z),(w*.10,h*.62,.005)),box((0,h*.10,z),(w*.50,h*.075,.005))]
        for sx in(-1,1):
            for sy in(-1,1): L.append(box((sx*w*.41,sy*h*.43,z),(w*.13,h*.09,.006)))
    for y in(-h*.25,h*.25): L.append(box((w/2,y,0),(.010,.020,t+.012)))
    return cat(L)
def key(l=.34,r=.052,s=1.):
    """柄環在上、齒在下；沿 y"""
    a=np.linspace(0,2*np.pi,25);L=[tube(np.c_[np.cos(a)*r,np.sin(a)*r+l*.5-r,a*0],.0105,10)]
    for b in np.linspace(0,2*np.pi,4,endpoint=False)+.785: L.append(sph((np.cos(b)*r*1.0,np.sin(b)*r+l*.5-r,0),.0165,10))
    L+=[box((0,l*.5-r,0),(r*1.7,.012,.012)),box((0,l*.5-r,0),(.012,r*1.7,.012)),tube([[0,l*.5-2*r,0],[0,-l*.5,0]],.0115,10),lathe([[.0115,l*.5-2*r-.004],[.021,l*.5-2*r-.012],[.014,l*.5-2*r-.024],[.019,l*.5-2*r-.034],[.0115,l*.5-2*r-.044]],14),sph((0,-l*.5,0),.015,10)]
    for x,y,w,h in((.052,-l*.5+.040,.080,.016),(.052,-l*.5+.092,.080,.016),(.080,-l*.5+.066,.018,.062),(.030,-l*.5+.066,.014,.030)): L.append(box((x,y,0),(w,h,.013)))
    return cat(L)
def sword(l=1.12):
    """劍尖朝下在原點，握柄在上；沿 y"""
    h0=l*.78;q=[];
    for y,w in((0,.001),(.05,.020),(.10,.027),(h0*.6,.031),(h0,.035)): q.append([[w,y,0],[w*.35,y,.0072],[0,y,.0050],[-w*.35,y,.0072],[-w,y,0],[-w*.35,y,-.0072],[0,y,-.0050],[w*.35,y,-.0072],[w,y,0]])
    L=[grid(np.array(q))];c=np.linspace(-.125,.125,13);L.append(tube([[x,h0+.012-.018*(x/.125)**2,0] for x in c],.0125+.004*(abs(c)/.125)**3,12));L+=[sph((s*.128,h0-.008,0),.0195,14) for s in(-1,1)]
    y0,y1=h0+.02,l-.045;L.append(tube([[0,y,0] for y in np.linspace(y0,y1,30)],.0150+.0016*np.sin(np.arange(30)*np.pi),12));L.append(sph((0,l-.022,0),(.029,.028,.022),18));return cat(L)
def scroll_closed(l=.30,r=.030):
    L=[lathe([[.001,-l/2-.03],[.011,-l/2-.03],[.013,-l/2-.018],[.008,-l/2-.008],[.008,-l/2]],14),lathe([[.008,l/2],[.008,l/2+.008],[.013,l/2+.018],[.011,l/2+.03],[.001,l/2+.03]],14)]
    a=np.linspace(0,2*np.pi*3.4,90);R=np.linspace(r*.30,r,90);L.append(grid(np.array([[[np.cos(b)*q,y,np.sin(b)*q] for b,q in zip(a,R)] for y in(-l/2,l/2)])));b=np.linspace(0,2*np.pi,25);L.append(grid(np.array([[[np.cos(c)*r*1.0,y,np.sin(c)*r*1.0] for c in b] for y in(-l/2,l/2)])))
    L.append(tube(np.c_[np.cos(b)*(r+.003),b*0+.012,np.sin(b)*(r+.003)],.0052,8));return cat(L)
def scroll_open(w=.27,l=.62,r=.026,wave=.02):
    """垂掛展開的書卷：上端一軸在原點，往 -y 展開，下端一軸；字行刻痕"""
    n=60;y=np.linspace(0,-l,n);z=wave*np.sin(np.linspace(0,1,n)*np.pi*1.6)*np.linspace(0,1,n);xs=np.linspace(-w/2,w/2,40);P=[]
    for i in range(n): P.append([[x,y[i],z[i]+r+(-.0032 if (i%4 in(1,2) and 4<i<n-6 and abs(x)<w*.40 and np.sin(x*190+i*7.7)+np.sin(x*413+i*3.1)>-.35) else 0)] for x in xs])
    P=np.array(P);L=[grid(P),grid((P-np.array([0,0,.007]))[:,::-1])]
    for yy,zz in((0,0),(-l,z[-1])):
        a=np.linspace(0,2*np.pi,25);L.append(grid(np.array([[[x,yy+np.cos(b)*r,zz+np.sin(b)*r] for b in a] for x in(-w/2,w/2)])))
        for s in(-1,1): L.append(put(lathe([[r,0],[r*.96,.001],[.015,.004],[.013,.016],[.021,.026],[.021,.038],[.001,.050]],14),1,rz(-s*np.pi/2),(s*w/2,yy,zz)))
    return cat(L)
def tablets(w=.24,h=.40,t=.038):
    """兩塊圓頂石版併排，原點在底邊中央；刻一到十（羅馬數字以刻痕表示）"""
    L=[]
    for s in(-1,1):
        cx=s*w*.5+s*.002;a=np.linspace(0,np.pi,17);o=[[cx+w*.5,0]]+[[cx+np.cos(b)*w*.5,h-w*.5+np.sin(b)*w*.5] for b in a]+[[cx-w*.5,0]];o=np.array(o);c=o.mean(0);bev=lambda k:c+(o-c)*k
        for z,dz in((t/2,1),(-t/2,-1)):
            f0=np.c_[bev(1.),np.full(len(o),z-dz*.005)];f1=np.c_[bev(.955),np.full(len(o),z)];L.append(grid(np.stack([f0,f1]) if dz>0 else np.stack([f1,f0])));cc=np.array([[c[0],c[1],z]]);V=np.concatenate([f1,cc]);m=len(o);L.append((V,np.array([[i,(i+1)%m,m] if dz>0 else [(i+1)%m,i,m] for i in range(m)])))
        L.append(grid(np.stack([np.c_[o,np.full(len(o),-t/2+.005)],np.c_[o,np.full(len(o),t/2-.005)]])))
        for r in range(5):
            yy=h*.70-r*h*.135;g=np.random.default_rng(r+(s+1)*7);x=cx-w*.36
            while x<cx+w*.36: q=g.uniform(.012,.030);L.append(box((x+q/2,yy,t/2+.0015),(q*.72,h*.055,.005)));x+=q
    return cat(L)
def staff(l=1.75,crook=False,r=.0165,seed=0):
    g=np.random.default_rng(seed);n=26;y=np.linspace(0,l,n);P=np.c_[np.cumsum(g.normal(0,.0016,n)),y,np.cumsum(g.normal(0,.0016,n))];R=r*(1+.12*np.sin(np.arange(n)*2.3)+g.normal(0,.05,n))
    if crook: a=np.linspace(0,np.pi*1.25,16);c=P[-1]+np.array([-.075,0,0]);P=np.r_[P,np.c_[c[0]+.075*np.cos(a[1:]),c[1]+.095*np.sin(a[1:]),np.full(15,c[2])]];R=np.r_[R,np.linspace(r,r*.7,15)]
    L=[tube(P,R,12),sph(P[0],r*1.05,10),sph(P[-1],R[-1]*1.02,10)]
    for i in(6,12,17,22): L.append(sph(P[i]+np.array([.008,0,.004]),r*1.15,10))
    return cat(L)
def cross(h=2.0,w=1.05,t=.085,at=.70):
    L=[]
    for q in(((0,h/2,0),(t,h,t*.8)),((0,h*at,0),(w,t,t*.8))):
        c,s=np.array(q[0]),np.array(q[1]);b=.012;V,F=box(c,s);L.append((V,F))
    return cat(L)
def saltire(h=1.9,w=1.35,t=.12):
    a=np.arctan2(w,h);l=np.hypot(h,w);return cat([put(box((0,0,0),(t,l,t*.7)),1,rz(s*a),(0,h/2,-s*t*.30)) for s in(1,-1)])
def harp(h=.74):
    a=np.linspace(0,1,24);neck=spl([[-.02,h*.86,0],[.10,h*.99,0],[.22,h*.90,0],[.36,h*.98,0]],24);body=spl([[-.02,h*.86,0],[-.05,h*.5,0],[.0,h*.12,0],[.09,0,0]],24);pil=spl([[.36,h*.98,0],[.385,h*.6,0],[.30,h*.22,0],[.09,0,0]],24)
    L=[tube(neck,.021-.004*a,12),tube(pil,.017+.003*np.sin(a*np.pi),12),tube(body,.030+.018*a,14),sph((.375,h*.985,0),.034,14),sph((-.022,h*.87,0),.030,14)]
    for i in range(10): u=(i+.8)/11;p=neck[int(u*23)];q=body[int((.12+u*.80)*23)];L.append(tube([p,q],.0030,5))
    return cat(L)
def crown(r=.092,ry_=.112,h=.050):
    n=96;a=np.linspace(0,2*np.pi,n+1);hh=h*(.62+.38*np.abs(np.sin(a*5))**1.6);o=np.array([[[np.cos(b)*(r+k),y*q,np.sin(b)*(ry_+k)] for b,q in zip(a,hh/h)] for y,k in((0,.004),(h,.009))]);i=np.array([[[np.cos(b)*(r+k),y*q,np.sin(b)*(ry_+k)] for b,q in zip(a[::-1],hh[::-1]/h)] for y,k in((0,-.002),(h,.003))]);tp=np.stack([o[1],i[1][::-1]]);L=[grid(o),grid(i),grid(tp)]
    for y in(.004,.022): L.append(tube([[np.cos(b)*(r+.006),y,np.sin(b)*(ry_+.006)] for b in a],.0042,8))
    for k in range(10): b=(k+.5)*np.pi/5;L.append(sph((np.cos(b)*(r+.010),h+.004,np.sin(b)*(ry_+.010)),.0085,10))
    for k in range(20): b=k*np.pi/10;L.append(sph((np.cos(b)*(r+.008),.0132,np.sin(b)*(ry_+.008)),.0056,8))
    return cat(L)
def quill(l=.26):
    t=np.linspace(0,1,16);P=np.c_[t*0,t*l,.03*t*t];L=[tube(P,.0028*(1-.6*t)+.0005,8)];w=.017*np.sin(np.pi*np.clip((t-.25)/.75,0,1)**.7)**.8;L.append(grid(np.array([[[-w[i],P[i,1]-.02*(w[i]>0),P[i,2]+.002],[0,P[i,1],P[i,2]],[w[i],P[i,1]-.02*(w[i]>0),P[i,2]+.002]] for i in range(16)])));return cat(L)
def plinth(rx_=.36,rz_=.30,h=.10,n=40,seed=0,rock=0.):
    g=np.random.default_rng(seed);a=np.linspace(0,2*np.pi,n+1);sq=lambda b:(abs(np.cos(b))**6+abs(np.sin(b))**6)**(-1/6);pr=[(0,h),(.93,h),(.985,h-.006),(1.,h-.020),(1.,.018),(.985,.004),(.97,0)];return grid(np.array([[[np.cos(b)*sq(b)*rx_*k,y,np.sin(b)*sq(b)*rz_*k] for b in a[::-1]] for k,y in pr]))
def bookopen(w=.165,h=.235,t=.022):
    """攤開的書：原點在書脊底，書頁朝 +z，書脊沿 y"""
    L=[]
    for s in(1,-1):
        x=np.linspace(0,1,14);z=t*(.25+.95*np.sin(np.pi*np.clip(x*.95+.02,0,1))**.55*(1-.35*x));P=[[[s*w*u,y,zz-(.0016 if (int(y*150)%2==0 and .14<u<.86 and abs(y)<h*.40) else 0)] for u,zz in zip(x,z)] for y in np.linspace(-h/2,h/2,36)];P=np.array(P);L.append(grid(P if s<0 else P[:,::-1]));L.append(box((s*w*.515,0,-.003),(w*1.05,h*1.04,.006)))
        e=np.array([[[s*w,y,zz] for zz in(0,z[-1])] for y in(-h/2,h/2)]);L.append(grid(e if s<0 else e[:,::-1]));
        for yy,q in((-h/2,1),(h/2,-1)): e=np.array([[[s*w*u,yy,0] for u in x],[[s*w*u,yy,zz] for u,zz in zip(x,z)]]);L.append(grid(e if s*q<0 else e[::-1]))
    return cat(L)
