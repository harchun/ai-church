# 檢查：每 0.5 秒取頻譜尖峰，看偏離十二平均律多少（音準），並列出各段最強音級
import numpy as np,sys
from scipy.io import wavfile
N=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
for n in sys.argv[1:]:
    sr,y=wavfile.read(n+'.wav');m=y.mean(1)/32768;L=int(1.2*sr);dev=[];wt=[]
    for a in range(0,len(m)-L,int(.6*sr)):
        P=np.abs(np.fft.rfft(m[a:a+L]*np.hanning(L),1<<18));hz=sr/(1<<18);lo,hi=int(180/hz),int(1500/hz);Q=P[lo:hi].copy();mx=Q.max()
        if mx<1: continue
        for _ in range(7):
            i=int(np.argmax(Q))
            if Q[i]<mx*.12: break
            f=(i+lo)*hz;k=69+12*np.log2(f/440);dev.append(k-round(k));wt.append(Q[i]);w=int(f*.02/hz);Q[max(0,i-w):i+w]=0
    dev,wt=np.array(dev),np.array(wt);print(n,'mean %.3f'%((dev*wt).sum()/wt.sum()),'abs %.3f'%((abs(dev)*wt).sum()/wt.sum()),'>25c %.3f'%(wt[abs(dev)>.25].sum()/wt.sum()))
