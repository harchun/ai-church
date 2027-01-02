"""網站「主要特點」用的去背圖：籃子裡的收成。用遊戲裡同一批模型"""
import sys;sys.argv=['x'];sys.path.insert(0,'/home/claude/farm')
import icons as I
from icons import *
def place(L,R,t,k=1.):
    for m,g in L: g.tf(R,t,k)
    return L
A=[]
A+=place([('f',put(P('wicker'),P('hoop')))],RY(.18),(0,0,0),1.25)
L,_,_=lek();A+=place(L,RX(-.18)@RZ(.62),(-.03,.10,.00),1.05)
L,_,_=lek();A+=place(L,RX(-.30)@RZ(.95)@RY(1.3),(-.05,.10,-.05),.98)
rr=np.random.default_rng(3)
for lay,(y,n,sx,sz) in enumerate(((.055,7,.15,.10),(.092,6,.13,.085),(.128,5,.11,.06))):
    for i in range(n):
        a=rr.normal()*.35+(1.5708 if lay!=1 else 1.35);b=rr.normal()*.35+(.12 if lay%2 else -.15);L_=.185+.02*rr.random();g=cukf(L_,.0212+.002*rr.random(),.012*(1 if i%2 else -1));g.tf(RY(b)@RZ(a),(0,0,0));c=(g.P.min(0)+g.P.max(0))/2;g.P-=c;g.P+=[(-1 if i%2 else 1)*sx*.42+rr.normal()*.012,y,(i/(n-1)-.5)*2*sz];A+=[('p',g)]
L,_,_=mel();A+=place(L,RY(.9)@RZ(.35),(.375,.150,-.05),1.15)
L,_,_=I.len_();A+=place(L,RY(.3),(.235,0,.27),1.15)
L,_,_=ears('whe');A+=place(L,RX(-.22)@RZ(-.34),(.075,.215,-.05),1.25)
A+=place([('f',P('jar'))],RY(2.45),(-.385,0,-.08),1.30)
bpy.ops.wm.read_factory_settings(use_empty=True);s=setup(1300,980,110,sun=(-.55,.8,.62),sky=.75,se=3.6);s.render.film_transparent=True;s.view_settings.view_transform='Standard';s.render.image_settings.color_mode='RGBA'
M={'f':mat('f','/home/claude/farm/out/farm.png','/home/claude/farm/out/farm_n.png'),'p':mat('p','/home/claude/farm/out/plant.png','/home/claude/farm/out/plant_n.png',alpha=True),'v':mat('v',rough=.55)}
l=bpy.data.lights.new('rim','SUN');l.energy=2.4;l.color=(1,.80,.52);o=bpy.data.objects.new('rim',l);s.collection.objects.link(o);o.rotation_euler=Vector((.75,.45,-.35)).to_track_quat('Z','Y').to_euler()
for j,(m,g) in enumerate(A): mesh(f'm{j}',g,M[m])
# 地面只接影子
g=ground(-.001,(.5,.5,.5),4);o=mesh('gr',g,mat('g'));o.is_shadow_catcher=True
shot((.10,.92,1.95),(.0,.20,0),'/home/claude/farm/out/cut.png',34)
im=Image.open('/home/claude/farm/out/cut.png').convert('RGBA');a=np.asarray(im).copy();al=a[...,3].astype(float)/255;dark=(a[...,:3].max(-1)<9);al=np.where(dark,al*.55,al);a[...,3]=(al*255).astype(np.uint8);im=Image.fromarray(a);b=im.getchannel('A').point(lambda v:255 if v>70 else 0).getbbox();im=im.crop(b);im.thumbnail((1000,800),Image.LANCZOS);im.save('/home/claude/ai-church/site/s/h/farm.webp',quality=86,method=6,alpha_quality=90);V=Image.new('RGB',im.size,(60,56,52));V.paste(im,(0,0),im);V.save('/tmp/cut.jpg',quality=92);print(im.size,os.path.getsize('/home/claude/ai-church/site/s/h/farm.webp')//1024,'KB')
