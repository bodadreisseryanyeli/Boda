# Estilo 2 (M&R). Uso: python3 estilo2_palabra.py VIDEO.mov words.json SALIDA.mp4 "TITULO LINEA 1|LINEA 2" "PALABRA1,PALABRA2"
# Style B: one big word at a time (bounce pop), punch-zooms on key words, top progress bar,
# intro hook banner, white flash on key moments, end card slides in.
import json, subprocess, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
HERE=os.path.dirname(os.path.abspath(__file__))
ASSETS=os.environ.get('MR_ASSETS',os.path.join(HERE,'..','assets'))
SRC,WORDS,OUTF,HOOK=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]
KEYS=set(sys.argv[5].split(',')) if len(sys.argv)>5 else set()
MUS=os.path.join(ASSETS,'gaita_fondo.mp3'); LOGO=os.path.join(ASSETS,'logo_official.png')
W,H,FPS=1080,1920,30
OR=(236,120,40); WH=(255,255,255); BK=(10,10,10)
FB='/usr/share/fonts/opentype/inter/'
def F(n,s): return ImageFont.truetype(FB+n,s)
DUR=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',SRC],capture_output=True,text=True).stdout)
ENDC=3.8; END=DUR+ENDC
words=json.load(open(WORDS))
def ease(p): p=min(max(p,0),1); return 1-(1-p)**3
def back(p):
    p=min(max(p,0),1); c=2.2; return 1+(c+1)*(p-1)**3+c*(p-1)**2
keyt=[w[0] for w in words if w[2].strip('¡!,.') in KEYS]
def zoom_at(t):
    z=1.0
    for k in keyt:
        dt=t-k
        if 0<=dt<0.9: z=max(z,1+0.12*(1-ease(dt/0.9)))
    return z
def flash_at(t):
    a=0
    for k in keyt:
        dt=t-k
        if 0<=dt<0.12: a=max(a,0.35*(1-dt/0.12))
    return a
FW=F('InterDisplay-BlackItalic.otf',150)
def word_layer(fr,t):
    cur=None
    for i,w in enumerate(words):
        nx=words[i+1][0] if i+1<len(words) else w[1]+0.5
        end=min(nx,w[1]+0.5)
        if w[0]<=t<end: cur=w;break
    if not cur: return
    p=back((t-cur[0])/0.18)
    key=cur[2].strip('¡!,.') in KEYS
    txt=cur[2]
    f=FW
    d0=ImageDraw.Draw(fr)
    tw=d0.textlength(txt,font=f)
    while tw>960: f=ImageFont.truetype(FB+'InterDisplay-BlackItalic.otf',f.size-10); tw=d0.textlength(txt,font=f)
    L=Image.new('RGBA',(int(tw)+80,f.size+90),(0,0,0,0)); d=ImageDraw.Draw(L)
    d.text((40,20),txt,font=f,fill=OR if key else WH,stroke_width=12,stroke_fill=BK)
    s=max(0.05,p)
    L=L.resize((max(1,int(L.width*s)),max(1,int(L.height*s))),Image.LANCZOS)
    # drop shadow
    sh=Image.new('RGBA',L.size,(0,0,0,0)); sh.putalpha(L.getchannel('A').point(lambda v:int(v*0.5)))
    sh=sh.filter(ImageFilter.GaussianBlur(10))
    x=(W-L.width)//2; y=1180-L.height//2
    fr.alpha_composite(sh,(x+8,y+12)); fr.alpha_composite(L,(x,y))
def hook_layer(fr,t):
    if t>2.6: return
    a=ease(t/0.3)*(1-ease((t-2.3)/0.3))
    dy=int((1-ease(t/0.35))*-160)
    f=F('Inter-Black.otf',62); d=ImageDraw.Draw(fr)
    lines=HOOK.split('|')
    bw=max(d.textlength(l,font=f) for l in lines)+90
    bh=78*len(lines)+50; x0=(W-bw)/2; y0=230+dy
    L=Image.new('RGBA',(W,H),(0,0,0,0)); dl=ImageDraw.Draw(L)
    dl.rounded_rectangle((x0,y0,x0+bw,y0+bh),28,fill=OR+(int(240*a),))
    for i,l in enumerate(lines):
        w=dl.textlength(l,font=f); dl.text(((W-w)/2,y0+25+i*78),l,font=f,fill=BK+(int(255*a),))
    fr.alpha_composite(L)
def bar(fr,t):
    d=ImageDraw.Draw(fr); p=min(1,t/DUR)
    d.rectangle((0,0,W,14),fill=(0,0,0,120)); d.rectangle((0,0,int(W*p),14),fill=OR+(255,))
dec=subprocess.Popen(['ffmpeg','-loglevel','error','-i',SRC,'-vf','scale=1188:2112:flags=lanczos,fps=30,unsharp=5:5:0.8,eq=contrast=1.1:saturation=1.2:gamma=0.97,vignette=PI/5','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-',
  '-i',SRC,'-stream_loop','-1','-i',MUS,'-filter_complex',
  '[1:a]highpass=f=70,afftdn=nf=-25,loudnorm=I=-15:TP=-2:LRA=9,aformat=sample_rates=48000:channel_layouts=stereo,apad[v];[2:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.22,volume=enable=gte(t\\,'+str(round(DUR,2))+'):volume=2.2,afade=t=in:d=0.5,afade=t=out:st='+str(round(END-1.2,2))+':d=1.2[m];[v][m]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]',
  '-map','0:v','-map','[a]','-t',str(END),'-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',OUTF],stdin=subprocess.PIPE)
BW,BH=1188,2112; n=0; last=None
while True:
    b=dec.stdout.read(BW*BH*3)
    if len(b)<BW*BH*3: break
    t=n/FPS
    big=Image.frombytes('RGB',(BW,BH),b)
    z=zoom_at(t); ww,hh=W/z,H/z
    a=ww/W; x0=(BW-ww)/2; y0=(BH-hh)/2
    fr=big.transform((W,H),Image.AFFINE,(a,0,x0,0,a,y0),Image.BICUBIC).convert('RGBA')
    fl=flash_at(t)
    if fl>0: fr=Image.blend(fr,Image.new('RGBA',(W,H),(255,255,255,255)),fl)
    last=fr.convert('RGB')
    hook_layer(fr,t); word_layer(fr,t); bar(fr,t)
    enc.stdin.write(fr.convert('RGB').tobytes()); n+=1
# end card: slide-in layout
LG=Image.open(LOGO).convert('RGBA')
bg=last.filter(ImageFilter.GaussianBlur(30)); bg=Image.blend(bg,Image.new('RGB',(W,H),(15,15,15)),0.6)
for k in range(int(ENDC*FPS)):
    t=k/FPS
    # background zooms slowly
    zz=1+0.06*t/ENDC
    fr=bg.transform((W,H),Image.AFFINE,(1/zz,0,(W-W/zz)/2,0,1/zz,(H-H/zz)/2),Image.BICUBIC).convert('RGBA')
    L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
    a=ease(t/0.5)
    lw=760; lh=int(LG.height*lw/LG.width)
    y=int(-lh+(470-lh/2+lh)*a)
    L.alpha_composite(LG.resize((lw,lh),Image.LANCZOS),((W-lw)//2,y))
    def slide(txt,f,col,yy,start,fromleft):
        p=ease((t-start)/0.4)
        if p<=0: return
        w=d.textlength(txt,font=f); xf=(W-w)/2; xs=-w if fromleft else W
        d.text((xs+(xf-xs)*p,yy),txt,font=f,fill=col+(int(255*p),))
    slide('CERRAJERÍA AUTOMOTRIZ',F('Inter-Black.otf',66),WH,760,0.35,True)
    slide('RESIDENCIAL · COMERCIAL',F('Inter-Black.otf',44),OR,845,0.5,False)
    slide('TAMPA, FL',F('Inter-Black.otf',44),WH,925,0.65,True)
    p=back((t-0.9)/0.4)
    if p>0:
        bw,bh=740*p,200*p; x0,y0=(W-bw)/2,1040+(200-bh)/2
        pulse=1+0.03*math.sin(max(0,t-1.4)*6)
        bw2,bh2=bw*pulse,bh*pulse; x0,y0=(W-bw2)/2,1040+(200-bh2)/2
        d.rounded_rectangle((x0,y0,x0+bw2,y0+bh2),50*p,fill=OR+(255,))
        if p>0.7:
            al=int(255*min(1,(p-0.7)/0.3))
            for txt,f,yy in (('¡LLÁMANOS HOY!',F('Inter-Black.otf',52),1060),('(813) 577-9983',F('Inter-Black.otf',86),1125)):
                w=d.textlength(txt,font=f); d.text(((W-w)/2,yy),txt,font=f,fill=BK+(al,))
    fr.alpha_composite(L)
    enc.stdin.write(fr.convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); print('frames',n)
