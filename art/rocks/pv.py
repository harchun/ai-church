# 預覽掃描模型：python3 pv.py name:path ... -> pv.json + 貼圖
import sys,os,json;os.chdir('/home/claude/dl');sys.argv=[sys.argv[0]]+sys.argv[1:]
src=open('build.py',encoding='utf8').read();src=src[:src.index("trees={'t1'")];src=src.replace("A='../church/a/'","A='/home/claude/t/rk/'");exec(src)
for a in sys.argv[1:]:
    n,p,t=a.split(':');ms=load(p);x=simp(join([compact(m) for m in ms]),int(t));put(n,x);tex(img(p,'_diff'),n,1024,88)
    try: tex(img(p,'_nor_gl'),n+'_n',1024,90)
    except Exception as e: print('no normal',e)
json.dump(dict(m=PACK),open(A+'pv.json','w'))
