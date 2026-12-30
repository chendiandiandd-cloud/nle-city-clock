"""Travel clock. 17 image cuts, independent hands and numbered hour discs."""
from bisect import bisect_right
from functools import lru_cache
from math import sin, cos, radians
from PIL import Image, ImageDraw, ImageFont

CUTS=(0,.7,1.13333,1.56667,2,2.4,2.83333,3.3,3.7,4.13333,4.56667,5,5.43333,5.86667,6.3,6.73333,7.16667,7.57)
FOCUS=(.54,.50,.47,.70,.56,.54,.55,.55,.54,.35,.45,.4,.50,.54,.37,.58,.52)
MARKS=((360,43),(484,77),(563,158),(585,272),(560,386),(479,466),(360,497),(240,466),(160,386),(134,272),(163,158),(244,77))
DEFAULT=('Random','day','in','italy')
AQUA='#58ffed'
PINK='#ed3bc9'
WHITE='#fffdfb'
S=4/3
GRADE=[round((a*.765+b*.235)*.955+c*.045) for b,c in [(32,228),(13,125),(17,53)] for a in range(256)]

def _disc(draw,cx,cy,r,color):
    draw.ellipse(((cx-r)*S,(cy-r)*S,(cx+r)*S,(cy+r)*S),fill=color)

@lru_cache(maxsize=12)
def _face(fontfile,index,words):
    panel=Image.new('RGBA',(960,720))
    d=ImageDraw.Draw(panel)
    font=ImageFont.truetype(str(fontfile),round(26*S))
    for j,(x,y) in enumerate(MARKS):
        if j==index:
            _disc(d,x,y,21.6,PINK)
        d.text((x*S,(y+1)*S),str(j or 12),font=font,fill=WHITE if j==index else AQUA,anchor='mm',stroke_width=1)
    font=ImageFont.truetype(str(fontfile),round(28*S))
    for j,word in enumerate(words):
        word=word.strip()
        if not word:
            continue
        l,t,r,b=font.getbbox(word)
        ink=Image.new('L',(max(1,r-l),max(1,b-t)))
        ImageDraw.Draw(ink).text((-l,-t),word,fill=255,font=font)
        scale=min(.81,111*S/ink.width)
        ink=ink.resize((max(1,round(ink.width*scale)),ink.height),Image.Resampling.LANCZOS)
        x=round(8*S if j<2 else 702*S-ink.width)
        y=round((282 if j%2 else 256)*S-ink.height/2)
        panel.paste(WHITE,(x,y,x+ink.width,y+ink.height),ink)
    return panel

def render(f,images,cfg,assets):
    t=max(0,min(226,f))/30
    k=min(16,bisect_right(CUTS,t+.001)-1)
    p=(t-CUTS[k])/(CUTS[k+1]-CUTS[k])
    drift=8+6*p
    src=images[k%len(images)]
    w,h=src.size
    ow,oh=960+drift*2,720+drift*2
    z=max(ow/w,oh/h)
    x=(w-ow/z)*.5+(drift-(1 if k%2 else -1)*(p-.5)*10)/z
    y=(h-oh/z)*FOCUS[k]+drift/z
    im=src.resize((960,720),Image.Resampling.BICUBIC,(max(0,x),max(0,y),min(w,x+960/z),min(h,y+720/z))).point(GRADE)
    words=cfg.get('words') or []
    ink=_face(assets/'font.ttf',k%12,tuple(str(words[i]) if i<len(words) else DEFAULT[i] for i in range(4)))
    im.paste(ink,(0,0),ink)
    u=max(0,min(1,(t-.333333)/6.833334))
    side=480
    hands=Image.new('RGBA',(side*2,side*2))
    d=ImageDraw.Draw(hands)
    for angle,length,tail,width,color in [(118+98*u,103,14,6.1,'#f6ff2d'),(480*u,144,14,6.2,PINK),(287+3293*u,173,21,3.3,WHITE)]:
        a=radians(angle)
        d.polygon([(side+2*S*(x*cos(a)-y*sin(a)),side+2*S*(x*sin(a)+y*cos(a))) for x,y in [(-width/2,-length),(width/2,-length),(width/2,tail),(-width/2,tail)]],fill=color)
    d.ellipse((side-19,side-19,side+19,side+19),fill=AQUA)
    hands=hands.resize((side,side),Image.Resampling.BILINEAR)
    im.paste(hands,(480-side//2,360-side//2),hands)
    return im
