# 把俯瞰圖做成手繪地圖
import cv2,numpy as np
a=cv2.imread('mapraw.png').astype(np.float32)/255;S=1400;H=5400*np.tan(np.radians(9.1/2));print('half size m',H)
yy,xx=np.mgrid[0:S,0:S].astype(np.float32);X=(xx/S*2-1)*H;Z=(yy/S*2-1)*H;R=np.hypot(X,Z);th=np.arctan2(Z,X)
wob=lambda a,s:.45*np.sin(14*a+s)+.3*np.sin(21*a+s*2.1)+.22*np.sin(35*a+s*3.3)+.13*np.sin(63*a+s*1.7)
sand=409+6*wob(th,4.2);sh=R-sand
b=(a*255).astype(np.uint8);b=cv2.pyrMeanShiftFiltering(b,7,16);b=cv2.edgePreservingFilter(b,flags=1,sigma_s=22,sigma_r=.28).astype(np.float32)/255
g=cv2.cvtColor((a*255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)/255;d=np.clip((cv2.GaussianBlur(g,(0,0),3.2)-cv2.GaussianBlur(g,(0,0),1.0))*7,0,1);
rng=np.random.default_rng(3)
def fbm(s0):
    o=np.zeros((S,S),np.float32);amp=.5
    for k in range(6):
        n=max(2,int(s0*2**k));o+=amp*cv2.resize(rng.random((n,n)).astype(np.float32),(S,S),interpolation=cv2.INTER_CUBIC);amp*=.5
    return o
n1,n2=fbm(4),fbm(14)
land=b.copy();land=land**.86;lum=land@np.array([.11,.59,.30],np.float32);land=lum[...,None]+(land-lum[...,None])*.92;land*=np.array([.90,1.0,1.06],np.float32)
land=land*(1-.62*d[...,None])
# 海：由岸往外變深，等距水紋
sea=np.array([118,92,44],np.float32)/255;sea2=np.array([92,58,26],np.float32)/255;k=np.clip(sh/70,0,1)[...,None];w=sea*1.35*(1-k)+sea2*k;w=w*(.90+.24*n2[...,None]);
for q,al in ((6,.42),(15,.26),(28,.16),(45,.09)): w+=al*np.exp(-((sh-q-5*(n2-.5))/1.3)**2)[...,None]*np.array([.75,.86,.92],np.float32)
m=np.clip(sh/2.0,0,1)[...,None];isl=((cv2.GaussianBlur(g,(0,0),2)>.36)&(sh>20)&(R>440)&(np.hypot(X+103.5,Z-641.7)<60)).astype(np.float32);isl=cv2.GaussianBlur(isl,(0,0),2)[...,None]
ark=((np.abs(X*np.cos(.72)-Z*np.sin(.72))<78)&(np.abs(X*np.sin(.72)+Z*np.cos(.72)-425)<17)).astype(np.float32);ark=cv2.GaussianBlur(ark,(0,0),1.5)[...,None]
o=land*(1-m)+w*m;o=o*(1-ark)+land*ark
ink=np.exp(-(sh/1.6)**2)[...,None]*(1-ark);o=o*(1-.55*ink)+np.array([40,58,82],np.float32)/255*.55*ink
pap=(.93+.12*n1+.05*n2)[...,None];o=o*pap
e=np.minimum(np.minimum(xx,S-1-xx),np.minimum(yy,S-1-yy))/S;v=np.clip(e/.05+(n2-.5)*.5,0,1)[...,None];o=o*(.72+.28*v)
o=np.clip(o,0,1);cv2.imwrite('/home/claude/church/a/map.webp',(o*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84]);cv2.imwrite('mp.jpg',cv2.resize((o*255).astype(np.uint8),(1000,1000),interpolation=cv2.INTER_AREA))
k=cv2.imread('key.png');k=cv2.resize(k,(1920,900));cv2.imwrite('/home/claude/church/a/key.webp',k,[cv2.IMWRITE_WEBP_QUALITY,80])
import os;print(os.path.getsize('/home/claude/church/a/map.webp')//1024,os.path.getsize('/home/claude/church/a/key.webp')//1024)
