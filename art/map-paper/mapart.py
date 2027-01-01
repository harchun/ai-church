# 把正上方往下看的畫面做成手繪地圖
#   python3 mapart.py isle  mapraw_isle.png  shore.json  ../../site/a/map.webp        整座島（半寬 830 公尺，中心在世界的 0,ZC）
#   python3 mapart.py city  mapraw_city.png  -           ../../site/a/map_city.webp   聖城（半寬 356 公尺）
# shore.json 是遊戲裡的岸線：每 0.25 度一個 sandR，從 -180 度開始（{"s":[…1440 個…]}）
import sys,json,cv2,numpy as np
kind,raw,shf,out=sys.argv[1:5];S=1400;H=830. if kind=='isle' else 356.
a=cv2.resize(cv2.imread(raw),(S,S),interpolation=cv2.INTER_AREA)
yy,xx=np.mgrid[0:S,0:S].astype(np.float32);X=((xx+.5)/S*2-1)*H;Z=((yy+.5)/S*2-1)*H
b=cv2.pyrMeanShiftFiltering(a,5 if kind=='city' else 6,14);b=cv2.edgePreservingFilter(b,flags=1,sigma_s=16,sigma_r=.24).astype(np.float32)/255
g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype(np.float32)/255;d=np.clip((cv2.GaussianBlur(g,(0,0),2.8)-cv2.GaussianBlur(g,(0,0),.9))*6,0,1)
rng=np.random.default_rng(3)
def fbm(s0):
    o=np.zeros((S,S),np.float32);amp=.5
    for k in range(6):
        n=max(2,int(s0*2**k));o+=amp*cv2.resize(rng.random((n,n)).astype(np.float32),(S,S),interpolation=cv2.INTER_CUBIC);amp*=.5
    return o
n1,n2=fbm(4),fbm(14)
land=b**.88;lum=land@np.array([.11,.59,.30],np.float32);land=lum[...,None]+(land-lum[...,None])*.94;land*=np.array([.90,1.0,1.06],np.float32)
land=land*(1-(.52 if kind=='city' else .60)*d[...,None]);o=land
if kind=='isle':
    s=np.array(json.loads(json.load(open(shf)))['s'] if open(shf).read(1)=='"' else json.load(open(shf))['s'],np.float32)
    R=np.hypot(X,Z);u=(np.arctan2(Z,X)+np.pi)/(2*np.pi)*1440;i=u.astype(int)%1440;f=u-np.floor(u);sh=R-(s[i]*(1-f)+s[(i+1)%1440]*f)
    # 海：由岸往外變深，等距水紋
    sea=np.array([118,92,44],np.float32)/255;sea2=np.array([92,58,26],np.float32)/255;k=np.clip(sh/110,0,1)[...,None];w=sea*1.35*(1-k)+sea2*k;w=w*(.90+.24*n2[...,None])
    for q,al in ((10,.42),(26,.26),(48,.16),(78,.09)): w+=al*np.exp(-((sh-q-9*(n2-.5))/2.3)**2)[...,None]*np.array([.75,.86,.92],np.float32)
    # 方舟留著：位置與方向跟 10-world.js 的 fromArk 一樣（R=720、AA=.72）
    AA=.72;U=X*np.cos(AA)-Z*np.sin(AA);V=X*np.sin(AA)+Z*np.cos(AA)+150-720
    ark=((np.abs(U)<78)&(np.abs(V-167)<20)).astype(np.uint8)
    hsv=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);wood=((hsv[...,0]<32)|(hsv[...,0]>165))&(hsv[...,2]>60);ark=(ark&wood).astype(np.uint8)
    ark=cv2.morphologyEx(ark,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8));ark=cv2.GaussianBlur(ark.astype(np.float32),(0,0),1.1)[...,None]
    # 山腳伸進海裡的那一塊也留著：山的範圍裡、岸線外，只要不是海的藍色
    rock=((np.hypot(X-474,Z+418)<168)&(sh>-3)&~((hsv[...,0]>88)&(hsv[...,0]<125)&(hsv[...,1]>120))).astype(np.uint8);rock=cv2.morphologyEx(cv2.morphologyEx(rock,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)),cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
    n,lb,st,_=cv2.connectedComponentsWithStats(rock);rock=(lb==1+int(np.argmax(st[1:,4]))) if n>1 else rock;rock=cv2.GaussianBlur(rock.astype(np.float32),(0,0),1.2)[...,None]
    keep=np.maximum(ark,rock);m=np.clip(sh/3.4,0,1)[...,None];o=land*(1-m)+w*m;o=o*(1-keep)+land*keep
    ink=np.exp(-(sh/2.6)**2)[...,None]*(1-keep);o=o*(1-.55*ink)+np.array([40,58,82],np.float32)/255*.55*ink
pap=(.93+.12*n1+.05*n2)[...,None];o=o*pap
e=np.minimum(np.minimum(xx,S-1-xx),np.minimum(yy,S-1-yy))/S;v=np.clip(e/.045+(n2-.5)*.5,0,1)[...,None];o=o*(.66+.34*v)
o=(np.clip(o,0,1)*255).astype(np.uint8);cv2.imwrite(out,o,[cv2.IMWRITE_WEBP_QUALITY,84])
import os;print(out,os.path.getsize(out)//1024,'KB')
