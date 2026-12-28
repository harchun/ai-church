# 原創配樂（主題以 D 大調「起初」為本），教堂管風琴用公有領域聖詩〈Old Hundredth〉，1551
import sys
from eng import *
def harp(s,notes,t0,step,v=.42,gain=1,n=None,jit=.012):
    for i,k in enumerate(notes):
        if k!='r': s.note('harp',k,t0*s.b+i*step*s.b+rng.uniform(0,jit),2.6,v*rng.uniform(.86,1.1),gain=gain)
D=[('D2','A2','F#3','A3','D4'),('F#2','A2','D3','A3','D4'),('G2','B2','D3','B3','D4'),('A2','A2','E3','A3','C#4'),('E2','B2','G3','B3','D4'),('F#2','A2','D3','A3','F#4'),('G2','D3','G3','B3','E4'),('A2','E3','A3','C#4','E4'),
('B1','B2','F#3','B3','F#4'),('G2','B2','D3','B3','G4'),('B1','F#2','D3','B3','F#4'),('G2','D3','G3','B3','D4'),('E2','B2','G3','B3','G4'),('A2','A2','D3','A3','F#4'),('A1','E3','G3','C#4','E4'),('D2','A2','F#3','A3','D4')]
HP={0:'D3 A3 D4 F#4 A4 F#4 D4 A3',1:'D3 A3 D4 F#4 A4 F#4 D4 A3',2:'G3 B3 D4 G4 B4 G4 D4 B3',3:'A3 C#4 E4 A4 C#5 A4 E4 C#4',4:'E3 B3 D4 G4 B4 G4 D4 B3',5:'F#3 A3 D4 F#4 A4 F#4 D4 A3',6:'G3 B3 E4 G4 B4 G4 E4 B3',7:'A3 C#4 E4 A4 E5 C#5 A4 E4',8:'B2 F#3 B3 D4 F#4 D4 B3 F#3',9:'G2 D3 G3 B3 D4 B3 G3 D3',10:'B2 F#3 B3 D4 F#4 D4 B3 F#3',11:'G2 D3 G3 B3 D4 B3 G3 D3',12:'E3 B3 E4 G4 B4 G4 E4 B3',13:'A2 D3 A3 D4 F#4 D4 A3 D3',14:'A2 E3 G3 C#4 E4 C#4 G3 E3',15:'D3 A3 D4 F#4 A4 D5 F#5 A5'}
A8='A4:2 D5:1 E5:1 | F#5:3 E5:1 | D5:2 B4:1 D5:1 | A4:4 | G4:1 A4:1 B4:1 D5:1 | F#5:2 E5:1 D5:1 | E5:3 D5:1 | E5:4'
B8='F#5:2 A5:1 F#5:1 | G5:2 F#5:1 E5:1 | D5:2 E5:1 F#5:1 | B4:3 A4:1 | G4:1 B4:1 D5:1 G5:1 | F#5:2 E5:1 D5:1 | E5:2 C#5:2 | D5:4'
def theme():
    s=Song(86,64);I=2
    s.note('cb','D2',0,8*s.b,.45,att=1.4);s.note('vc','D3',0,8*s.b,.35,att=1.6);s.note('vc','A3',s.b,7*s.b,.30,att=1.6)
    for k in range(2): harp(s,HP[0].split(),k*4,.5,.40)
    s.hit('cymL',5.0*s.b,.10,.2,.8);s.note('glk','A5',4*s.b,2,.25);s.note('glk','D6',6*s.b,2,.22)
    # 甲段：法國號與豎琴
    s.pad([(4,D[i]) for i in range(8)],.34,t0=8);s.mel('hn',A8,8,.50,-1)
    for i in range(8): harp(s,HP[i].split(),8+i*4,.5,.36)
    s.mel('cl','r:4 | r:2 A4:2 | G4:4 | F#4:2 E4:2 | r:4 | r:2 D4:2 | B4:2 G4:2 | A4:4',8,.30)
    s.hit('cymL',(8+27)*s.b-1.0,.30,.2,.8);s.hit('roll_Timpani3_Roll_v3_rr1_Sum',(8+28)*s.b,.22,.2,.7,2**((45-49.3)/12),4*s.b)
    # 乙段：弦樂齊奏
    s.pad([(4,D[i]) for i in range(8,16)],.56,t0=40,att=.35);s.mel('vln',B8,40,.72,0,gain=1.15);s.mel('vln',B8,40,.55,-1,gain=.7);s.mel('fl',B8,40,.42,1,gain=.65);s.mel('hn','D4:4 | B3:2 D4:2 | F#4:4 | G4:2 D4:2 | E4:4 | A3:2 D4:2 | A3:2 G3:2 | F#3:4',40,.46)
    for i in range(8,16): harp(s,HP[i].split(),40+(i-8)*4,.5,.40)
    for b,n in ((40,'D3'),(48,'B2'),(56,'E3'),(60,'A2'),(64,'A2'),(68,'D3')): s.note('timp',n,b*s.b,2.5,.42)
    s.hit('crashp',40*s.b,.30,.3,.8);s.note('tb','D5',68*s.b,8,.35)
    # 尾聲
    s.pad([(4,('D2','A2','F#3','A3','F#4')),(4,('G2','B2','D3','B3','D4')),(4,('D2','A2','E3','A3','F#4')),(6,('D2','A2','D3','A3','F#4'))],.32,t0=72);s.mel('fl','r:1 A4:1 D5:1 E5:1 | F#5:3 E5:1 | D5:6',72,.38);harp(s,HP[0].split(),72,.5,.34);harp(s,HP[2].split(),76,.5,.32);harp(s,'D3 A3 D4 F#4 A4 D5 F#5 A5 D6'.split(),80,.5,.34);s.note('glk','D6',84*s.b,3,.2)
    s.out('m_theme',2.9,.95,kb=128)
G=lambda t:[ (d,tuple(x and x for x in n)) for d,n in t]
def eden():
    s=Song(133,58);C=[('G2','D3','B3','D4','A4'),('G2','E3','C4','E4','B4'),('E2','B2','G3','D4','F#4'),('D2','A2','G3','C4','E4'),('G2','D3','B3','D4','G4'),('B1','F#3','B3','D4','A4'),('C2','G2','E3','B3','D4'),('D2','A2','F#3','C4','D4')]
    H=['G2 D3 A3 B3 D4 A4 D4 B3','G2 E3 G3 C4 E4 B4 E4 C4','E2 B2 G3 D4 F#4 B4 F#4 D4','D3 A3 C4 E4 G4 A4 E4 C4','G2 D3 G3 B3 D4 G4 D4 B3','B2 F#3 A3 D4 F#4 A4 F#4 D4','C3 G3 B3 D4 E4 G4 E4 D4','D3 A3 D4 F#4 A4 C5 A4 F#4']
    C2=[C[0],('G2','E3','C4','E4','G4'),('E2','B2','G3','B3','E4'),C[3],('C2','G2','E3','G3','C4'),('B1','G2','D3','G3','D4'),('D2','A2','F#3','C4','D4'),('G2','D3','B3','D4','G4')];H2=[H[0],'G2 E3 G3 C4 E4 G4 E4 C4','E2 B2 E3 G3 B3 E4 B3 G3',H[3],'C3 G3 C4 E4 G4 C5 G4 E4','B2 G3 B3 D4 G4 B4 G4 D4',H[7],'G2 D3 G3 B3 D4 G4 D4 B3'];C0,H0=C,H
    for r in range(4):
        C,H=(C2,H2) if r==2 else (C0,H0)
        for i in range(8):
            if r==1 and i in (1,2): C=C2
            elif r==1: C=C0
            t=(r*8+i)*4;s.pad([(4,C[i])],[.24,.28,.33,.26][r],t0=t,att=1.0,rel=1.4)
            if r!=3 or i%2==0: harp(s,H[i].split(),t,.5,[.40,.34,.32,.30][r])
            if r==3 and i%2: harp(s,H[i].split()[:4],t,1,.28)
    s.mel('fl','r:8 | r:2 B4:1 D5:1 | E5:3 D5:1 | B4:4 | r:2 A4:1 B4:1 | D5:2 B4:1 A4:1 | A4:4',0,.36)
    s.mel('cl','D4:2 G4:1 A4:1 | B4:3 A4:1 | G4:2 E4:1 G4:1 | D4:4 | B3:1 D4:1 E4:1 G4:1 | B4:2 A4:1 G4:1 | A4:3 G4:1 | A4:4',32,.42);s.mel('fl','r:12 | r:2 F#5:1 E5:1 | r:4 | r:3 D5:1 | E5:2 D5:2 | r:4',32,.28)
    s.mel('ob','B4:2 D5:1 B4:1 | C5:2 B4:1 A4:1 | G4:2 A4:1 B4:1 | E4:3 D4:1 | C4:1 E4:1 G4:1 C5:1 | B4:2 A4:1 G4:1 | A4:2 F#4:2 | G4:4',64,.40);s.mel('fl','r:4 | E5:3 D5:1 | r:4 | r:2 G4:1 A4:1 | r:4 | F#5:2 E5:1 D5:1 | E5:4 | D5:4',64,.30);s.mel('vln','r:16 | C5:4 | D5:4 | E5:2 D5:2 | D5:4',64,.32)
    s.mel('solo','r:8 | r:2 D5:1 E5:1 | G5:3 E5:1 | D5:4 | r:4 | r:2 B4:1 D5:1 | D5:4',96,.34)
    for b,n in ((6,'D6'),(22,'B5'),(46,'A5'),(70,'D6'),(102,'A5'),(118,'B5')): s.note('glk',n,b*s.b,3,.16)
    s.out('m_eden',2.4,.85,fade=(1.5,5),lufs=-20,kb=104)
def night():
    s=Song(116,50);C=[('F2','C3','A3','E4'),('D2','A2','F3','C4','E4'),('A#1','F2','D3','A3','D4'),('C2','G2','F3','C4','D4'),('A1','E3','G3','C4','E4'),('D2','A2','F3','C4','F4'),('G2','D3','A#3','F4','A4'),('C2','G2','E3','A#3','D4')]
    H=['F3 C4 E4 A4 C5 E5','D3 A3 C4 F4 A4 C5','A#2 F3 A3 D4 F4 A4','C3 G3 C4 D4 F4 G4','A2 E3 G3 C4 E4 G4','D3 A3 C4 F4 A4 F4','G2 D3 A#3 F4 A4 D5','C3 G3 A#3 D4 E4 G4']
    for r in range(3):
        for i in range(8):
            t=(r*8+i)*4;s.pad([(4,('D2','A2','F3','C4','D4') if r==1 and i==1 else C[i])],[.19,.23,.20][r],('cb','vc','vla','vla','vln'),t,att=1.6,rel=2.0);harp(s,H[i].split(),t,[.6667,.5,.6667][r],.27);
    s.mel('glk','r:2 A5:1 C6:1 | E6:4 | r:2 F6:1 E6:1 | D6:4 | r:2 G5:1 C6:1 | A5:4 | r:4 | r:4',0,.17,swell=False)
    s.mel('cl','r:2 C4:1 D4:1 | F4:3 E4:1 | D4:4 | r:2 C4:1 D4:1 | E4:2 G4:1 E4:1 | F4:4 | r:1 D4:1 F4:1 A4:1 | G4:4',32,.30);s.mel('fl','C5:2 A4:2 | E5:3 D5:1 | D5:4 | C5:4 | B4:1 C5:1 E5:2 | F5:2 E5:1 C5:1 | D5:3 A4:1 | G4:4',64,.27,tr=0)
    s.mel('glk','r:8 | r:3 A5:1 | D6:4 | r:8 | r:2 A5:1 D6:1 | G5:4',64,.14,swell=False);s.out('m_night',3.0,.95,fade=(1.5,6),lufs=-22,kb=96)
def voice(sop,chords,lo=((52,67),(43,62))):
    """四部和聲：依和弦替中音、次中音找最近的音"""
    prev=[64,55];out=[]
    for m,(pcs,b) in zip(sop,chords):
        best=None
        for a in range(lo[0][0],lo[0][1]+1):
            if a%12 not in pcs or a>=m: continue
            for t in range(lo[1][0],lo[1][1]+1):
                if t%12 not in pcs or t>=a or t<=b: continue
                miss=len(set(pcs)-{m%12,a%12,t%12,b%12});c=abs(a-prev[0])+abs(t-prev[1])+miss*9+(a-t>12)*4+(m-a>12)*5
                if best is None or c<best[0]: best=(c,a,t)
        _,a,t=best;prev=[a,t];out.append((b,t,a,m))
    return out
def church():
    s=Song(172,56);T=lambda r,k='':[(r+x)%12 for x in ((0,3,7) if k=='m' else (0,4,7))];g=7;pc=NN
    ch=lambda x:( [(NN[x[0]]+(1 if '#' in x else 0)+i)%12 for i in ((0,3,7) if 'm' in x else (0,3,6) if 'o' in x else (0,4,7))])
    P=[('G4 G4 F#4 E4 D4 G4 A4 B4','G G D Em Bm Em D G','G2 G2 A2 B2 B2 E2 F#2 G2'),('B4 B4 B4 A4 G4 C5 B4 A4','G G G D Em Am G D','G2 G2 B2 D3 E3 C3 D3 D2'),('G4 A4 B4 A4 G4 E4 F#4 G4','G D G D Em C D G','B2 D3 G2 F#2 E2 C3 D3 G2'),('D5 B4 G4 A4 C5 B4 A4 G4','G G Em D Am G D G','B2 D3 E3 F#2 C3 D3 D3 G2')]
    def hymn(t0,man,ped,v,oct8=False):
        t=t0
        for S,CH,BB in P:
            V=voice([midi(x) for x in S.split()],[(ch(c),midi(b)) for c,b in zip(CH.split(),BB.split())])
            for j,q in enumerate(V):
                d=2 if j==0 else 3 if j==7 else 1.25 if j in (3,) else 1;d=[1.5,1,1,1,1,1,1,3][j]
                for i,m in enumerate(q):
                    if i==0: s.note(ped,m,t*s.b,d*s.b*.97,v,att=.05,rel=.35,gain=1.0)
                    else: s.note(man,m,t*s.b+rng.uniform(0,.012),d*s.b*.965,v,att=.05,rel=.3,gain=.62 if i<3 else .82)
                    if oct8 and i==3: s.note(man,m+12,t*s.b,d*s.b*.965,v,att=.05,rel=.3,gain=.38)
                t+=d
        return t
    # 前奏
    for d,(b,*n) in ((0,('G2','B3','D4','G4')),(4,('E2','B3','E4','G4')),(8,('C3','C4','E4','G4')),(12,('D2','A3','D4','F#4'))):
        s.note('orp',b,d*s.b,3.9*s.b,.5,att=.15)
        for x in n: s.note('orq',x,d*s.b,3.9*s.b,.5,att=.2,gain=.7)
    s.mel('orq','D5:2 B4:2 | G5:2 E5:2 | E5:2 D5:1 C5:1 | A4:4',0,.5,gain=.7,swell=False)
    t=hymn(16,'orq','orp',.55);t+=1
    # 主題的聖詠版
    Q=[('A4 D5 E5 F#5 E5 D5 B4 D5 A4',(2,1,1,3,1,2,1,1,4),'D D A D A G G Bm D','F#2 B2 A2 D3 C#3 G2 G2 B2 F#2'),('G4 A4 B4 D5 F#5 E5 D5 E5 C#5 D5',(1,1,1,1,2,1,1,2,2,4),'Em D G G D A Bm A A D','E2 F#2 G2 B2 A2 A2 B2 A2 A2 D2')]
    for S,du,CH,BB in Q:
        V=voice([midi(x)-7 for x in S.split()],[([(p-7)%12 for p in ch(c)],midi(b)-7+(12 if midi(b)-7<38 else 0)) for c,b in zip(CH.split(),BB.split())])
        for d,q in zip(du,V):
            for i,m in enumerate(q): s.note('orp' if i==0 else 'orq',m,t*s.b,d*s.b*.97,.5,att=.06,rel=.35,gain=.95 if i==0 else .6 if i<3 else .85)
            t+=d
        s.pad([(sum(du),('G2','D3','B3','D4','G4'))],.0,t0=t-sum(du)) if False else None
    t+=1;t1=t;t=hymn(t,'orl','olp',.55,True);print('church beats',t,'sec',t*s.b);s.dur=t*s.b+1;s.out('m_church',5.2,1.25,fade=(.6,5.5),lufs=-20,tail=5,kb=112)
def sea():
    s=Song(66,96);b=s.b
    # 起風：10 秒
    for i,(lo,mi) in enumerate((('D2','A2'),('D2','A#2'),('F2','C3'),('A2','E3'))):
        v=.30+.14*i;s.note('vctr',lo,i*4*b,4*b,v,att=.4);s.note('vctr',mi,i*4*b,4*b,v,att=.4);s.note('vatr',midi(mi)+12,i*4*b,4*b,v,att=.4);s.note('vntr',midi(lo)+24+(12 if i>1 else 0),i*4*b,4*b,v*.9,att=.4);s.note('cb','D2' if i<3 else 'A1',i*4*b,4*b,v)
    s.hit('roll_Timpani3_Roll_v5_rr1_Sum',0,.30,.2,.6,2**((50-49.3)/12),9.6);s.hit('roll_Timpani3_Roll_v5_rr1_Sum',8*b,.62,.2,.6,2**((45-49.3)/12),5);s.hit('cymL',10-6.2 if False else 4.2,.75,.2,.7);s.mel('hn','r:4 | D3:3 A3:1 | A3:2 F3:2 | E3:2 A3:2',0,.60);s.hit('gong',0,.5,0,.7);s.hit('rub',4*b,.3)
    # 海分開
    t=16;s.hit('crash',t*b,.95,.2,.8);s.hit('gongm',t*b,.6,0,.7);s.note('timp','D3',t*b,3,.9);s.hit('bdf',t*b,.7)
    CH=[('D2','A2','F3','A3','D4'),('D2','A2','F3','A3','D4'),('A#1','F2','D3','A#3','F4'),('C2','G2','E3','C4','E4'),('F2','C3','A3','C4','F4'),('G2','D3','A#3','D4','G4'),('A1','E3','A3','D4','E4'),('A1','E3','A3','C#4','E4')]
    s.pad([(4,c) for c in CH],.58,t0=t,att=.12);s.mel('hn','D4:2 E4:1 F4:1 | A4:3 F4:1 | F4:2 D4:1 F4:1 | G4:3 E4:1 | A4:2 C5:1 A4:1 | A#4:2 A4:1 G4:1 | A4:4 | A4:4',t,.74,-1,gain=1.15);s.mel('vln','D5:4 | D5:2 F5:2 | A#5:2 F5:2 | G5:2 E5:2 | A5:3 C6:1 | A#5:2 D6:2 | E5:4 | C#6:4',t,.58,gain=.8)
    pt=['D2 A2 D3 A2 F2 A2 D3 A2']*2+['A#1 F2 A#2 F2 D2 F2 A#2 F2','C2 G2 C3 G2 E2 G2 C3 G2','F2 C3 F3 C3 A2 C3 F3 C3','G2 D3 G3 D3 A#2 D3 G3 D3','A1 E2 A2 E2 D2 E2 A2 E2','A1 E2 A2 E2 C#2 E2 A2 E2']
    for i,p in enumerate(pt):
        for j,n in enumerate(p.split()): s.note('piz',n,(t+i*4+j*.5)*b,.7,.62 if j%4==0 else .46)
        for q,v in ((0,.6),(2.5,.35),(3,.45)): s.note('timp',{0:'D3',1:'D3',2:'A#2',3:'C3',4:'F2',5:'G2',6:'A2',7:'A2'}[i],(t+i*4+q)*b,1.5,v)
    s.hit('cymM',(t+30)*b-1.2,.6,.2,.7)
    # 走乾地：D 大調
    t=48;s.hit('crash',t*b,.8,.2,.8);M=[D[0],D[1],D[2],D[3],D[4],D[5],D[7],D[7]];
    s.pad([(4,c) for c in M],.62,t0=t,att=.15);s.mel('vln',A8,t,.80,0,gain=1.2);s.mel('vln',A8,t,.6,-1,gain=.8);s.mel('hn','F#4:4 | A4:4 | G4:4 | E4:2 F#4:2 | E4:4 | D4:4 | E4:4 | A4:4',t,.62,-1);s.mel('fl',A8,t,.45,1,gain=.6)
    for i in range(8):
        harp(s,HP[[0,1,2,3,4,5,7,7][i]].split(),t+i*4,.5,.46)
        for q,v in ((0,.55),(2,.32),(3,.40)): s.note('timp',['D3','F#2','G2','A2','E3','F#2','A2','A2'][i],(t+i*4+q)*b,1.6,v)
    t=80;s.hit('crash',t*b,.7,.2,.8);s.pad([(8,('D2','A2','F#3','A3','D4')),(12,('D2','A2','D3','A3','F#4'))],.5,t0=t,att=.2,rel=2.5);s.mel('vln','D5:4 A4:4 | F#5:12',t,.55);s.note('tb','D5',t*b,9,.5);harp(s,HP[15].split(),t,.5,.45);s.note('timp','D3',t*b,3,.6);s.out('m_sea',3.0,.9,lufs=-15,fade=(.05,4.5),tail=2,kb=128)
def tent():
    s=Song(118,46);n=int(118/(4*s.b))+1
    for i in range(0,n,2):
        s.note('cb','E2',i*4*s.b,8.3*s.b,.34,att=2,rel=2);s.note('vc','E3',i*4*s.b,8.3*s.b,.24,att=2.4,rel=2.4);s.note('vc','B3',(i*4+1)*s.b,7.3*s.b,.20,att=2.6,rel=2.4);s.note('vla','E4' if i%4 else 'D4',(i*4+4)*s.b,4.2*s.b,.16,att=2.2,rel=2)
    s.mel('ob','r:6 | B3:1.5 C4:.5 B3:.5 A3:.5 G#3:1 | A3:.5 B3:2.5 | r:2 E4:2 F4:.5 E4:.5 D4:1 | C4:.5 D4:.5 B3:3 | r:3 | B3:.5 C4:.5 D4:1 E4:1.5 D4:.25 C4:.25 | B3:1 A3:.5 G#3:.5 A3:1 F3:1 | E3:4 | r:4',0,.40,oct=1,gain=.95)
    s.mel('fl','E4:2 G#4:1 A4:1 | B4:3 C5:.5 B4:.5 | A4:1 G#4:1 F4:1 G#4:1 | E4:4 | r:2 B4:1 C5:1 | D5:1.5 C5:.5 B4:1 A4:1 | B4:4',46,.30);s.mel('ob','r:4 | r:2 E5:1 D5:.5 C5:.5 | B4:1 C5:.5 B4:.5 A4:1 G#4:1 | A4:.5 G#4:.5 F4:1 E4:2',72,.32)
    for b in (2,14,30,45,58,74): harp(s,'E3 B3 E4 F4 G#4 B4'.split(),b,.34,.30)
    for b in range(0,n*4,8): s.hit('tri6',(b+.5)*s.b,.10,.4,.85);s.hit('con2',(b+4)*s.b,.12,-.2,.7,.80);s.hit('cont',(b+5.5)*s.b,.10,-.2,.7,.85)
    s.hit('gong',.2,.085,0,.85,.75);s.hit('gong',44*s.b,.07,0,.85,.7);s.out('m_tent',3.6,1.1,fade=(1.5,6),lufs=-22,kb=96)
def babylon():
    s=Song(118,84);b=s.b;bars=40
    BL=['D2 A2 D3 A2 D2 A2 D3 A2','D2 A2 D3 A2 F2 A2 E3 A2','G2 D3 G3 D3 A#2 D3 G3 D3','D2 A2 D3 A2 F2 A2 D3 A2','C2 G2 C3 G2 E2 G2 C3 G2','A#1 F2 A#2 F2 D2 F2 A#2 F2','A1 E2 A2 E2 C#2 E2 A2 E2','D2 A2 D3 A2 D2 A2 F3 A2'];CP=[('D2','A3','D4','A4'),('D2','A3','D4','E4'),('G2','A#3','D4','G4'),('D2','A3','D4','F4'),('C2','G3','C4','E4'),('A#1','F3','A#3','D4'),('A1','E3','A3','C#4'),('D2','A3','D4','F4')]
    for i in range(bars):
        if i<bars-1:
            for j,n in enumerate(BL[(i-4)%8 if i>3 else i%2].split()): s.note('piz',n,(i*4+j*.5)*b,.6,(.50 if j%4==0 else .34)*(1 if i>=2 else .7))
        if i>=4 and i<bars-1:
            for q,k,v in ((0,'tum',.20),(1,'cont',.12),(1.5,'con',.16),(2.5,'con',.15),(3,'tumt',.14),(3.5,'quit',.11)): s.hit(k,(i*4+q)*b+rng.uniform(0,.01),v,-.25,.45)
            if i>=8:
                for q in (1,3): s.hit('tam',(i*4+q)*b,.07,.35,.5)
        if i>=8: s.pad([(4,CP[(i-4)%8])],.20,('cb','vla','vla','vln'),i*4,att=.6)
        if i%4==3: harp(s,'D4 F4 A4 D5 F5 A5'.split(),i*4+2.5,.25,.26)
    m1='D5:1.5 D#5:.5 F#5:1 D#5:1 | D5:3 C5:.5 D5:.5 | A#4:1 C5:.5 A#4:.5 A4:1 G4:1 | A4:4 | C5:1.5 D5:.5 E5:1 C5:1 | D5:2 A#4:1 A4:1 | G4:.5 A4:.5 A#4:1 A4:1 G4:.5 F4:.5 | D4:4'
    s.mel('cl',m1,16,.46,-1+0);s.mel('ob','A4:3 A#4:.5 A4:.5 | G4:1 A4:1 F4:2 | r:1 D5:1 D5:.5 C5:.5 A#4:1 | A4:4 | G4:1 C5:1 E5:1.5 D5:.5 | D5:2 F5:1 D5:1 | C#5:1 A#4:.5 A4:.5 A4:2 | D5:4',48,.40);s.mel('fl',m1,80,.34,0);s.mel('cl','D4:4 | A4:4 | G4:4 | F4:4 | E4:4 | F4:4 | E4:4 | D4:4',80,.26,0)
    s.mel('ob','D5:3 C5:1 | A4:4 | r:4 | A#4:2 A4:2 | G4:4 | F4:2 G4:2 | A4:4 | D4:4',112,.32);s.dur=(bars*4)*b-1;s.out('m_babylon',2.2,.8,fade=(.8,5),lufs=-20,kb=104)
def glory():
    s=Song(24,60);
    for i,n in enumerate('E3 G#3 B3 E4 F#4 G#4 B4 E5 F#5 G#5 B5 E6 G#6 B6'.split()): s.note('harp',n,.15+i*.085,3,.42)
    s.hit('cymL',0,.35,.2,.85);s.hit('belltree',.6,.10,.4,.9);s.pad([(8,('E2','B2','G#3','B3','E4')),(6,('A2','E3','A3','C#4','E4')),(9,('E2','B2','G#3','B3','F#4'))],.42,t0=1.4,att=1.6,rel=3)
    for n,t,d in (('B5',1.6,8),('E6',2.4,7),('G#5',2,8),('C#6',9.6,6),('E6',9.8,6),('B5',15.6,8),('G#6',16,7)): s.note('vln' if midi(n)<87 else 'solo',n,t,d,.34,att=1.8,rel=2.6,gain=.7)
    s.mel('hn','r:3 B2:2 E3:1 F#3:1 | G#3:3 F#3:1 | E3:2 C#3:2 | B2:4 | E3:6',0,.42,1);s.note('tb','E5',3,12,.42);s.note('glk','B5',4,3,.2);s.note('glk','E6',5,3,.2);s.note('glk','G#6',11,3,.16);s.out('m_glory',4.4,1.15,fade=(.02,5),lufs=-18,kb=112)
if __name__=='__main__':
    for n in (sys.argv[1:] or ['theme','eden','night','church','sea','tent','babylon','glory']): globals()[n]()
