import sys;sys.path[:0]=['/home/claude/cg','/home/claude/statue']
from hm import *
l=sys.argv[1];Z=np.load('/home/claude/cg/coin_b.npz');H=Z['H'];N=H.shape[0];cj=l in('zh-Hans',)
T=np.asarray(Image.open('/home/claude/cg/ml/'+l+'.png').split()[3]).astype(np.float32)/255
k=9 if cj else 5;T=cv2.dilate(T,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)));T=blur(T,1.2);Tb=bevel(T,14 if cj else 9,'smooth')
Tw=cv2.dilate((T>.5).astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19) if cj else (41,41)));base=blur(Tw,2.2 if cj else 7)
H=H*(1-base)+base*.012+blur(Tb,.8)*(.105 if cj else .088)
np.savez('/home/claude/cg/coin.npz',H=H.astype(np.float32),T=(T>.35).astype(np.float32),O=Z['O'],B=Z['B'],r=Z['r'])
