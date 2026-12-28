# 取樣器與混音：VSCO-2-CE（CC0）
import numpy as np,glob,re,os,subprocess,pickle
from scipy.io import wavfile
from scipy.signal import fftconvolve,butter,sosfilt,sosfiltfilt
SR=44100;V='/home/claude/sgossner/vsco-2-ce/'
NN={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def midi(n):
    m=re.match(r'([A-G])([#b]?)(-?\d)$',n);return NN[m[1]]+(1 if m[2]=='#' else -1 if m[2]=='b' else 0)+12*(int(m[3])+1)
def rdwav(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout;return np.frombuffer(r,np.float32).reshape(-1,2).copy()
def f0est(x,cand):
    """在候選音高裡找自相關最高的"""
    n=min(len(x),int(SR*.9));a=x[:n].mean(1)-x[:n].mean();a=a*np.hanning(n);F=np.fft.rfft(a,2*n);ac=np.fft.irfft(np.abs(F)**2)[:n];ac/=ac[0]+1e-9;best=None
    for c in cand:
        f=440*2**((c-69)/12);p=SR/f
        if p*1.06>=n-2: continue
        lo,hi=int(p*.955),int(np.ceil(p*1.047))+1;k=lo+int(np.argmax(ac[lo:hi]));s=ac[k]
        # 泛音列檢查：這個音高的奇數泛音要有能量
        fr=np.fft.rfftfreq(2*n,1/SR);P=np.abs(F);e=lambda q:P[(fr>q*.985)&(fr<q*1.015)].max() if q<SR/2-100 else 0
        odd=e(f)+e(3*f);ev=e(2*f)+e(4*f);s2=s*(1 if odd>.10*ev else .55)
        if best is None or s2>best[0]+.015: best=(s2,c,SR/k)
    return best[1],best[2]
CACHE='samples.pkl'
def load(name,pat,sus=True,names=True,off=0):
    L=[]
    for f in sorted(glob.glob(V+pat)):
        x=rdwav(f);e=np.abs(x).max(1);pk=e.max()
        if pk<1e-4: continue
        s=np.argmax(e>pk*(.02 if sus else .03));x=x[max(0,s-int(.004*SR)):];b=os.path.basename(f);m=re.search(r'_([A-G]#?\d)(?=[_.])',b)
        md=x[int(.5*SR):] if sus and len(x)>SR*1.6 else x[int(.03*SR):]
        if m and names: n=midi(m[1]);c,fr=f0est(md,[n,n+12,n+24,n-12])
        else: c,fr=f0est(md,range(24,100))
        v=re.search(r'_v(\d)',b);v=int(v[1]) if v else 1;r=np.sqrt((x[int(.6*SR):int(2.6*SR)]**2).mean()) if sus else np.abs(x[:int(.25*SR)]).max()*.35
        L.append(dict(x=x,m=69+12*np.log2(fr/440),v=v,r=max(r,1e-4),b=b))
    L.sort(key=lambda q:q['m']);print(name,len(L),[f"{q['b'].split('_')[-3] if len(q['b'].split('_'))>3 else q['b']}:{q['m']:.1f}" for q in L][::max(1,len(L)//8)],flush=True);return dict(L=L,sus=sus)
def bank():
    if os.path.exists(CACHE): return pickle.load(open(CACHE,'rb'))
    B=dict(vln=load('vln','Strings/Violin Section/susVib/*.wav'),vla=load('vla','Strings/Viola Section/susvib/*.wav'),vc=load('vc','Strings/Cello Section/susvib/*.wav'),cb=load('cb','Strings/Solo Contrabass/SusVib/*.wav'),solo=load('solo','Strings/Solo Violin/Arco Vib/*.wav'),
     vctr=load('vctr','Strings/Cello Section/trem/*.wav'),vatr=load('vatr','Strings/Viola Section/trem/*.wav'),vntr=load('vntr','Strings/Violin Section/Trem/*.wav'),piz=load('piz','Strings/Cello Section/pizzT/*.wav',False),harp=load('harp','Strings/Harp/*.wav',False),fl=load('fl','Woodwinds/Flute/susvib/*.wav'),ob=load('ob','Woodwinds/Oboe/Vib/*.wav'),cl=load('cl','Woodwinds/Clarinet/susLong/*.wav'),hn=load('hn','Brass/F Horn/sus/*.wav'),orq=load('orq','Keys/Organ/Quiet/*Man*.wav',names=False),orp=load('orp','Keys/Organ/Quiet/*Pedal*.wav',names=False),orl=load('orl','Keys/Organ/Loud/*Man*.wav',names=False),olp=load('olp','Keys/Organ/Loud/*Pedal*.wav',names=False),glk=load('glk','Percussion/Glock/*.wav',False),tb=load('tb','Percussion/TB_hit*.wav',False),timp=load('timp','Percussion/Timpani/*Hit*.wav',False,names=False))
    P={}
    for k,f in dict(cymL='Percussion/susCymb1-cresc-Long_v1.wav',cymM='Percussion/susCymb1-cresc-Median_v1.wav',cymS='Percussion/susCymb1-cresc-Short_v1.wav',crash='Percussion/cymbal-crash1_mf_rr1.wav',crashp='Percussion/cymbal-crash1_pp_rr1.wav',gong='Percussion/gongHit_p.wav',gongm='Percussion/gongHit_mf.wav',tri='Percussion/Triangle3-Hit_v1_rr1_Sum.wav',tri6='Percussion/Triangle6-Hit_v1_rr1_Sum.wav',belltree='Percussion/BellTree_Stroke1_v1_Sum.wav',con='Percussion/Conga-HitN_v1_rr1_Sum.wav',con2='Percussion/Conga-HitN_v2_rr1_Sum.wav',cont='Percussion/Conga-Tap1_v1_rr1_Sum.wav',tum='Percussion/Tumba-HitN_v2_rr1_Sum.wav',tumt='Percussion/Tumba-Tap1_v1_rr1_Sum.wav',qui='Percussion/Quinto-HitN_v1_rr1_Sum.wav',quit='Percussion/Quinto-Tap1_v1_rr1_Sum.wav',tam='Percussion/Tamb1-Hit_v1_rr1_Sum.wav',tamr='Percussion/Tamb1-Roll_v1_rr1_Sum.wav',tams='Percussion/Tamb1-Shake_v1_rr1_Sum.wav',bd='Percussion/BDrumNewhit_v3_rr1_Sum.wav',bdf='Percussion/BDrumNewhit_v5_rr1_Sum.wav',rub='Percussion/bassdrum_rub1_v1.wav').items():
        x=rdwav(V+f);e=np.abs(x).max(1);s=np.argmax(e>e.max()*.02);P[k]=x[s:]/max(e.max(),1e-4)
    for f in sorted(glob.glob(V+'Percussion/Timpani/Rolls/*.wav')): x=rdwav(f);P['roll_'+os.path.basename(f)[:-4]]=x/max(np.abs(x).max(),1e-4)
    B['P']=P;print([k for k in P if k.startswith('roll')]);pickle.dump(B,open(CACHE,'wb'));return B
def fine(x,n,sus=True):
    """用泛音列的頻譜尖峰量準音高（±60 音分內），回傳相對名目音高的偏差"""
    a=x.mean(1);a=a[int(.35*SR):int(2.6*SR)] if sus and len(a)>SR*1.2 else a[int(.02*SR):int(1.4*SR)]
    if len(a)<2000: return 0.
    N=1<<18;P=np.abs(np.fft.rfft(a*np.hanning(len(a)),N));hz=SR/N;f=440*2**((n-69)/12);A=[];W=[]
    for k in range(1,6):
        lo,hi=int(f*k*2**(-.6/12)/hz),int(f*k*2**(.6/12)/hz)+1
        if hi>=len(P)-2: break
        i=lo+int(np.argmax(P[lo:hi]))
        if i in (lo,hi-1): continue
        l0,l1,l2=np.log(P[i-1:i+2]+1e-12);d=.5*(l0-l2)/(l0-2*l1+l2+1e-12);A.append(12*np.log2((i+d)*hz/(f*k)));W.append(P[i]*(1.6 if k==1 else 1))
        if x.shape[0] and not sus and k==1: break
    if not A: return 0.
    A,W=np.array(A),np.array(W);m=A[np.argmax(W)];g=np.abs(A-m)<.12;return float((A[g]*W[g]).sum()/W[g].sum())
def fix(B):
    for k,o in (('orq',122),('orp',64),('orl',1),('olp',1)):
        for q in B[k]['L']: q['m']=36+int(re.search(r'_(\d+)(_rr1)?\.wav',q['b'])[1])-o;q['v']=1
        B[k]['L'].sort(key=lambda q:q['m'])
    for k in B:
        if k in ('P','timp','orq','orp','orl','olp'): continue
        Z=[(q,re.search(r'[_ ]([A-G]#?\d)(?=[_.])',q['b'])) for q in B[k]['L']];Z=[(q,midi(m[1])) for q,m in Z if m]
        if not Z: continue
        maj=int(np.median([round((q['m']-n)/12) for q,n in Z]))*12
        for q,n in Z:
            c=fine(q['x'],n+maj,B[k]['sus']);c=0 if k in ('vctr','vatr','vntr') else .06 if k=='tb' else -1. if k=='cl' and 'F#5' in q['b'] else c if k in ('harp','glk') else max(-.12,min(.12,c));w=n+maj+c;q['c']=c
            q['m']=w
        B[k]['L'].sort(key=lambda q:q['m'])
    for q in B['timp']['L']: q['m']={1:42.1,2:46.6,3:49.3,4:52.3,5:54.5}[int(q['b'][7])]
    for q in B['tb']['L']+B['glk']['L']+B['harp']['L']: q['v']=1
    return B
BK=fix(bank())
rng=np.random.default_rng(1)
MIX={'vln':(.80,-.34,.55),'vla':(.72,.18,.55),'vc':(.82,.38,.5),'cb':(.80,.30,.45),'solo':(.8,-.15,.6),'vctr':(.8,.3,.5),'vatr':(.7,.1,.5),'vntr':(.65,-.4,.5),'piz':(.75,.30,.45),'harp':(.62,.30,.6),'fl':(.55,-.12,.65),'ob':(.50,.14,.65),'cl':(.60,.10,.6),'hn':(.78,-.06,.75),'orq':(.75,0,.8),'orp':(.85,0,.7),'orl':(.62,0,.85),'olp':(.8,0,.75),'glk':(.30,.35,.75),'tb':(.50,.45,.85),'timp':(.75,.2,.6)}
class Song:
    def __init__(s,dur,bpm): s.n=int((dur+9)*SR);s.d=np.zeros((s.n,2),np.float32);s.w=np.zeros((s.n,2),np.float32);s.dur=dur;s.b=60/bpm
    def add(s,y,t,g,pan,send):
        a=int(t*SR);b=min(s.n,a+len(y))
        if a<0 or b<=a: return
        l=np.cos((pan+1)*np.pi/4)*1.414;r=np.sin((pan+1)*np.pi/4)*1.414;m=y[:b-a]*np.array([g*l,g*r],np.float32);s.d[a:b]+=m*(1-send*.45);s.w[a:b]+=m*send
    def note(s,inst,m,t,d,v=.6,att=None,rel=None,gain=1,exp=None,pan=None):
        """t、d 為秒；v 0–1"""
        if isinstance(m,str): m=midi(m)
        B=BK[inst];L=B['L'];vs=sorted({q['v'] for q in L});want=vs[min(len(vs)-1,int(v*len(vs)*.999))];q=min(L,key=lambda q:abs(q['m']-m)+.9*abs(q['v']-want)*(1 if len(vs)>1 else 0)+(1.2 if q['m']<m-5 else 0)+rng.random()*.05);k=2**((m-q['m']+rng.normal(0,.02))/12);x=q['x'];sus=B['sus'];g0,p0,sd=MIX[inst];rel=rel if rel is not None else (.45 if sus else 1.2);att=att if att is not None else (.09 if sus else .002);N=int((d+rel)*SR);pos=np.arange(N)*k
        if sus:
            a=int(1.1*SR);e=len(x)-int(1.4*SR);xf=int(.45*SR)
            if e-a<SR*1.2: a=int(.5*SR);e=len(x)-int(.6*SR)
            if pos[-1]>e:
                # 交疊循環
                Ln=e-a-xf;y=np.zeros((N,2),np.float32);over=pos>e-xf;y0=pos.copy();ph=(pos-(a+xf))%Ln+(a+xf);first=pos<a+xf;src=np.where(first|(pos<e-xf),pos,ph);i=src.astype(np.int64);f=(src-i)[:,None].astype(np.float32);i=np.clip(i,0,len(x)-2);y=x[i]*(1-f)+x[i+1]*f
                z=src>e-xf
                if z.any(): w=((src[z]-(e-xf))/xf)[:,None].astype(np.float32);j=src[z]-Ln;ii=np.clip(j.astype(np.int64),0,len(x)-2);ff=(j-ii)[:,None].astype(np.float32);y[z]=y[z]*np.sqrt(1-np.clip(w,0,1))+(x[ii]*(1-ff)+x[ii+1]*ff)*np.sqrt(np.clip(w,0,1))
            else: i=pos.astype(np.int64);f=(pos-i)[:,None].astype(np.float32);i=np.clip(i,0,len(x)-2);y=x[i]*(1-f)+x[i+1]*f
        else:
            N=min(N,int((len(x)-2)/k));pos=pos[:N];i=pos.astype(np.int64);f=(pos-i)[:,None].astype(np.float32);y=x[i]*(1-f)+x[i+1]*f
        env=np.ones(N,np.float32);A=max(1,int(att*SR));env[:A]=np.sin(np.linspace(0,np.pi/2,A))[:N];R=int(rel*SR);b=int(d*SR)
        if b<N: env[b:]*=np.cos(np.linspace(0,np.pi/2,N-b))**2
        if exp is not None: env*=np.interp(np.linspace(0,1,N),np.linspace(0,1,len(exp)),exp).astype(np.float32)
        s.add(y*env[:,None]/q['r']*.085*(v**1.25),t,g0*gain,p0 if pan is None else pan,sd)
    def hit(s,k,t,v=.5,pan=0,send=.6,rate=1,cut=None):
        x=BK['P'][k]
        if rate!=1: i=np.arange(int(len(x)/rate)-1)*rate;j=i.astype(int);f=(i-j)[:,None];x=(x[j]*(1-f)+x[np.minimum(j+1,len(x)-1)]*f).astype(np.float32)
        if cut: n=int(cut*SR);x=x[:n].copy();r=min(n,int(.5*SR));x[-r:]*=np.linspace(1,0,r)[:,None]
        s.add(x*.4*v,t,1,pan,send)
    def mel(s,inst,txt,t0=0,v=.6,oct=0,leg=.96,tr=0,gain=1,swell=True):
        """'A4:2 D5:1 r:1 | …' 以拍為單位"""
        t=t0
        for w in txt.replace('|',' ').split():
            n,d=w.split(':');d=float(d)
            if n!='r':
                L_=d*s.b;ex=None
                if swell and L_>.9 and BK[inst]['sus']: ex=[.80,1.0,1.0,.88,.72]
                for q in n.split('+'): s.note(inst,midi(q)+12*oct+tr,t*s.b+rng.normal(0,.008),L_*leg,v*rng.uniform(.94,1.04),gain=gain,exp=ex,att=.07 if L_<.6 else None)
            t+=d
        return t
    def pad(s,chords,v=.4,insts=('cb','vc','vla','vla','vln'),t0=0,gain=1,att=.7,rel=1.1):
        """chords: [(拍數, [音…由低到高])]"""
        t=t0
        for d,N in chords:
            for i,n in enumerate(N):
                if n: s.note(insts[min(i,len(insts)-1)],n,t*s.b,d*s.b*.98,v,att=att,rel=rel,gain=gain,exp=[.75,1,1,.85])
            t+=d
        return t
    def out(s,name,room=2.6,wet=.9,hp=32,lufs=-17,fade=(.02,3.0),tail=6,kb=112):
        n=int(room*1.6*SR);t=np.arange(n)/SR;ir=np.zeros((n,2),np.float32);r=np.random.default_rng(7)
        for lo,hi,rt,g in ((40,250,1.05,.9),(250,1200,1.0,1.),(1200,4200,.72,.85),(4200,11000,.38,.55)):
            q=butter(2,[lo,hi],'band',fs=SR,output='sos');z=sosfilt(q,r.standard_normal((n,2)),axis=0);ir+=(z*np.exp(-6.9*t/(room*rt))[:,None]*g).astype(np.float32)
        ir*=np.minimum(1,t/.018)[:,None]
        for k in range(14): i=int((.012+.006*k*r.uniform(.8,1.5))*SR);ir[i,k%2]+=r.uniform(2,5)*(1-k/18)*(1 if k%3 else -1)
        ir/=np.sqrt((ir**2).sum(0)).mean();pre=int(.022*SR);W=np.stack([fftconvolve(s.w[:,c],ir[:,c])[:s.n] for c in (0,1)],1);W=np.roll(W,pre,0);W[:pre]=0;y=s.d+W*wet
        y=sosfiltfilt(butter(2,hp,'high',fs=SR,output='sos'),y,axis=0);n=int((s.dur+tail)*SR);y=y[:n]
        # 響度：以短時能量的上半段為準
        h=int(.4*SR);e=np.array([(y[i:i+h]**2).mean() for i in range(0,len(y)-h,h)]);e=np.sort(e)[len(e)//3:];g=10**(lufs/20)/np.sqrt(e.mean()+1e-12);y=y*g;pk=np.abs(y).max();y=np.where(np.abs(y)>.7,np.sign(y)*(.7+.29*np.tanh((np.abs(y)-.7)/.29)),y)
        a=int(fade[0]*SR);b=int(fade[1]*SR);y[:a]*=np.linspace(0,1,a)[:,None];y[-b:]*=(np.cos(np.linspace(0,np.pi/2,b))**2)[:,None]
        wavfile.write(name+'.wav',SR,(y*32767).clip(-32767,32767).astype(np.int16));o=f'/home/claude/church/a/{name}.mp3';subprocess.run(['ffmpeg','-y','-v','error','-i',name+'.wav','-c:a','libmp3lame','-b:a',f'{kb}k','-ar','44100',o]);print(name,round(len(y)/SR,1),'s peak',round(float(pk),2),os.path.getsize(o)//1024,'KB',flush=True)
