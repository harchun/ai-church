# 代禱牆用的石牆貼圖（可無縫接續）
import numpy as np, random
from PIL import Image, ImageDraw, ImageFilter
random.seed(7); np.random.seed(7)
W,H=1280,960; A='/home/claude/church/a/'
slab=np.asarray(Image.open(A+'slab.webp').convert('RGB').resize((1400,1400),Image.LANCZOS)).astype(np.float32)/255
trav=np.asarray(Image.open(A+'trav.webp').convert('RGB').resize((1400,1400),Image.LANCZOS)).astype(np.float32)/255
out=np.zeros((H,W,3),np.float32)+np.array([.16,.14,.12],np.float32)
y=0
for h in (150,118,168,130,158,112,124):
    ws=[]; 
    while sum(ws)<W-170: ws.append(random.randint(190,390))
    k=W/sum(ws); ws=[int(w*k) for w in ws]; ws[-1]+=W-sum(ws); x=random.randint(0,W)
    for w in ws:
        g=random.randint(5,9); bw,bh=w-g,h-g; a=random.randint(0,1400-bh-1); b=random.randint(0,1400-bw-1); c=random.randint(0,1400-bh-1); d=random.randint(0,1400-bw-1)
        s=slab[a:a+bh,b:b+bw]; t=trav[c:c+bh,d:d+bw]; base=.45*s+.55*t; m=base.mean((0,1),keepdims=True); base=m+(base-m)*.75
        gray=base.mean(2,keepdims=True); base=gray+(base-gray)*.45; base=base/base.mean()*.60*random.uniform(.80,1.12)*np.array([1+random.uniform(-.03,.05),1,1-random.uniform(-.02,.06)],np.float32)
        M=Image.new('L',(bw*2,bh*2),0); dr=ImageDraw.Draw(M); j=lambda v:v+random.randint(0,7); dr.rounded_rectangle((j(1),j(1),bw*2-j(2),bh*2-j(2)),random.randint(14,30),fill=255)
        M=M.resize((bw,bh),Image.LANCZOS); mk=np.asarray(M).astype(np.float32)/255; soft=np.asarray(M.filter(ImageFilter.GaussianBlur(5))).astype(np.float32)/255
        gy,gx=np.gradient(soft); lit=np.clip(1+(gy*3.4+gx*2.0),.55,1.5); edge=.72+.28*np.clip((soft-.5)*2,0,1)
        bump=np.asarray(Image.fromarray((np.clip(gray[...,0],0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32)/255; by,bx=np.gradient(bump); lit*=np.clip(1+(by+bx)*5,.8,1.2)
        px=base*(lit*edge)[...,None]
        for r in range(bh):
            pass
        xs=(x+np.arange(bw))%W; blk=out[np.ix_(range(y,y+bh),xs)]; out[np.ix_(range(y,y+bh),xs)]=blk*(1-mk[...,None])+px*mk[...,None]; x=(x+w)%W
    y+=h
Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).save('/home/claude/pub/s/stone.webp',quality=66,method=6)
import os; print(os.path.getsize('/home/claude/pub/s/stone.webp')//1024,'KB')
