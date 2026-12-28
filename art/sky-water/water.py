import numpy as np,cv2
from PIL import Image
N=512;L=9.0;rng=np.random.default_rng(3)
k=np.fft.fftfreq(N,L/N)*2*np.pi;kx,ky=np.meshgrid(k,k);K=np.hypot(kx,ky);K[0,0]=1e-6
wd=np.array([.8,.6]);c=(kx*wd[0]+ky*wd[1])/K
V=2.6;Lw=V*V/9.81
P=np.exp(-1/(K*Lw)**2)/K**4*(.25+.75*np.abs(c)**2)*np.exp(-(K*.034)**2);P[0,0]=0
h=np.fft.ifft2(np.sqrt(P)*(rng.standard_normal((N,N))+1j*rng.standard_normal((N,N)))).real;h/=h.std()
gx=np.fft.ifft2(1j*kx*np.fft.fft2(h)).real;gy=np.fft.ifft2(1j*ky*np.fft.fft2(h)).real
s=np.hypot(gx,gy).std();gx/=s*3.2;gy/=s*3.2
# 焦散：光線折射後的落點密度
kc=2*np.pi/1.15;H=np.fft.ifft2(np.exp(-((K-kc)/(kc*.42))**2)*np.fft.fft2(rng.standard_normal((N,N)))).real;H/=H.std();ups=4;M=N*ups;big=cv2.resize(np.pad(H,8,mode='wrap'),None,fx=ups,fy=ups,interpolation=cv2.INTER_CUBIC)[8*ups:-8*ups,8*ups:-8*ups]
Gx=(np.roll(big,-1,1)-np.roll(big,1,1))/2;Gy=(np.roll(big,-1,0)-np.roll(big,1,0))/2;Gxx=np.roll(Gx,-1,1)-Gx;sg=np.abs(Gxx).std()
y,x=np.mgrid[0:M,0:M];d=1.35
u=(x-Gx/sg*d)%M/ups;v=(y-Gy/sg*d)%M/ups
C=np.zeros((N,N));np.add.at(C,(v.astype(int)%N,u.astype(int)%N),1);C/=ups*ups
C=cv2.GaussianBlur(np.pad(C,8,mode='wrap'),(0,0),1.25)[8:-8,8:-8];C=np.clip((C-.5)/3.4,0,1)**.8
print(C.mean(),np.abs(gx).max())
im=np.stack([np.clip(gx*.5+.5,0,1),np.clip(gy*.5+.5,0,1),C],-1);Image.fromarray(np.round(im*255).astype(np.uint8)).save('../../church/a/water_n.webp',quality=93,method=6)
# 雲影、草地大尺度色塊（可無縫重複）
def fb(n,o,seed,p=.55):
    r=np.random.default_rng(seed);a=np.zeros((n,n));w=1;t=0
    for i in range(o):
        f=4*2**i;g=r.random((f,f));q=cv2.resize(np.pad(g,2,mode='wrap'),None,fx=n/f,fy=n/f,interpolation=cv2.INTER_CUBIC);m=int(2*n/f);a+=w*q[m:m+n,m:m+n];t+=w;w*=p
    a/=t;return (a-a.min())/(a.max()-a.min())
im=np.stack([fb(256,4,1,.5),fb(256,6,2,.62),fb(256,6,9,.8)],-1);Image.fromarray(np.round(im*255).astype(np.uint8)).save('../../church/a/macro.webp',quality=92,method=6)
a=cv2.imread('/dev/null');v=np.concatenate([np.repeat((np.clip(gx*.5+.5,0,1)*255)[...,None],3,2),np.repeat(C[...,None]*255,3,2)],1);cv2.imwrite('w.jpg',v)
