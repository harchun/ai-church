import numpy as np,sys,cv2
W,H=int(sys.argv[1]),int(sys.argv[2]);D=np.fromfile('sky.f32',np.float32).reshape(5,H,W)
v=1-(np.arange(H)+.5)/H;el=np.deg2rad(-1.5+91.5*v**1.7)
print([ (round(float(D[k].max()),2),round(float(np.percentile(D[k],99)),2),round(float(D[k].mean()),2)) for k in range(5)])
def view(az,el0,fov,w,h,k,sun,amb,zen,hor,sd):
    f=w/2/np.tan(np.deg2rad(fov)/2);x,y=np.meshgrid(np.arange(w)-w/2+.5,h/2-np.arange(h)-.5);d=np.stack([x/f,y/f,np.ones_like(x)],-1);d/=np.linalg.norm(d,axis=-1,keepdims=True)
    ce,se=np.cos(el0),np.sin(el0);d=np.stack([d[...,0],d[...,1]*ce+d[...,2]*se,-d[...,1]*se+d[...,2]*ce],-1);ca,sa=np.cos(az),np.sin(az);d=np.stack([d[...,0]*ca+d[...,2]*sa,d[...,1],-d[...,0]*sa+d[...,2]*ca],-1)
    a=np.arctan2(d[...,0],d[...,2]);e=np.rad2deg(np.arcsin(np.clip(d[...,1],-1,1)));u=(a/2/np.pi+.5)*W-.5;vv=(1-np.clip((e+1.5)/91.5,0,1)**(1/1.7))*H-.5
    S=[cv2.remap(D[i],u.astype(np.float32),vv.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[...,None] for i in (k,3,4)]
    hh=np.clip(d[...,1:2],0,1);g=np.clip((d*np.array(sd)).sum(-1,keepdims=True),0,1)
    sky=np.array(hor)*(1-hh**.42)+np.array(zen)*hh**.42;sky=sky+np.array(sun)*(g**6*.10*(1-hh)**2+g**60*.25+(g>.99995)*30)
    c=sky*S[2]+np.array(sun)*S[0]+np.array(amb)*S[1]
    c=np.where(d[...,1:2]<-.0,np.array(hor)*.4,c)
    c=c*.9;c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);return (np.clip(c,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1]
sd=[[-.788,.438,.433],[-.681,.63,.3745],[-.82,.156,.55]]
R=[]
P=[(0,(1.05,.86,.62),(.42,.50,.66),(.10,.24,.55),(.62,.66,.70)),(1,(1.0,.93,.82),(.40,.52,.72),(.07,.20,.52),(.50,.64,.80)),(2,(1.25,.62,.30),(.34,.32,.46),(.13,.17,.38),(.85,.52,.36))]
azs=[float(a) for a in (sys.argv[3].split(',') if len(sys.argv)>3 else ['3.14','-1.1'])]
for (k,s,a,z,h) in P: R.append(np.concatenate([view(q,.28,78,760,400,k,s,a,z,h,sd[k]) for q in azs],1))
cv2.imwrite('prev.jpg',np.concatenate(R,0),[cv2.IMWRITE_JPEG_QUALITY,88])
