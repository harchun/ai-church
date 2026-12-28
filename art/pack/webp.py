# 逐格轉成網站用的 webp：python3 webp.py 來源 目的 寬 高 品質 [間隔]
import sys,os,glob
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
src,dst,W,H,Q=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); os.makedirs(dst,exist_ok=True)
def go(f):
    o=dst+'/'+os.path.basename(f)[:-4]+'.webp'
    if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(f) and Image.open(o).size==(W,H): return 0
    m=Image.open(f).convert('RGB')
    if m.size!=(W,H): m=m.resize((W,H),Image.LANCZOS)
    m.save(o,quality=Q,method=4); return 1
F=sorted(glob.glob(src+'/*.png'))
with ThreadPoolExecutor(2) as p: n=sum(p.map(go,F))
s=[os.path.getsize(f) for f in glob.glob(dst+'/*.webp')]
print(n,'new;',len(s),'files',sum(s)//1024,'KB, avg',sum(s)//1024//max(1,len(s)))
