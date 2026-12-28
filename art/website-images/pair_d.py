# 電腦用的鏡頭畫面：兩格併成一張
import cv2,numpy as np,os,sys
from PIL import Image
S='/home/claude/seq_d/';O='/home/claude/pub/s/w2/';T=0
r=lambda n:cv2.resize(cv2.imread(S+'%03d.png'%n),(1600,900),interpolation=cv2.INTER_AREA)
a=r(80);b=cv2.imread('/home/claude/pub/s/w/080.webp');print('diff',np.abs(a.astype(int)-b).mean(),(b.astype(int)-a).mean((0,1)));q=int(sys.argv[1])
if len(sys.argv)>2:
    for q in (70,74,78,82):
        Image.fromarray(a[...,::-1]).save('/tmp/q.webp',quality=q,method=5);c=cv2.imread('/tmp/q.webp');print(q,os.path.getsize('/tmp/q.webp'),os.path.getsize('/home/claude/pub/s/w/080.webp'),np.abs(a.astype(int)-c).mean())
    sys.exit()
for k in range(81):
    n=[min(k*2,160),min(k*2+1,160)];m=np.hstack([r(q) for q in n]);f=O+'%03d.webp'%k;Image.fromarray(m[...,::-1]).save(f,quality=q,method=5);T+=os.path.getsize(f)
print(len(os.listdir(O)),T//1024,'KB')
