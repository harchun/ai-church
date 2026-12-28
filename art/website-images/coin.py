import sys;sys.path[:0]=['/home/claude/cg','/home/claude/statue']
from hm import *
N=1400;R=N/2-8;c0=N/2
Y,X=np.mgrid[0:N,0:N].astype(np.float32);x=(X-c0+.5)/R;y=(Y-c0+.5)/R;r=np.hypot(x,y);a=np.arctan2(y,x)
ss=lambda e0,e1,v:(lambda t:t*t*(3-2*t))(np.clip((v-e0)/(e1-e0),0,1))
band=lambda r0,r1:np.sqrt(np.clip(1-((r-(r0+r1)/2)/((r1-r0)/2))**2,0,1))
H=np.zeros((N,N),np.float32)
# 外緣：兩股絞繩
tw=.5+.5*np.cos(a*66+(r-.925)*70);H+=band(.872,.985)*(.060+.040*tw**.8)
H+=band(.845,.866)*.05
# 橄欖枝圈
s,c=canvas(N,N);s2,cv=canvas(N,N);c.set_source_rgba(0,0,0,1);cv.set_source_rgba(0,0,0,1);LV=[]
Lm=np.zeros((N,N),np.float32)
def one(px,py,an,L,w):
    s,c=canvas(N,N);c.set_source_rgba(0,0,0,1);leaf(c,px,py,an,L,w);x0,x1=int(max(0,px-L-4)),int(min(N,px+L+4));y0,y1=int(max(0,py-L-4)),int(min(N,py+L+4));m=arr(s)[y0:y1,x0:x1];h=bevel(m,w*.46);yy,xx=np.mgrid[y0:y1,x0:x1];v=-(xx-px)*math.sin(an)+(yy-py)*math.cos(an);h=h*(.80+.20*np.clip(np.abs(v)/(w*.16),0,1));Lm[y0:y1,x0:x1]=np.where(h>.02,np.maximum(Lm[y0:y1,x0:x1]*.0+h,0),Lm[y0:y1,x0:x1])
rm=.768
for sd in (1,-1):
    for i in range(15):
        t=math.pi/2+sd*(.14+i*.188);px=c0+math.cos(t)*rm*R;py=c0+math.sin(t)*rm*R;tg=t+sd*math.pi/2
        for q in (1,-1): one(px+math.cos(t)*q*6,py+math.sin(t)*q*6,tg-sd*q*.40,.150*R,.056*R)
        one(px,py,tg,.150*R,.050*R)
        if i%2: 
            for q in (1,-1): cv2.circle(Lm,(int(px+math.cos(t)*q*.052*R),int(py+math.sin(t)*q*.052*R)),int(.0165*R),.0,-1)
            for q in (1,-1):
                bx,by=px+math.cos(t)*q*.052*R,py+math.sin(t)*q*.052*R;d=np.hypot(X-bx,Y-by)/(.0165*R);Lm=np.maximum(Lm,np.sqrt(np.clip(1-d*d,0,1))*1.1)
# 上方的十字、下方的結
s,c=canvas(N,N);c.set_source_rgba(0,0,0,1);cy=c0-rm*R
for (x0,y0,x1,y1) in ((-.013,-.064,.013,.064),(-.040,-.034,.040,-.008)): c.rectangle(c0+x0*R,cy+y0*R,(x1-x0)*R,(y1-y0)*R);c.fill()
Lm=np.maximum(Lm,bevel(arr(s),9)*1.15)
for dx,dy,rr in ((0,0,.026),(-.050,.004,.019),(.050,.004,.019)):
    d=np.hypot(X-(c0+dx*R),Y-(c0+rm*R+dy*R))/(rr*R);Lm=np.maximum(Lm,np.sqrt(np.clip(1-d*d,0,1))*1.2)
Lm*=(r>.700)&(r<.838)
H+=blur(Lm,.7)*.062
H+=band(.668,.692)*.045
orn=np.clip(H/.03,0,1)
# 中間：教堂正面與光
f=r<.668;s,c=canvas(N,N);c.set_source_rgba(0,0,0,1);u=R
def rect(x0,y0,x1,y1): c.rectangle(c0+x0*u,c0+y0*u,(x1-x0)*u,(y1-y0)*u);c.fill()
c.arc(c0,c0-.20*u,.235*u,math.pi,2*math.pi);c.fill();rect(-.255,-.205,.255,-.165);rect(-.215,-.165,.215,-.06);rect(-.040,-.51,.040,-.42);rect(-.011,-.625,.011,-.50);rect(-.045,-.592,.045,-.570)
c.move_to(c0-.36*u,c0+.0*u);c.line_to(c0,c0-.115*u);c.line_to(c0+.36*u,c0+.0*u);c.close_path();c.fill();rect(-.50,.0,.50,.045)
for i in range(8): q=-.455+i*.13;rect(q-.021,.045,q+.021,.40)
rect(-.54,.40,.54,.44);rect(-.58,.45,.58,.50)
m=arr(s);ch=bevel(m,10)*.5
rays=np.clip(np.cos(np.arctan2(y+.20,x)*24)*2,0,1)*ss(.24,.32,np.hypot(x,y+.20))*(y<.0)*.16
H=np.where(f,H+blur(ch,1.4)*.030+blur(rays,2)*.030,H)
# 字
T=text(N,N,[('走',c0-.292*R,c0-.282*R,.590*R,1.0),('進',c0+.292*R,c0-.282*R,.590*R,1.0),('教',c0-.292*R,c0+.312*R,.590*R,1.0),('堂',c0+.292*R,c0+.312*R,.590*R,1.0)])
T=cv2.dilate(T,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)));T=blur(T,1.2);Tb=bevel(T,14,'smooth');Tw=cv2.dilate((T>.5).astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19)));base=blur(Tw,2.2)
H=H*(1-base)+base*.012+blur(Tb,.8)*.105
body=ss(1.0,.985,r)
np.savez('/home/claude/cg/coin.npz',H=H.astype(np.float32),T=(T>.35).astype(np.float32),O=orn.astype(np.float32),B=body.astype(np.float32),r=r)
cv2.imwrite('/tmp/lk/coinh.png',np.clip(H/.13*255,0,255).astype(np.uint8))
print(H.min(),H.max())
