"""道具：掃描模型減面 + 自己做的農具、陶器、床、井…，全部收進一張圖集"""
import sys,pickle;sys.path.insert(0,'/home/claude/farm')
from lib import *
from geo import *
from atlas import *
import tiles,os
TX='/home/claude/dl/'
def tf(k,kind): 
    f=glob.glob(f'{TX}p_textures-*/{k}/1k/*_{kind}_1k.jpg');return im(f[0])
A=Atlas(2048);RAW={}
# ---------- 掃描 ----------
def scan(n,key,w,h,tris,sel=None,mat=None,R=None,k=1.,ang=40,ao=.75,cen=True,parts=None,drop=()):
    """讀一個掃描模型（可只挑幾個零件），減面，存成 RAW[n]；parts 給定時每個零件各存一份"""
    clear();L=load(key)
    if sel: L=[o for o in L if any(s in o.name for s in sel)]
    col=texf(key,'diff');ix=0
    if mat: col=[f for f in col if mat in f]
    c=col[0];nor=c.replace('_diff_','_nor_gl_');arm=im(c.replace('_diff_','_arm_'))
    d=srgb(lin(im(c))*(1-ao+ao*arm[...,:1]));A.add(n.split('/')[0],d,im(nor),arm[...,1],None,w,h);MT=arm[...,2]
    tot=sum(len(o.data.polygons)*2 for o in L);g=None
    def one(L,t):
        q=sum(max(1,o.data.calc_loop_triangles() or len(o.data.loop_triangles)) for o in L);G0=G()
        for o in L:
            deci(o,max(24,int(t*len(o.data.loop_triangles)/q)));p,_,u,T=arr(o,drop);x=np.clip((u[:,0]%1)*(MT.shape[1]-1),0,MT.shape[1]-1).astype(int);y=np.clip((1-u[:,1]%1)*(MT.shape[0]-1),0,MT.shape[0]-1).astype(int);G0.add(G(p,np.clip(u,0,1),T,None,MT[y,x]))
        if R is not None: G0.tf(R)
        G0.P*=k
        if cen: a,b=G0.P.min(0),G0.P.max(0);G0.P-=[(a[0]+b[0])/2,a[1],(a[2]+b[2])/2]
        return G0.norms(ang)
    if parts:
        for m,(s,t) in parts.items(): RAW[m]=(one([o for o in L if any(o.name.endswith(q) or (len(q)>3 and q in o.name) for q in s)],t),n)
    else: RAW[n]=(one(L,tris),n)
def own(n,tile,g,ang=45): RAW[n]=(g.norms(ang) if g.N is None else g,tile)
def normt(c,base,con=1.,hue=.5):
    """把一張貼圖的平均色調成 base（線性），保留紋理"""
    l=lin(c);L=(l*[.3,.6,.1]).sum(-1,keepdims=True);m=L.mean();r=(L/m)**con;h=l/np.maximum(L,1e-4);h/=h.reshape(-1,3).mean(0);return srgb(np.clip(np.array(base)*r*(1+(h-1)*hue),0,1))
def build():
    R=np.random.default_rng(11)
    scan('hammer','cross_pein_hammer',384,384,1500,ang=35)
    scan('barrelp','wooden_barrels_01',512,512,0,mat='pieces',ang=35,parts={'bp1':(['piece01'],1100),'bp3':(['piece03'],700),'bp4':(['piece04'],120),'bp5':(['piece05'],120),'bp6':(['piece06'],120),'bp8':(['piece08'],260)})
    scan('barrel','wooden_barrels_01',384,384,3000,sel=['barrel01'],mat='barrel01',ang=35)
    scan('crate','wooden_crate_01',384,384,1100,ang=35)
    scan('chest','treasure_chest',512,512,0,ang=35,cen=False,parts={'chestb':(['bottom','handle','lock'],3000),'chestl':(['lid'],2200)})
    scan('wicker','wicker_basket_01',512,512,7000,ang=60)
    scan('bucket','wooden_bucket_01',384,384,1400,ang=35)
    scan('stool','wooden_stool_02',384,384,900,k=2.35,ang=40)
    scan('table','WoodenTable_01',384,384,952,k=1.,ang=30)
    scan('pot','ceramic_pot',256,256,1300,k=.42,ang=50)
    scan('brass','brass_pot_02',256,256,1000,k=.95,ang=45)
    scan('plate','carved_wooden_plate',256,256,500,ang=50)
    scan('bowl','wooden_bowl_02',256,256,700,ang=60)
    scan('spoon','wooden_spoon',128,256,300,ang=60)
    scan('lantern','brass_diya_lantern',256,256,1700,sel=['brass_diya_lantern'],k=1.55,ang=40,drop=('glass','flame'))
    scan('candle','wooden_candlestick',128,128,420,ang=50)
    scan('stump','tree_stump_01',384,384,1500,k=.48,ang=60)
    scan('rocka','rock_07',384,384,420,ang=60);A.L['rocka']['r']=np.clip(A.L['rocka']['r'],.8,1);A.L['rocka']['c']=normt(A.L['rocka']['c'],(.30,.235,.165),.9,.6)
    scan('rockb','stone_01',256,256,360,ang=60,k=2.);A.L['rockb']['c']=normt(A.L['rockb']['c'],(.34,.265,.185),.9,.5)
    scan('branch','dry_branches_medium_01',384,384,0,ang=60,parts={'bra':(['_a'],520),'brb':(['_b'],420),'brc':(['_c'],380)})
    scan('log','dead_tree_trunk',512,256,0,ang=60,parts={'log':(['dead_tree'],900),'logl':(['dead_tree'],190)})
    scan('bark','bark_debris_01',256,256,0,ang=60,parts={'bka':(['_a'],300),'bkb':(['_b'],300),'bkc':(['_c'],320)})
    # 木頭調亮一點，陰影裡才看得出來
    for k,b in (('log',(.165,.125,.085)),('branch',(.190,.155,.115)),('bark',(.175,.128,.086)),('barrelp',(.150,.088,.048))): A.L[k]['c']=normt(A.L[k]['c'],b,.95,.6)
    # ---------- 自己做的材質格 ----------
    c=im(SRC['picke_dirty_01']+'/textures/picke_dirty_01_diff_1k.jpg')[240:1000,352:592];a=im(SRC['picke_dirty_01']+'/textures/picke_dirty_01_arm_1k.jpg')[240:1000,352:592];nn=im(SRC['picke_dirty_01']+'/textures/picke_dirty_01_nor_gl_1k.jpg')[240:1000,352:592];nn=nn.copy();nn[...,0]=(nn[...,0]-nn[...,0].mean(0,keepdims=True))+.5
    A.add('hnd',srgb(lin(c)*np.array([1.0,.86,.66])*1.05),nn,np.clip(a[...,1]*.85,0,1),None,128,512)
    D=SRC['rusted_spade_01']+'/textures/rusted_spade_01_';b=(slice(520,1006),slice(20,336));c=im(D+'diff_1k.jpg')[b];a=im(D+'arm_1k.jpg')[b];A.add('irn',c*.92,im(D+'nor_gl_1k.jpg')[b],np.clip(a[...,1]*.9+.05,0,1),None,256,256)
    A.add('stn',normt(tf('sandstone_cracks','diff'),(.47,.36,.24),1.15,.6),tf('sandstone_cracks','nor_gl'),tf('sandstone_cracks','arm')[...,1],None,384,384)
    q=(slice(0,512),slice(0,512));cl=tf('clay_floor_001','diff')[q];A.add('cly',normt(cl,(.36,.155,.075),1.25,.3),tf('clay_floor_001','nor_gl')[q],.78,None,256,256)
    q=(slice(0,256),slice(0,256));A.add('lin',normt(tf('cotton_jersey','diff')[q],(.58,.51,.40),1.6,.3),tf('cotton_jersey','nor_gl')[q],.92,None,192,192)
    A.add('wol',normt(tf('caban','diff')[q],(.5,.5,.5),1.5,0),tf('caban','nor_gl')[q],.95,None,192,192)
    # 織毯：條紋與菱形，上下有流蘇
    w,h=192,320;y,x=np.mgrid[0:h,0:w];t=y/h;S=np.zeros((h,w,3));S[:]=(.50,.40,.27);red=(.30,.045,.035);ind=(.05,.07,.15);och=(.48,.27,.07)
    for a0,a1,cc in ((.05,.09,red),(.10,.115,ind),(.125,.20,red),(.21,.225,och),(.24,.26,ind),(.74,.76,ind),(.775,.79,och),(.80,.875,red),(.885,.90,ind),(.91,.95,red)): S[(t>=a0)&(t<a1)]=cc
    dm=np.abs(((x/w*6)%1)-.5)*2*.09+np.abs(t-.5);m=(dm<.205)&(dm>.155)|(dm<.10)&(dm>.06);S[m&(t>.27)&(t<.73)]=red;S[(dm<.045)&(t>.27)&(t<.73)]=ind;S[(t>.265)&(t<.28)|(t>.72)&(t<.735)]=och
    we=(.5+.5*np.sin(x*np.pi/1.5))*(.5+.5*np.sin(y*np.pi/1.5+np.pi*(x//3%2)));S*=(.72+.5*we+.12*fbm(w,h,8,3,5))[...,None];A.add('rug',srgb(np.clip(S,0,1)),nfromh(we*1.2),.95,None,w,h)
    # 皮膚：把手那一塊放大，補上毛孔、關節的紅與紋路
    sk=im('/home/claude/mh/npm/x_makehuman-data/package/public/data/skins/middleage_caucasian_male/textures/middleage_lightskinned_male_diffuse.png');S0=sk.shape[0];b=(slice(int((1-.2)*S0)-1,S0),slice(int(.355*S0),int(.56*S0)+1));c=rs(lin(sk[b]),320,320);f=fbm(320,320,90,2,3)*.5+fbm(320,320,24,4,4)*.5;c=c*(1+.10*f[...,None])*np.array([.98,.90,.84]);A.add('skn',srgb(np.clip(c,0,1)),nfromh(fbm(320,320,80,2,9)*.9+fbm(320,320,30,2,8)*.5),.62,None,320,320)
    A.add('wht',np.ones((64,64,3),np.float32)*.95,None,.92,None,64,64)
    T=tiles.cut();h_=np.concatenate([np.concatenate([t[0] for t in T[i:i+4]],1) for i in range(0,16,4)],0);a_=np.concatenate([np.concatenate([t[1] for t in T[i:i+4]],1) for i in range(0,16,4)],0);A.add('til',h_,nfromh(np.clip(h_.mean(-1),0,1)*2.2),np.clip(a_[...,1],.6,1),None,256,512)
    # ---------- 農具 ----------
    def handle(L,r,bow=.006,n=12,seg=12,taper=.0,k0=0.): 
        y=np.linspace(0,L,seg+1);C=np.stack([bow*np.sin(y/L*np.pi)+.0015*np.sin(y*23),y,.0015*np.cos(y*17)],1);r_=r*(1+.05*np.sin(y*31)+taper*(y/L-.5));r_[0]*=.9;r_[-1]*=.95;return tube(C,r_,n,(1,1),sq=(1,.86))
    hoe=handle(1.28,.0158,.008);ir=G()
    # 鋤頭：套環、頸、刃（往前彎，刃口磨亮）
    ir.add(lathe([[.0165,-.03],[.0235,-.027],[.0245,0],[.0235,.027],[.0165,.03]],16,(1,.25)).tf(None,(0,1.245,0)))
    def blade(u,v): # u 橫 0..1，v 由刃口(0)到頸(1)
        w_=.082*(1-.34*v**1.6);x=(u-.5)*2*w_;z=-.205+.185*v;y=1.245-.055+.052*v-.012*(1-v)**2-.006*(1-(2*u-1)**2);return np.stack([x,y,z],1),np.stack([u,v*.96+.02],1)
    for s in (1,-1): b=grid(6,8,blade,flip=s<0);b.P[:,1]+=s*.0022*(.35+.65*np.clip(b.U[:,1]*3,0,1));ir.add(b)
    ir.M[:]=.45;ir.col([1.5,1.45,1.4]);h1=hoe.cp();own('hoe_h','hnd',h1);own('hoe_i','irn',ir,40)
    # 鐮刀
    a=np.linspace(-.35,3.35,34);cx=np.cos(a);sy=np.sin(a);t_=np.linspace(0,1,34);wd=.030*(1-t_)**.55*np.clip(.55+t_*6,0,1)+.0012;rr=.135;ce=np.stack([rr*(1-cx)*1.0,.155+rr*sy*1.12,0*a],1);nr_=np.stack([-cx,sy,0*a],1);B=G()
    for s in (1,-1):
        P=np.concatenate([ce+nr_*0,ce-nr_*wd[:,None]]);P[:34,2]=s*.0018;P[34:,2]=s*.0003;U=np.concatenate([np.stack([t_,np.full(34,.55)],1),np.stack([t_,np.full(34,.02)],1)]);k=np.arange(33);T=np.concatenate([np.stack([k,k+34,k+35],1),np.stack([k,k+35,k+1],1)]);B.add(G(P,U,T if s<0 else T[:,::-1]))
    bk=G();P=np.concatenate([ce+[0,0,.0018],ce-[0,0,.0018]]);k=np.arange(33);bk.add(G(P,np.concatenate([np.stack([t_,0*t_+.5],1),np.stack([t_,0*t_+.56],1)]),np.concatenate([np.stack([k,k+1,k+35],1),np.stack([k,k+35,k+34],1)])));bk.add(G(P,bk.U,bk.T[:,::-1]));B.add(bk)
    tang=tube([[0,.10,0],[0,.155,0]],[.008,.006],8,(.2,.2));B.add(tang);B.add(lathe([[.0135,.120],[.0162,.1215],[.0162,.1385],[.0125,.140]],14,(1,.2)));B.M[:]=.45;B.col([1.6,1.55,1.5]);own('sic_i','irn',B,40)
    gh=lathe([[.001,-.012],[.011,-.011],[.0165,-.004],[.0172,.01],[.0150,.04],[.0162,.075],[.0150,.11],[.0128,.131],[.001,.132]],14,(1,.35));own('sic_h','hnd',gh)
    # 掃把：一束細枝
    br=handle(1.18,.0135,.01);tw=G()
    for i in range(96):
        an=R.random()*6.283;q=np.sqrt(R.random());r0=.021*q;r1=.021+.085*q+R.random()*.012;L=.42+R.random()*.07;y0=.02+R.random()*.06;t3=np.linspace(0,1,4);sw=R.normal(size=2)*.008
        C=np.stack([np.cos(an)*(r0+(r1-r0)*t3**1.5)+sw[0]*t3**2,y0-L*t3,np.sin(an)*(r0+(r1-r0)*t3**1.5)*.62+sw[1]*t3**2],1);q_=tube(C,[.0024,.0022,.0017,.0007],3,(.12,.5),cap=False);q_.U+=[R.random()*.85,R.random()*.4];q_.col(np.array([.95,.78,.52])*(.55+R.random()*.5));tw.add(q_)
    for y,r in ((-.02,.0265),(-.085,.033)): 
        for k in range(3): t4=np.linspace(0,2*np.pi,17);q_=tube(np.stack([np.cos(t4)*r,y+k*.0055+.001*np.sin(t4*3),np.sin(t4)*r*.72],1),.0027,5,(1,.1),cap=False);q_.col([.34,.22,.13]);tw.add(q_)
    br.add(tw);own('broom','hnd',br,70)
    # 水瓶：圓肚、窄頸、尖嘴、一個大耳；裡面有水
    pr=[[.001,0],[.052,0],[.058,.004],[.060,.010],[.074,.04],[.094,.085],[.105,.13],[.106,.155],[.098,.19],[.078,.222],[.056,.244],[.046,.262],[.0445,.282],[.048,.300],[.056,.314],[.0585,.318],[.0575,.322],[.052,.319],[.044,.304],[.040,.284],[.042,.262],[.055,.238]]
    j=lathe(pr,40,(2,1));j.U[:,0]=np.abs(j.U[:,0]-1)*.96+.02;j.U[:,1]=j.U[:,1]*.96+.02;z=j.P[:,2];rr_=np.hypot(j.P[:,0],z);up=np.clip((j.P[:,1]-.285)/.035,0,1);an=np.arctan2(j.P[:,0],-z);sp=np.exp(-(an/.42)**2)*up;j.P[:,2]-=sp*.030;j.P[:,1]+=sp*.010;j.P[:,0]*=1-sp*.25
    j.P+=noise(j.P,30,1)[:,None]*.0008;band=np.exp(-((j.P[:,1]-.168)/.006)**2)+np.exp(-((j.P[:,1]-.186)/.003)**2);j.C=(1-.35*np.clip(band,0,1))[:,None]*(1+.14*noise(j.P,16,2))[:,None]*np.ones(3);j.C[(j.P[:,1]>.24)&(rr_<.043)]*=.35
    t5=np.linspace(0,1,15);hx=np.stack([0*t5,.285-.125*t5-.01*np.sin(t5*np.pi),.046+.075*np.sin(t5*np.pi)**.8+.052*t5],1);e=tube(hx,.0098*(1+.25*np.abs(t5-.5)),10,(.3,1),sq=(1.35,.8),cap=False);j.add(e);own('jar','cly',j,60)
    # 陶碎片、小陶罐
    for n,(s,sq) in {'urn':(1,1),'urn2':(.62,1.12)}.items():
        u=lathe([[.001,0],[.07,0],[.082,.008],[.118,.07],[.148,.15],[.150,.19],[.132,.25],[.098,.292],[.078,.312],[.076,.33],[.090,.345],[.094,.350],[.088,.354],[.066,.336],[.066,.31],[.11,.27]],30,(2,1));u.U[:,0]=np.abs(u.U[:,0]-1)*.96+.02;u.U[:,1]=u.U[:,1]*.96+.02;u.P+=noise(u.P,20,4)[:,None]*.0012;u.tf(None,(0,0,0),(s*sq,s,s*sq));b_=np.exp(-((u.P[:,1]-.2*s)/(.006))**2);u.C*=(1-.4*b_)[:,None];u.C[np.hypot(u.P[:,0],u.P[:,2])<.069*s*sq]*=.4;own(n,'cly',u,60)
    sh=G()
    for i in range(9):
        a0=R.random()*6.28;da=.5+R.random()*.9;y0=R.random()*.18;q_=grid(5,4,lambda u,v,a0=a0,da=da,y0=y0:(np.stack([.14*np.sin(a0+da*(u-.5)*(1-.4*np.abs(v-.5))),y0+v*(.07+.05*np.sin(u*9+a0)),.14*np.cos(a0+da*(u-.5)*(1-.4*np.abs(v-.5)))],1),np.stack([u*.5,v*.5],1)))
        b2=G(q_.P*.94,q_.U,q_.T[:,::-1]);q_.add(b2);q_.P-=q_.P.mean(0);RR=rot(R.normal(size=3),R.random()*3);q_.tf(RR);q_.P-=[0,q_.P[:,1].min(),0];an=R.random()*6.28;d_=.05+.24*np.sqrt(R.random());q_.P+=[np.cos(an)*d_,.002+.02*R.random(),np.sin(an)*d_];q_.col(.75+R.random()*.5);sh.add(q_)
    own('shard','cly',sh,50)
    # 單片瓦（碎在地上的、拿在手上的）
    def tile(i,L=.42,w=.098,t=.013,seg=8,rows=3,chip=0,k=0):
        u0=(i%4)/4;v0=1-(i//4+1)/4;g=G()
        def f(u,v,r): a=(u-.5)*np.pi*.94;rr=r*(1-.13*v);return np.stack([np.sin(a)*rr,np.cos(a)*rr-.028,-L/2+L*v],1),np.stack([u0+.02+u*.21,v0+.01+(1-v)*.23],1)
        g.add(grid(seg,rows,lambda u,v:f(u,v,w),flip=True));q=grid(seg,rows,lambda u,v:f(u,v,w-t));q.C*=.55;g.add(q)
        for v in (0,1): g.add(grid(seg,1,lambda u,s,v=v:(np.stack([f(u,np.full_like(u,v),w-t*s)[0][:,0],f(u,np.full_like(u,v),w-t*s)[0][:,1],f(u,np.full_like(u,v),w)[0][:,2]],1),np.stack([u0+.03+u*.19,v0+.02+s*.01+.2*v],1)),flip=v==0))
        for s in (0,1): g.add(grid(rows,1,lambda v,q,s=s:(f(np.full_like(v,s),v,w-t*q)[0],np.stack([u0+.03+q*.01,v0+.02+v*.2],1)),flip=s==1))
        return g
    global TILE;TILE=tile
    tr=G()
    for i in range(7):
        q_=tile(i*2%16,L=.42 if i<2 else .16+R.random()*.16);q_.tf(rot([R.normal()*.3,1,R.normal()*.3],R.random()*6.28)@RX(R.normal()*.25+(np.pi if R.random()<.4 else 0)));q_.P-=[0,q_.P[:,1].min(),0];an=i*.9+R.random();d_=.10+.30*R.random();q_.P+=[np.cos(an)*d_,.01*(i%3),np.sin(an)*d_];tr.add(q_)
    own('tiler','til',tr,35)
    # ---------- 石塊、井、床 ----------
    def block(w,h,d,b=.022,seg=3,sd=0,rough=.007):
        g=box(w,h,d,b,(seg,)*3,1.35,(R.random(),R.random()));n_=np.sign(g.P);g.P+=(noise(g.P,7,sd)[:,None]*rough*1.3+noise(g.P,21,sd+3)[:,None]*rough*.5)*np.stack([g.P[:,0]/w,g.P[:,1]/h,g.P[:,2]/d],1)*2;g.U=g.U%1.0;return g
    def block2(w,h,d,**k): # uv 不跨邊：每一面縮進 0..1
        g=box(w,h,d,k.get('b',.022),k.get('seg',(2,2,2)),1,(0,0));o=R.random(2)*.35;g.U=(g.U-g.U.min(0))/max(1.,np.ptp(g.U,0).max())*.62+o*.9+.02;g.U=np.clip(g.U,.01,.99);sd=int(R.integers(999));r_=k.get('rough',.008);g.P+=(noise(g.P,7,sd)[:,None]*1.4+noise(g.P,21,sd+3)[:,None]*.5)*r_*np.stack([g.P[:,0]/w,g.P[:,1]/h,g.P[:,2]/d],1)*2;g.col(np.array([1,1-.05*R.random(),1-.14*R.random()])*(.78+.34*R.random()));return g
    global BLOCK;BLOCK=block2
    we=G();
    for c in range(4):
        n=12;h=.165 if c<3 else .10;y=[.0825,.2475,.4125,.545][c]
        for i in range(n):
            a=(i+.5*(c%2))/n*2*np.pi;ro,ri=(.62,.40) if c<3 else (.655,.385);w_=2*np.pi*(ro+ri)/2/n-.006;b=block2(w_*(1+.08*R.normal()*.5),h-.004,ro-ri,b=.02);x=b.P[:,0].copy();z=b.P[:,2];b.P[:,0]=x*(1+z/((ro+ri)/2)*.95);b.tf(RY(a),(np.sin(a)*(ro+ri)/2,y,np.cos(a)*(ro+ri)/2));we.add(b)
    own('well','stn',we,50)
    bw=lathe([[.405,-.35],[.400,.50]],24,(4,1));bw.U[:,0]=np.abs((bw.U[:,0]%2)-1)*.96+.02;bw.T=bw.T[:,::-1];bw.C=np.clip((bw.P[:,1:2]+.35)/.85,0,1)**1.5*.8+.03*np.ones((1,3));own('welli','stn',bw,70)
    # 布：床墊、枕頭、毯子
    def soft(w,h,d,nx,nz,uvk,sd,lump=.012):
        g=box(w,h,d,min(h*.46,.05),(nx,3,nz),1);P=g.P;e=np.minimum(1,np.minimum((w/2-np.abs(P[:,0]))/.07,(d/2-np.abs(P[:,2]))/.07));P[:,1]+=np.where(P[:,1]>0,1,0)*(noise(P,4,sd)*lump+np.clip(e,0,1)*.014);g.U=(np.stack([P[:,0]/w+.5,P[:,2]/d+.5],1)*.96+.02)*np.array(uvk);return g
    own('matt','lin',soft(.84,.13,1.84,16,30,(1,1),3),70);own('pill','lin',soft(.62,.13,.36,12,8,(.8,.5),8,.02),80)
    def blanket(u,v):
        x=(u-.5)*1.30;z=-.38+v*1.28;s=np.clip((np.abs(x)-.435)/.05,0,1);y=.145+.010*noise(np.stack([x*3,z*2.2,0*x],1),2.2,5)+.008*np.sin(z*14+2*noise(np.stack([x,z,0*x],1),3,2))*.6;ov=np.maximum(0,np.abs(x)-.445);X=np.sign(x)*(np.minimum(np.abs(x),.445)+.008*np.sin(z*17+x*3)*np.clip(ov*9,0,1)+.042*np.clip(ov*14,0,1));Y=y-ov*1.0+.0;f=np.clip((z-.84)/.06,0,1);return np.stack([X,Y-.02*f,z],1),np.stack([u*.98+.01,v*.98+.01],1)
    bl=grid(30,26,blanket,flip=True);b2=G(bl.P-[0,.012,0],bl.U,bl.T[:,::-1]);b2.C*=.5;bl.col([.34,.075,.055]);s_=(np.abs((bl.U[:,1]*7)%1-.5)<.09);bl.C[s_]=[.62,.46,.25];s_=(np.abs((bl.U[:,1]*7)%1-.5)<.022);bl.C[s_]=[.08,.09,.18];b2.C=bl.C*.5;bl.add(b2);own('blan','wol',bl,80)
    rg=grid(20,30,lambda u,v:(np.stack([(u-.5)*1.15,.010+.004*noise(np.stack([u*3,v*4,0*u],1),2,6)*np.sin(u*np.pi),(v-.5)*1.9],1),np.stack([u*.98+.01,v*.98+.01],1)),flip=True);own('rugm','rug',rg,80)
    # 提水的繩、鍋架的鏈
    rp=tube([[0,y,0] for y in np.linspace(0,1,9)],.010,7,(1,1));own('rope','hnd',rp,80)
    # 籃子的提把：兩股藤條絞在一起
    t=np.linspace(0,1,26);ar=G()
    for k in (0,1): C_=np.stack([-.186*np.cos(t*np.pi),.098+.205*np.sin(t*np.pi)**.9,0*t],1);C_=C_+np.stack([np.cos(t*40+k*np.pi)*np.cos(t*np.pi)*.006,np.cos(t*40+k*np.pi)*np.sin(t*np.pi)*.006,np.sin(t*40+k*np.pi)*.006],1);q_=tube(C_,.0066,6,(.3,1));q_.col([.52,.40,.27]);ar.add(q_)
    own('hoop','hnd',ar,80)
    # 一把劈好的木柴：院子裡撿的
    bd=G();Rb=np.random.default_rng(8)
    for i,(x,y,r,L) in enumerate(((-.075,.036,.036,.74),(.0,.031,.031,.80),(.078,.038,.038,.70),(-.040,.095,.033,.76),(.042,.098,.036,.72),(.0,.155,.030,.78),(-.112,.088,.022,.66))):
        t=np.linspace(-L/2,L/2,7);C=np.stack([x+Rb.normal(size=7)*.006,y+Rb.normal(size=7)*.004,t+Rb.normal()*.03],1);g=tube(C,r*(1+Rb.normal(size=7)*.05),11,(.92,.92),cap=False,jit=.05,rs=Rb);g.U=g.U*.96+.02;g.col(np.array([1.05,1.,.95])*(.85+.35*Rb.random()));bd.add(g)
        for s_,q in ((-1,C[0]),(1,C[-1])):
            a_=np.linspace(0,2*np.pi,12)[:-1];p=np.c_[np.cos(a_)*r*.98,np.sin(a_)*r*.98,0*a_]+q;n_=len(p);cc=G(np.r_[p,[q+[0,0,.002*s_]]],np.r_[np.c_[.5+.05*np.cos(a_),.5+.05*np.sin(a_)],[[.5,.5]]],[[n_,k_,(k_+1)%n_] if s_>0 else [n_,(k_+1)%n_,k_] for k_ in range(n_)]);cc.C=np.r_[np.tile([1.5,1.15,.72],(n_,1)),[[2.,1.75,1.25]]];bd.add(cc)
    hp=np.array([[-.075,-.004],[.0,-.003],[.080,-.004],[.120,.034],[.084,.126],[.022,.186],[-.022,.186],[-.120,.114],[-.136,.084],[-.114,.030],[-.075,-.004]]);hl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(hp,axis=0),axis=1))];t=np.linspace(0,hl[-1],41)
    for z_ in (-.17,.19): w=tube(np.stack([np.interp(t,hl,hp[:,0]),np.interp(t,hl,hp[:,1]),z_+.005*np.sin(t*19)],1),.0055,6,(.3,.9),cap=False);w.col([1.35,1.1,.7]);bd.add(w)
    own('bund','bark',bd,50)
    # 種子攤前面的六袋種子：袋口往外翻，種子堆得尖尖的
    sb=G();sg=G();Rs=np.random.default_rng(31)
    for i,(cs,gl,gw,cn) in enumerate((((.045,.040,.038),.0050,.0034,60),((.86,.76,.52),.0095,.0042,60),((.62,.17,.045),.0062,.0052,70),((.66,.47,.22),.0100,.0038,64),((.80,.52,.20),.0085,.0042,66),((.16,.075,.035),.0105,.0062,48))):
        h=.40+.05*Rs.random();r=.165+.02*Rs.random();x0=(i-2.5)*.415+.03*Rs.normal();z0=.03*Rs.normal()+(.05 if i%2 else 0);ph=Rs.random()*6.28
        pr=np.array([[.001,0],[r*.80,0],[r*1.02,.045],[r*1.10,.13],[r*1.06,.24],[r*.97,h-.055],[r*.95,h-.012],[r*1.04,h+.012],[r*1.15,h-.004],[r*1.18,h-.045],[r*1.10,h-.075]]);L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))];tt=np.linspace(0,L_[-1],26);q=lathe(np.stack([np.interp(tt,L_,pr[:,0]),np.interp(tt,L_,pr[:,1])],1),26,(2,2));an=np.arctan2(q.P[:,0],q.P[:,2]);k=1+.030*np.sin(an*3+ph)+.022*np.sin(an*7+ph*2)*np.clip(q.P[:,1]/h,0,1);q.P[:,0]*=k;q.P[:,2]*=k;q.P[:,1]+=.014*np.sin(an*4+ph)*np.clip((q.P[:,1]-h*.6)/(h*.4),0,1);q.U=np.abs((q.U%2)-1)*.96+.02;q.col(np.array([.60,.47,.30])*(.85+.35*Rs.random())*(.72+.40*np.clip(q.P[:,1:2]/h,0,1)));q.P+=[x0,0,z0];sb.add(q)
        m=lathe([[r*.96,h-.030],[r*.70,h+.018],[r*.38,h+.052],[.001,h+.066]],18,(1,1));m.U[:]=.5;m.col(np.array(cs)*.55);m.P+=[x0,0,z0];sg.add(m)
        for j in range(cn):
            a_=Rs.random()*6.283;rr=r*.90*np.sqrt(Rs.random());y=h-.022+.088*(1-(rr/r)**1.3);t=np.linspace(0,np.pi,4);g=lathe(np.stack([np.sin(t)*gw*1.9+1e-5,-np.cos(t)*gl*1.5],1),5);g.U[:]=.5;g.tf(RX(np.pi/2+Rs.normal()*.3)@RZ(0));g.tf(RY(Rs.random()*6.28));g.col(np.array(cs)*(.75+.6*Rs.random()));g.P+=[x0+np.sin(a_)*rr,y,z0+np.cos(a_)*rr];sg.add(g)
    own('sackb','lin',sb,70);own('sackg','wht',sg,70)
    # 手
    import hands as H;os.chdir('/home/claude/farm');g=np.load('out/grip.npy');C=[g[2+3*i:5+3*i] for i in range(4)];tp=np.load('out/thumb.npy')
    def R3(v): a=np.linalg.norm(v);return ((v/a).tolist() if a>1e-6 else [1,0,0],a)
    def fin(h):
        n_=h.U[:,1]>.5;u=h.U.copy();u[~n_]=(u[~n_]-[.355,0])/[.205,.2];c=np.ones((len(u),3))
        # 指甲另外一塊，指尖與關節紅一點
        u[n_]=[.5,.5];c[n_]=[1.06,1.02,1.0];h.U=np.clip(u,.01,.99);tip=np.clip((h.P[:,1]-.075)/.03,0,1);c*=np.stack([1+0*tip,1-.07*tip,1-.06*tip],1);h.C=c;return h
    own('hgrip','skn',fin(H.hand(H.posed(C,tuple(R3(tp[3*i:3*i+3]) for i in range(3)))[0],.38)),70)
    op=[[30,38,22],[34,42,24],[38,46,26],[40,48,28]];own('hopen','skn',fin(H.hand(H.posed(op,(([0,1,0],-24),([1,0,0],-12),([1,0,0],8)))[0],.38)),70)
    pk=[[48,52,26],[52,56,30],[60,64,34],[64,68,36]];own('hpick','skn',fin(H.hand(H.posed(pk,(R3(tp[0:3]*.75),R3(tp[3:6]*.8),R3(tp[6:9]*.6)))[0],.38)),70)
    # 袖子：麻布，有皺褶。沿 +y 從袖口（0）到手肘（1）
    def sleeve(u,v): a=u*2*np.pi;r=.046+.022*v+.004*np.exp(-(v/.04)**2);f=.0045*np.sin(v*34+2.2*np.sin(a)+noise(np.stack([np.cos(a),np.sin(a),v*3],1),1.5,4)*3)*np.clip(v*6,0,1)*(.6+.4*np.sin(a*1+1))+.0035*noise(np.stack([np.cos(a)*1.5,np.sin(a)*1.5,v*6],1),1.7,7);return np.stack([np.sin(a)*(r+f),v,np.cos(a)*(r+f)*.92],1),np.stack([np.abs(u*2-1)*.96+.02,v*.96+.02],1)
    sl=grid(28,26,sleeve);i2=grid(28,3,lambda u,v:((lambda p:np.stack([p[:,0]*.90,p[:,1]+.004*(1-v),p[:,2]*.90],1))(sleeve(u,v*.18)[0]),sleeve(u,v*.18)[1]),flip=True);i2.C*=.35;sl.add(i2);sl.col([.70,.615,.48]);own('sleeve','lin',sl,80)
if __name__=='__main__':
    build();A.pack();OUT={}
    for n,(g,t) in RAW.items(): g=g.cp();g.uv(A.rect(t));OUT[n]=g
    C,N,_=A.images();Image.fromarray((C*255+.5).astype(np.uint8)).save('out/farm.png');Image.fromarray((np.clip(N,0,1)*255+.5).astype(np.uint8)).save('out/farm_n.png')
    pickle.dump(dict(P={n:(g.P,g.N,g.U,g.T,g.C,g.M) for n,g in OUT.items()},R={n:A.rect(n) for n in A.R}),open('out/props.pkl','wb'))
    tot=0
    for n,g in sorted(OUT.items()): print(f'{n:8s} 點 {len(g.P):5d} 面 {len(g.T):5d} 大小 {np.round(np.ptp(g.P,0),2)}');tot+=len(g.T)
    print('合計',tot)
