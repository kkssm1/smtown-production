#!/usr/bin/env python3
"""SM town kinetic typo reels v2 — design-upgraded, 1080x1920 (Reels + Naver Clip)."""
import math, subprocess, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W,H=1080,1920; FPS=30; DUR=16.0; N=int(FPS*DUR)
BG=(10,15,24); INK=(243,237,227); MUT=(166,162,152); ACC=(199,154,84)
ACC2=(224,188,120); LINE=(56,63,76); CARD=(19,26,39); CARD2=(24,33,49)
B="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
R="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
SB="/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
def F(p,s): return ImageFont.truetype(p,max(8,int(s)))
def clamp(x,a=0,b=1): return max(a,min(b,x))
def eo(x): x=clamp(x); return 1-(1-x)**3
def eio(x): x=clamp(x); return 3*x*x-2*x*x*x
def eb(x):
    x=clamp(x); c=1.70158; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def seg(t,a,b): return clamp((t-a)/(b-a))
def lerp(a,b,x): return a+(b-a)*x
def mix(c1,c2,x): return tuple(int(lerp(a,b,x)) for a,b in zip(c1,c2))

# ---------- precomputed atmosphere: gradient + glow + grain + vignette ----------
def make_bg():
    img=Image.new("RGB",(W,H),BG)
    px=img.load()
    for y in range(H):
        k=y/H
        c=mix((13,19,31),(7,11,18),k)
        for x in range(0,W,4):
            for dx in range(4): px[x+dx,y]=c
    # warm glow upper-right + cool glow lower-left
    glow=Image.new("RGB",(W,H),(0,0,0)); gd=ImageDraw.Draw(glow)
    gd.ellipse((W-720,-420,W+420,720),fill=(34,26,12))
    gd.ellipse((-520,H-760,420,H+300),fill=(10,26,34))
    glow=glow.filter(ImageFilter.GaussianBlur(180))
    img=ImageChops.add(img,glow)
    # ledger vertical hairlines (very faint)
    d=ImageDraw.Draw(img,"RGBA")
    for x in (80,W-80):
        d.line((x,180,x,1560),fill=(255,255,255,14),width=1)
    # grain
    rnd=random.Random(20261217)
    grain=Image.new("L",(W,H),0); gp=grain.load()
    for _ in range(26000):
        gp[rnd.randrange(W),rnd.randrange(H)]=rnd.randrange(10,42)
    img=ImageChops.add(img,Image.merge("RGB",(grain,grain,grain)))
    # vignette
    vig=Image.new("L",(W,H),0); vd=ImageDraw.Draw(vig)
    vd.ellipse((-W*0.35,-H*0.22,W*1.35,H*1.22),fill=255)
    vig=vig.filter(ImageFilter.GaussianBlur(220))
    dark=Image.new("RGB",(W,H),(4,6,10))
    img=Image.composite(img,dark,vig.point(lambda v:int(120+v*0.53)))
    return img
BGIMG=make_bg()

def text(d,xy,s,font,fill=INK,anchor="la",spacing=8):
    d.text(xy,s,font=font,fill=fill,anchor=anchor,spacing=spacing)
def tw(d,s,font): return d.textbbox((0,0),s,font=font)[2]

def rolling(img,cx,y,old,new,p,size=300,color=ACC,suffix=""):
    d=ImageDraw.Draw(img); font=F(B,size)
    dw=int(size*0.62); dotw=int(size*0.34)
    def chw(ch): return dotw if ch in ".," else dw
    suf_w=tw(d,suffix,F(B,int(size*0.42)))+16 if suffix else 0
    total=sum(chw(c) for c in new)+suf_w
    x=cx-total//2; old=old.rjust(len(new))
    for oc,nc in zip(old,new):
        w=chw(nc)
        if oc==nc or not nc.isdigit():
            d.text((x+w//2,y),nc,font=font,fill=color,anchor="ma")
        else:
            strip=Image.new("RGBA",(w,int(size*1.30)),(0,0,0,0)); sd=ImageDraw.Draw(strip)
            # pass through intermediate digits for slot feel
            seq=[oc]+[str((int(oc)+i)%10) for i in range(1,4)]+[nc]
            step=int(size*1.30); off=eo(p)*step*(len(seq)-1)
            for i,ch in enumerate(seq):
                sd.text((w//2,i*step-off),ch,font=font,fill=color,anchor="ma")
            img.paste(strip,(int(x),int(y)),strip)
        x+=w
    if suffix:
        d.text((x+14,y+size*0.52),suffix,font=F(B,int(size*0.42)),fill=INK,anchor="la")
    return total

def ghost(img,s,x,y,size,alpha=26):
    layer=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(layer)
    d.text((x,y),s,font=F(B,size),fill=(243,237,227,alpha),anchor="ma",stroke_width=2,stroke_fill=(243,237,227,alpha+14))
    img.paste(Image.alpha_composite(img.convert("RGBA"),layer).convert("RGB"),(0,0))

def rings(img,cx,cy,r,p,color=ACC):
    layer=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(layer)
    for i in range(3):
        rr=r+i*86+math.sin(p*math.pi)*10
        a=int(70-i*20)
        d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),outline=color+(a,),width=2)
    img.paste(Image.alpha_composite(img.convert("RGBA"),layer).convert("RGB"),(0,0))

def base(t,scene_idx):
    img=BGIMG.copy(); d=ImageDraw.Draw(img,"RGBA")
    text(d,(80,88),"SM town",F(B,42),INK)
    # gold dot signature
    d.ellipse((252,104,268,120),fill=ACC)
    text(d,(W-80,94),"2026.12.17",F(R,34),MUT,anchor="ra")
    d.line((80,156,W-80,156),fill=LINE,width=2)
    # scene index ticks top-right area under masthead
    for i in range(5):
        x=W-80-(4-i)*34
        c=ACC if i==scene_idx else LINE
        d.rounded_rectangle((x,178,x+22,186),radius=4,fill=c)
    # progress + footer (above platform UI safe zone)
    d.line((80,1608,W-80,1608),fill=LINE,width=3)
    d.line((80,1608,80+(W-160)*clamp(t/DUR),1608),fill=ACC,width=5)
    text(d,(80,1634),"생활 · 혜택 · 트렌드 노트",F(R,34),MUT)
    text(d,(W-80,1634),f"0{scene_idx+1} / 05",F(R,34),MUT,anchor="ra")
    return img

def eyebrow(d,x,y,s,p):
    e=eo(p)
    d.rectangle((x,y+10,x+34*e,y+16),fill=ACC)
    text(d,(x+52-(1-e)*30,y-14),s,F(SB,46),(ACC2[0],ACC2[1],ACC2[2],int(255*e)))

def slam_line(d,x,y,s,p,size):
    """Letter-by-letter stagger rise with mask feel."""
    cx=x
    for i,ch in enumerate(s):
        q=eb(seg(p,0,1)) if False else eb(clamp(p*1.5-i*0.09))
        if q<=0:
            cx+=tw(d,ch,F(B,size)); continue
        yy=y+(1-q)*70
        alpha=int(255*clamp(q*1.4))
        text(d,(cx,yy),ch,F(B,size),(INK[0],INK[1],INK[2],alpha))
        cx+=tw(d,ch,F(B,size))

# ---------------- scenes ----------------
def s_hook(img,t):
    d=ImageDraw.Draw(img,"RGBA")
    ghost(img,"18",880,210,560,20)
    # tilted calendar page behind, slides in
    p=eo(seg(t,0.05,0.8))
    cal=Image.new("RGBA",(520,640),(0,0,0,0)); cd=ImageDraw.Draw(cal)
    cd.rounded_rectangle((6,6,514,634),radius=30,fill=CARD2+(235,),outline=LINE+(255,),width=2)
    cd.rectangle((6,6,514,120),fill=(30,40,58,255))
    for gx in (90,260,430):
        cd.ellipse((gx-16,44,gx+16,76),fill=BG+(255,),outline=ACC+(255,),width=5)
    text(cd,(260,190),"12월",F(B,64),MUT,anchor="ma")
    text(cd,(260,280),"18",F(B,240),INK,anchor="ma")
    text(cd,(260,515),"마감일",F(R,46),MUT,anchor="ma")
    cal=cal.resize((390,480)).rotate(6,expand=True,resample=Image.BICUBIC)
    img.paste(cal,(int(lerp(820,618,p)),int(lerp(1180,1095,p))),cal)
    d=ImageDraw.Draw(img,"RGBA")
    eyebrow(d,80,268,"연말정산 미리보기",seg(t,0,0.5))
    slam_line(d,76,368,"내일이면",seg(t,0.15,1.0),176)
    slam_line(d,76,560,"못 봅니다",seg(t,0.45,1.3),196)
    u=eo(seg(t,1.05,1.6)); d.rectangle((82,824,82+560*u,838),fill=ACC)
    text(d,(80,890),"마감",F(B,56),MUT)
    rolling(img,585,862,"12.17","12.18",seg(t,1.3,2.25),size=205,color=ACC)
    f=eo(seg(t,2.0,2.5))
    text(d,(80,1150),"환급액, 오늘 먼저 확인하세요",F(R,54),(INK[0],INK[1],INK[2],int(255*f)))

def s_number(img,t):
    lt=t-2.9; d=ImageDraw.Draw(img,"RGBA")
    rings(img,W//2,640,330,seg(lt,0.2,1.4))
    eyebrow(d,80,268,"핵심 숫자 하나",seg(lt,0,0.5))
    rolling(img,W//2,470,"12.17","12.18",seg(lt,0.3,1.35),size=305,color=ACC)
    # underline sweep under number
    u=eo(seg(lt,1.25,1.75)); d.rectangle((W//2-330*u,860,W//2+330*u,872),fill=ACC)
    lines=[("연말정산 미리보기","12월 18일까지"),("탄소중립포인트 2배","12월 20일까지"),("놓치면","다시 열리지 않습니다")]
    for i,(a,b) in enumerate(lines):
        p=eo(seg(lt,1.5+i*0.3,2.0+i*0.3)); y=980+i*178
        if p<=0: continue
        x=80-(1-p)*80
        d.line((80,y-30,W-80,y-30),fill=LINE,width=2)
        d.ellipse((x,y+16,x+14,y+30),fill=ACC)
        text(d,(x+40,y),a,F(B,56),(INK[0],INK[1],INK[2],int(255*p)))
        text(d,(W-80,y+6),b,F(R,48),(MUT[0],MUT[1],MUT[2],int(255*p)),anchor="ra")

def s_money(img,t):
    lt=t-6.2; d=ImageDraw.Draw(img,"RGBA")
    ghost(img,"₩",860,180,520,18)
    eyebrow(d,80,268,"텀블러 한 번에",seg(lt,0,0.5))
    rolling(img,450,420,"300","600",seg(lt,0.35,1.5),size=335,color=ACC,suffix="원")
    # coin stack: abstract gold-rim circles dropping in
    for i in range(4):
        p=eb(seg(lt,0.9+i*0.22,1.5+i*0.22))
        if p<=0: continue
        cx,cy=918,760-i*64-(1-p)*260
        d.ellipse((cx-66,cy-30,cx+66,cy+30),fill=(38,30,16,255),outline=ACC,width=4)
        d.ellipse((cx-66,cy-38,cx+66,cy+22),fill=(52,41,20,255),outline=ACC2,width=3)
    p=eb(seg(lt,1.5,2.05)); s=int(lerp(60,122,p))
    text(d,(80,880),"2배 적립",F(B,s),INK)
    u=eo(seg(lt,1.95,2.4)); d.rectangle((82,1046,82+430*u,1058),fill=ACC)
    rows=[("기간","12월 20일까지"),("조건","텀블러 이용 인증"),("주의","예산 소진 시 조기 종료")]
    for i,(a,b) in enumerate(rows):
        q=eo(seg(lt,2.15+i*0.26,2.6+i*0.26)); y=1130+i*132
        if q<=0: continue
        x=80-(1-q)*70
        text(d,(x,y),a,F(B,50),MUT); text(d,(x+220,y),b,F(R,50),INK)

def s_check(img,t):
    lt=t-9.6; d=ImageDraw.Draw(img,"RGBA")
    eyebrow(d,80,268,"오늘 할 일",seg(lt,0,0.5))
    items=[("미리보기에서","환급액 확인"),("텀블러 챙겨","600원 적립"),("이 영상","저장해두기")]
    for i,(a,b) in enumerate(items):
        p=eo(seg(lt,0.4+i*0.45,1.05+i*0.45)); y=470+i*330
        if p<=0: continue
        x=lerp(-220,80,p)
        # soft shadow
        sh=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh)
        sd.rounded_rectangle((x+10,y+16,W-70,y+266),radius=32,fill=(0,0,0,110))
        sh=sh.filter(ImageFilter.GaussianBlur(18))
        img.paste(Image.alpha_composite(img.convert("RGBA"),sh).convert("RGB"),(0,0))
        d=ImageDraw.Draw(img,"RGBA")
        d.rounded_rectangle((x,y,W-80,y+250),radius=32,fill=CARD,outline=LINE,width=2)
        d.rectangle((x,y+36,x+6,y+214),fill=ACC)
        # number pop
        q=eb(seg(lt,0.65+i*0.45,1.2+i*0.45)); r=int(54*clamp(q))
        cx,cy=int(x+118),int(y+125)
        if r>4:
            d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=ACC)
            if r>32: text(d,(cx,cy-42),str(i+1),F(B,66),BG,anchor="ma")
        text(d,(x+220,y+52),a,F(B,58),INK)
        text(d,(x+220,y+134),b,F(R,52),MUT)
        # drawn check stroke
        cp=eo(seg(lt,1.15+i*0.45,1.55+i*0.45))
        if cp>0:
            bx,by=W-190,y+125
            pts=[(bx-34,by),(bx-8,by+28),(bx+42,by-36)]
            if cp<0.4:
                k=cp/0.4; d.line((pts[0][0],pts[0][1],lerp(pts[0][0],pts[1][0],k),lerp(pts[0][1],pts[1][1],k)),fill=ACC,width=11)
            else:
                k=(cp-0.4)/0.6
                d.line((pts[0],pts[1]),fill=ACC,width=11)
                d.line((pts[1][0],pts[1][1],lerp(pts[1][0],pts[2][0],k),lerp(pts[1][1],pts[2][1],k)),fill=ACC,width=11)

def s_cta(img,t):
    lt=t-12.9; d=ImageDraw.Draw(img,"RGBA")
    ghost(img,"SAVE",540,240,300,16)
    # bookmark ribbon drawing in, right side
    p=eo(seg(lt,0.2,1.0))
    bx,by=820,430; bh=int(430*p)
    if bh>10:
        d.polygon([(bx,by),(bx+130,by),(bx+130,by+bh),(bx+65,by+bh-64),(bx,by+bh)],fill=ACC)
    slam_line(d,76,400,"저장하고",seg(lt,0.1,0.95),184)
    slam_line(d,76,610,"내일 전에",seg(lt,0.5,1.35),168)
    u=eo(seg(lt,1.2,1.75)); d.rectangle((82,850,82+620*u,864),fill=ACC)
    f=eo(seg(lt,1.5,2.05))
    text(d,(80,940),"12.18  연말정산 미리보기",F(B,58),(INK[0],INK[1],INK[2],int(255*f)))
    text(d,(80,1042),"12.20  탄소포인트 2배",F(R,54),(MUT[0],MUT[1],MUT[2],int(255*f)))
    if lt>1.95:
        rolling(img,400,1160,"12.17","12.18",seg(lt,1.95,2.7),size=150,color=ACC)

SCENES=[(0.0,s_hook),(2.9,s_number),(6.2,s_money),(9.6,s_check),(12.9,s_cta)]
def scene_frame(t,idx):
    img=base(t,idx); SCENES[idx][1](img,t); return img
def frame(t):
    idx=max(i for i,(st,_) in enumerate(SCENES) if t>=st)
    img=scene_frame(t,idx)
    # 0.28s morph-ish crossfade+rise into next scene
    if idx+1<len(SCENES):
        nxt=SCENES[idx+1][0]
        if nxt-0.28<=t<nxt:
            k=eio((t-(nxt-0.28))/0.28)
            nim=scene_frame(t,idx+1)
            img=Image.blend(img,nim,k)
    return img

outdir=os.path.dirname(os.path.abspath(__file__))
# ---- audio: stereo pad progression + synced ticks/pop/chime (synthesized) ----
import wave, struct
sr=44100; dur=DUR
chords=[(110.0,164.81,261.63),(98.0,146.83,246.94),(87.31,130.81,220.0),(110.0,164.81,329.63)]
ticks=[0.15,0.45,1.3,3.2,4.55,6.55,7.7,10.0,10.45,10.9,13.0,14.85]
pops=[10.25,10.7,11.15]
frames=[]
for i in range(int(sr*dur)):
    tt=i/sr
    ci=min(3,int(tt/4.0)); fr=(tt%4.0)/4.0
    nxt=chords[min(3,ci+1)]
    v=0.0
    for j,f0 in enumerate(chords[ci]):
        f=lerp(f0,nxt[j],eio(clamp((fr-0.8)/0.2))) if fr>0.8 else f0
        v+= (0.030-0.006*j)*math.sin(2*math.pi*f*tt)
    v*=0.8+0.2*math.sin(2*math.pi*0.1*tt)
    for tk in ticks:
        dt=tt-tk
        if 0<=dt<0.09: v+=0.13*math.sin(2*math.pi*880*dt)*math.exp(-dt*45)
    for tk in pops:
        dt=tt-tk
        if 0<=dt<0.14: v+=0.16*math.sin(2*math.pi*(520+900*dt)*dt)*math.exp(-dt*30)
    dt=tt-14.9
    if 0<=dt<0.9: v+=0.07*math.sin(2*math.pi*1318.5*dt)*math.exp(-dt*4)
    v*=min(1,tt/0.4)*min(1,(dur-tt)/0.7)
    v=max(-0.9,min(0.9,v))
    frames.append(struct.pack("<hh",int(v*32767),int(v*0.92*32767)))
wav=os.path.join(outdir,"audio.wav")
with wave.open(wav,"wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
    wf.writeframes(b"".join(frames))

mp4=os.path.join(outdir,"kinetic_typo_reels_v2.mp4")
cmd=["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
     "-i",wav,"-c:v","libx264","-pix_fmt","yuv420p","-crf","17","-preset","medium",
     "-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",mp4]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
for i in range(N):
    proc.stdin.write(frame(i/FPS).tobytes())
proc.stdin.close(); proc.wait()
times=[1.2,2.7,5.6,9.2,12.4,15.7]
imgs=[frame(x) for x in times]
imgs[1].save(os.path.join(outdir,"cover.png"))
sheet=Image.new("RGB",(1620,1920),BG)
for i,im in enumerate(imgs):
    sheet.paste(im.resize((540,960)),((i%3)*540,(i//3)*960))
sheet.resize((1080,1280)).save(os.path.join(outdir,"contact_sheet.png"))
print(mp4, os.path.getsize(mp4))
