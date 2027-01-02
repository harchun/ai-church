"""把一個人物收成自己的一個檔：python3 pack1.py bishop → site/a/bishop.json、bishop.webp、bishop_n.webp"""
import numpy as np,json,base64,sys,re,zlib
from PIL import Image
from asm import BN,PA
src=open('pack.py').read();i=src.index('def lod(f):');j=src.index("for n in ('pilgrim'");import meshoptimizer as mo
b64=lambda a:base64.b64encode(a.tobytes()).decode();exec(src[i:j])
sys.path.insert(0,'/home/claude/ai-church/art/pack');import binpack
O='/home/claude/ai-church/site/a/'
for n in sys.argv[1:]:
    b=json.load(open(f'{n}_b.json'));D={n:dict(l=[lod(f'{n}_m.npz'),lod(f'{n}_m1.npz')],b=[dict(p=b[k],k=PA[i]) for i,k in enumerate(BN)],m={k:i for i,k in enumerate(BN)})}
    Image.open(f'{n}_c.png').save(O+n+'.webp',quality=88,method=6,exact=True);Image.open(f'{n}_n.png').convert('RGB').save(O+n+'_n.webp',quality=84,method=6)
    json.dump(D,open('/tmp/'+n+'.json','w'),separators=(',',':'));binpack.A='/tmp/';binpack.pack(n);open(O+n+'.json','w').write(open('/tmp/'+n+'.json.new').read())
