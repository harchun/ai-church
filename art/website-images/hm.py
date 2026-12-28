import numpy as np,cv2,math
from PIL import Image,ImageDraw,ImageFont
import cairocffi as C
FD='/home/claude/dl/fonts/node_modules/@expo-google-fonts/'
SERIF=FD+'noto-serif-tc/900Black/NotoSerifTC_900Black.ttf';SANS=FD+'noto-sans-tc/900Black/NotoSansTC_900Black.ttf'
def canvas(W,H):
    s=C.ImageSurface(C.FORMAT_A8,W,H);c=C.Context(s);return s,c
def arr(s):
    W,H,st=s.get_width(),s.get_height(),s.get_stride();s.flush();return np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H,st)[:,:W].astype(np.float32)/255
def dist(m): return cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5)
def bevel(m,w,p='round'):
    d=np.clip(dist(m)/w,0,1);return np.sqrt(np.clip(1-(1-d)**2,0,1)) if p=='round' else (d if p=='flat' else d*d*(3-2*d))
def blur(a,s): return cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
def text(W,H,items,font=SERIF):
    """items: (字, 中心x, 中心y, 字高px, 橫向比例)"""
    m=np.zeros((H,W),np.float32)
    for t,cx,cy,px,sx in items:
        f=ImageFont.truetype(font,int(px));b=f.getbbox(t);w,h=b[2]-b[0],b[3]-b[1];i=Image.new('L',(w+8,h+8));ImageDraw.Draw(i).text((4-b[0],4-b[1]),t,fill=255,font=f);W2=int(w*sx)+8;i=np.asarray(i.resize((W2,h+8),Image.LANCZOS),np.float32)/255;x=int(cx-W2/2);y=int(cy-(h+8)/2);m[y:y+h+8,x:x+W2]=np.maximum(m[y:y+h+8,x:x+W2],i)
    return m
def leaf(c,x,y,a,L,w):
    """一片葉子：填滿的尖橢圓"""
    c.save();c.translate(x,y);c.rotate(a);c.move_to(0,0);c.curve_to(L*.22,-w*.62,L*.68,-w*.55,L,0);c.curve_to(L*.68,w*.55,L*.22,w*.62,0,0);c.close_path();c.fill();c.restore()
