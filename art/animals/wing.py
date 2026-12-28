# 白鴿的翅膀（張開，從上面看）：u 沿翼展 0..0.31 公尺，v 沿翼弦 z -0.11..0.06
import cairocffi as C,numpy as np,cv2,math,os
from PIL import Image
S=3;W,H=512*S,256*S;X=lambda x:x/.31*W;Y=lambda z:(1-(z+.11)/.17)*H;kx=W/.31;ky=H/.17
sf=C.ImageSurface(C.FORMAT_ARGB32,W,H);c=C.Context(sf);R=np.random.RandomState(4)
def feather(b,t,w,g0=.985,g1=.90,rd=.55,bend=0.,sh=.34):
    """b 根、t 尖（公尺）、w 半寬；rd 尖端圓的程度"""
    b=np.array(b,float);t=np.array(t,float);d=t-b;L=np.hypot(*d);d/=L;n=np.array([-d[1],d[0]])
    P=lambda s,o:b+d*L*s+n*(o+bend*L*math.sin(math.pi*s))
    pts=[(0,.42),(.18,.80),(.45,1.),(.74,.98),(.90,.72),(.975,.34),(1.,0.)] if rd>.5 else [(0,.42),(.18,.82),(.45,1.),(.70,.90),(.88,.56),(.97,.22),(1.,0.)]
    A=[P(s,o*w) for s,o in pts];B=[P(s,-o*w) for s,o in pts[::-1]]
    def path():
        Q=A+B[1:];Q=[(X(p[0]),Y(p[1])) for p in Q];c.new_path();c.move_to(*Q[0]);n_=len(Q)
        for i in range(n_-1):
            p0,p1,p2,p3=Q[max(i-1,0)],Q[i],Q[i+1],Q[min(i+2,n_-1)];c.curve_to(p1[0]+(p2[0]-p0[0])/6,p1[1]+(p2[1]-p0[1])/6,p2[0]-(p3[0]-p1[0])/6,p2[1]-(p3[1]-p1[1])/6,*p2)
        c.close_path()
    # 影子落在下面那根羽毛上
    c.save();c.translate(1.2*S,1.6*S);path();c.set_source_rgba(.42,.42,.46,sh);c.set_operator(C.OPERATOR_ATOP);c.fill();c.restore()
    e0,e1=P(.5,w),P(.5,-w);G=C.LinearGradient(X(e0[0]),Y(e0[1]),X(e1[0]),Y(e1[1]));G.add_color_stop_rgba(0,g1,g1*.995,g1*.99,1);G.add_color_stop_rgba(.42,g0,g0*.995,g0*.985,1);G.add_color_stop_rgba(.55,g0*.97,g0*.965,g0*.955,1);G.add_color_stop_rgba(1,g0,g0*.995,g0*.985,1);path();c.set_source(G);c.fill_preserve();c.set_source_rgba(.62,.61,.62,.55);c.set_line_width(.55*S);c.stroke()
    # 羽軸與羽枝
    c.new_path();p=P(0,0);c.move_to(X(p[0]),Y(p[1]));
    for s in np.linspace(.1,.97,12):p=P(s,0);c.line_to(X(p[0]),Y(p[1]))
    c.set_source_rgba(.78,.75,.70,.9);c.set_line_width(.8*S);c.stroke();c.set_line_width(.30*S);c.set_source_rgba(.70,.70,.72,.22)
    for s in np.arange(.06,.94,.0125*.06/L*1.6):
        o=np.interp(s,[q[0] for q in pts],[q[1] for q in pts])*w*.93
        for g in(-1,1):p=P(s,0);q=P(min(s+.055,1),o*g);c.move_to(X(p[0]),Y(p[1]));c.line_to(X(q[0]),Y(q[1]))
    c.stroke()
lerp=lambda a,b,t:a+(b-a)*t
# 初級飛羽（外側先畫）
for i in range(10):
    t=1-i/9;b=(lerp(.112,.150,t),lerp(.026,.020,t));a=lerp(0,1,t**.92);tip=(lerp(.142,.300,a),lerp(-.094,-.034,a**1.35));feather(b,tip,lerp(.0108,.0088,t),rd=.4,bend=-.035*t)
for i in range(12):
    t=1-i/11;b=(lerp(.006,.116,t),lerp(.016,.028,t));tip=(b[0]+lerp(-.004,.020,t),lerp(-.078,-.094,t));feather(b,tip,.0092,rd=.6)
# 覆羽
for i in range(9):
    t=1-i/8;b=(lerp(.120,.172,t),lerp(.030,.022,t));feather(b,(b[0]+lerp(.012,.058,t),lerp(-.030,-.004,t)),.0070,rd=.6)
for row,(z0,L,w,n) in enumerate(((.026,.058,.0086,13),(.034,.040,.0078,15),(.041,.030,.0070,17),(.047,.022,.0060,20))):
    for i in range(n):
        t=1-i/(n-1);x=lerp(.002,.135-.004*row,t)+R.uniform(-.0012,.0012);zz=z0+.010*math.sin(math.pi*min(t*1.05,1)*.5)-.004*(t>.9);feather((x,zz),(x+lerp(-.003,.012,t),zz-L+R.uniform(-.002,.002)),w,g0=.99,g1=.93,rd=.7,sh=.26)
# 前緣
c.new_path();c.move_to(X(0),Y(.040));c.curve_to(X(.05),Y(.055),X(.09),Y(.060),X(.120),Y(.052));c.curve_to(X(.150),Y(.044),X(.175),Y(.032),X(.190),Y(.022));c.line_to(X(.180),Y(.016));c.curve_to(X(.15),Y(.032),X(.12),Y(.040),X(.09),Y(.044));c.curve_to(X(.05),Y(.044),X(.02),Y(.034),X(0),Y(.026));c.close_path();c.set_source_rgba(.975,.97,.96,1);c.fill()
sf.flush();a=np.frombuffer(sf.get_data(),np.uint8).reshape(H,W,4).astype(np.float32);al=a[...,3:]/255;rgb=np.where(al>.01,a[...,2::-1]/np.maximum(al,.01),240);o=np.dstack([rgb*al,al*255]);o=cv2.resize(o,(512,256),interpolation=cv2.INTER_AREA);al=o[...,3:]/255;rgb=np.where(al>.02,o[...,:3]/np.maximum(al,.02),238);im=np.dstack([np.clip(rgb,0,255),o[...,3]]).astype(np.uint8)
Image.fromarray(im).save('/home/claude/church/a/z_wing.webp',quality=88,alpha_quality=92,method=6);print(os.path.getsize('/home/claude/church/a/z_wing.webp'));p=im[...,:3]*(im[...,3:]/255.)+np.array([92,128,168])*(1-im[...,3:]/255.);cv2.imwrite('cg.jpg',cv2.resize(p[...,::-1].astype(np.uint8),(1024,560),interpolation=cv2.INTER_CUBIC))
