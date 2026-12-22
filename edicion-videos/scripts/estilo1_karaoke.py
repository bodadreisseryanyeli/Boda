# Estilo 1 (M&R): subtitulos palabra por palabra, palabra activa en recuadro naranja,
# gaita de fondo y cierre con logo + telefono.
# Uso: python3 estilo1_karaoke.py VIDEO.mov words.json SALIDA.mp4
import json, subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
HERE=os.path.dirname(os.path.abspath(__file__))
ASSETS=os.environ.get('MR_ASSETS',os.path.join(HERE,'..','assets'))
D=os.getcwd()+'/'
MUS=os.path.join(ASSETS,'gaita_fondo.mp3')
LOGO=os.path.join(ASSETS,'logo_official.png')
import sys
SRC0=None
SRC=sys.argv[1] if len(sys.argv)>1 else SRC0
WORDS=sys.argv[2] if len(sys.argv)>2 else D+'words.json'
OUTF=sys.argv[3] if len(sys.argv)>3 else D+'MR_Locksmith_v3.mp4'
W,H,FPS=1080,1920,30
import subprocess as _sp
DUR=float(_sp.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',SRC],capture_output=True,text=True).stdout)
END=DUR+3.5
OR=(236,120,40); WH=(255,255,255); BK=(10,10,10)
FB='/usr/share/fonts/opentype/inter/'
def F(n,s): return ImageFont.truetype(FB+n,s)
FC=F('Inter-Black.otf',92)
words=json.load(open(WORDS))
# group words
groups=[];cur=[]
for w in words:
    cur.append(w)
    txt=' '.join(x[2] for x in cur)
    if len(cur)>=3 or w[2][-1] in ',.…:' or len(txt)>14:
        groups.append(cur);cur=[]
if cur: groups.append(cur)
for i,g in enumerate(groups):
    nxt=groups[i+1][0][0] if i+1<len(groups) else g[-1][1]+0.6
    g_end=min(nxt, g[-1][1]+0.6)
    groups[i]=(g[0][0],g_end,g)
def caption(fr,t):
    for gs,ge,g in groups:
        if gs<=t<ge: break
    else: return
    d=ImageDraw.Draw(fr)
    # layout into lines max width 900
    lines=[[]];lw=0
    sp=d.textlength(' ',font=FC)
    for k,w in enumerate(g):
        ww=d.textlength(w[2],font=FC)
        if lines[-1] and lw+sp+ww>900: lines.append([]);lw=0
        lines[-1].append((k,w,ww)); lw+= (sp if lw else 0)+ww
    # active word
    act=None
    for k,w in enumerate(g):
        nx=g[k+1][0] if k+1<len(g) else ge
        if w[0]<=t<nx: act=k
    if act is None and t>=g[0][0]: act=len(g)-1
    pop=min(1,(t-gs)/0.08)
    y=1150
    for ln in lines:
        tw=sum(x[2] for x in ln)+sp*(len(ln)-1); x=(W-tw)/2
        for k,w,ww in ln:
            if k==act:
                d.rounded_rectangle((x-14,y-6,x+ww+14,y+112),22,fill=OR)
            d.text((x,y),w[2],font=FC,fill=WH,stroke_width=9 if k!=act else 0,stroke_fill=BK)
            x+=ww+sp
        y+=120
# decode source
dec=subprocess.Popen(['ffmpeg','-loglevel','error','-i',SRC,'-vf','scale=1080:1920:flags=lanczos,fps=30,unsharp=5:5:0.7,eq=contrast=1.06:saturation=1.12:brightness=0.01','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-',
  '-i',SRC,'-stream_loop','-1','-i',MUS,'-filter_complex','[1:a]highpass=f=70,afftdn=nf=-25,loudnorm=I=-15:TP=-2:LRA=9,aformat=sample_rates=48000:channel_layouts=stereo,apad[v];[2:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.22,volume=enable=gte(t\\,'+str(round(DUR,2))+'):volume=2.2,afade=t=in:d=0.5,afade=t=out:st='+str(round(END-1.2,2))+':d=1.2[m];[v][m]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]',
  '-map','0:v','-map','[a]','-t',str(END),'-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',OUTF],stdin=subprocess.PIPE)
n=0;last=None
while True:
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    fr=Image.frombytes('RGB',(W,H),b); last=fr.copy()
    caption(fr,n/FPS); enc.stdin.write(fr.tobytes()); n+=1
# end card 3.5s over blurred last frame
LG=Image.open(LOGO).convert('RGBA')
bg=last.filter(ImageFilter.GaussianBlur(28))
bg=Image.blend(bg,Image.new('RGB',(W,H),(20,20,20)),0.55)
def ease(p): p=min(max(p,0),1); return 1-(1-p)**3
def back(p):
    p=min(max(p,0),1); c=1.70158; return 1+(c+1)*(p-1)**3+c*(p-1)**2
def ctext(d,y,s,f,fill,alpha):
    w=d.textlength(s,font=f); d.text(((W-w)/2,y),s,font=f,fill=fill+(int(255*alpha),))
for k in range(int(3.5*FPS)):
    t=k/FPS
    fr=bg.convert('RGBA'); L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
    a=back(t/0.45)
    if a>0:
        lw=int(720*a); lh=int(LG.height*lw/LG.width)
        if lw>4:
            L.alpha_composite(LG.resize((lw,lh),Image.LANCZOS),((W-lw)//2,int(475-lh/2)))
    a2=ease((t-0.35)/0.35)
    if a2>0:
        ctext(d,745,'CERRAJERÍA AUTOMOTRIZ',F('Inter-Black.otf',66),WH,a2)
        ctext(d,830,'RESIDENCIAL · COMERCIAL',F('Inter-Black.otf',44),OR,a2)
    a3=ease((t-0.6)/0.35)
    if a3>0:
        f=F('Inter-Black.otf',40); s='TAMPA, FL'; tw=d.textlength(s,font=f)
        d.rounded_rectangle(((W-tw)/2-50,930,(W+tw)/2+50,1000),35,fill=(0,0,0,int(255*a3)),outline=(255,255,255,int(255*a3)),width=3)
        ctext(d,942,s,f,WH,a3)
    a4=back((t-0.85)/0.4)
    if a4>0:
        bw,bh=720*a4,200*a4; x0,y0=(W-bw)/2,1060+(200-bh)/2
        d.rounded_rectangle((x0,y0,x0+bw,y0+bh),50*a4,fill=OR+(255,))
        if a4>0.7:
            al=min(1,(a4-0.7)/0.3)
            ctext(d,1080,'¡LLÁMANOS HOY!',F('Inter-Black.otf',52),WH,al)
            ctext(d,1145,'(813) 577-9983',F('Inter-Black.otf',86),WH,al)
    fr.alpha_composite(L)
    enc.stdin.write(fr.convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); print('frames',n)
