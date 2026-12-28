# 環境聲：CC0 實錄做成無縫循環；腳步與單響做成一個檔案
import numpy as np,subprocess,json,os
from scipy.signal import butter,sosfilt,sosfiltfilt
from scipy.io import wavfile
SR=44100;S='/home/claude/snd/x_game-sound-effects-0.2.6/package/public/sounds/';A='/home/claude/church/a/';rng=np.random.default_rng(2)
def rd(f,ac=1): r=subprocess.run(['ffmpeg','-v','error','-i',S+f+'.mp3','-f','f32le','-ac',str(ac),'-ar',str(SR),'-'],capture_output=True).stdout;return np.frombuffer(r,np.float32).copy()
def eq(x,lo=None,hi=None): 
    if lo: x=sosfiltfilt(butter(2,lo,'high',fs=SR,output='sos'),x,axis=0)
    if hi: x=sosfiltfilt(butter(2,hi,'low',fs=SR,output='sos'),x,axis=0)
    return x.astype(np.float32)
def put(B,x,t,g=1,pan=0,fi=.4,fo=.4):
    """放進環狀緩衝：尾巴繞回開頭，所以循環處沒有接縫"""
    x=x.copy();a=min(len(x)//2,int(fi*SR));b=min(len(x)//2,int(fo*SR));x[:a]*=np.sin(np.linspace(0,np.pi/2,a))**1;x[-b:]*=np.cos(np.linspace(0,np.pi/2,b));l=np.cos((pan+1)*np.pi/4)*1.414*g;r=np.sin((pan+1)*np.pi/4)*1.414*g;i=(int(t*SR)+np.arange(len(x)))%len(B);np.add.at(B,(i,0),x*l);np.add.at(B,(i,1),x*r)
nr=lambda x:x/(np.sqrt((x**2).mean())+1e-9)*.1
def lim(B,th):
    from scipy.ndimage import maximum_filter1d,uniform_filter1d
    e=maximum_filter1d(np.abs(B).max(1),int(.012*SR),mode='wrap');g=np.minimum(1,th/np.maximum(e,1e-6));g=uniform_filter1d(uniform_filter1d(g,int(.012*SR),mode='wrap'),int(.03*SR),mode='wrap');return B*g[:,None]
def save(n,B,rms,kb=96,xtra=.25):
    B=B/np.sqrt((B**2).mean())*rms;p=np.abs(B).max();B=lim(B,rms*4.2);B=lim(B/np.sqrt((B**2).mean())*rms,.8);e=int(xtra*SR);Y=np.concatenate([B[-e:],B,B[:e]]);wavfile.write('t.wav',SR,(Y*32767).clip(-32767,32767).astype(np.int16));subprocess.run(['ffmpeg','-y','-v','error','-i','t.wav','-c:a','libmp3lame','-b:a',f'{kb}k',A+n+'.mp3']);print(n,round(len(B)/SR,2),'s peak',round(float(p),2),os.path.getsize(A+n+'.mp3')//1024,'KB');return round(len(B)/SR,3)
L={}
B=np.zeros((38*SR,2),np.float32)
for i,(k,t,g,p) in enumerate((('forest-1',0,.9,-.35),('forest-2',12.5,.9,.3),('forest-3',25,.9,-.2),('forest-4',6,.55,.55),('forest-5',19,.55,-.6),('forest-1',31,.5,.5))): put(B,eq(nr(rd('opengameart/'+k)),260),t,g,p,2.4,2.4)
L['day']=save('s_day',B,.075)
B=np.zeros((31*SR,2),np.float32)
for k,t,g,p in (('crickets-1',0,.8,-.5),('crickets-2',9.5,.8,.4),('crickets-4',20,.8,-.2),('crickets-2',2,.35,.7),('crickets-1',16,.35,.6)): put(B,eq(nr(rd('opengameart/'+k)),500),t,g,p,2,2)
L['night']=save('s_night',B,.05)
B=np.zeros((20*SR,2),np.float32)
for i in range(7): put(B,eq(nr(rd(['opengameart/water_flow-2','opengameart/water_flow-3'][i%2])),180),i*2.9,.8,[-.5,.5,0,.7,-.7,.2,-.2][i],1.5,1.5)
L['river']=save('s_river',B,.07)
B=np.zeros((32*SR,2),np.float32);w=[eq(nr(rd('opengameart/ocean_wave-%d'%(i+1))),90) for i in range(4)];n=rng.standard_normal((len(B)*2)).astype(np.float32);n=sosfilt(butter(1,[90,900],'band',fs=SR,output='sos'),n)[len(B):]
for c in (0,1): 
    m=np.fft.irfft(np.fft.rfft(rng.standard_normal(len(B)))*np.where(np.fft.rfftfreq(len(B),1/SR)<1100,1/np.maximum(np.fft.rfftfreq(len(B),1/SR),60)**.8,0));t=np.arange(len(B))/SR/32*2*np.pi;B[:,c]+=(m/np.sqrt((m**2).mean())*.045*(1+.55*np.sin(t*4+c)+.25*np.sin(t*7+1+c))).astype(np.float32)
for i in range(17):
    x=w[rng.integers(4)];k=rng.uniform(.62,.95);j=np.arange(int(len(x)/k)-1)*k;y=np.interp(j,np.arange(len(x)),x).astype(np.float32);put(B,y,i*1.9+rng.uniform(-.5,.5),rng.uniform(.5,1),rng.uniform(-.8,.8),.5,.9)
L['sea']=save('s_sea',B,.09)
B=np.zeros((26*SR,2),np.float32)
for t,p in ((0,-.15),(13,.15)): put(B,nr(rd('opengameart/campfire-1')),t,.9,p,1.6,1.6)
L['fire']=save('s_fire',B,.07,80)
B=np.zeros((27*SR,2),np.float32)
for t,p,k in ((0,-.4,'wind-4'),(13,.4,'wind-4'),(6,.2,'wind-1'),(20,-.2,'wind-2')): put(B,eq(nr(rd('opengameart/'+k)),70),t,.8,p,2.2,2.2)
L['wind']=save('s_wind',B,.07,80)
# 單響
Y=[];off=0;F={}
def one(k,f,g,cut=None,rate=1,hi=None,lo=None):
    global off
    x=rd(f)
    if rate!=1: j=np.arange(int(len(x)/rate)-1)*rate;x=np.interp(j,np.arange(len(x)),x).astype(np.float32)
    e=np.abs(x);s=int(np.argmax(e>e.max()*.05));x=x[max(0,s-60):]
    if cut: x=x[:int(cut*SR)];x[-int(.04*SR):]*=np.linspace(1,0,int(.04*SR))
    if hi or lo: x=eq(x,lo,hi)
    x=x/np.abs(x).max()*g;F.setdefault(k,[]).append([round(off/SR+.0,4),round(len(x)/SR,3)]);z=np.zeros(int(.12*SR),np.float32);Y.append(np.concatenate([x,z]));off+=len(x)+len(z)
Y.append(np.zeros(int(.1*SR),np.float32));off+=len(Y[0])
for i in range(5): one('grass',f'impact-sounds/footstep_grass_00{i}',.55,.34,hi=5200)
for i in range(5): one('stone',f'impact-sounds/footstep_concrete_00{i}',.60)
for i in range(5): one('wood',f'impact-sounds/footstep_wood_00{i}',.55)
for i in range(5): one('sand',f'impact-sounds/footstep_snow_00{i}',.42,hi=4200)
wt=rd('opengameart/water_flow-3')
for i in range(4):
    a=int((.6+i*1.35)*SR);x=wt[a:a+int(.42*SR)].copy();x*=np.exp(-np.linspace(0,4.2,len(x)))*np.minimum(1,np.linspace(0,30,len(x)));x=x/np.abs(x).max()*.6;F.setdefault('water',[]).append([round(off/SR,4),round(len(x)/SR,3)]);Y.append(np.concatenate([x,np.zeros(int(.12*SR),np.float32)]).astype(np.float32));off+=len(Y[-1])
for i in range(1,6): one('page',f'opengameart/page_turn-{i}',.5)
for i in range(1,5): one('gull',f'opengameart/seagull-{i}',.4)
for i in range(1,6): one('bird',f'opengameart/bird-{i}',.4,2.6)
from eng import rdwav,V
x=rdwav(V+'Percussion/TB_hit_C4_v4_rr1.wav').mean(1);n=int(9.5*SR);z=np.zeros(n,np.float32)
for k,g in ((.445,1.),(.668,.55),(.89,.42),(1.12,.12)):
    j=np.arange(n)*k;j=j[j<len(x)-1];y=np.interp(j,np.arange(len(x)),x);z[:len(y)]+=(y*g).astype(np.float32)
z*=np.minimum(1,np.linspace(0,400,n))*np.minimum(1,np.linspace(9.5/1.5,0,n));z=z/np.abs(z).max()*.75;F['bell']=[[round(off/SR,4),9.4]];Y.append(z);off+=n
Y=np.concatenate(Y);wavfile.write('t.wav',SR,(Y*32767).astype(np.int16));subprocess.run(['ffmpeg','-y','-v','error','-i','t.wav','-c:a','libmp3lame','-b:a','80k',A+'s_fx.mp3']);print('fx',round(len(Y)/SR,1),os.path.getsize(A+'s_fx.mp3')//1024,'KB');json.dump(dict(L=L,F=F),open('sfx.json','w'),separators=(',',':'));print(open('sfx.json').read()[:300])
