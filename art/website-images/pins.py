# 世界地圖上的旗子：用拍地圖的同一個鏡頭把島上的座標投影到畫面（python3 pins.py > ../../src/web/pins.json）
import numpy as np,json,math
cam=np.array([195,815,1075.]);tgt=np.array([8,0,-145.]);f=50;asp=16/9
w=tgt-cam;w/=np.linalg.norm(w);r=np.cross(w,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,w);t=math.tan(math.radians(f/2))
P=dict(chapel=(0,150,-224),pray=(-9,2,3),verse=(100,16,-32),gate=(0,44,214),mkt=(-116,14,-8),bell=(-94,84,-53),pool=(142,6,-266),eden=(-210,8,360),ark=(491.9,14,410.8),law=(465,176,-565),sea=(-114.7,0,555.8),tent=(-480,6,-215),babel=(-470,66,-490),hang=(-492,20,70),vine=(388,3,-17))
# 擠在一起的旗子往外移，用一條細線連回真正的位置（單位：畫面寬的 %）
D=dict(chapel=(0,-.4),pray=(-4.6,3.8),verse=(4.2,2.6),gate=(1.4,2.7),mkt=(-5.0,3.4),bell=(-3.6,-3.6),pool=(3.4,-2.4),eden=(0,0),ark=(0,-.3),law=(1.6,-.3),sea=(0,0),tent=(-1.0,-.4),babel=(.8,-.3),hang=(-1.2,.7),vine=(1.6,0))
O={}
for k,p in P.items():
    g=np.array(p)-cam;z=g@w;x=50+50*(g@r)/(z*t*asp);y=50-50*(g@u)/(z*t);d=D[k];O[k]=[round(float(x),2),round(float(y),2),d[0],round(d[1]*asp,2)]
print(json.dumps(O))
