import sys;sys.path[:0]=['/home/claude/cg']
import grade as G,numpy as np
from PIL import Image
T='/home/claude/t/'
P={'dawn':dict(sat=.74,ex=.66,con=1.42,sh=(.62,.50,.50),mid=(1.05,.965,.91),hi=(1.12,.97,.86),vig=.70,vc=(.70,.42),bloom=.60),
'noon':dict(sat=.76,ex=.68,con=1.36,sh=(.54,.56,.58),mid=(1.0,1.0,.98),hi=(1.04,1.0,.92),vig=.66,vc=(.70,.42),bloom=.36),
'night':dict(sat=.60,ex=.96,con=1.28,sh=(.44,.50,.64),mid=(.92,.97,1.08),hi=(1.12,.97,.76),vig=.66,vc=(.70,.45),bloom=.95)}
for k,q in P.items():
    a=G.load(T+'mu_'+k+'.png');H,W=a.shape[:2]
    if k=='dawn':   # 天邊剛亮：粉金色的光從地平線往上淡掉，只加在天空與遠山
        y=(np.arange(H)/H)[:,None,None].astype(np.float32);b=np.clip((a[...,2:]-a[...,:1])*3+.35,0,1);g=np.where(y<.66,np.exp(-((y-.66)/.30)**2),np.exp(-((y-.66)/.07)**2))
        a=a*(1-.30*g*b)+np.array([1.,.66,.52],np.float32)*g*(.10+.22*b)
    G.sv(G.grade(a,**q),'b/main_'+k+'.webp')
w=Image.new('RGB',(1300,4*470))
for i,k in enumerate(('dawn','noon','dusk','night')): w.paste(Image.open('/home/claude/pub/s/b/main_'+k+'.webp').convert('RGB').resize((1300,466),Image.LANCZOS),(0,i*470))
w.save('/tmp/o/mt2.jpg',quality=88)
