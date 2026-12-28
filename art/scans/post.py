import numpy as np,glob
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt
A='../church/a/'
for k in('t1','t2','t3'):
    im=np.asarray(Image.open(f'tmp/{k}_sprig.png').resize((1024,1024),Image.LANCZOS)).copy();a=im[...,3];i=edt(a<200,return_distances=False,return_indices=True);rgb=im[...,:3][i[0],i[1]];o=np.dstack([rgb,a]);Image.fromarray(o).save(A+k+'_sprig.webp',quality=84,alpha_quality=80,method=5,exact=True);print(k,'cover',(a>120).mean().round(2),rgb[a>200].mean(0).round())
def hdr(f):
    b=open(f,'rb').read();h=b.index(b'\n\n')+2;e=b.index(b'\n',h);d=b[h:e].split();H,W=int(d[1]),int(d[3]);p=e+1;out=np.zeros((H,W,4),np.uint8);x=np.frombuffer(b,np.uint8)
    for y in range(H):
        p+=4
        for c in range(4):
            q=0
            while q<W:
                n=int(x[p]);p+=1
                if n>128: n-=128;out[y,q:q+n,c]=x[p];p+=1
                else: out[y,q:q+n,c]=x[p:p+n];p+=n
                q+=n
    return out[...,:3]*np.ldexp(1.0,out[...,3:].astype(int)-136)
S=[]
for n in ['kloppenheim_06','belfast_sunset','kloofendal_48d_partly_cloudy','rosendal_park_sunset']:
    r=hdr(f'p_hdris-pure-skies/{n}_puresky/{n}_puresky_2k.hdr');np.save(f'tmp/{n}.npy',r.astype(np.float32));l=r.sum(2);y,x=np.unravel_index(l.argmax(),l.shape);print(n,'sun az',round((x+.5)/l.shape[1]*360-180,1),'el',round(90-(y+.5)/l.shape[0]*180,1),'max',l.max().round(),'mean',r.mean((0,1)).round(2))
    v=r/ np.percentile(r[:r.shape[0]//2],75)*.62;v=v*(2.51*v+.03)/(v*(2.43*v+.59)+.14);im=Image.fromarray((np.clip(v,0,1)**(1/2.2)*255).astype(np.uint8));im.save(f'tmp/{n}.png');S.append(im.crop((0,0,2048,560)).resize((1000,273)))
o=Image.new('RGB',(2020,1240),(90,120,90))
for i,s in enumerate(S): o.paste(s,(i%2*1010,i//2*280))
for i,k in enumerate(('t1','t2','t3')): m=Image.open(A+k+'_sprig.webp').resize((500,500));o.paste(m,(i*340-0,570),m)
for i,k in enumerate(['fern','gaz','peri','grs','statue','chand']): o.paste(Image.open(A+k+'.webp').resize((160,160)),(1060+i*160,1060))
o.save('prev2.png')
