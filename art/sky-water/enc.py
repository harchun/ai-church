import numpy as np,cv2
from PIL import Image
W,H=8192,1365;D=np.fromfile('sky.f32',np.float32).reshape(5,H,W)
# 輕微的筆觸：保邊平滑，雲緣留住
def paint(a,r=2,s=.10):
    q=np.concatenate([a[:,-24:],a,a[:,:24]],1);q=cv2.bilateralFilter(q,7,s,2.6);q=cv2.bilateralFilter(q,7,s*.7,2.6);return q[:,24:-24]
S=[paint(np.sqrt(np.clip(D[k]/2.4,0,1))) for k in range(3)];A=paint(np.clip(D[3],0,1),2,.06);T=paint(np.clip(D[4],0,1),2,.10)
im=np.concatenate(S,0);Image.fromarray(np.round(im*255).astype(np.uint8)).save('../../church/a/cloud_s.webp',quality=82,method=6)
im=np.concatenate([A,T],0);Image.fromarray(np.round(im*255).astype(np.uint8)).save('../../church/a/cloud_a.webp',quality=82,method=6)
