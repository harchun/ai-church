# 聖城版的網站圖：把從島上拍的畫面調色、縮放，存進 site/s/ 與 site/a/
#   python3 city4.py 拍好的資料夾 [main,key,map,place,city,walk]
#   資料夾裡：b/main_{dawn,noon,dusk,night}.jpg、k/key_*.jpg、m4/map_*.jpg、p/*.jpg、b/city.jpg、w/000…240.jpg、t/000…240.jpg
import sys,os,cv2,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from PIL import Image
import grade as G
T=sys.argv[1].rstrip('/')+'/';WANT=(sys.argv[2] if len(sys.argv)>2 else 'main,key,map,place,city').split(',')
S=os.path.join(HERE,'../../site/s/');A=os.path.join(HERE,'../../site/a/');G.P=S
load=G.load
def save(a,f,q=82):
    im=Image.fromarray(np.clip(a*255+.5,0,255).astype(np.uint8));im.save(f,quality=q,method=6);print(os.path.relpath(f,HERE+'/../../site'),im.size,os.path.getsize(f)//1024,'KB',flush=True)
def lights(a,k=1.,warm=(1.,.68,.34)):
    """夜裡的燈火：窗、門洞、街燈這些暖色的亮點往外暈開一點"""
    H,W=a.shape[:2];w=np.clip((a.max(2)-.52)*2.6,0,1)*np.clip((a[...,0]-a[...,2]-.14)*4,0,1);s=cv2.resize(w,(W//2,H//2),interpolation=cv2.INTER_AREA);g=cv2.GaussianBlur(s,(0,0),1.4)*.7+cv2.GaussianBlur(s,(0,0),5)*.7+cv2.GaussianBlur(s,(0,0),16)*.5
    return a+cv2.resize(g,(W,H))[...,None]*k*np.array(warm,np.float32)
def plain(a,vig=.16):
    """白天的照片幾乎不動，只壓一點點暗角"""
    H,W=a.shape[:2];Y,X=np.mgrid[0:H,0:W].astype(np.float32);d=np.hypot((X/W-.5)/.72,(Y/H-.5)/.86);return a*(1-vig*np.clip(d-.25,0,1)**1.35)[...,None]
if 'main' in WANT:
    P={'dawn':dict(sat=.74,ex=.66,con=1.42,sh=(.62,.50,.50),mid=(1.05,.965,.91),hi=(1.12,.97,.86),vig=.66,vc=(.66,.46),bloom=.55),
    'noon':dict(sat=.80,ex=.70,con=1.34,sh=(.54,.56,.58),mid=(1.0,1.0,.98),hi=(1.04,1.0,.92),vig=.62,vc=(.66,.46),bloom=.32),
    'dusk':dict(sat=.72,ex=.64,con=1.48,sh=(.62,.50,.42),hi=(1.10,.98,.80),vig=.70,vc=(.66,.46),bloom=.50),
    'night':dict(sat=.80,ex=.92,con=1.24,sh=(.44,.50,.64),mid=(.92,.97,1.08),hi=(1.12,.97,.76),vig=.60,vc=(.66,.48),bloom=.60)}
    for k,q in P.items():
        a=load(T+'b/main_'+k+'.jpg');H,W=a.shape[:2]
        if k=='dawn':   # 天邊剛亮：粉金色的光從地平線往上淡掉，只加在天空與遠山
            y=(np.arange(H)/H)[:,None,None].astype(np.float32);b=np.clip((a[...,2:]-a[...,:1])*3+.35,0,1);g=np.where(y<.58,np.exp(-((y-.58)/.30)**2),np.exp(-((y-.58)/.06)**2));a=a*(1-.30*g*b)+np.array([1.,.66,.52],np.float32)*g*(.10+.22*b)
        if k=='night': a=lights(a,.5)
        save(G.grade(a,**q),S+'b/main_'+k+'.webp')
if 'key' in WANT:
    for k in ('noon','dawn','dusk','night'):
        a=load(T+'k/key_'+k+'.jpg')
        if k=='night': a=lights(a,.4)
        save(plain(a,.24),A+'key'+('' if k=='noon' else '_'+k)+'.webp',80)
if 'map' in WANT:
    def fix(a):   # 海的盡頭以外是黑的：用海面在天邊的顏色補滿，越往上越亮一點，再讓天邊那一帶蒙上薄霧
        H,W=a.shape[:2];y0=next(y for y in range(H) if np.median(a[y].max(1))>.045);c=np.median(a[y0+3:y0+26].reshape(-1,3),0)*1.12
        m=(a.max(2)<.045).astype(np.uint8);m[y0+90:]=0;m=cv2.dilate(m,np.ones((5,5),np.uint8));n=cv2.connectedComponents(m)[1];top=set(np.unique(n[0]))-{0};m=np.isin(n,list(top)).astype(np.uint8);w=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.1)[...,None]
        y=np.arange(H,dtype=np.float32)[:,None,None];sky=c*(1+.16*np.clip((y0-y)/max(y0,1),0,1));hz=.62*np.exp(-np.abs(y-y0)/52.);keep=1-w;b=a*(1-hz)+c*hz
        return (b*keep+sky*w).astype(np.float32)
    for k,o,q in (('dawn','morning',dict(sat=.80,ex=.84,con=1.22,hi=(1.03,.99,.92))),('noon','noon',dict(sat=.80,ex=.84,con=1.20,hi=(1.02,1.,.95))),('dusk','dusk',dict(sat=.78,ex=.90,con=1.24,hi=(1.08,.97,.82))),('night','night',dict(sat=.86,ex=1.25,con=1.10,sh=(.62,.62,.70),mid=(.96,.98,1.04),hi=(1.06,.98,.84),bloom=.6))):
        a=fix(load(T+'m4/map_'+k+'.jpg'))
        if k=='night': a=lights(a,.7)
        save(G.grade(a,vig=.34,vc=(.5,.5),grain=0,**{**dict(sh=(.66,.60,.55)),**q}),S+'m4/'+o+'.webp',80)
if 'city' in WANT: save(G.grade(load(T+'b/city.jpg'),sat=.84,ex=.78,con=1.30,sh=(.60,.52,.46),hi=(1.10,.98,.82),vig=.62,vc=(.72,.5),bloom=.5),S+'b/city.webp')
if 'place' in WANT:
    for f in ('gate','ave','mkt','upper','bell','wall','pool','odeon','vine','pray','garden','fire','ave_n'):
        p=T+'p/'+f+'.jpg'
        if os.path.exists(p): save(plain(load(p)),S+'p/'+f+'.webp')
if 'walk' in WANT:
    # 沿路走進教堂的畫面：四格橫排成一張
    for d,o,w,h,st in (('w','w2',1600,900,1),('t','m2',540,960,2)):
        I=list(range(0,241,st));O=S+o;[os.remove(O+'/'+x) for x in os.listdir(O)]
        for n in range(0,len(I),4):
            L=[Image.open(T+d+'/%03d.jpg'%i).convert('RGB') for i in I[n:n+4]];m=Image.new('RGB',(w*4,h),(0,0,0))
            for k,x in enumerate(L):
                m.paste(x,(k*w,0))
            for k in range(len(L),4): m.paste(m.crop(((len(L)-1)*w,0,len(L)*w,h)),(k*w,0))
            m.save(O+'/%03d.webp'%(n//4),quality=72,method=4)
        print(o,len(os.listdir(O)),'張',sum(os.path.getsize(O+'/'+x) for x in os.listdir(O))//1048576,'MB',flush=True)
if 'still' in WANT:
    # 不要動畫的訪客看的定格、消息用的圖、捲動一開始的那一格
    O=S+'st/';[os.remove(O+x) for x in os.listdir(O)]
    for n in (0,16,61,79,100,121,132,153,177,199,233): Image.open(T+'w/%03d.jpg'%n).save(O+'%03d.webp'%n,quality=80,method=6)
    Image.open(T+'t/000.jpg').save(S+'m/000.webp',quality=80,method=6);print('st',sorted(os.listdir(O)))
if 'film' in WANT:
    # 影片「從空中走進大教堂」：241 格，每秒 30 格，配大教堂的音樂
    import subprocess as sp
    VF="scale=1280:720:flags=lanczos,setsar=1,eq=saturation=.92:contrast=1.05:brightness=-0.01,colorbalance=rm=0.012:bm=-0.012,vignette=PI/5.6,fade=t=in:d=0.35,fade=t=out:st=7.4:d=0.6,format=yuv420p"
    o=S+'f/walk.mp4';sp.run(['ffmpeg','-y','-v','error','-framerate','30','-i',T+'w/%03d.jpg','-ss','6','-t','8.03','-i',A+'m_church.mp3','-filter_complex','[0:v]'+VF+'[v];[1:a]afade=t=in:d=0.5,afade=t=out:st=6.9:d=1.1[a]','-map','[v]','-map','[a]','-c:v','libx264','-preset','slow','-b:v','4200k','-maxrate','6000k','-bufsize','8400k','-movflags','+faststart','-r','30','-c:a','aac','-b:a','96k','-t','8.03',o],check=True)
    sp.run(['ffmpeg','-y','-v','error','-ss','0.6','-i',o,'-frames:v','1','-vf','scale=960:-2','/tmp/walk.png'],check=True);Image.open('/tmp/walk.png').save(S+'f/walk.webp',quality=82,method=6);print('walk.mp4',os.path.getsize(o)//1024,'KB')
