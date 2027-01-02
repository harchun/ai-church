"""平鋪貼圖：顏色（含縫隙的暗）一張，法線 xy＋粗糙度 一張"""
import numpy as np,glob
from PIL import Image
DL='/home/claude/dl/'
def rd(k,kind,z='2k'):
    f=glob.glob(f'{DL}p_textures-*/{k}/{z}/*_{kind}_{z}.jpg')
    return np.asarray(Image.open(f[0]).convert('RGB'),np.float32)/255
lin=lambda s:np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)
srgb=lambda l:np.where(l<=.0031308,l*12.92,1.055*np.clip(l,0,None)**(1/2.4)-.055)
def save(a,f,q,size):
    im=Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8));im=im.resize((size,size),Image.LANCZOS) if im.width!=size else im
    im.save(f,quality=q,method=6);import os;print(f,im.size,os.path.getsize(f)//1024,'KB')
def mk(name,k,size,ao=.7,norm=None,hue=1.,con=1.,flat=0,q=(82,86),rough=(1,0),nk=1.):
    """norm：把平均亮度調成 .5（線性），顏色交給頂點；hue：保留多少原來的色差；con：明暗對比；flat：把大範圍的明暗抹平"""
    c=lin(rd(k,'diff'));arm=rd(k,'arm');c=c*(1-ao+ao*arm[...,:1])
    if norm is not None:
        L=(c*[.3,.6,.1]).sum(-1,keepdims=True)
        if flat:
            from scipy.ndimage import gaussian_filter as G
            b=G(L[...,0],90,mode='wrap')[...,None];L2=L*(b.mean()/b)**flat;c=c*(L2/np.maximum(L,1e-5));L=L2
        m=L.mean();r=(L/m)**con;r*=.5/r.mean();h=c/np.maximum(L,1e-4);h/=h.reshape(-1,3).mean(0);c=r*(1+(h-1)*hue)
    n=rd(k,'nor_gl')
    if nk!=1:
        v=n*2-1;v[...,:2]*=nk;v/=np.linalg.norm(v,axis=-1,keepdims=True);n=v*.5+.5
    o=np.stack([n[...,0],n[...,1],np.clip(arm[...,1]*rough[0]+rough[1],0,1)],-1)
    save(srgb(np.clip(c,0,1)),f'out/{name}.webp',q[0],size);save(o,f'out/{name}_n.webp',q[1],size)
if __name__=='__main__':
    mk('h_stone','medieval_blocks_05',1024,ao=.75)
    mk('h_plas','rough_plaster_broken',1024,ao=.6,norm=1,hue=.45,con=.85,flat=.7)
    mk('h_floor','rock_tile_floor',1024,ao=.7,norm=1,hue=.3,con=.8,nk=.8)
    mk('h_wood','rough_wood',1024,ao=.8,norm=1,hue=.35,con=1.05,flat=.6)
    mk('h_soil','farm_soil',1024,ao=.7,norm=1,hue=.5,con=1.)
