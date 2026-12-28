import sys,numpy as np,bpy
import prevm
from prevm import *
n,parts,out=sys.argv[1],[int(x) for x in sys.argv[2].split(',')],sys.argv[3]
d=dict(np.load(f'{n}_m.npz'));k=np.isin(d['P'][d['T'][:,0]],parts)
if len(sys.argv)>4: k&=np.arange(len(k))<int(sys.argv[4])
d['T']=d['T'][k];np.savez('zz_m.npz',**d)
import shutil;[shutil.copy(f'{n}_{a}.png',f'zz_{a}.png') for a in 'cn']
reset();bpy.context.scene.cycles.samples=24;o,V=load('zz');h=1.85 if n!='pilgrim3' else 1.72
P=[]
for i,e in enumerate(((.0,h-.17,.55),(.40,h-.17,.42))): shot(f'q{i}.png',(0,h-.19,.06),e,760,560,75);P.append(Image.open(f'q{i}.png').convert('RGB'))
r=Image.new('RGB',(1520,560));[r.paste(p,(i*760,0)) for i,p in enumerate(P)];r.save(out,quality=90)
