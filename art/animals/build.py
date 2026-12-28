# 建一種動物：python3 build.py lion [快速]
import sys,time,json,base64,zlib,importlib
from bake import *
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a+1e-12),0,1))
rgb=lambda *c:np.array(c,float)/255
def mix(A,B,t):t=np.asarray(t)[...,None] if np.ndim(t) else t;return A*(1-t)+B*t
class Ctx:pass
def eyegeo(e,r,quv,seg=14,rings=7,th=1.45):
    """眼球前半：以 quad 的 uv 對應虹膜圓盤"""
    c=np.array(e['c'],float);g=nrm(e['g']);up=nrm(np.array([0,1,0.])-g*g[1]);sx=np.cross(up,g);V=[c+g*r];N=[g];U=[(.5,.5)]
    for i in range(1,rings+1):
        a=th*i/rings
        for j in range(seg):
            p=2*np.pi*j/seg;d=g*np.cos(a)+(sx*np.cos(p)+up*np.sin(p))*np.sin(a);V.append(c+d*r);N.append(d);q=.46*a/th;U.append((.5+q*np.cos(p),.5+q*np.sin(p)))
    F=[]
    for j in range(seg):F.append((0,1+j,1+(j+1)%seg))
    for i in range(rings-1):
        for j in range(seg):a=1+i*seg+j;b=1+i*seg+(j+1)%seg;F+=[(a,a+seg,b+seg),(a,b+seg,b)]
    U=np.array(U);o,ux,uy=quv;return np.array(V),np.array(N),o+U[:,:1]*ux+U[:,1:]*uy,np.array(F)
def lidgeo(e,r,quv,seg=10,rings=5,open_=-78):
    """上眼皮：四分之一球殼，靜止時轉到眉骨裡"""
    c=np.array(e['c'],float);g=nrm(e['g']);up=nrm(np.array([0,1,0.])-g*g[1]);sx=np.cross(up,g);V=[];N=[];U=[];R=r*1.07;A=np.radians(open_)
    # 眼皮：以 sx 為軸，從 -100° 到 +0°（閉合時蓋住前面）
    for i in range(rings+1):
        a=np.radians(-8+118*i/rings)+(-A) # 仰角
        for j in range(seg+1):
            t=np.radians(-84+168*j/seg);d=(g*np.cos(a)+up*np.sin(a))*np.cos(t)+sx*np.sin(t);V.append(c+d*R);N.append(d);U.append((.03+.04*j/seg,.03+.04*i/rings))
    F=[]
    for i in range(rings):
        for j in range(seg):a=i*(seg+1)+j;b=a+seg+1;F+=[(a,b,b+1),(a,b+1,a+1)]
    F=np.array(F);V=np.array(V);N=np.array(N)
    fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);
    if (fn*N[F[:,0]]).sum()<0:F=F[:,::-1]
    U=np.array(U);o,ux,uy=quv;return V,N,o+U[:,:1]*ux+U[:,1:]*uy,F,sx
def irisimg(P,e):
    """quad 內的眼睛貼圖：P=(n,2) 0..1"""
    d=P-.5;r=np.linalg.norm(d,axis=1)/.46*1.45;an=np.arctan2(d[:,1],d[:,0]);R=np.random.RandomState(5);f=np.zeros(len(P))
    for k in range(1,60):f+=R.uniform(-1,1)*np.sin(an*k*1.0+R.uniform(0,6.28))*(1 if k>8 else .4)
    f=f/f.std();ri=e.get('iris',.62);px,py=e.get('pupil',(.24,.24)) # 瞳孔橫、直半徑（弧度）
    c0,c1,c2=[np.array(x,float)/255 for x in e.get('col',((58,34,14),(196,134,48),(150,92,34)))];sc=np.array(e.get('sclera',(66,48,40)),float)/255
    t=np.clip((r-max(px,py)*.6)/(ri-max(px,py)*.6),0,1);c=mix(np.repeat(c2[None],len(P),0),np.repeat(c1[None],len(P),0),ss(0,.35,t))*(1+.16*f*ss(0,.2,t))[:,None];c=mix(c,np.repeat(c0[None],len(P),0),ss(.68,1,t));c=mix(c,np.repeat(sc[None],len(P),0),ss(ri*.99,ri*1.07,r));c*=(1-.65*ss(ri*1.15,ri*1.6,r))[:,None]
    a=d/.46*1.45;p=np.sqrt((a[:,0]/px)**2+(a[:,1]/py)**2);c=mix(c,np.repeat(np.array([[.012,.010,.012]]),len(P),0),1-ss(.90,1.06,p));return np.clip(c,0,1)
def run(name,fast=False,show=True):
    t0=time.time();S=importlib.import_module('sp_'+name);a=S.make();o=S.OPT;h=o['h']*(1.8 if fast else 1);res=o['res']//(2 if fast else 1)
    lo=None
    b=S.base(a) if hasattr(S,'base') else a
    V,F=b.mesh(h,close=getattr(b,'close',None));V,F=biggest(V,F);print(name,'高模',len(V),len(F),round(time.time()-t0,1))
    if o.get('half'):
        k=(V[F][:,:,0]>-h*.3).all(1);F=F[k];V,F,_=compact(V,F);V[np.abs(V[:,0])<h*.35,0]=0
    N=b.grad(V,h*.6);D=o.get('detail',());nt=o['tri']//(2 if o.get('half') else 1)
    F0,er=simp(V,F,nt,D,N,o.get('nw',.02));V0,F0,_=compact(V,F0);V0,F0=biggest(V0,F0);print('  減面',len(V0),len(F0),'誤差',round(er,5),round(time.time()-t0,1))
    # 眼睛用的方塊一起排進圖
    qs=o.get('eyequad',.26);n0=len(V0);far=V0.max(0)+np.array([3,0,0.]);Q=np.array([far,far+[0,0,qs],far+[0,qs,qs],far+[0,qs,0]]);Vq=np.concatenate([V0,Q]).astype(np.float32);Fq=np.concatenate([F0,np.array([[0,1,2],[0,2,3]])+n0]).astype(np.int32)
    m,I,uv=unwrap(Vq,Fq,D,o.get('cost',4),res);qv=np.nonzero(m>=n0)[0];qc={int(m[i])-n0:uv[i] for i in qv};quv=(qc[0],qc[3]-qc[0],qc[1]-qc[0]) # 原點、右、上（quad 的 y、z）
    V1=Vq[m];keep=(m[I]<n0).all(1);I1=I[keep];N1=a.grad(V1,.004)
    # 烘焙（分批、每批是隨機的一部分，統計值才一致）
    id,tr,bc=raster(uv,I1,res);gu,gv=uvgrad(V1,uv,I1);n=len(id);R=np.random.RandomState(0);perm=R.permutation(n);cs=o.get('chunk',int(min(240000,240000*90/len(a.P))));del V,F,N;col=np.zeros((res*res,3),np.float32);nm=np.zeros((res*res,3),np.float32);wn=np.zeros((res*res,3),np.float32);mask=np.zeros(res*res,bool);bad=0
    for q0 in range(0,n,cs):
        pk=perm[q0:q0+cs];ii,t_,b_=id[pk],tr[pk],bc[pk];P=(V1[I1[t_]]*b_[...,None]).sum(1).astype(np.float32);Ni=nrm((N1[I1[t_]]*b_[...,None]).sum(1));P0=P.copy();P=a.proj(P,4,.0015)
        c=Ctx();c.a=a;c.P=P;Nb=a.grad(P,o.get('nb',.008));c.Nb=Nb;c.D,c.T=a.parts(P);c.flow,c.w,c.U=flow(a,P,Nb,D=c.D,T=c.T);soft=c.w[:,[i for i,x in enumerate(c.U) if a.meta[x]['tag'] in o.get('soft',('body','wool','thigh','shoulder','arm','legF','legH','tail'))]].sum(1)[:,None];nf=a.grad(P,o.get('ne',.0025));soft=np.clip(soft*1.3-.3,0,1);c.N=nrm(nf*(1-soft)+Nb*soft)
        ok=(np.abs(a.ev(P))<.002)&((c.N*Ni).sum(1)>.05)&(np.linalg.norm(P-P0,axis=1)<o.get('pmax',.07))
        c.ao=a.ao(P,Nb,o.get('aor',.22))*.6+.4*a.ao(P,c.N,o.get('aor',.22)*.23)
        S.flowfix(c) if hasattr(S,'flowfix') else None
        C=c.flow-c.N*(c.flow*c.N).sum(1,keepdims=True);c.C=nrm(C);c.hgt=None;S.paint(c) # 填 c.col(sRGB) c.rough c.hgt
        if c.hgt is not None:
            e=o.get('be',.0012);tx=c.C;ty=np.cross(c.N,tx);h0=c.hgt(P);hx=c.hgt(P+tx*e);hy=c.hgt(P+ty*e);nd=nrm(c.N-tx*((hx-h0)/e)[:,None]-ty*((hy-h0)/e)[:,None])
        else:nd=c.N
        tn=tangent(nd,Ni,gu[t_],gv[t_]);col[ii]=np.clip(c.col*(o.get('aomin',.45)+(1-o.get('aomin',.45))*c.ao)[:,None],0,1);nm[ii]=np.stack([tn[:,0]*.5+.5,tn[:,1]*.5+.5,c.rough],1);wn[ii]=nd
        ok&=(c.ao>.02)|(c.N[:,1]<-.9);bad+=int((~ok).sum());mask[ii[ok]]=True;del c
    print('  貼圖點',n,'無效',bad,round(time.time()-t0,1))
    # 眼睛方塊
    yy,xx=np.mgrid[0:res,0:res];pt=np.stack([(xx.ravel()+.5)/res,(yy.ravel()+.5)/res],1);Mq=np.linalg.inv(np.stack([quv[1],quv[2]],1));q=(pt-quv[0])@Mq.T;k=((q>-.01)&(q<1.01)).all(1)
    if len(a.eyes):
        img=irisimg(q[k],a.eyes[0]);cor=(q[k]<.16).all(1);img[cor]=np.array(a.eyes[0].get('lid',(120,92,64)))/255;col[k]=img;nm[k]=np.array([.5,.5,.10]);nm[np.nonzero(k)[0][cor]]=np.array([.5,.5,.8])
    mask[k]=True
    col=fill(col.reshape(res,res,3),mask.reshape(res,res));nm=fill(nm.reshape(res,res,3),mask.reshape(res,res));wn=fill(wn.reshape(res,res,3),mask.reshape(res,res));print('  烘焙',round(time.time()-t0,1))
    # 權重
    D1,T1=a.parts(V1);B=bones(a,D1,T1,o.get('sig',.018));names=list(a.J);W=np.stack([B.get(b,np.zeros(len(V1))) for b in names],1);miss=[b for b in B if b not in names];assert not miss,miss
    # 焊接後平滑
    u,inv=np.unique(np.round(V1*1e5).astype(np.int64),axis=0,return_inverse=True);inv=inv.ravel();X=np.zeros((len(u),len(names)));X[inv]=W;X=nbr_smooth(inv[I1],len(u),X,o.get('ws',2));W=X[inv]
    # 毛長、毛向（頂點）
    fl,w1,U1=flow(a,V1,N1,D=D1,T=T1);c1=Ctx();c1.a=a;c1.P=V1;c1.N=N1;c1.Nb=N1;c1.D,c1.T,c1.w,c1.U,c1.flow=D1,T1,w1,U1,fl
    S.flowfix(c1) if hasattr(S,'flowfix') else None
    f1=nrm(c1.flow-N1*(c1.flow*N1).sum(1,keepdims=True));L1=S.furlen(c1)
    if hasattr(S,'weights'):W=S.weights(c1,W,names)
    G=dict(V=V1,N=N1,uv=uv,W=W,F=I1,fur=L1,comb=f1,names=names)
    # 只留用到的頂點
    used=np.unique(I1);mp=np.full(len(V1),-1);mp[used]=np.arange(len(used));
    for k_ in('V','N','uv','W','fur','comb'):G[k_]=G[k_][used]
    G['F']=mp[I1]
    # LOD
    G['L']=[G['F']]
    for r in o.get('lod',(.33,.10)):
        q,er=simp(G['V'],G['F'],int(len(G['F'])*r),D);G['L'].append(q);print('  LOD',len(q),round(er,4))
    # 眼睛、眼皮
    for e in a.eyes:
        if o.get('half') and e['c'][0]<0:continue
        v,n,u_,f=eyegeo(e,e['r'],quv);addg(G,v,n,u_,f,'head');
        if e.get('blink',True):v,n,u_,f,ax=lidgeo(e,e['r'],quv);addg(G,v,n,u_,f,e['lidb'],lod=1);e['ax']=ax
    G['J']=a.J;G['eyes']=a.eyes
    if o.get('post'):
        sc_=np.array(o['post'],float);G['V']=(G['V']*sc_).astype(np.float32);G['N']=nrm(G['N']/sc_).astype(np.float32);G['J']={b:(p,np.asarray(q)*sc_) for b,(p,q) in a.J.items()}
    G['mirror']=int(bool(o.get('half')));np.save(f'cache/{name}_col.npy',(col*255).astype(np.uint8));np.save(f'cache/{name}_nm.npy',(nm*255).round().astype(np.uint8));np.save(f'cache/{name}_wn.npy',wn.astype(np.float16))
    if show:preview(name,G,col,wn,o)
    import pickle;pickle.dump(G,open(f'cache/{name}.pkl','wb'));print('  完成',round(time.time()-t0,1));return G,col,nm
def addg(G,v,n,u,f,b,lod=3):
    o=len(G['V']);W=np.zeros((len(v),len(G['names'])));W[:,G['names'].index(b)]=1
    G['V']=np.concatenate([G['V'],v]).astype(np.float32);G['N']=np.concatenate([G['N'],n]).astype(np.float32);G['uv']=np.concatenate([G['uv'],u]).astype(np.float32);G['W']=np.concatenate([G['W'],W]);G['fur']=np.concatenate([G['fur'],np.zeros(len(v))]);G['comb']=np.concatenate([G['comb'],np.zeros((len(v),3))])
    for i in range(min(lod,len(G['L']))):G['L'][i]=np.concatenate([G['L'][i],np.asarray(f)+o]).astype(np.int32)
def preview(name,G,col,wn,o,views=((90,4),(38,8),(0,3)),W=760,H=640,lod=0):
    # 物件空間法線貼圖預覽
    V,F=G['V'],G['L'][lod];uv=G['uv'];NN=G['N']
    if G.get('mirror'):F=np.concatenate([F,F[:,::-1]+len(V)]);V=np.concatenate([V,V*MX]).astype(np.float32);uv=np.concatenate([uv,uv]);NN=np.concatenate([NN,NN*MX]).astype(np.float32)
    c=(V.min(0)+V.max(0))/2;s=np.linalg.norm(V.max(0)-V.min(0))
    def sh(at,d,az,el,W=W,H=H,fov=22):
        import clay
        # 先描出 uv
        T=np.concatenate([col**2.2,wn],2).astype(np.float32);return texview(V,F,NN,uv,T,az,el,at,d,fov,W,H)
    ims=[sh(c,s*.5/np.tan(np.radians(11))*.88,*v) for v in views]
    hd=np.array(o.get('look',c));ims+=[sh(hd,o.get('lookd',2.2),*v) for v in o.get('lookv',((0,2),(42,5),(90,2)))]
    clay.sheet(ims,3,f'p_{name}.jpg')
def texview(V,F,N,uv,T,az,el,at,d,fov,W,H,ss_=2,key=(-.45,.75,.55)):
    a,e=np.radians(az),np.radians(el);w=np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]);eye=np.array(at)+w*d;z=-w;x=np.cross(z,[0,1,0]);x/=np.linalg.norm(x);y=np.cross(x,z)
    M=np.stack([np.r_[x,-x@eye],np.r_[y,-y@eye],np.r_[z,-z@eye]]).astype(np.float32).ravel();w2,h2=W*ss_,H*ss_;fo=h2/2/np.tan(np.radians(fov/2));Z=np.empty(w2*h2,np.float32);O=np.zeros((h2*w2,9),np.float32)
    V=np.ascontiguousarray(V,np.float32);N=np.ascontiguousarray(N,np.float32);uv=np.ascontiguousarray(uv,np.float32);F=np.ascontiguousarray(F,np.int32)
    clay.R.ras(clay.P(V),clay.P(N),None,clay.P(uv),F.ctypes.data_as(clay.ip),len(F),clay.P(M),ct.c_float(fo),ct.c_float(w2/2),ct.c_float(h2/2),0,w2,h2,clay.P(Z),clay.P(O));O=O.reshape(h2,w2,9);hit=(Z<1e29).reshape(h2,w2);R=T.shape[0]
    mp=lambda q:cv2.remap(q,(O[...,6]*R-.5).astype(np.float32),(O[...,7]*R-.5).astype(np.float32),cv2.INTER_LINEAR)
    c=mp(T[...,:3]);n=mp(T[...,3:6]);n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-9
    k=nrm(x*key[0]+y*key[1]-z*key[2]);kl=np.clip(n@k,0,1);sky=.5+.5*n[...,1];hv=nrm(k-z);sp=np.clip(n@hv,0,1)**24
    im=c*(kl[...,None]*np.array([1.75,1.62,1.42])+sky[...,None]*np.array([.42,.52,.66])*.9+np.array([.10,.09,.07]))+sp[...,None]*.03;im=np.where(hit[...,None],im,np.array([.34,.46,.30])*.8);im=im/(1+im*.25);im=(np.clip(im,0,1)**(1/2.2)*255).astype(np.uint8)
    return cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA)
if __name__=='__main__':run(sys.argv[1],len(sys.argv)>2 and sys.argv[2]=='f')
