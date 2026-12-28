# 手機用的鏡頭畫面：兩格併成一張（作品最多 512 個檔案）
import cv2,numpy as np,os
from PIL import Image
S='/home/claude/seq_m/';O='/home/claude/pub/s/m2/';T=0
r=lambda n:cv2.resize(cv2.imread(S+'%03d.png'%n),(540,960),interpolation=cv2.INTER_AREA)
a=r(80);b=cv2.imread('/home/claude/pub/s/m/080.webp');print('diff',np.abs(a.astype(int)-b).mean(),(b.astype(int)-a).mean((0,1)))
for k in range(0,81,2):
    n=[k*2,k*2+2 if k<80 else k*2];m=np.hstack([r(q) for q in n]);f=O+'%03d.webp'%(k//2);Image.fromarray(m[...,::-1]).save(f,quality=78,method=5);T+=os.path.getsize(f)
print(len(os.listdir(O)),T//1024,'KB')
