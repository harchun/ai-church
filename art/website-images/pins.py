import numpy as np,json,math
cam=np.array([120,470,620.]);tgt=np.array([8,0,-70.]);f=52;asp=16/9
w=tgt-cam;w/=np.linalg.norm(w);r=np.cross(w,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,w);t=math.tan(math.radians(f/2))
P=dict(chapel=(0,150,-225),pray=(-9,2,3),verse=(100,16,-32),fire=(22,1,4),garden=(38,2,-14),eden=(-80,8,-60),ark=(280.9,12,170.3),law=(235,180,-345),sea=(-63.7,0,240),tent=(-230,6,-200),babel=(-215,66,-370),hang=(-250,18,40))
# 擠在一起的旗子往外移，用一條細線連回真正的位置（單位：畫面寬的 %）
D=dict(pray=(-3.4,5.4),fire=(1.2,8.2),garden=(5.6,5.2),verse=(3.6,-1.2),eden=(-3.2,-1.0),chapel=(0,-.2),law=(1.6,9.2),babel=(0,-.4),tent=(-1.2,.2),ark=(0,-.5),sea=(0,0),hang=(-1.0,0))
O={}
for k,p in P.items():
    g=np.array(p)-cam;z=g@w;x=50+50*(g@r)/(z*t*asp);y=50-50*(g@u)/(z*t);d=D[k];O[k]=[round(float(x),2),round(float(y),2),d[0],round(d[1]*asp,2)]
json.dump(O,open('/home/claude/new/pins.json','w'));print(O)
