# 找出長時間的半音相撞（小二度、小九度），分曲列出
import eng,score,sys,numpy as np
from eng import midi
N=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'];nm=lambda m:N[m%12]+str(m//12-1)
class F(eng.Song):
    def __init__(s,dur,bpm): super().__init__(dur,bpm);s.L=[];s.s0=(dur,bpm)
    def note(s,inst,m,t,d,v=.6,**k): s.L.append((inst,midi(m) if isinstance(m,str) else m,t,d if eng.BK[inst]['sus'] else min(d,1.2),v))
    def hit(s,*a,**k): pass
    def out(s,name,*a,**k):
        L=sorted(s.L,key=lambda x:x[2]);b=s.b;R=[]
        for i,a in enumerate(L):
            for c in L[i+1:]:
                if c[2]>=a[2]+a[3]: break
                ov=min(a[2]+a[3],c[2]+c[3])-c[2];iv=abs(a[1]-c[1])
                if ov>.8*b and iv in (1,13): R.append((round(c[2]/b,2),a[0]+' '+nm(a[1]),c[0]+' '+nm(c[1]),round(ov/b,1)))
        print('==',name,len(L),'notes',len(R),'clashes');[print('  ',*r) for r in R[:60]]
score.Song=F
for n in sys.argv[1:] or ['theme','eden','night','church','sea','tent','babylon','glory']: getattr(score,n)()
