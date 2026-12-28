from props import *
from PIL import Image
LT=ct.CDLL('./tess.so');PPM=110.;XW,YH=13.2,13.8;Y0=3.5  # 圖的 y=0 在世界 14.9；往下再 3.5
W,H=int(XW*PPM),int(YH*PPM);X,Y=np.meshgrid((np.arange(W)+.5)/PPM-XW/2,(H-np.arange(H)-.5)/PPM-Y0)
C=np.zeros((H,W,3),np.float32);EG=np.zeros((H,W),np.uint8) # EG：輪廓
hx=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)],np.float32)
def fill(m,c,edge=True):
    m=m.astype(bool);C[m]=hx(c) if isinstance(c,str) else (c[m] if getattr(c,'ndim',0)==3 else c)
    if edge:e=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8));EG[e>0]=1
def poly(P):
    P=np.array(P,float);q=np.stack([(P[:,0]+XW/2)*PPM,H-(P[:,1]+Y0)*PPM],1);M=np.zeros((H,W),np.uint8);cv2.fillPoly(M,[np.round(q).astype(np.int32)],1);return M>0
def obj(m,at,sc,yaw=0,pitch=.05,tones=None,line='#5a3420',light=(-.4,.65,.65),lw=1):
    V=np.asarray(m[0],float)@ry(yaw).T@rx(pitch).T*sc+np.array([at[0],at[1],0]);T=np.stack([(V[:,0]+XW/2)*PPM,H-(V[:,1]+Y0)*PPM,V[:,2]*PPM],1)[np.asarray(m[1])];z=zbuf(T,W,H);M=z>-1e6;zz=np.where(M,z,0);w=M.astype(np.float32);b=lambda a:cv2.GaussianBlur(a,(0,0),1.3);zs=b(zz*w)/np.maximum(b(w),1e-3);gx=cv2.Sobel(zs,cv2.CV_32F,1,0,ksize=3)/8;gy=cv2.Sobel(zs,cv2.CV_32F,0,1,ksize=3)/8;n=np.dstack([-gx,gy,np.ones_like(zs)]);n/=np.linalg.norm(n,axis=2,keepdims=True);L=np.array(light)/np.linalg.norm(light);d=np.clip(n@L,0,1);t=[hx(x) for x in tones];k=np.clip((d*len(t)*1.05).astype(int),0,len(t)-1);c=np.array(t)[k];fill(M,c);e=cv2.morphologyEx(M.astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))>0
    if line:e2=cv2.dilate(e.astype(np.uint8),np.ones((2+lw,2+lw),np.uint8))>0;C[e2]=hx(line)
    return M
def main():
    q=rs_(5)
    # 金底
    r=np.hypot(X,Y-4.6);g=np.clip(1.06-.045*r,.70,1.1);n=nfield(H,W,170,3,4);C[:]=hx('#dba63f')*(g*(1+.07*n))[...,None]
    # 上方的雲：紅、藍、白一縷一縷
    for s in(-1,1):
        for i in range(26):
            t=q.uniform(0,1);x=s*(1.9+3.6*t);y=7.7-1.9*t**1.4+q.uniform(-.75,.75);w=q.uniform(.45,1.0)*(1-.3*t);h=q.uniform(.045,.085);a=s*(-.18-.25*t)+q.uniform(-.08,.08);u=(X-x)*np.cos(a)+(Y-y)*np.sin(a);v=-(X-x)*np.sin(a)+(Y-y)*np.cos(a)+.05*np.sin(u*9+i);m=(u/w)**2+(v/h)**2<1;fill(m,['#b8452e','#d9785a','#2f5f9e','#7fa9cf','#efe6d2'][i%5],False)
            m=((u-.1*w)/(w*.72))**2+((v+h*.9)/(h*.6))**2<1;fill(m,['#e39a7c','#efd9c0','#6f9ccb','#dfe9ee','#c9d6dd'][i%5],False)
    # 藍色圓盤、星、十字架
    cx,cy=0,7.75;d=np.hypot(X-cx,Y-cy);a=np.arctan2(Y-cy,X-cx)
    fill(d<1.90,'#7a1f1c');fill(d<1.84,'#e2b24c');fill(d<1.66,'#8a2a22');k=np.floor((a/(2*np.pi)+.5)*28);u=((a/(2*np.pi)+.5)*28%1-.5)*2*np.pi*1.57/28;m=(np.hypot(u/.105,(d-1.75)/.055)<1);fill(m&(k%2==0),'#2c6e58');fill(m&(k%2==1),'#24508f')
    for i in range(56):b=i/56*2*np.pi;fill(np.hypot(X-cx-np.cos(b)*1.60,Y-cy-np.sin(b)*1.60)<.028,'#f3ead6',False)
    R=np.clip(d/1.55,0,1);B=np.array([hx('#4f86c4')*(1-t)+hx('#142a5e')*t for t in np.linspace(0,1,7)]);fill(d<1.54,B[np.clip((R*7).astype(int),0,6)])
    for j,(rr,m_) in enumerate(((.62,10),(.90,14),(1.16,18),(1.40,22))):
        for i in range(m_):
            b=(i+.5*(j%2))/m_*2*np.pi;x,y=cx+np.cos(b)*rr,cy+np.sin(b)*rr;dx,dy=X-x,Y-y;e=np.hypot(dx,dy);th=np.arctan2(dy,dx);fill(e<.075*(.42+.58*np.abs(np.cos(th*4))**2.2),'#f2cf74',False)
    for (w,h,ox,oy) in((.12,1.02,0,-.10),(.72,.12,0,.18)):pass
    cr=((np.abs(X-cx)<.085+.05*np.abs(Y-cy-.14)**1.2)&(Y-cy<.86)&(Y-cy>-1.10))|((np.abs(Y-cy-.14)<.085+.05*np.abs(X-cx)**1.2)&(np.abs(X-cx)<.64));fill(cr,'#f0c65a');fill(cv2.erode(cr.astype(np.uint8),np.ones((9,9),np.uint8))>0,'#f7e2a0',False)
    for x,y,c in((0,.14,'#b02a24'),(0,.58,'#1f5f8f'),(0,-.30,'#2c6e58'),(0,-.72,'#1f5f8f'),(-.40,.14,'#2c6e58'),(.40,.14,'#2c6e58')):fill(np.hypot(X-cx-x,Y-cy-y)<.062,c)
    # 草地
    e=lambda x:1.55+.16*np.sin(x*1.1+.5)+.08*np.sin(x*2.7);M=Y<e(X);dp=e(X)-Y;P=np.array([hx(c) for c in('#a9bf4e','#7fa23c','#5c8a36','#3f6f33','#2f5a30')]);fill(M,P[np.clip((dp*1.25+.55*nfield(H,W,60,9,3)).astype(int),0,4)])
    # 山丘與四道河
    hill=poly(spl([(-1.75,1.35,0),(-1.35,2.10,0),(-.95,2.55,0),(-.55,2.78,0),(0,2.86,0),(.55,2.78,0),(.95,2.55,0),(1.35,2.10,0),(1.75,1.35,0),(.9,1.15,0),(-.9,1.15,0)],90)[:,:2]);HP=np.array([hx(c) for c in('#d8c27a','#b99a55','#8f7440','#6f8a3e')]);rn=nfield(H,W,46,12,4);fill(hill,HP[np.clip(((2.9-Y)*1.5+rn*1.3).astype(int),0,3)])
    for s0 in(-1.5,-.5,.5,1.5):
        yy=np.linspace(2.45,-3.5,90);t=(2.45-yy)/5.95;xx=s0*(.20+3.4*t**.85)+.10*np.sin(yy*3+s0);ww=.055+.26*t;c=np.interp(Y,yy[::-1],xx[::-1]);w=np.interp(Y,yy[::-1],ww[::-1]);u=(X-c)/w;m=(np.abs(u)<1)&(Y<2.5);BL=np.array([hx(c) for c in('#e8f1f2','#8fc1dd','#3f7fb8','#1f4f8f')]);k=np.clip((np.abs(np.sin(u*3.2+np.sin(Y*7+s0)*.9))*3.9).astype(int),0,3);fill(m,BL[k])
    # 花
    for i in range(150):
        x,y=q.uniform(-6.4,6.4),q.uniform(-3.4,1.35)
        if y<e(x)-.12 and abs(x)>.2:
            c=['#d2452f','#f4efe0','#e8b93c','#7a4fa0'][i%4]
            for k in range(5):b=k*1.257+i;fill(np.hypot(X-x-np.cos(b)*.050,Y-y-np.sin(b)*.050)<.036,c,False)
            fill(np.hypot(X-x,Y-y)<.024,'#f0c65a' if i%4!=2 else '#8a4a20',False)
    # 棕櫚
    for s in(-1,1):
        bx,cx0,cy0=s*4.62,s*4.50,4.62;yy=np.linspace(1.15,cy0,60);cc=np.interp(Y,yy,bx+(cx0-bx)*((yy-1.15)/3.47)**1.4+.05*np.sin(yy*1.6));wt=.155-.012*(Y-1.15);u=(X-cc)/wt;m=(np.abs(u)<1)&(Y>1.15)&(Y<cy0+.05);T4=np.array([hx(c) for c in('#5a3a1e','#8a5f32','#bd9150','#e0c084')]);v=(Y*5.2+np.abs(u)*.55)%1;fill(m,T4[np.clip((2.4-u*s*1.0-1.7*(v<.22)).astype(int),0,3)])
        F=[(-28,1.35,2),(208,1.35,2),(-2,1.50,1),(182,1.50,1),(22,1.55,0),(158,1.55,0),(46,1.50,1),(134,1.50,1),(68,1.40,2),(112,1.40,2),(90,1.36,0)];GR=[('#2f5a2c','#5f9a3c'),('#234826','#7fb24a'),('#3a6b34','#a2c456')]
        for ag,l,g in F:
            a=np.radians(ag);dx,dy=np.cos(a),np.sin(a);t=np.linspace(0,1,30);sag=.62*(abs(dx)+.12);cxs=cx0+dx*l*t;cys=cy0+dy*l*t+.18*np.sin(np.pi*t)-sag*t**2.1;tx=np.gradient(cxs);ty=np.gradient(cys);n_=np.hypot(tx,ty);tx/=n_;ty/=n_
            for i in range(3,30):
                for sd in(-1,1):
                    L=.40*np.sin(np.pi*(.10+.86*t[i]))**.75;ex=tx[i]*.62-ty[i]*sd*.78;ey=ty[i]*.62+tx[i]*sd*.78-.22;k=np.hypot(ex,ey);ex/=k;ey/=k;px,py=-ey,ex;wd=.040;p=np.array([cxs[i],cys[i]]);fill(poly([p+np.array([px,py])*wd*.5,p+np.array([ex,ey])*L*.55+np.array([px,py])*wd,p+np.array([ex,ey])*L,p+np.array([ex,ey])*L*.55-np.array([px,py])*wd,p-np.array([px,py])*wd*.5]),GR[g][(i+(sd>0))%2],False)
            for i in range(29):fill(poly([(cxs[i]-ty[i]*.022,cys[i]+tx[i]*.022),(cxs[i+1]-ty[i]*.018,cys[i+1]+tx[i]*.018),(cxs[i+1]+ty[i]*.018,cys[i+1]-tx[i]*.018),(cxs[i]+ty[i]*.022,cys[i]-tx[i]*.022)]),'#d9cf86',False)
        for k in(-1,1):
            for i in range(30):b=q.uniform(0,6.28);h=q.uniform(0,1);fill(np.hypot(X-cx0-k*.24-np.cos(b)*.13*(1-h*.6),Y-cy0+.12+h*.50)<.044,'#c23a22' if i%3 else '#e8843a',False)
    W4=['#6f7f94','#a9b2ba','#d8d3c4','#f3eddc','#fbf7ec']
    for s in(-1,1):
        for i,(x,y,sc) in enumerate(((2.35,.98,1.42),(3.75,.62,1.46),(5.35,.34,1.46))):m=animal('sheep',{'neck1':(-.05,0,0),'head':(.05,s*.35,0)} if i%2 else {'neck1':(-.15,0,0)},curl=1);obj(m[:2],(s*x,y),sc,-s*1.32,.04,W4,'#4a3a34')
    # 羔羊與光環
    d=np.hypot(X-.62,Y-4.52);fill(d<.62,'#8a2a22');fill(d<.585,'#f3e3ac');fill(d<.50,'#e9c25a');fill((d<.50)&((np.abs(X-.62)<.075)|(np.abs(Y-4.52)<.075)),'#b8452e',False);fill(d<.10,'#f3e3ac',False)
    m=animal('sheep',{'neck1':(-.22,0,0),'neck2':(-.10,0,0),'head':(.12,-.35,0)},curl=1);obj(m[:2],(-.06,2.74),2.05,1.30,.03,W4,'#4a3a34')
    # 拱形的寶石邊
    da=np.where(Y>3.7,np.hypot(X,Y-3.7),np.abs(X));bd=6.6-da;fill(bd<.50,'#f0c65a',True);fill((bd<.44)&(bd>.06),'#1d3f7d',True);s_=np.where(Y>3.7,np.arctan2(Y-3.7,X)*6.35,np.where(X>0,Y-3.7,6.35*np.pi-(Y-3.7)));u=(s_/.52)%1-.5;k=np.floor(s_/.52);o=np.hypot(u*.52/.17,(bd-.25)/.105);fill((o<1.25)&(bd<.44),'#f0c65a');fill((o<1)&(k%2==0)&(bd<.44),'#a82a22');fill((o<1)&(k%2!=0)&(bd<.44),'#2c7a58');fill((np.hypot(u*.52/.17+.3,(bd-.25)/.105-.35)<.28)&(bd<.44),'#f6e6c8',False)
    for q_ in(-.5,.5):fill((np.hypot((u-q_)*.52,(np.abs(bd-.25)-.11))<.034)&(bd<.44),'#f4efe2',False)
    np.save('mo_c.npy',C);np.save('mo_e.npy',EG);Image.fromarray((np.clip(C,0,1)*255).astype(np.uint8)).save('mo_c.png')
def tessel():
    C=np.load('mo_c.npy');EG=np.load('mo_e.npy');s=6.4;dist=cv2.distanceTransform((EG==0).astype(np.uint8),cv2.DIST_L2,5);ds=cv2.GaussianBlur(dist,(0,0),2.2);gx=cv2.Sobel(ds,cv2.CV_32F,1,0,ksize=3);gy=cv2.Sobel(ds,cv2.CV_32F,0,1,ksize=3);c2=gx*gx-gy*gy;s2=2*gx*gy;w=np.exp(-dist/26);c2=cv2.GaussianBlur(c2*w,(0,0),3);s2=cv2.GaussianBlur(s2*w,(0,0),3);c2=c2+.010;th=(np.arctan2(s2,c2)/2).astype(np.float32);n=int(W*H/(s*s));q=rs_(2);nx,ny=int(W/s),int(H/s);gxx,gyy=np.meshgrid((np.arange(nx)+.5)*s,(np.arange(ny)+.5)*s);cx=(gxx+(np.arange(ny)%2)[:,None]*s*.5+q.uniform(-1,1,gxx.shape)).ravel().astype(np.float32);cy=(gyy+q.uniform(-1,1,gyy.shape)).ravel().astype(np.float32);n=len(cx);lab=np.empty((H,W),np.int32);gap=np.empty((H,W),np.float32);f=lambda a:a.ctypes.data_as(fp)
    LT.tess(W,H,f(th),n,f(cx),f(cy),ct.c_float(s),14,lab.ctypes.data_as(ip),f(gap));l=lab.ravel();ok=l>=0;cnt=np.maximum(np.bincount(l[ok],minlength=n),1);ix=np.clip(cx.astype(int),0,W-1);iy=np.clip(cy.astype(int),0,H-1);mean=np.stack([np.bincount(l[ok],C[...,i].ravel()[ok],n)/cnt for i in range(3)],1);cen=C[iy,ix];col=mean*.45+cen*.55;gold=(col[:,0]-col[:,2]>.30)&(col[:,1]/np.maximum(col[:,0],.01)>.60)&(col[:,1]<col[:,0]);j=q.normal(0,1,n);col=col*(1+np.where(gold,.13,.055)*j)[:,None]*(1+q.normal(0,.018,(n,3)));dk=gold&(q.uniform(size=n)<.05);col[dk]*=.68
    o=col[np.maximum(l,0)].reshape(H,W,3);gr=np.clip(1-gap/1.15,0,1)[...,None]*.62;o=o*(1-gr)+np.array([.36,.30,.22])*gr;o=np.clip(o,0,1);Image.fromarray((o*255).astype(np.uint8)).save('/home/claude/church/a/apse.webp',quality=80,method=6);cv2.imwrite('m.jpg',(o[...,::-1]*255).astype(np.uint8),[1,88]);print(W,H,n,os.path.getsize('/home/claude/church/a/apse.webp'))
if __name__=='__main__':main();tessel()
