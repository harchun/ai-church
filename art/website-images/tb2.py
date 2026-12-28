# 十戒石版（第二版）：石面平整、字刻得深一點、兩塊前後相疊
import sys;sys.argv=[sys.argv[0],'none']+sys.argv[1:]
exec(open('/home/claude/cg/objs.py').read().replace("for n in sys.argv[1].split(','): globals()[n]()",''))
from hm import *
def fbm(H,W,b=2.2,seed=0,lo=1):
    r=np.random.RandomState(seed);f=np.fft.rfft2(r.randn(H,W));ky=np.fft.fftfreq(H)[:,None]*H;kx=np.fft.rfftfreq(W)[None]*W;k=np.hypot(kx,ky);k[0,0]=1e9;f*=k**(-b/2)*(k>=lo);a=np.fft.irfft2(f,(H,W));return ((a-a.mean())/a.std()).astype(np.float32)
def tablet(lines,seed):
    W,H=900,1400;s,c=canvas(W,H);c.set_source_rgba(0,0,0,1);r=430;c.move_to(20,H-20);c.line_to(20,450);c.arc(450,450,r,math.pi,2*math.pi);c.line_to(880,H-20);c.close_path();c.fill();m=arr(s)
    d=dist(m)+blur(fbm(H,W,3.2,seed,3),5)*7+blur(np.maximum(0,fbm(H,W,3.,seed+1,7)-1.5),4)*-34;d=blur(d,3.);m=(d>6)&(m>.5);d=np.where(m,d-6,0);h=np.sqrt(np.clip(1-(1-np.clip(d/30,0,1))**2,0,1))
    s0=blur(fbm(H,W,3.2,seed+2,3),6)*.020;ch=blur(np.clip(fbm(H,W,3.,seed+4,6)-2.0,0,1),3)*.09
    T=np.zeros((H,W),np.float32)
    for i,t in enumerate(lines):
        f=ImageFont.truetype('/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf',206);b=f.getbbox(t);im=Image.new('L',(W,260));ImageDraw.Draw(im).text(((W-(b[2]-b[0]))/2-b[0],130-(b[3]+b[1])/2),t,fill=255,font=f);y0=236+i*216;T[y0:y0+260]=np.maximum(T[y0:y0+260],np.asarray(im,np.float32)/255)
    T=blur(cv2.dilate(T,np.ones((7,7))),1.2);z=h*.060+s0*.10*h-ch*.10-bevel(T,10,'smooth')*.012
    return z.astype(np.float32),m.astype(np.float32),(T>.45).astype(np.float32)
def stone2(col=(.33,.30,.265),letter=(1.,.60,.20)):
    m=stone(col,letter);t=m.node_tree
    for n in t.nodes:
        if n.type=='BUMP': n.inputs['Strength'].default_value=.16;n.inputs['Distance'].default_value=.0016
        if n.type=='TEX_NOISE' and abs(n.inputs['Scale'].default_value-90)<1: n.inputs['Scale'].default_value=170;n.inputs['Detail'].default_value=4
        if n.type=='TEX_NOISE' and abs(n.inputs['Scale'].default_value-11)<1: n.inputs['Scale'].default_value=5.5;n.inputs['Detail'].default_value=9;n.inputs['Roughness'].default_value=.58
        if n.type=='AMBIENT_OCCLUSION': n.inputs['Distance'].default_value=.018
    return m
w=arg('w','tab')
if 'tab' in w:
    reset();A=tablet(['אנכי','לא יהיה','לא תשא','זכור את','כבד את'],3);B=tablet(['לא תרצח','לא תנאף','לא תגנב','לא תענה','לא תחמד'],11);st=2;m=stone2()
    for (z,k,t),x,y,zz,rz,ry in ((B,-.205,.10,.040,.13,-.045),(A,.182,0,0,-.10,.028)):
        o=grid(z[::st,::st],k[::st,::st],.42,.653,m,t[::st,::st],loc=(x,y,zz),rz=rz,rx=-.10);o.rotation_euler=(-.10,ry,rz)
    rig(1.35);shoot((-.45,-4.2,.95),(0,0,.350),.80,int(1080*sc),int(1000*sc),S,O+'o_tab2.png')
if 'men' in w:
    src=open('/home/claude/cg/objs.py').read();i=src.index('def menorah()');j=src.index('\ndef ',i+5);b=src[i:j].replace("shoot((.55,-6.6,1.75),(0,0,.72),1.80,","shoot((.55,-6.6,1.75),(0,0,.655),1.93,").replace("o_men.png","o_men2.png");exec(b);menorah()
