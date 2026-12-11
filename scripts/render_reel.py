#!/usr/bin/env python3
"""Render one kundlireports.com Instagram Reel (1080x1920, 30 fps) from data/reels_365.json.

Usage:
  python3 scripts/render_reel.py --day 4 --out out/day-004
Outputs in --out: reel.mp4, cover.jpg, caption.txt, info.json

Free tools only: edge-tts (Microsoft Edge read-aloud voice), Pillow, NumPy, ffmpeg.
"""
import argparse, asyncio, json, math, os, random, subprocess, sys, time, zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, 'assets')
DATA = os.path.join(ROOT, 'data', 'reels_365.json')
W, H, FPS = 1080, 1920, 30
INTER = os.path.join(ASSETS, 'fonts', 'Inter-Variable.ttf')
CORM = os.path.join(ASSETS, 'fonts', 'CormorantGaramond-Variable.ttf')
VOICE, RATE, PITCH = 'en-US-AndrewNeural', '-8%', '-3Hz'
MIN_SECONDS = 24.2
SHOT_FILES = {
    'kundli-result': 'tool-result.jpg', 'kundli-form': 'tool-form.jpg',
    'site-reports': 'site-reports.jpg', 'site-home': 'site-home.jpg',
    'page-cover': 'page-cover.jpg', 'page-dasha-timeline': 'page-dasha-timeline.jpg',
    'page-north-chart': 'page-north-chart.jpg', 'page-panchang': 'page-panchang.jpg',
    'page-janam-patrika': 'page-janam-patrika.jpg', 'page-dasha-periods': 'page-dasha-periods.jpg',
    'page-south-chart': 'page-south-chart.jpg',
}
SHOT_NOTES = {
    'kundli-result': 'Live tool  ·  sample chart: 17 Aug 1994, 07:42, Jaipur',
    'kundli-form': 'Live tool  ·  kundlireports.com/free-kundli',
    'site-reports': 'Live site  ·  kundlireports.com',
    'site-home': 'Live site  ·  kundlireports.com',
}
# Cormorant Garamond defaults to old-style figures ("1" looks like "I"). Ask for lining figures when
# Pillow has Raqm layout (install libraqm0 + libfribidi0 on Ubuntu); otherwise fall back silently.
try:
    from PIL import features as _features
    _LNUM = bool(_features.check('raqm'))
except Exception:
    _LNUM = False
if _LNUM:
    _orig_text, _orig_len = ImageDraw.ImageDraw.text, ImageDraw.ImageDraw.textlength
    def _is_serif(f): return getattr(f, 'path', '') == CORM
    def _text(self, xy, text, fill=None, font=None, *a, **k):
        if font is not None and _is_serif(font) and 'features' not in k: k['features'] = ['lnum']
        return _orig_text(self, xy, text, fill, font, *a, **k)
    def _textlength(self, text, font=None, *a, **k):
        if font is not None and _is_serif(font) and 'features' not in k: k['features'] = ['lnum']
        return _orig_len(self, text, font, *a, **k)
    ImageDraw.ImageDraw.text, ImageDraw.ImageDraw.textlength = _text, _textlength
_fc = {}
def font(path, size, var):
    k = (path, size, var)
    if k not in _fc:
        f = ImageFont.truetype(path, size); f.set_variation_by_name(var); _fc[k] = f
    return _fc[k]
def serif(s, v='Bold'): return font(CORM, s, v)
def sans(s, v='Medium'): return font(INTER, s, v)
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def wrap(d, text, f, maxw):
    out = []
    for para in text.split('\n'):
        cur = ''
        for w in para.split(' '):
            t = (cur + ' ' + w).strip()
            if d.textlength(t, font=f) <= maxw or not cur: cur = t
            else: out.append(cur); cur = w
        out.append(cur)
    return out
GOLD=(226,200,142); GOLD2=(201,165,92); IVORY=(246,239,226); INDIGO=(13,11,38)
def gold_text_layer(lines,f,lh,align_cx=W//2,top=0,grad=((250,232,186),(201,160,82)),shadow=True):
    """returns RGBA full-frame layer with gold-gradient centered text (auto-shrinks to fit the frame)"""
    _d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    while max(_d0.textlength(l, font=f) for l in lines) > 950 and f.size > 44:
        ns = int(f.size * 0.92); lh = int(lh * ns / f.size); f = serif(ns, 'Bold')
    mask=Image.new('L',(W,H),0); d=ImageDraw.Draw(mask)
    y=top
    for ln in lines:
        tw=d.textlength(ln,font=f); d.text((align_cx-tw/2,y),ln,font=f,fill=255); y+=lh
    g=np.zeros((H,W,3),np.uint8)
    yy=np.linspace(0,1,H)[:,None]
    # gradient localized to text block
    t0=top; t1=max(top+1,y)
    loc=np.clip((np.arange(H)-t0)/(t1-t0),0,1)[:,None]
    for c in range(3): g[:,:,c]=(grad[0][c]*(1-loc)+grad[1][c]*loc).astype(np.uint8)
    lay=Image.fromarray(g).convert('RGBA'); lay.putalpha(mask)
    if shadow:
        sh=Image.new('RGBA',(W,H),(5,3,18,0)); sh.putalpha(mask.filter(ImageFilter.GaussianBlur(14)).point(lambda v:int(v*0.85)))
        sh=Image.alpha_composite(sh,lay); return sh,y
    return lay,y
def plain_text(d,xy,text,f,fill,anchor='mm'):
    d.text(xy,text,font=f,fill=fill,anchor=anchor)
def shadowed(layer_draw_fn):
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); layer_draw_fn(ImageDraw.Draw(lay))
    a=lay.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*0.8))
    sh=Image.new('RGBA',(W,H),(5,3,18,0)); sh.putalpha(a)
    return Image.alpha_composite(sh,lay)
def divider(d,cy,w=260,col=GOLD+(230,)):
    d.line([(W/2-w/2,cy),(W/2-14,cy)],fill=col,width=2); d.line([(W/2+14,cy),(W/2+w/2,cy)],fill=col,width=2)
    d.polygon([(W/2,cy-8),(W/2+8,cy),(W/2,cy+8),(W/2-8,cy)],fill=col)
def emblem(size):
    s=size; im=Image.new('RGBA',(s*4,s*4),(0,0,0,0)); d=ImageDraw.Draw(im); S=s*4/64
    d.rounded_rectangle([0,0,s*4-1,s*4-1],radius=14*S,fill=(13,11,38,255),outline=(201,165,92,255),width=int(1.5*S))
    d.ellipse([6*S,6*S,58*S,58*S],outline=(201,165,92,255),width=int(2*S))
    d.rectangle([15*S,15*S,49*S,49*S],outline=(226,200,142,255),width=int(2*S))
    for a,b in [((15,15),(49,49)),((49,15),(15,49)),((32,15),(49,32)),((49,32),(32,49)),((32,49),(15,32)),((15,32),(32,15))]:
        d.line([(a[0]*S,a[1]*S),(b[0]*S,b[1]*S)],fill=(226,200,142,255),width=int(1.6*S))
    return im.resize((s,s),Image.LANCZOS)
def prep_bg(name):
    im=Image.open(f'{ASSETS}/bg/{name}.jpg').convert('RGB')
    im=im.resize((int(W*1.18),int(H*1.18)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2))
    a=np.asarray(im).astype(np.float32)
    # grade: slight darken + vignette
    hh,ww=a.shape[:2]; y,x=np.mgrid[0:hh,0:ww]
    r=np.sqrt(((x-ww/2)/(ww/2))**2+((y-hh/2)/(hh/2))**2)
    vig=np.clip(1-0.42*(r**2.2),0.35,1)[...,None]
    a=a*0.80*vig
    tint=np.array([14,10,40],np.float32); a=a*0.92+tint*0.08*3
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def kenburns(bg,t,dur,seed):
    rnd=random.Random(seed); zin=rnd.random()<0.6
    p=t/dur if dur>0 else 0; p=0.5-0.5*math.cos(math.pi*min(1,max(0,p)))
    z0,z1=(1.0,1.075) if zin else (1.075,1.0); z=z0+(z1-z0)*p
    bw,bh=bg.size; dx=(rnd.random()-0.5)*0.05*bw*p; dy=(rnd.random()-0.5)*0.04*bh*p
    cw,ch=W*(bw/W)/1.18/z*1.0, H*(bh/H)/1.18/z
    cw=bw/(1.18*z)*1.0; ch=bh/(1.18*z)
    cx=bw/2+dx; cy=bh/2+dy
    sx=cw/W; sy=ch/H
    return bg.transform((W,H),Image.AFFINE,(sx,0,cx-cw/2,0,sy,cy-ch/2),resample=Image.BICUBIC)
# overlays
def grad_overlay(top_strength=0.55,bot_strength=0.6,mid=0.18):
    a=np.zeros(H,np.float32); y=np.arange(H)/H
    a+= top_strength*np.clip(1-y/0.45,0,1)**1.4
    a+= bot_strength*np.clip((y-0.55)/0.45,0,1)**1.3
    a+= mid
    a=np.clip(a,0,0.85)
    lay=np.zeros((H,W,4),np.uint8); lay[...,0]=8; lay[...,1]=6; lay[...,2]=24; lay[...,3]=(a[:,None]*255).astype(np.uint8)
    return Image.fromarray(lay,'RGBA')
STARS=[(random.Random(i).randint(40,W-40),random.Random(i*7+1).randint(320,1480),random.Random(i*3+2).uniform(1.2,3.2),random.Random(i*5+3).uniform(0,6.28),random.Random(i*11+4).uniform(0.6,1.6)) for i in range(46)]
def stars_layer(t):
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    for x,y,r,ph,sp in STARS:
        a=0.5+0.5*math.sin(t*sp*2+ph); a=a**3
        if a<0.05: continue
        y2=y-t*6*sp
        d.ellipse([x-r,y2-r,x+r,y2+r],fill=(255,236,190,int(200*a)))
    return lay.filter(ImageFilter.GaussianBlur(0.8))
def watermark():
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    f=sans(27,'Medium'); txt='kundlireports.com'; f2=sans(22,'SemiBold'); lab='AI-GENERATED'
    w1=d.textlength(txt,font=f); w2=d.textlength(lab,font=f2)+28; gap=22
    x0=W/2-(w1+gap+w2)/2; y=1476
    d.text((x0,y),txt,font=f,fill=GOLD+(215,),anchor='lm')
    d.rounded_rectangle([x0+w1+gap,y-17,x0+w1+gap+w2,y+17],radius=17,outline=IVORY+(150,),width=2)
    d.text((x0+w1+gap+w2/2,y+1),lab,font=f2,fill=IVORY+(190,),anchor='mm')
    return lay
# ---------- scene content builders: return list of (layer, appear_time) ----------
def build_scene(s,shots):
    k=s['kind']; parts=[]
    if k=='hook':
        lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
        f=serif(132,'Bold'); lines=s['head'].split('\n'); lh=138
        top=960-len(lines)*lh/2-20
        tl,yend=gold_text_layer(lines,f,lh,top=top)
        kick=Image.new('RGBA',(W,H),(0,0,0,0)); dk=ImageDraw.Draw(kick)
        ff=sans(30,'SemiBold'); txt='V E D I C   A S T R O L O G Y'
        dk.text((W/2,top-70),txt,font=ff,fill=GOLD+(235,),anchor='mm')
        divider(dk,yend+46,300)
        parts=[(tl,0.0,'pop'),(kick,0.15,'fade')]
    elif k=='title':
        f=serif(118 if len(s['head'])<14 else 100,'Bold'); lines=s['head'].split('\n'); lh=int(f.size*1.04)
        top=420
        tl,yend=gold_text_layer(lines,f,lh,top=top)
        sub=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(sub)
        divider(d,yend+40,260)
        fs=sans(46,'Medium'); sl=wrap(d,s['sub'],fs,820); y=yend+95
        def dr(dd):
            yy=y
            for ln in sl: dd.text((W/2,yy),ln,font=fs,fill=IVORY+(250,),anchor='ma'); yy+=62
        subl=shadowed(dr); subl=Image.alpha_composite(sub,subl)
        parts=[(tl,0.0,'rise'),(subl,0.35,'rise')]
    elif k=='list':
        f=serif(98,'Bold'); tl,yend=gold_text_layer([s['head']],f,100,top=360)
        dv=Image.new('RGBA',(W,H),(0,0,0,0)); divider(ImageDraw.Draw(dv),yend+34,260)
        parts=[(tl,0.0,'rise'),(dv,0.15,'fade')]
        items=s['items']; n=len(items); y0=yend+100; step=118 if n>3 else 150
        fs=sans(48 if n>3 else 46,'SemiBold')
        span=max(1.0,s['_dur']*0.55)
        for i,it in enumerate(items):
            card=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(card)
            yc=y0+i*step; x0,x1=150,930
            d.rounded_rectangle([x0,yc-46,x1,yc+46],radius=22,fill=(16,12,44,190),outline=GOLD2+(160,),width=2)
            d.polygon([(x0+44,yc-11),(x0+55,yc),(x0+44,yc+11),(x0+33,yc)],fill=GOLD+(255,))
            d.text((x0+82,yc+1),it,font=fs,fill=IVORY+(255,),anchor='lm')
            parts.append((card,0.25+i*span/n,'slide'))
    elif k=='phone':
        f=serif(84,'Bold'); tl,yend=gold_text_layer(s['head'].split('\n'),f,86,top=318)
        parts=[(tl,0.0,'rise')]
        shot=shots[s['shot']]
        pw=540; scale=pw/shot.width; ph=700
        fr=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(fr)
        px=(W-pw)//2; py=yend+36
        s['_phone']=(px,py,pw,ph,shot.resize((pw,int(shot.height*scale)),Image.LANCZOS))
        # frame + shadow
        sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).rounded_rectangle([px-14,py-14,px+pw+14,py+ph+14],radius=54,fill=200)
        shl=Image.new('RGBA',(W,H),(0,0,0,0)); shl.putalpha(sh.filter(ImageFilter.GaussianBlur(26)))
        d.rounded_rectangle([px-14,py-14,px+pw+14,py+ph+14],radius=54,fill=(10,8,26,255),outline=GOLD2+(255,),width=3)
        fr=Image.alpha_composite(shl,fr)
        cap=Image.new('RGBA',(W,H),(0,0,0,0)); dc=ImageDraw.Draw(cap)
        dc.text((W/2,py+ph+44),SHOT_NOTES.get(s['shot'],'Live site  ·  kundlireports.com'),font=sans(24,'Medium'),fill=IVORY+(200,),anchor='mm')
        s['_phoneframe']=fr; parts.append((cap,0.4,'fade'))
    elif k=='page':
        f=serif(92,'Bold'); tl,yend=gold_text_layer([s['head']],f,94,top=320)
        sub=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(sub)
        fs=sans(36,'Medium'); sl=wrap(d,s['sub'],fs,860); y=yend+22
        def dr(dd):
            yy=y
            for ln in sl: dd.text((W/2,yy),ln,font=fs,fill=IVORY+(250,),anchor='ma'); yy+=48
        subl=shadowed(dr); ysub=y+48*len(sl)
        pg=shots[s['page']]; pw=540; phh=int(pg.height*pw/pg.width)
        avail=1236-(ysub+30)
        if phh>avail: phh=avail; pw=int(pg.width*phh/pg.height)
        pgi=pg.resize((pw,phh),Image.LANCZOS)
        card=Image.new('RGBA',(W,H),(0,0,0,0))
        px=(W-pw)//2; py=ysub+30
        sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).rectangle([px+10,py+18,px+pw+10,py+phh+18],fill=210)
        card.putalpha(sh.filter(ImageFilter.GaussianBlur(24)))
        card.paste(pgi,(px,py))
        ImageDraw.Draw(card).rectangle([px,py,px+pw,py+phh],outline=GOLD2+(255,),width=3)
        tag=Image.new('RGBA',(W,H),(0,0,0,0)); dt=ImageDraw.Draw(tag)
        dt.text((W/2,py+phh+26),'Actual pages from the sample report (fictional birth data)',font=sans(23,'Medium'),fill=IVORY+(200,),anchor='mm')
        parts=[(tl,0.0,'rise'),(subl,0.2,'rise'),(card,0.35,'zoomcard'),(tag,0.6,'fade')]
    elif k=='stat':
        big=s.get('big','')
        fb=serif(260 if len(big)<=4 else (200 if len(big)<=7 else 150),'Bold')
        tl,yend=gold_text_layer([big],fb,int(fb.size*1.0),top=430)
        lab=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lab)
        f2=serif(78 if len(s['head'])<22 else 64,'Bold'); hl=wrap(d,s['head'],f2,900)
        divider(d,yend+40,260)
        fs=sans(44,'Medium'); sl=wrap(d,s.get('sub',''),fs,840) if s.get('sub') else []
        def dr(dd):
            yy=yend+80
            for ln in hl: dd.text((W/2,yy),ln,font=f2,fill=IVORY+(255,),anchor='ma'); yy+=int(f2.size*1.05)
            yy+=20
            for ln in sl: dd.text((W/2,yy),ln,font=fs,fill=IVORY+(235,),anchor='ma'); yy+=60
        labl=Image.alpha_composite(lab,shadowed(dr))
        y_end=yend+80+len(hl)*int(f2.size*1.05)+20+60*len(sl)
        pn=Image.new('RGBA',(W,H),(0,0,0,0))
        ImageDraw.Draw(pn).rounded_rectangle([90,400,990,y_end+30],radius=40,fill=(9,7,26,165),outline=GOLD2+(120,),width=2)
        parts=[(pn,0.0,'fade'),(tl,0.0,'pop'),(labl,0.3,'rise')]
    elif k=='cta':
        em=emblem(170); lay=Image.new('RGBA',(W,H),(0,0,0,0))
        glow=Image.new('RGBA',(W,H),(0,0,0,0)); dg=ImageDraw.Draw(glow); dg.ellipse([W/2-170,450-170,W/2+170,450+170],fill=(226,190,120,90)); glow=glow.filter(ImageFilter.GaussianBlur(60))
        lay=Image.alpha_composite(lay,glow); lay.alpha_composite(em,(W//2-85,450-85))
        d=ImageDraw.Draw(lay); d.text((W/2,580),'K U N D L I   R E P O R T S',font=sans(30,'SemiBold'),fill=GOLD+(240,),anchor='mm')
        f=serif(124,'Bold'); lines=s['head'].split('\n'); tl,yend=gold_text_layer(lines,f,128,top=660)
        btn=Image.new('RGBA',(W,H),(0,0,0,0)); db=ImageDraw.Draw(btn)
        divider(db,yend+36,300)
        fb=sans(42,'SemiBold'); txt=s['sub']; tw=db.textlength(txt,font=fb)
        by=yend+130
        db.rounded_rectangle([W/2-tw/2-46,by-48,W/2+tw/2+46,by+48],radius=48,fill=(232,196,130,255))
        db.text((W/2,by+2),txt,font=fb,fill=(20,12,34,255),anchor='mm')
        db.text((W/2,by+120),'Astrology is for guidance and self-reflection.',font=sans(27,'Medium'),fill=(255,250,238,245,),anchor='mm',stroke_width=1,stroke_fill=(6,4,18,230))
        db.text((W/2,by+156),'Reports are computer-generated; no outcome is guaranteed.',font=sans(27,'Medium'),fill=(255,250,238,245,),anchor='mm',stroke_width=1,stroke_fill=(6,4,18,230))
        parts=[(lay,0.0,'fade'),(tl,0.1,'rise'),(btn,0.4,'rise')]
    return parts
def apply_anim(layer,lt,start,mode):
    p=ease((lt-start)/0.55)
    if p<=0: return None,0
    if mode=='fade': return layer,p
    if mode=='pop':
        p=ease((lt-start)/0.35); sc=1.0+0.06*(1-ease(lt/1.2))
        if abs(sc-1)>0.002:
            lw=int(W*sc); lhh=int(H*sc); l2=layer.resize((lw,lhh),Image.BICUBIC).crop(((lw-W)//2,(lhh-H)//2,(lw-W)//2+W,(lhh-H)//2+H))
            return l2,max(p,0.999 if lt<0.05 else p)
        return layer,p
    if mode in('rise','slide','zoomcard'):
        off=int((1-p)*(40 if mode=='rise' else 0)); offx=int((1-p)*-60) if mode=='slide' else 0
        if mode=='zoomcard':
            off=int((1-p)*60)
        l2=Image.new('RGBA',(W,H),(0,0,0,0)); l2.alpha_composite(layer,(offx,off) if (offx or off) else (0,0)) if True else None
        return l2,p
    return layer,p
def blend_alpha(base,layer,a):
    if a>=0.999: base.alpha_composite(layer); return
    l=layer.copy(); al=l.split()[3].point(lambda v:int(v*a)); l.putalpha(al); base.alpha_composite(l)
# ---------- subtitles ----------
REPL=[("nine ninety-nine rupees","₹999"),("fourteen ninety-nine rupees","₹1,499"),("five forty-nine rupees","₹549"),("three ninety-nine rupees","₹399"),("two ninety-nine rupees","₹299"),("two forty-nine rupees","₹249"),("one ninety-nine rupees","₹199"),
      ("hundred-and-twenty-year","120-year"),("a hundred and twenty years","120 years"),("a hundred and twenty pages","120 pages"),("fifty-four","54"),("twenty-seven","27"),("twenty-four hours","24 hours"),("sixteen","16"),("twelve","12")]
def chunks_for(scene,words,vo):
    toks=[[w[0],w[0]+w[1],w[2]] for w in words]
    # merge replacements
    i=0; out=[]
    while i<len(toks):
        done=False
        for k,v in REPL:
            kw=k.split(' '); n=len(kw)
            seq=' '.join(t[2] for t in toks[i:i+n]).lower()
            if seq==k.lower():
                out.append([toks[i][0],toks[i+n-1][1],v]); i+=n; done=True; break
        if not done: out.append(toks[i]); i+=1
    # punctuation from vo
    pos=0; low=vo.lower()
    for t in out:
        j=low.find(t[2].lower(),pos)
        if j>=0:
            e=j+len(t[2]); 
            while e<len(vo) and vo[e] in ".,:?!'’": e+=1
            t.append(vo[j:e].replace(t[2],t[2]) if t[2] not in [v for _,v in REPL] else t[2]+vo[j+len(t[2]):e]); pos=e
        else: t.append(t[2])
    # display text keep punctuation except trailing commas/periods visual: keep ? and :
    ch=[];cur=[]
    for t in out:
        cur.append(t)
        brk=t[3][-1:] in '.,:?!' or len(cur)>=4
        if brk: ch.append(cur); cur=[]
    if cur: ch.append(cur)
    return ch
def sub_layer(chunk,lt):
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay); f=sans(50,'Bold')
    words=[t[3].rstrip('.,') for t in chunk]
    widths=[d.textlength(w+' ',font=f) for w in words]; tot=sum(widths)-d.textlength(' ',font=f)
    fsz=50
    while tot>800 and fsz>38:
        fsz-=2; f=sans(fsz,'Bold'); widths=[d.textlength(w+' ',font=f) for w in words]; tot=sum(widths)-d.textlength(' ',font=f)
    y=1352; x=W/2-tot/2
    d.rounded_rectangle([x-30,y-44,x+tot+30,y+44],radius=26,fill=(9,7,26,175))
    for w,wd,t in zip(words,widths,chunk):
        on=t[0]<=lt+0.02
        col=(246,214,140,255) if (t[0]<=lt<t[1]+0.08) else (IVORY+(255,) if on else IVORY+(150,))
        d.text((x,y+1),w,font=f,fill=col,anchor='lm'); x+=wd
    return lay
# ---------- audio ----------
SR=48000
def build_audio(R,timeline,total,td):
    N=int((total+0.5)*SR)
    voice=np.zeros(N,np.float32)
    import wave
    for i,tl in enumerate(timeline):
        w=wave.open(f'{td}/s{i}.wav'); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
        a=int(tl['trim']*SR); b=a+int(tl['speech']*SR); x=x[a:b]
        fade=int(0.02*SR); x[-fade:]*=np.linspace(1,0,fade)
        st=int(tl['vo_at']*SR); voice[st:st+len(x)]+=x[:N-st]
    rng=np.random.default_rng(7); t=np.arange(N)/SR
    sa=138.59  # C#3
    L=np.zeros(N,np.float32); Rr=np.zeros(N,np.float32)
    # tanpura plucks: Pa(low) Sa' Sa' Sa
    pat=[sa*0.75,sa*2,sa*2,sa]; per=1.15; k=0; tp=0.0
    while tp<total+0.5:
        f0=pat[k%4]; st=int(tp*SR); ln=min(N-st,int(4.5*SR)); tt=np.arange(ln)/SR
        env=(1-np.exp(-tt/0.012))*np.exp(-tt/1.9)
        sig=np.zeros(ln,np.float32)
        for h in range(1,14):
            amp=(1/h**1.1)*(0.6+0.4*math.sin(h*1.7)); ph=rng.random()*6.28
            shimmer=1+0.35*np.sin(2*np.pi*(0.6+h*0.13)*tt+ph)
            sig+=amp*shimmer*np.sin(2*np.pi*f0*h*(1+0.0004*rng.standard_normal())*tt+ph)
        sig*=env*0.05; pan=0.35+0.3*(k%4)/3
        L[st:st+ln]+=sig*(1-pan); Rr[st:st+ln]+=sig*pan
        tp+=per; k+=1
    # pad: Sa Pa Sa' Ga'(maj3) soft sines with slow swell
    for f,amp in [(sa,0.05),(sa*1.5,0.035),(sa*2,0.03),(sa*2.52,0.015),(sa*3,0.012)]:
        lfo=0.75+0.25*np.sin(2*np.pi*0.07*t+f)
        L+=amp*lfo*np.sin(2*np.pi*f*0.999*t); Rr+=amp*lfo*np.sin(2*np.pi*f*1.001*t+0.5)
    fade_in=np.clip(t/1.2,0,1); fade_out=np.clip((total+0.3-t)/1.5,0,1)
    # chimes at scene starts
    notes=[sa*8,sa*12,sa*10.08,sa*8*1.5]
    for i,tl in enumerate(timeline):
        st=int(max(0,tl['start']-0.12)*SR) if i>0 else int(0.02*SR); f0=notes[i%len(notes)]
        ln=min(N-st,int(3*SR)); tt=np.arange(ln)/SR
        c=sum(a*np.sin(2*np.pi*f0*r*tt)*np.exp(-tt/(1.4/r**0.5)) for r,a in [(1,1),(2.0,0.25),(2.76,0.18),(5.4,0.05)])
        c*=(1-np.exp(-tt/0.004))*0.06
        L[st:st+ln]+=c*0.9; Rr[st:st+ln]+=c*1.1
    # soft low-pass + reverb
    def lp(x,a=0.22):
        y=np.empty_like(x); acc=0.0
        # vectorised one-pole via lfilter-like cumulative approach (use FFT filter)
        X=np.fft.rfft(x); fr=np.fft.rfftfreq(len(x),1/SR); X*=1/np.sqrt(1+(fr/5200)**4); return np.fft.irfft(X,len(x)).astype(np.float32)
    def reverb(x,seed):
        r=np.random.default_rng(seed); ln=int(2.2*SR); ir=r.standard_normal(ln).astype(np.float32)*np.exp(-np.arange(ln)/SR/0.55)
        ir/=np.sqrt((ir**2).sum()); n=len(x)+ln
        y=np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(ir,n),n)[:len(x)]
        return (0.72*x+0.45*y).astype(np.float32)
    L=reverb(lp(L),1); Rr=reverb(lp(Rr),2)
    env=fade_in*fade_out; L*=env; Rr*=env
    # ducking from voice envelope
    v=np.abs(voice); win=int(0.05*SR); ker=np.ones(win)/win
    def mavg(x,n):
        c=np.concatenate([[0],np.cumsum(x,dtype=np.float64)]); h=n//2
        idx=np.arange(len(x)); lo=np.clip(idx-h,0,len(x)); hi=np.clip(idx-h+n,0,len(x))
        return ((c[hi]-c[lo])/n).astype(np.float32)
    ve=mavg(v,win); ve=mavg((ve>0.01).astype(np.float32),int(0.35*SR))
    duck=1-0.55*np.clip(ve,0,1)
    L*=duck; Rr*=duck
    mus_gain=0.55
    outL=voice*1.0+L*mus_gain; outR=voice*1.0+Rr*mus_gain
    st=np.stack([outL,outR],1); st/=max(1e-6,np.abs(st).max())/0.7
    import wave as wv
    w=wv.open(f'{td}/premix.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes()); w.close()
    # two-pass loudnorm
    r=subprocess.run(['ffmpeg','-hide_banner','-i',f'{td}/premix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
    js=json.loads(r[r.rfind('{'):r.rfind('}')+1])
    af=f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true"
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'{td}/premix.wav','-af',af,'-ar','48000',f'{td}/mix.wav'],check=True)
# ---------- voice (edge-tts with retry/backoff) ----------
async def _tts_once(text, mp3):
    import edge_tts
    c = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH, boundary='WordBoundary')
    words = []
    with open(mp3, 'wb') as f:
        async for ch in c.stream():
            if ch['type'] == 'audio': f.write(ch['data'])
            elif ch['type'] == 'WordBoundary': words.append((ch['offset'] / 1e7, ch['duration'] / 1e7, ch['text']))
    if not words or os.path.getsize(mp3) < 2000: raise RuntimeError('empty TTS response')
    return words
def synth_voice(scenes, td, attempts=10):
    meta = []
    for i, s in enumerate(scenes):
        mp3 = f'{td}/s{i}.mp3'
        for a in range(attempts):
            try:
                if i: time.sleep(0.6)
                w = asyncio.run(_tts_once(s['vo'], mp3)); break
            except Exception as e:
                wait = min(45, 2 * 2 ** a) + random.random() * 2
                print(f'  tts retry scene {i} attempt {a+1}: {e!r}; waiting {wait:.0f}s', flush=True); time.sleep(wait)
        else:
            raise RuntimeError(f'edge-tts failed for scene {i} after {attempts} attempts')
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', mp3, '-ar', '48000', '-ac', '1', f'{td}/s{i}.wav'], check=True)
        meta.append(dict(words=w))
    return meta
# ---------- main render ----------
def load_shots(scenes):
    shots = {}
    for s in scenes:
        for key in (s.get('shot'), s.get('page')):
            if key and key not in shots:
                shots[key] = Image.open(os.path.join(ASSETS, 'shots', SHOT_FILES[key])).convert('RGB')
    return shots
def render(entry, od):
    os.makedirs(od, exist_ok=True)
    td = os.path.join(od, 'work'); os.makedirs(td, exist_ok=True)
    slug = f"day-{entry['day']:03d}"
    sc = [dict(s) for s in entry['scenes']]
    t0 = time.time()
    meta = synth_voice(sc, td)
    print(f'  voice ready in {time.time()-t0:.1f}s', flush=True)
    shots = load_shots(sc)
    LEAD, TAIL = 0.10, 0.18
    t = 0; timeline = []
    for i, (s, m) in enumerate(zip(sc, meta)):
        a = m['words'][0][0]; b = m['words'][-1][0] + m['words'][-1][1]
        lead = 0.08 if i == 0 else LEAD
        dur = lead + (b - a) + TAIL + (0.9 if i == len(sc) - 1 else 0)
        s['_dur'] = dur
        timeline.append(dict(start=t, dur=dur, vo_at=t + lead, trim=max(0, a - 0.03), speech=b - a + 0.12,
                             words=[(w[0] - a + lead, w[1], w[2]) for w in m['words']]))
        t += dur
    if t < MIN_SECONDS:  # hold the closing CTA card a little longer so every Reel is >= MIN_SECONDS
        extra = MIN_SECONDS - t; timeline[-1]['dur'] += extra; sc[-1]['_dur'] += extra; t = MIN_SECONDS
    total = t
    bgs = [prep_bg(s['bg']) for s in sc]
    built = [build_scene(s, shots) for s in sc]
    subs = [(chunks_for(s, [(w[0], w[1], w[2]) for w in tl['words']], s['vo']) if s['kind'] not in ('hook', 'cta') else [])
            for s, tl in zip(sc, timeline)]
    ov = grad_overlay(); wm = watermark()
    nfr = int(round(total * FPS))
    build_audio(None, timeline, total, td)
    out_mp4 = os.path.join(od, 'reel.mp4')
    ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', f'{td}/mix.wav', '-c:v', 'libx264', '-preset', os.environ.get('X264_PRESET', 'medium'), '-crf', '18',
                           '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-level', '4.1', '-g', '60', '-c:a', 'aac', '-b:a', '192k',
                           '-ar', '48000', '-ac', '2', '-movflags', '+faststart', '-shortest', out_mp4], stdin=subprocess.PIPE)
    XF = 0.35
    seed = zlib.crc32(slug.encode())
    def scene_frame(i, lt):
        s = sc[i]; tl = timeline[i]
        fr = kenburns(bgs[i], lt, tl['dur'] + XF, seed + i).convert('RGBA')
        fr.alpha_composite(ov); fr.alpha_composite(stars_layer(tl['start'] + lt))
        if s['kind'] == 'phone':
            px, py, pw, ph, sim = s['_phone']; fa = ease(lt / 0.5)
            win = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            maxs = max(0, sim.height - ph)
            p = min(1, max(0, (lt - 0.9) / max(0.5, tl['dur'] - 1.8))); p = 0.5 - 0.5 * math.cos(math.pi * p)
            off = int(p * min(maxs, int(sim.height * 0.40)))
            crop = sim.crop((0, off, pw, off + ph)).convert('RGBA')
            m = Image.new('L', (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=42, fill=255); crop.putalpha(m)
            win.alpha_composite(s['_phoneframe']); win.alpha_composite(crop, (px, py))
            yo = int((1 - fa) * 60); w2 = Image.new('RGBA', (W, H), (0, 0, 0, 0)); w2.alpha_composite(win, (0, yo)); blend_alpha(fr, w2, fa)
        for lay, st, mode in built[i]:
            l2, a = apply_anim(lay, lt, st, mode)
            if l2 is not None and a > 0: blend_alpha(fr, l2, a)
        cur = None
        for ch in subs[i]:
            if ch[0][0] - 0.05 <= lt: cur = ch
        if cur is not None and lt < tl['dur'] - 0.05: fr.alpha_composite(sub_layer(cur, lt))
        return fr
    def frame_bytes(n):
        T = n / FPS
        i = max(k for k in range(len(sc)) if timeline[k]['start'] <= T + 1e-9)
        lt = T - timeline[i]['start']
        fr = scene_frame(i, lt)
        if i + 1 < len(sc):
            rem = timeline[i]['dur'] - lt
            if rem < XF:
                nx = scene_frame(i + 1, 0.0); a = 1 - rem / XF; a = 0.5 - 0.5 * math.cos(math.pi * a)
                fr = Image.blend(fr, nx, a * 0.85)
        fr.alpha_composite(wm)
        return fr.convert('RGB').tobytes()
    global _FRAME_FN
    _FRAME_FN = frame_bytes
    workers = int(os.environ.get('RENDER_WORKERS', os.cpu_count() or 2))
    if workers > 1:
        import multiprocessing as mp
        with mp.get_context('fork').Pool(workers) as pool:
            for buf in pool.imap(_frame_worker, range(nfr), chunksize=3):
                ff.stdin.write(buf)
    else:
        for n in range(nfr): ff.stdin.write(frame_bytes(n))
    ff.stdin.close()
    if ff.wait() != 0: raise RuntimeError('ffmpeg encode failed')
    make_cover(entry, os.path.join(od, 'cover.jpg'))
    with open(os.path.join(od, 'caption.txt'), 'w', encoding='utf-8') as f: f.write(entry['caption'].strip() + '\n')
    info = dict(day=entry['day'], pillar=entry['pillar'], hook=entry['hook'], duration=round(total, 2),
                render_seconds=round(time.time() - t0, 1))
    json.dump(info, open(os.path.join(od, 'info.json'), 'w'), indent=1)
    print(f"  {slug} rendered: {total:.2f}s of video in {time.time()-t0:.1f}s", flush=True)
    return info
_FRAME_FN = None
def _frame_worker(n): return _FRAME_FN(n)
def make_cover(entry, path):
    bg = prep_bg(entry.get('cover_bg') or entry['scenes'][0]['bg'])
    fr = kenburns(bg, 0, 1, 1).convert('RGBA')
    fr.alpha_composite(grad_overlay(0.5, 0.55, 0.32))
    pn = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(pn).rounded_rectangle([90, 610, 990, 1310], radius=40, fill=(9, 7, 26, 150), outline=GOLD2 + (170,), width=3)
    fr.alpha_composite(pn.filter(ImageFilter.GaussianBlur(1)))
    em = emblem(96); fr.alpha_composite(em, (W // 2 - 48, 660))
    d = ImageDraw.Draw(fr)
    kick = entry.get('cover_kicker') or entry['pillar'].upper()
    d.text((W / 2, 800), ' '.join(kick), font=sans(30 if len(kick) < 18 else 24, 'SemiBold'), fill=GOLD + (255,), anchor='mm')
    title = entry['cover_title']; lines = title.split('\n')
    longest = max(len(x) for x in lines)
    size = 128 if longest <= 12 else (108 if longest <= 15 else 92)
    f = serif(size, 'Bold'); lh = int(size * 1.03)
    top = 850 if len(lines) <= 2 else 830
    tl, yend = gold_text_layer(lines, f, lh, top=top); fr.alpha_composite(tl)
    d = ImageDraw.Draw(fr); divider(d, yend + 30, 280)
    sub = entry.get('cover_sub', '')
    if sub:
        fs = sans(38, 'Medium')
        while d.textlength(sub, font=fs) > 840 and fs.size > 26: fs = sans(fs.size - 2, 'Medium')
        d.text((W / 2, yend + 90), sub, font=fs, fill=IVORY + (245,), anchor='mm')
    fr.alpha_composite(watermark())
    fr.convert('RGB').save(path, quality=93)
def load_entry(day):
    data = json.load(open(DATA, encoding='utf-8'))
    for e in data:
        if e['day'] == day: return e
    raise SystemExit(f'day {day} not found in {DATA}')
if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--day', type=int, required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    render(load_entry(a.day), a.out)
