from fin import *
U=np.array([0,1.,0]);BD=lambda y,o,h=.1,**k:dict(gender='male',age=dict(young=y,old=o),race=dict(caucasian=.8,african=.1,asian=.1),height=h,**k);TU=dict(W=.70,hb=.40,hem=.05,flare=1.14)
def look(P,p,y,r=0): P.W['neck01']=e2(p*.4,y*.35,r*.3)@P.par('neck01');P.W['head']=e2(p,y,r)
def p_peter(P):
    arm(P,'R',(-.34,-.92,.18),(-.10,.30,.95),pn=(.55,.20,-.2),hd=(-.05,.55,.83),kind='grip');arm(P,'L',(.22,-.95,-.05),(-.42,-.10,.90),pn=(-.75,.55,-.2),kind='hold');look(P,.05,-.30,.03)
def i_peter(D,H):
    hs=hair(H,L=.046,w=.0105,r=.0115,comma=.007,curl=.004)+beard(H,L=.044,chin=1.6,wave=(.005,1.0),layers=2);o,d,pn,x=handf(D,'R');ax=nz(x*.9+U*.4);c=o+pn*.030+d*.022;it=[place(PR.key(.36),c+ax*.05,d,ax),place(PR.key(.36),c+ax*.045+pn*.018,nz(d+x*.35),nz(ax-d*.38))];o,d,pn,x=handf(D,'L');it.append(place(PR.book(),o+np.array([.02,.115,.015]),nz(np.array([-.75,.12,.62])),np.array([.10,1.,-.10])));return hs,it
def p_paul(P):
    arm(P,'R',(-.46,-.86,.22),(-.10,-.36,.93),pn=(.05,-1.,.10),hd=(.10,-.30,.95),kind='hold');arm(P,'L',(.24,-.95,-.02),(-.44,.20,.87),pn=(-.75,.30,-.45),kind='grip');look(P,-.06,.34,-.02)
def i_paul(D,H):
    hs=hair(H,L=.060,w=.0105,r=.0120,style='back',front=.088,temple=.046,wave=(.003,1.),curl=.004,layers=2)+beard(H,L=.088,chin=1.75,w=.0095,wave=(.006,1.6),layers=3,wid=.060,conv=.5,r=.0125);o,d,pn,x=handf(D,'R');c=o+pn*.034+d*.015;h=c[1]+.012;it=[place(PR.sword(h),np.array([c[0],0,c[2]]),nz(x*np.array([1,0,1])),U)];o,d,pn,x=handf(D,'L');c=o+pn*.034+d*.022;it.append(place(PR.scroll_closed(.33,.030),c+x*.02,d,nz(x+U*.2)));return hs,it
def p_moses(P):
    arm(P,'R',(-.66,-.70,.20),(-.28,.22,.93),pn=(.9,.10,-.3),hd=(-.10,.22,.95),kind='grip');arm(P,'L',(.34,-.92,.10),(-.30,-.05,.95),pn=(-.1,1.,-.05),hd=(-.45,.05,.89),kind='open');look(P,-.02,.42,.0)
def i_moses(D,H):
    hs=hair(H,L=.17,style='part',w=.0115,th=.010,r=.0135,wave=(.007,2.2),front=.072,layers=2)+beard(H,L=.115,chin=1.70,w=.0100,wave=(.007,1.9),layers=3,wid=.062,conv=.5,r=.0125);o,d,pn,x=handf(D,'R');c=o+pn*.026+d*.022;it=[place(PR.staff(1.98),np.array([c[0]-.012,0,c[2]]),(1,0,0),nz(np.array([.012,1.,0])))];o,d,pn,x=handf(D,'L');it.append(place(PR.tablets(),o+np.array([.015,.020,.020]),nz(np.array([1.,-.04,-.10])),nz(np.array([.10,1.,-.16]))));return hs,it
def p_david(P):
    arm(P,'R',(-.36,-.84,.40),(.52,.32,.79),pn=(.75,-.45,.10),hd=(.55,.10,.83),kind='relax');arm(P,'L',(.42,-.86,.28),(-.06,.34,.94),pn=(-.92,.05,-.20),hd=(-.10,.55,.83),kind='open');look(P,-.10,-.26,-.05)
def i_david(D,H):
    hs=hair(H,L=.115,style='part',w=.0110,th=.0095,r=.0128,wave=(.006,1.8),front=.068,layers=2)+beard(H,L=.034,chin=1.4,wave=(.004,1.),layers=2);cr=PR.crown(.090,.114,.056);V=cr[0]@rx(-.16).T+np.array([0,H.e[1]+.058,.050]);it=[(H.world(V),cr[1])];oL,d,pn,x=handf(D,'L');h=PR.harp(.76);it.append(place(h,np.array([oL[0]-.105,oL[1]-.46,oL[2]-.005]),nz(np.array([-.30,.0,.95])),nz(np.array([.10,1.,.0]))));return hs,it
def p_isaiah(P):
    arm(P,'R',(-.80,.18,.38),(-.16,.96,.20),pn=(.35,.05,.93),hd=(-.06,1.,.10),kind='point');arm(P,'L',(.30,-.84,.42),(-.34,.36,.87),pn=(.05,-.95,.32),hd=(-.05,.30,.95),kind='grip');look(P,-.24,-.30,.04)
def i_isaiah(D,H):
    hs=hair(H,L=.150,style='part',w=.0115,th=.010,r=.0135,wave=(.006,2.),front=.080,temple=.040,layers=2)+beard(H,L=.095,chin=1.80,w=.0098,wave=(.006,1.7),layers=3,wid=.056,conv=.5,r=.0125);o,d,pn,x=handf(D,'L');c=o+pn*.030+d*.020;return hs,[place(PR.scroll_open(.27,.64),c-np.array([.02,0,0]),(1,0,-.12),U)]
def p_elijah(P):
    arm(P,'R',(-.80,.40,.36),(-.30,.94,.10),pn=(.30,.10,.94),hd=(-.12,.97,.12),kind='open');arm(P,'L',(.50,-.82,.24),(.10,-.02,.99),pn=(-.95,.05,-.15),hd=(-.02,.05,1.),kind='grip');look(P,-.34,-.24,.04)
def i_elijah(D,H):
    hs=hair(H,L=.135,style='back',w=.0118,th=.0105,r=.0135,wave=(.009,2.4),front=.066,curl=.006,layers=2)+beard(H,L=.082,chin=1.70,w=.0100,wave=(.008,2.),layers=3,wid=.058,conv=.25,r=.0125);o,d,pn,x=handf(D,'L');c=o+pn*.026+d*.022;return hs,[place(PR.staff(1.72,True,seed=4),np.array([c[0]+.010,0,c[2]]),(1,0,.25),nz(np.array([-.010,1.,0])))]
def p_john(P):
    arm(P,'R',(-.36,-.88,.32),(.44,.42,.79),pn=(.50,-.55,-.55),hd=(.55,.20,.80),kind='hold',thumb=.8);arm(P,'L',(.30,-.92,.16),(-.36,.12,.92),pn=(-.10,.97,-.20),hd=(-.42,.10,.90),kind='flat');look(P,.20,.22,.05)
def i_john(D,H):
    hs=hair(H,L=.185,style='part',w=.0112,th=.0100,r=.0130,wave=(.008,2.6),front=.066,layers=2);o,d,pn,x=handf(D,'L');it=[place(PR.bookopen(),o+np.array([-.02,.040,.030]),nz(np.array([-1.,.05,-.16])),nz(np.array([-.12,.50,.86])))];o,d,pn,x=handf(D,'R');c=o+pn*.030+d*.055;it.append(place(PR.quill(.29),c-np.array([-.03,.055,.0]),(1,0,0),nz(np.array([-.42,.80,-.05]))));return hs,it
def p_andrew(P):
    arm(P,'R',(-.86,.02,-.10),(-.10,.98,-.10),pn=(.30,.0,-.95),hd=(.10,.98,-.15),kind='grip');arm(P,'L',(.34,-.88,.30),(-.78,.34,.50),pn=(-.25,.05,-.97),hd=(-.88,.35,.05),kind='flat');look(P,-.08,-.30,.06)
def i_andrew(D,H):
    hs=hair(H,L=.120,style='part',w=.0115,th=.010,r=.0130,wave=(.006,1.9),front=.074,layers=2)+beard(H,L=.074,chin=1.85,w=.0095,wave=(.006,1.7),layers=3,wid=.056,conv=.5,r=.0125);o,d,pn,x=handf(D,'R');sc=PR.saltire(1.95,1.02,.115);return hs,[(sc[0]+np.array([.01,-.02,-.285]),sc[1])]
CF=dict(peter=(p_peter,i_peter,BD(.35,.65),'w','L'),paul=(p_paul,i_paul,BD(.25,.75),'w','L'),moses=(p_moses,i_moses,BD(.20,.80,.2),'w','L'),david=(p_david,i_david,BD(.85,.15),'m','R'),isaiah=(p_isaiah,i_isaiah,BD(.10,.90),'w','L'),elijah=(p_elijah,i_elijah,BD(.45,.55,.15),'m','R'),john=(p_john,i_john,BD(1.,0.,.05),'w','L'),andrew=(p_andrew,i_andrew,BD(.30,.70),'w','L'))
def run(n,re=0):
    po,it,bd,st,fr=CF[n];f=OUT+n+'_d.pkl'
    if re or not os.path.exists(f):
        f0=OUT+n+'_t.pkl'
        if os.path.exists(f0): D=pickle.load(open(f0,'rb'))
        else: D=simulate(n,dict(body=bd,tu=dict(TU),pose=po,free=fr));pickle.dump({k:v for k,v in D.items() if k!='BO'},open(f0,'wb'))
        if st=='w': strip(D);wrap(D)
        else: strip(D,w=.70,lf=.62,lb=1.12,x1=.265);strip(D,w=.70,lf=.62,lb=1.12,x1=.265,side=-1)
        pickle.dump({k:v for k,v in D.items() if k!='BO'},open(f,'wb'))
    D=pickle.load(open(f,'rb'));H=Head(D);hs,i=it(D,H);finish(D,n,hs,i,plin={'paul':(.49,.33,.085),'moses':(.55,.33,.085),'elijah':(.49,.33,.085),'andrew':(.46,.35,.085)}.get(n,(.37,.31,.085)))
if __name__=='__main__':
    for n in sys.argv[1:]:
        try: run(n)
        except Exception as e: import traceback;traceback.print_exc()
