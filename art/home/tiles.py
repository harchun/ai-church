"""從掃描的瓦屋頂照片裡切出一片片瓦"""
import sys;sys.path.insert(0,'/home/claude/farm')
import numpy as np
from atlas import *
from scipy.ndimage import gaussian_filter1d as g1
D='/home/claude/dl/p_textures-ceramic/clay_roof_tiles_02/2k/clay_roof_tiles_02_'
def cut(n=16,w=64,h=128):
    c=im(D+'diff_2k.jpg');arm=im(D+'arm_2k.jpg');d=im(D+'disp_2k.jpg')[...,0];S=c.shape[0]
    p=d.mean(0);p=p-p.mean();ac=[(p*np.roll(p,k)).mean() for k in range(40,140)];per=40+int(np.argmax(ac));k=np.arange(S);ph=np.angle((g1(p,3,mode='wrap')*np.exp(-2j*np.pi*k*round(S/per)/S)).sum());NC=round(S/per);print('直行',NC,per)
    out=[]
    for j in range(NC):
        x=(j-ph*-1/(2*np.pi))*S/NC;x=int(round(x))%S;col=np.stack([d[:,(x+q)%S] for q in range(-8,9)],1).mean(1);e=g1(np.roll(col,-3)-np.roll(col,3),2,mode='wrap');i=[y for y in range(S) if abs(e[y])>.045 and abs(e[y])==np.abs(np.take(e,range(y-25,y+26),mode='wrap')).max()]
        for a,b in zip(i,i[1:]):
            if 105<b-a<190: out.append((x,a,b,e[a],e[b]))
    print(len(out),'片',np.median([b-a for _,a,b,_,_ in out]))
    R=np.random.default_rng(4);hw=int(S/NC*.40);T=[]
    for q in R.permutation(len(out)):
        x,a,b,_,_=out[q]
        if x-hw<0 or x+hw>=S: continue
        x0,x1=x-int(S/NC*.42),x+int(S/NC*.24);s=c[a+4:b-4,x0:x1];m=arm[a+4:b-4,x0:x1]
        if (m[...,0]<.25).mean()>.12: continue
        T.append((rs(s,w,h),rs(m,w,h)))
        if len(T)==n: break
    return T
if __name__=='__main__':
    T=cut();im_=np.concatenate([np.concatenate([t[0] for t in T[i:i+8]],1) for i in range(0,len(T),8)],0);Image.fromarray((np.clip(im_,0,1)*255).astype(np.uint8)).resize((1024,512)).save('/tmp/tiles.png')
