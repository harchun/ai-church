import sys;sys.path[:0]=['/home/claude/cg']
from hm import *;import os
P='/home/claude/pub/s/'
for d in 'u c h a b f m4'.split(): os.makedirs(P+d,exist_ok=True)
def sv(im,f,q=84): im.save(P+f,quality=q,method=6,alpha_quality=92);print(f,im.size,os.path.getsize(P+f)//1024,'KB')
def fbm(H,W,b=2.2,seed=0,lo=1):
    r=np.random.RandomState(seed);f=np.fft.rfft2(r.randn(H,W));ky=np.fft.fftfreq(H)[:,None]*H;kx=np.fft.rfftfreq(W)[None]*W;k=np.hypot(kx,ky);k[0,0]=1e9;f*=k**(-b/2)*(k>=lo);a=np.fft.irfft2(f,(H,W));return ((a-a.mean())/a.std()).astype(np.float32)
def cardmask():
    W,H=640,1330;s,c=canvas(W,H);c.set_source_rgba(0,0,0,1)
    def box(i,w): c.set_line_width(w);c.rectangle(i,i,W-2*i,H-2*i);c.stroke()
    box(4,8);box(20,2.4)
    # 四角的捲草
    def corner(cx,cy,sx,sy,k=1.):
        c.save();c.translate(cx,cy);c.scale(sx*k,sy*k);c.set_line_width(4);c.set_line_cap(1)
        c.move_to(0,96);c.curve_to(0,40,40,0,96,0);c.stroke();c.move_to(14,120);c.curve_to(18,60,60,18,120,14);c.stroke()
        for a,b,d in ((96,0,1),(0,96,-1)):
            c.move_to(a,b)
            if d>0: c.curve_to(126,0,140,22,122,34);c.curve_to(108,42,96,30,106,20)
            else: c.curve_to(0,126,22,140,34,122);c.curve_to(42,108,30,96,20,106)
            c.stroke()
        leaf(c,26,26,math.pi/4,44,20);leaf(c,30,30,.18,46,14);leaf(c,30,30,math.pi/2-.18,46,14)
        c.restore()
    for cx,sx in ((20,1),(W-20,-1)):
        corner(cx,20,sx,1)
        corner(cx,H-20,sx,-1,.72)
    # 上緣中央的小十字與兩側捲葉
    for sx in (1,-1):
        c.save();c.translate(W/2,22);c.scale(sx,1);c.set_line_width(4);c.move_to(22,0);c.curve_to(60,0,60,34,34,34);c.curve_to(18,34,20,14,34,18);c.stroke();leaf(c,58,8,.12,60,14);c.restore()
    c.rectangle(W/2-4,10,8,44);c.fill();c.rectangle(W/2-15,22,30,8);c.fill()
    a=arr(s);im=Image.merge('RGBA',[Image.new('L',(W,H),255)]*3+[Image.fromarray((a*255).astype(np.uint8))]);sv(im,'u/cardm.webp',80)
def divider():
    W,H=640,50;s,c=canvas(W,H);c.set_source_rgba(0,0,0,1);y=20
    for dy,w in ((0,5),(10,2)): c.set_line_width(w);c.move_to(0,y+dy);c.line_to(W/2-46,y+dy);c.stroke();c.move_to(W/2+46,y+dy);c.line_to(W,y+dy);c.stroke()
    c.save();c.translate(W/2,y+5);c.rotate(math.pi/4);c.set_line_width(4);c.rectangle(-15,-15,30,30);c.stroke();c.rectangle(-6,-6,12,12);c.fill();c.restore()
    for sx in (1,-1): leaf(c,W/2+sx*24,y+5,0 if sx>0 else math.pi,38,16)
    a=arr(s);sv(Image.merge('RGBA',[Image.new('L',(W,H),255)]*3+[Image.fromarray((a*255).astype(np.uint8))]),'u/divm.webp',80)
def cloud():
    H,W=760,1500;Y,X=np.mgrid[0:H,0:W].astype(np.float32);n=fbm(H,W,2.9,3,2)*.62+fbm(H,W,2.1,4,8)*.22;e=1-np.clip(np.hypot((X/W-.5)*2.1,(Y/H-.5)*2.3),0,1)**1.7;d=np.clip(n*.5+e*1.5-.62,0,1);d=d*d*(3-2*d);hl=np.clip(.80+.20*np.clip((blur(d,22)-np.roll(blur(d,22),(26,22),(0,1)))*5,-1,1),0,1);im=np.dstack([hl*236,hl*238,hl*244]).astype(np.uint8);im=Image.fromarray(im).convert('RGBA');im.putalpha(Image.fromarray((d*235).astype(np.uint8)));sv(im,'u/cloud.webp',72)
def medal():
    i=Image.open('coin.png').convert('RGBA');b=i.getbbox();i=i.crop(b).resize((560,560),Image.LANCZOS);sv(i,'u/medal.webp',90)
def cards():
    for k,y in ((0,.02),(2,.36),(4,.54),(6,.60),(8,.56),(10,.50)):
        i=Image.open(f'/home/claude/glass/g{k}.png').convert('RGB');W,H=i.size;w=int(W*.80);h=int(w*1.28);x=(W-w)//2;t=int((H-h)*y);sv(i.crop((x,t,x+w,t+h)).resize((460,589),Image.LANCZOS),f'c/{k}.webp',82)
def cut(src,dst,W,q=84,pad=0.):
    i=Image.open(src).convert('RGBA');i=i.resize((W,round(i.height*W/i.width)),Image.LANCZOS);sv(i,dst,q)
def people():
    for n in 'peter paul moses david isaiah elijah john andrew'.split():
        f=f'st_{n}.png'
        if os.path.exists(f): cut(f,f'h/{n}.webp',1040)
def glow(i,b):
    # 火焰：亮心、橙邊，外面一圈暖光（連透明度一起長出來）
    p=70;W,H=i.size;c=Image.new('RGBA',(W+2*p,H+2*p));c.paste(i,(p,p));a=np.asarray(c).astype(np.float32)/255;rgb,al=a[...,:3],a[...,3];h,w=al.shape;Y,X=np.mgrid[0:h,0:w]
    z=(Y<p+H*.052) if b=='men' else ((X>p+W*.80)&(Y<p+H*.62));f=((rgb.min(2)>.80)&(al>.4)&z).astype(np.uint8)
    n,lb,st,_=cv2.connectedComponentsWithStats(f);f=np.isin(lb,[k for k in range(1,n) if st[k][4]>(30 if b=='men' else 200)]).astype(np.uint8);f=cv2.dilate(f,np.ones((3,3),np.uint8))
    d=cv2.distanceTransform(f,cv2.DIST_L2,5);m=d.max();t=np.clip(d/max(m*.62,1),0,1)[...,None];col=np.array([1.,.46,.08])*(1-t)+np.array([1.,.95,.74])*t;s=cv2.GaussianBlur(f.astype(np.float32),(0,0),1.)[...,None];rgb=rgb*(1-s)+col*s
    g=cv2.GaussianBlur(f.astype(np.float32),(0,0),7)*.9+cv2.GaussianBlur(f.astype(np.float32),(0,0),22)*(2.6 if b=='men' else 2.2);g=np.clip(g,0,1)*.85;gc=np.array([1.,.58,.18]);o=al[...,None]*rgb+(1-0)*g[...,None]*gc*(1-.35*al[...,None]);A=np.clip(al+g*(1-al),0,1);o=o/np.maximum(A,1e-3)[...,None]
    r=np.dstack([np.clip(o,0,1),A]);return Image.fromarray((r*255).astype(np.uint8),'RGBA').crop((p-46,p-46,p+W+46,p+H+20))
def objs():
    for a,b,w in (('o_tab','tab',860),('ark_panel','cov',1000),('o_men','men',760),('o_book','book',560),('o_lamp','lamp',760)):
        f=a+'.png'
        if os.path.exists(f):
            i=Image.open(f).convert('RGBA');bb=i.getchannel('A').point(lambda v:255 if v>8 else 0).getbbox();i=i.crop(bb);i=i.resize((w,round(i.height*w/i.width)),Image.LANCZOS);i=glow(i,b) if b in ('men','lamp') else i;sv(i,f'h/{b}.webp',86)
if __name__=='__main__':
    for n in sys.argv[1].split(','): globals()[n]()
