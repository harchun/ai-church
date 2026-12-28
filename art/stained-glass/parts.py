# 每個人物 → 一組分類好的高精細網格（皮膚、眼、眉、鬚髮、內袍、外袍、器物）
import sys;sys.path.insert(0,'/home/claude/statue');sys.path.insert(0,'/home/claude/glass')
from all8 import *
from gfig import FG
G='/home/claude/glass/'
JH=lambda H:hair(H,L=.190,style='part',w=.0110,th=.0098,r=.0128,wave=(.0075,2.4),front=.070,layers=2)
JB=lambda H:beard(H,L=.052,chin=1.55,w=.0092,wave=(.005,1.3),layers=3,wid=.050,conv=.4,r=.0115)
NEWI=dict(risen=lambda D,H:(JH(H),JB(H),[]),bless=lambda D,H:(JH(H),JB(H),[]),shep=lambda D,H:(JH(H),JB(H),[]),
 noah=lambda D,H:(hair(H,L=.150,style='back',w=.0118,th=.0105,r=.0135,wave=(.008,2.2),front=.080,temple=.040,curl=.005,layers=2),beard(H,L=.120,chin=1.80,w=.0100,wave=(.008,2.),layers=3,wid=.062,conv=.4,r=.0125),[]))
def mk(n):
    t=time.time();new=n in FG;D=pickle.load(open((G if new else OUT)+n+'_d.pkl','rb'));H=Head(D);P=[]
    if new: hs,bs,it=NEWI[n](D,H)
    else: hs,it=CF[n][1](D,H);bs=[]
    def add(c,V,F): V,F=weld(np.asarray(V,float),np.asarray(F));P.append((c,V.astype(np.float32),F.astype(np.int32),vnorm(V,F).astype(np.float32)))
    V,F=cat(bodyparts(D));add('skin',V,F)
    E=eyes(H)
    for v,f in E: add('eye',H.world(v),f)
    V,F=cat([(H.world(v),f) for v,f in brows(H)]);add('brow',V,F);V,F=cat([(H.world(v),f) for v,f in hs]);add('hair',V,F)
    if bs: V,F=cat([(H.world(v),f) for v,f in bs]);add('beard',V,F)
    for i,(v,f) in enumerate(cloth(D)): add('cloth%d'%i,v,f)
    for i,m in enumerate(it): v,f,nn=crease(*m);P.append(('item%d'%i,v.astype(np.float32),f.astype(np.int32),nn.astype(np.float32)))
    A={'head':D['M']['head'],'eL':H.world(H.J['eye.L____head'][None])[0],'eR':H.world(H.J['eye.R____head'][None])[0],'top':H.world(np.array([[0,H.top,0.]]))[0],'hR':handf(D,'R'),'hL':handf(D,'L'),'y':D['y']}
    pickle.dump((P,A),open(G+n+'.parts','wb'));print(n,[(c,len(f)) for c,_,f,_ in P],round(time.time()-t,1),flush=True)
if __name__=='__main__':
    for n in sys.argv[1:]:
        try: mk(n)
        except Exception: import traceback;traceback.print_exc()
