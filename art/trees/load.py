import json,glob,os,numpy as np
D='/home/claude/dl/'
def load(m):
    f=glob.glob(D+f'p_{m}/1k/*.gltf')[0];d=os.path.dirname(f);g=json.load(open(f));B=[open(d+'/'+b['uri'],'rb').read() for b in g['buffers']]
    def acc(i):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];t={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}[a['componentType']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        o=v.get('byteOffset',0)+a.get('byteOffset',0);x=np.frombuffer(B[v['buffer']],t,a['count']*n,o);return x.reshape(-1,n) if n>1 else x
    out=[]
    for n in g['nodes']:
        if 'mesh' not in n: continue
        q=np.array(n.get('rotation',[0,0,0,1.]));x,y,z,w=q;R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
        s=np.array(n.get('scale',[1,1,1.]));t=np.array(n.get('translation',[0,0,0.]))
        for p in g['meshes'][n['mesh']]['primitives']:
            at=p['attributes'];mat=g['materials'][p['material']];tx=None
            pb=mat.get('pbrMetallicRoughness',{})
            if 'baseColorTexture' in pb: tx=d+'/'+g['images'][g['textures'][pb['baseColorTexture']['index']]['source']]['uri']
            out.append(dict(name=n['name'],mat=mat['name'],alpha=mat.get('alphaMode'),tex=tx,t=t,p=((acc(at['POSITION'])*s)@R.T).astype(np.float32),n=(acc(at['NORMAL'])@R.T).astype(np.float32),u=acc(at['TEXCOORD_0']).astype(np.float32),i=acc(p['indices']).astype(np.uint32)))
    return out
if __name__=='__main__':
    import sys
    for m in sys.argv[1:]:
        print(m)
        for x in load(m): print('  ',x['name'],x['mat'],x['alpha'],len(x['i'])//3,'tris',x['p'].min(0).round(2),x['p'].max(0).round(2),'t',x['t'].round(2),os.path.basename(x['tex'] or ''))
