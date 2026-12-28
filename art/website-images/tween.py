# 每兩格之間補一格：光流各走一半再相疊（python3 tween.py 資料夾）
import cv2,numpy as np,sys,os
D=sys.argv[1]+'/';d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);d.setFinestScale(1)
f=lambda i:D+'%03d.jpg'%i
n=0
for i in range(1,200,2):
    if not(os.path.exists(f(i-1)) and os.path.exists(f(i+1))) or os.path.exists(f(i)): continue
    a,b=cv2.imread(f(i-1)),cv2.imread(f(i+1));ga,gb=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in (a,b)]
    ab,ba=d.calc(ga,gb,None),d.calc(gb,ga,None);H,W=ga.shape;X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
    A=cv2.remap(a,X-ab[...,0]*.5,Y-ab[...,1]*.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);B=cv2.remap(b,X-ba[...,0]*.5,Y-ba[...,1]*.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    cv2.imwrite(f(i),cv2.addWeighted(A,.5,B,.5,0),[cv2.IMWRITE_JPEG_QUALITY,95]);n+=1
print('補了',n,'格')
