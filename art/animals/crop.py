import sys,pickle,numpy as np,cv2,clay
from build import texview
# python3 crop.py name at d az el out ...
def shots(name,L,out,W=620,H=520,cols=3):
    G=pickle.load(open(f'cache/{name}.pkl','rb'));col=np.load(f'cache/{name}_col.npy').astype(np.float32)/255;wn=np.load(f'cache/{name}_wn.npy').astype(np.float32) if __import__('os').path.exists(f'cache/{name}_wn.npy') else None
    T=np.concatenate([col**2.2,wn],2).astype(np.float32);V,F,N,uv=G['V'],G['L'][0],G['N'],G['uv'];M=np.array([-1,1,1.])
    if G.get('mirror'):F=np.concatenate([F,F[:,::-1]+len(V)]);V=np.concatenate([V,V*M]).astype(np.float32);uv=np.concatenate([uv,uv]);N=np.concatenate([N,N*M]).astype(np.float32)
    ims=[texview(V,F,N,uv,T,az,el,at,d,22,W,H) for at,d,az,el in L];clay.sheet(ims,cols,out)
if __name__=='__main__':
    name=sys.argv[1];L=eval(sys.argv[2]);shots(name,L,sys.argv[3] if len(sys.argv)>3 else 'c.jpg')
