# 影片：圖序列 → 調色 → mp4（配上島上的音樂）
import subprocess as sp,sys,os,glob
sys.path[:0]=['/home/claude/cg']
P='/home/claude/pub/s/f/';A='/home/claude/church/a/'
VF="eq=saturation=.80:contrast=1.10:brightness=-.035,colorbalance=rs=.03:bs=-.035:rm=.02:bm=-.02:rh=.02:bh=-.03,vignette=PI/4.6"
def mk(name,parts,fps,music,ss,poster,vf=VF,fade=.6,vol=1.):
    n=[len(glob.glob(p)) for p in parts];d=sum(n)/fps;inp=[];fc=[]
    for i,p in enumerate(parts):
        inp+=['-framerate',str(fps),'-pattern_type','glob','-i',p];fc.append(f'[{i}:v]scale=1280:720:flags=lanczos,setsar=1,format=yuv420p[v{i}]')
    k=len(parts)
    if k>1:
        x=.5;off=n[0]/fps-x;fc.append(f'[v0][v1]xfade=transition=fade:duration={x}:offset={off:.3f}[vx]');d-=x
    else: fc.append('[v0]null[vx]')
    fc.append(f'[vx]{vf},fade=t=in:d=0.35,fade=t=out:st={d-fade:.2f}:d={fade}[v]')
    fc.append(f'[{k}:a]afade=t=in:d=0.5,afade=t=out:st={d-1.1:.2f}:d=1.1,volume={vol}[a]')
    o=P+name+'.mp4';sp.run(['ffmpeg','-y','-v','error',*inp,'-ss',str(ss),'-t',f'{d:.2f}','-i',A+music,'-filter_complex',';'.join(fc),'-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-b:v','3600k','-maxrate','5200k','-bufsize','7200k','-pix_fmt','yuv420p','-movflags','+faststart','-r','30' if fps>24 else str(fps),'-c:a','aac','-b:a','96k','-t',f'{d:.2f}',o],check=True)
    sp.run(['ffmpeg','-y','-v','error','-ss',str(poster),'-i',o,'-frames:v','1','-vf','scale=960:-2',P+name+'.png'],check=True)
    from PIL import Image
    Image.open(P+name+'.png').save(P+name+'.webp',quality=82,method=6);os.remove(P+name+'.png');print(name,'%.1fs'%d,os.path.getsize(o)//1024,'KB',os.path.getsize(P+name+'.webp')//1024,'KB')
if __name__=='__main__':
    n=sys.argv[1];C='/home/claude/cg/cx_'
    for c in glob.glob(C+n+'*'):
        if os.path.exists(c+'/000.jpg') and n!='walk': os.rename(c+'/000.jpg',c+'/first.bak')   # 第 0 格朝向不對
    if n=='walk': mk('walk',['/home/claude/seq_d/*.png'],20,'m_church.mp3',6,1.75)
    if n=='sea': mk('sea',[C+'sea1/*.jpg',C+'sea2/*.jpg'],24,'m_sea.mp3',4,5.6)
    if n=='ark': mk('ark',[C+'ark1/*.jpg',C+'ark2/*.jpg'],24,'m_eden.mp3',4,2.2,vf="eq=saturation=.93:contrast=1.07:brightness=-.012,colorbalance=rm=.015:bm=-.015,vignette=PI/5.4")
    if n=='lake': mk('lake',[C+'lake1/*.jpg',C+'lake2/*.jpg'],24,'m_night.mp3',4,2.2,vf="eq=saturation=.88:contrast=1.08,colorbalance=rh=.04:bh=-.05,vignette=PI/4.8")
