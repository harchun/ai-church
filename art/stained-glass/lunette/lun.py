src=open('glass.py').read();src=src[:src.index("im=[]\ns=S();s.rays(256,470")];exec(src)
w,h=1152,592;s=S(w,h);c=w/2;b=h-16
s.c.set_source_rgb(*rgb('#16245f'));s.c.paint()
def pt(a,r): return c+math.cos(a)*r,b-math.sin(a)*r
n=22
for k,(r0,r1,P) in enumerate([(0,250,['#fff0b0','#ffd97a','#ffe7a0','#f7c65a']),(250,392,['#f0b834','#e88a3a','#f7cf62','#e8a43a']),(392,470,B1+['#4d7fe6'])]):
    for i in range(n):
        a,e=i*math.pi/n,(i+1)*math.pi/n;s.poly([pt(a,r0),pt(a,r1),pt((a+e)/2,r1*1.002),pt(e,r1),pt(e,r0)],P[(i*(1+k)+k)%len(P)])
for i in range(33):
    a,e=i*math.pi/33,(i+1)*math.pi/33;s.poly([pt(a,470),pt(a,560),pt((a+e)/2,561),pt(e,560),pt(e,470)],['#b1263a','#2a56c4','#f0b834'][i%3])
for i in range(12):
    x,y=pt((i+.5)*math.pi/12,515);s.circ(x,y,30,'#f0c04a');s.circ(x,y,22,['#2f62cf','#c23a4a','#3f8a52','#7a4fb0'][i%4]);s.star(x,y,17,7,6,'#fff3c4')
# 翻開的聖經
y=b-18
for e in(-1,1):
    s.path((c,y+6),[(c+e*70,y-34,c+e*190,y-30,c+e*262,y+6),(c+e*262,y+22),(c+e*190,y-10,c+e*70,y-14,c,y+22)],'#8a2430')
    s.path((c,y-2),[(c+e*60,y-46,c+e*180,y-46,c+e*246,y-8),(c+e*232,y-150),(c+e*170,y-186,c+e*60,y-186,c,y-142)],'#fdf6df')
    for i in range(6):
        t=i/6;q=y-128+i*17;s.line([(c+e*30,q-8),(c+e*80,q-28,c+e*150,q-30,c+e*(206-i%3*18),q-8)],3.2,'#6b5a4a',.75)
s.line([(c,y-142),(c,y+20)],5,'#3a2a1c',.9)
# 燈
s.path((c-74,y-236),[(c-40,y-196,c+40,y-196,c+78,y-232),(c+104,y-250),(c+70,y-262),(c+20,y-262,c-40,y-262,c-74,y-236)],'#b8742a');s.path((c-70,y-238),[(c-112,y-262,c-112,y-214,c-58,y-222)],'#8a5630');s.poly([(c-26,y-206),(c+26,y-206),(c+36,y-190),(c-36,y-190)],'#d99a3a')
s.path((c+92,y-252),[(c+126,y-290,c+100,y-316,c+92,y-352),(c+66,y-312,c+66,y-282,c+92,y-252)],'#ff7a2a');s.path((c+92,y-258),[(c+106,y-280,c+98,y-296,c+92,y-314),(c+80,y-294,c+80,y-278,c+92,y-258)],'#fff0a0')
im=s.finish('lun',33,620,False,q=88);im.convert('RGB').save('/home/claude/t/lun.jpg');print(im.size)
