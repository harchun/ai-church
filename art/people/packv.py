"""把六個村民收成一個檔、兩張合圖：python3 packv.py → site/a/village.json、vil_a.webp、vil_a_n.webp、vil_b.webp、vil_b_n.webp
合圖：a 是 2×2（拿俄米、蘇撒拿、亞比該、耶西），b 是 2×1（亞薩、西緬）。貼圖座標用 ul、ue 移到自己那一格"""
import numpy as np,json,base64,sys
from PIL import Image
from asm import BN,PA
src=open('pack.py').read();i=src.index('def lod(f):');j=src.index("for n in ('pilgrim'");import meshoptimizer as mo
b64=lambda a:base64.b64encode(a.tobytes()).decode();exec(src[i:j])
sys.path.insert(0,'/home/claude/ai-church/art/pack');import binpack
O='/home/claude/ai-church/site/a/';D={}
for sh,names,rows in (('vil_a',('naomi','susanna','abigail','jesse'),2),('vil_b',('asaph','simeon'),1)):
    C=Image.new('RGBA',(2048,1024*rows));M=Image.new('RGB',(2048,1024*rows),(128,128,255))
    for k,n in enumerate(names):
        x,y=k%2,k//2;C.paste(Image.open(f'{n}_c.png').convert('RGBA'),(x*1024,y*1024));M.paste(Image.open(f'{n}_n.png').convert('RGB'),(x*1024,y*1024))
        b=json.load(open(f'{n}_b.json'));L=[lod(f'{n}_m.npz'),lod(f'{n}_m1.npz')]
        for q in L: q['ul']=[x/2,y/rows];q['ue']=[.5,1/rows]
        D[n]=dict(l=L,b=[dict(p=b[k2],k=PA[i2]) for i2,k2 in enumerate(BN)],m={k2:i2 for i2,k2 in enumerate(BN)})
    C.save(O+sh+'.webp',quality=86,method=6,exact=True);M.save(O+sh+'_n.webp',quality=80,method=6)
json.dump(D,open('/tmp/village.json','w'),separators=(',',':'));binpack.A='/tmp/';binpack.pack('village');open(O+'village.json','w').write(open('/tmp/village.json.new').read())
