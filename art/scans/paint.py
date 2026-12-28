import cv2,numpy as np,glob,os
from PIL import Image
A='../church/a/'
def kuwa(im,r):
    p=r*2;f=cv2.copyMakeBorder(im.astype(np.float32),p,p,p,p,cv2.BORDER_WRAP);k=r+1;best=None
    m=cv2.blur(f,(k,k),borderType=cv2.BORDER_REFLECT);v=(cv2.blur(f*f,(k,k),borderType=cv2.BORDER_REFLECT)-m*m).sum(2);h=k//2+0
    for dy,dx in((-h,-h),(-h,h),(h,-h),(h,h)):
        mm=np.roll(m,(dy,dx),(0,1));vv=np.roll(v,(dy,dx),(0,1))
        if best is None: best,bv=mm.copy(),vv.copy()
        else: c=vv<bv;best[c]=mm[c];bv=np.minimum(bv,vv)
    return best[p:-p,p:-p]
def paint(rgb,r=6,sat=1.22,strokes=.05):
    x=kuwa(kuwa(rgb,r),max(3,r-2));H,W=x.shape[:2]
    # brush grain: smeared noise that follows the light and dark shapes
    g=cv2.GaussianBlur(x.mean(2),(0,0),5);gx,gy=cv2.Sobel(g,cv2.CV_32F,1,0),cv2.Sobel(g,cv2.CV_32F,0,1);n=np.random.default_rng(1).normal(0,1,(H,W)).astype(np.float32);l=np.hypot(gx,gy)+1e-3;tx,ty=-gy/l,gx/l;Y,X=np.mgrid[:H,:W].astype(np.float32);s=np.zeros_like(n)
    for t in range(-9,10): s+=cv2.remap(n,(X+tx*t)%W,(Y+ty*t)%H,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    s=cv2.GaussianBlur(s/s.std(),(0,0),.7);x=x*(1+strokes*s[...,None]);L=x.mean(2,keepdims=True);x=L+(x-L)*sat;k=np.clip(L/255,0,1);x+=np.concatenate([(k-.45)*16,(k-.45)*5,-(k-.45)*14],2);return np.clip(x,0,255).astype(np.uint8)
avg={}
for f in sorted(glob.glob(A+'*.webp')):
    n=os.path.basename(f)[:-5]
    if n.endswith('_n') or n.endswith('barkn'): continue
    im=np.asarray(Image.open(f));rgb=im[...,:3];r=dict(sky=5).get(n,3 if im.shape[1]<1000 or 'sprig' in n or n in('gaz','peri') else 6);o=paint(rgb,r,1.16 if n=='sky' else 1.22,.018 if n=='sky' else .03 if 'sprig' in n else .055)
    if im.shape[2]==4: o=np.dstack([o,im[...,3]]);Image.fromarray(o).save(f,quality=86,alpha_quality=80,method=5,exact=True)
    else: Image.fromarray(o).save(f,quality=88,method=5)
    if n in 'turf path sand ivory pave cliff slab slate ashlar plank oak bark'.split(): avg[n]=((o/255.)**2.2).mean((0,1)).round(4).tolist()
print(avg)
W=6;N=[f for f in sorted(glob.glob(A+'*.webp')) if '_n' not in f and 'barkn' not in f][:30];o=Image.new('RGB',(1500,1000),(90,130,90))
for i,f in enumerate(N): m=Image.open(f).convert('RGBA');w=m.size[0];m=m.crop((0,0,w//2,m.size[1]//2)).resize((248,198));o.paste(m,(i%6*250,i//6*200),m)
o.save('prev3.png')
