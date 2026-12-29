# 3D karelerin üstüne altyazı, etiket, geri sarma, takip düğmesi ve sesi koyar
import sys,json,subprocess
from ev import T,ev,m2d; cairo=m2d.cairo
from PIL import Image,ImageFilter
W,H=1080,1920; D=sys.argv[1]
LB=[('soil','soil','Kalın toprak','#C98A4B'),('food','food','Karahindiba','#FFD23F'),('water','water','Sığ su','#5BC8FF'),('flat','flat','Yassı taş','#D9C7A8')]
SI=dict(lamp=3,uvb=4,soil=5,food=6,water=7,flat=11)
YM=[max(json.load(open(f'{D}/{f:05d}.json'))['box'][3] for f in range(int(a*30)+1,min(int(b*30),int(T.TOTAL*30))))*H for a,b in map(T.span,range(T.n))] if sys.argv[2:3]!=['stills'] else [0]*T.n
MK=Image.new('L',(W,H),0); [MK.paste(min(255,max(0,(y-1500)*2)),(0,y,W,y+1)) for y in range(1500,H)]
def base(f):
    im=Image.open(f'{D}/{f:05d}.jpg').convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,60,2))
    if T.at(T.source_time(f/30)[0])>1: im=Image.composite(im.filter(ImageFilter.GaussianBlur(4)),im,MK)   # [FIX] ön zemin hafif bulanık: ince ahşap çizgileri titremez
    r,g,b=im.split()
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); s.get_data()[:]=Image.merge('RGBA',(b,g,r,Image.new('L',im.size,255))).tobytes(); s.mark_dirty(); return s   # [FIX] ödünç bellek çökmeye yol açıyordu
def frame(f):
    t=f/30; ts,rew,k=T.source_time(t); s=base(f); c=cairo.Context(s); r=json.load(open(f'{D}/{f:05d}.json')); x=r['box']; box=(x[0]*W,x[1]*H,x[2]*W,x[3]*H)
    for e,an,txt,col in LB:
        if ev[e]+.1<=ts<min(T.span(SI[e])[1],ev[e]+2.2) and T.at(ts)==SI[e] and r['an']:
            ax,ay=r['an'][an][0]*W,r['an'][an][1]*H
            m2d.font(c,84); hw=c.text_extents(txt)[2]/2; ax=min(max(ax,hw+40),W-hw-40); ay=min(max(ay,260),H-380)
            if box[0]-hw-20<ax<box[2]+hw+20 and box[1]-50<ay<box[3]+90: ay=max(260,box[1]-110) if e!='water' else box[3]+150
            m2d.label(c,txt,ax,ay,col,(ts-ev[e]-.1)/.3)
    if rew: m2d.rewind_fx(c,s,f,k)
    i=T.at(t); y=YM[i]; dy=0 if y<1345 else 140 if y<1520 else -1090   # [FIX] altyazı yeri cümle boyunca sabit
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
        E=[(v,'pop') for v in ev.values()]+[(ev['water']+.3,'splash'),(T.s(8),'chime'),(T.s(9)+1.95,'thump'),(T.s(9)+2.05,'bad'),(T.dur-2.6,'pop')]
        m2d.mix('ses.mp3',T,E,'mix.wav')
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r','30','-i','-','-i','mix.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
        for f in range(int(T.TOTAL*30)): s=frame(f); p.stdin.write(bytes(s.get_data()))   # [FIX] yüzey okunana kadar yaşasın
        p.stdin.close(); print('ffmpeg',p.wait())
