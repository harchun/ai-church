# 彩繪玻璃用的新人物：沿用石像的人體、布料、鬚髮流程
import sys;sys.path.insert(0,'/home/claude/statue')
from all8 import *
G='/home/claude/glass/'
def p_risen(P):
    arm(P,'R',(-.78,-.52,.30),(-.66,.40,.62),pn=(.05,.12,.98),hd=(-.42,.86,.22),kind='open');arm(P,'L',(.78,-.52,.30),(.66,.40,.62),pn=(-.05,.12,.98),hd=(.42,.86,.22),kind='open');look(P,.02,.0,.0)
def p_bless(P):
    arm(P,'R',(-.52,-.80,.24),(-.22,.84,.48),pn=(.10,.05,.99),hd=(-.04,.99,.10),kind='bless');arm(P,'L',(.32,-.92,.18),(-.34,.10,.93),pn=(-.05,1.,-.05),hd=(-.45,.05,.89),kind='open');look(P,.05,-.12,.02)
def p_noah(P):
    arm(P,'R',(-.80,.36,.30),(-.26,.94,.20),pn=(.35,.05,.93),hd=(-.10,.98,.12),kind='open');arm(P,'L',(.80,.36,.30),(.26,.94,.20),pn=(-.35,.05,.93),hd=(.10,.98,.12),kind='open');look(P,-.30,.12,.0)
def p_shep(P):
    arm(P,'R',(-.62,-.62,.46),(.22,.92,.30),pn=(.70,.10,.45),hd=(.10,.96,.10),kind='grip');arm(P,'L',(.62,-.62,.46),(-.22,.92,.30),pn=(-.70,.10,.45),hd=(-.10,.96,.10),kind='grip');look(P,.10,-.22,-.03)
FG=dict(risen=(p_risen,BD(.60,.40),'w','L'),bless=(p_bless,BD(.60,.40),'w','L'),noah=(p_noah,BD(.05,.95),'m','R'),shep=(p_shep,BD(.65,.35),'m','L'))
def sim_(n):
    po,bd,st,fr=FG[n];t=time.time();D=simulate(n,dict(body=bd,tu=dict(TU),pose=po,free=fr));pickle.dump({k:v for k,v in D.items() if k!='BO'},open(G+n+'_t.pkl','wb'));print(n,'tunic',round(time.time()-t),flush=True)
    if st=='w': strip(D);wrap(D)
    else: strip(D,w=.70,lf=.62,lb=1.12,x1=.265);strip(D,w=.70,lf=.62,lb=1.12,x1=.265,side=-1)
    pickle.dump({k:v for k,v in D.items() if k!='BO'},open(G+n+'_d.pkl','wb'));print(n,'done',round(time.time()-t),flush=True)
if __name__=='__main__':
    for n in sys.argv[1:]:
        try: sim_(n)
        except Exception: import traceback;traceback.print_exc()
