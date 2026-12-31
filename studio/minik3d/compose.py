# 3D karelerin üstüne altyazı, etiket, geri sarma, takip düğmesi ve sesi koyar
import sys,json,subprocess
from ev import T,m2d; cairo=m2d.cairo
from PIL import Image,ImageFilter
W,H=1080,1920; D=sys.argv[1]
OV=json.load(open('overlay.json')); LB=OV['labels']   # [CHANGED] bölüme özel yazı ve efektler overlay.json'da
MK=Image.new('L',(W,H),0); [MK.paste(min(255,max(0,(y-1500)*2)),(0,y,W,y+1)) for y in range(1500,H)]
def base(f):
    im=Image.open(f'{D}/{f:05d}.jpg').convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,60,2))
    if False: im=Image.composite(im.filter(ImageFilter.GaussianBlur(4)),im,MK)   # [FIX] ön zemin hafif bulanık: ince ahşap çizgileri titremez
    r,g,b=im.split()
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); s.get_data()[:]=Image.merge('RGBA',(b,g,r,Image.new('L',im.size,255))).tobytes(); s.mark_dirty(); return s   # [FIX] ödünç bellek çökmeye yol açıyordu
def frame(f):
    t=f/30; ts,rew,k=T.source_time(t); s=base(f); c=cairo.Context(s); r=json.load(open(f'{D}/{f:05d}.json')); x=r['box']; box=(x[0]*W,x[1]*H,x[2]*W,x[3]*H)
    for a,b,txt,col,low in LB:
        if a<=t<b:
            z=78; m2d.font(c,z); w=c.text_extents(txt)[2]; z=min(z,z*(W-140)/w); m2d.label(c,txt,W/2,1250 if low else 330,col,(t-a)/.22,size=z,rot=-.035)
    if rew: m2d.rewind_fx(c,s,f,k)
    i=T.at(t); dy=0   # [FIX] altyazı yeri cümle boyunca sabit
    c.save(); c.translate(0,dy); m2d.caption(c,T,t,None); c.restore()
    if t>=T.dur-2.6: m2d.follow_button(c,min(1.,(t-T.dur+2.6)/.3))
    s.flush(); return s
def img(s): return Image.frombuffer('RGBA',(W,H),bytes(s.get_data()),'raw','BGRA',0,1).convert('RGB')
if __name__=='__main__':
    if sys.argv[2]=='stills':
        ts=[float(x) for x in sys.argv[3].split(',')]; sh=Image.new('RGB',(330*6,587*((len(ts)+5)//6)))
        for i,t in enumerate(ts): sh.paste(img(frame(round(t*30))).resize((330,587)),(i%6*330,i//6*587))
        sh.save(sys.argv[4])
    else:
        E=[(a,'pop') for a,*_ in LB]+[tuple(x) for x in OV['sfx']]+[(T.dur-2.6,'pop')]
        m2d.mix('ses.mp3',T,E,'mix.wav')
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r','30','-i','-','-i','mix.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
        for f in range(int(T.TOTAL*30)): s=frame(f); p.stdin.write(bytes(s.get_data()))   # [FIX] yüzey okunana kadar yaşasın
        p.stdin.close(); print('ffmpeg',p.wait())
