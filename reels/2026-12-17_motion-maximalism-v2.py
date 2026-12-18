import math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS,DUR=1080,1920,30,13
OUT=os.path.dirname(os.path.abspath(__file__))
B="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
R="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
S="/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
def f(p,s): return ImageFont.truetype(p,s,index=4)
BG=(23,16,31); INK=(251,243,246); MUT=(190,175,190); PINK=(224,80,123)
COLS=[(224,80,123),(183,224,92),(196,166,255),(245,190,90)]
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def clamp(x): return max(0,min(1,x))
def txt(d,xy,s,font,fill,anchor="la",alpha=255):
    d.text(xy,s,font=font,fill=fill+(alpha,),anchor=anchor)
def frame(t):
    img=Image.new("RGB",(W,H),BG)
    # glow
    glow=Image.new("RGB",(W,H),(0,0,0)); gd=ImageDraw.Draw(glow)
    cx,cy=540+120*math.sin(t*.5),760+80*math.cos(t*.4)
    gd.ellipse([cx-520,cy-520,cx+520,cy+520],fill=(55,25,55))
    img=Image.blend(img,Image.blend(img,glow.filter(ImageFilter.GaussianBlur(180)),.8),.7)
    d=ImageDraw.Draw(img,"RGBA")
    # plaid lines drawing
    p=ease((t-6.5)/2)
    if p>0:
        for i,x in enumerate(range(120,1000,110)):
            d.line([(x,240),(x,240+1180*p)],fill=COLS[i%4]+(55,),width=3)
        for i,y in enumerate(range(300,1450,110)):
            d.line([(90,y),(90+900*p,y)],fill=COLS[i%4]+(45,),width=3)
    txt(d,(90,120),"SM town  ·  MOTION NOTE",f(B,30),MUT)
    txt(d,(990,120),f"{min(4,int(t//3.25)+1):02d} / 04",f(B,30),MUT,anchor="ra")
    if t<3.25:
        a=ease(t/.7); y=420-(1-a)*80
        txt(d,(90,y),"전부 바꾸지",f(B,118),INK,alpha=int(255*a))
        txt(d,(90,y+145),"않아도 됩니다",f(B,118),INK,alpha=int(255*a))
        s=ease((t-1)/.8); txt(d,(90,820),"한 점만, 선명하게.",f(S,58),PINK,alpha=int(255*s))
        # big 1
        sc=ease((t-.5)/1); size=int(180+260*sc)
        txt(d,(820,1030),"1",f(B,size),INK,anchor="mm",alpha=int(255*sc))
        txt(d,(820,1280),"점",f(B,72),PINK,anchor="mm",alpha=int(255*sc))
    elif t<6.5:
        u=t-3.25; txt(d,(90,330),"2027 컬러",f(B,96),INK)
        words=[("로열베리","+245%"),("라임","+623%"),("라일락","+101%")]
        for i,(w,v) in enumerate(words):
            a=ease((u-i*.55)/.6); x=90-(1-a)*120; y=560+i*230
            d.ellipse([x,y+18,x+54,y+72],fill=COLS[i]+(255,))
            txt(d,(x+90,y),w,f(B,82),INK,alpha=int(255*a))
            txt(d,(990,y+8),v,f(B,64),COLS[i],anchor="ra",alpha=int(255*a))
            d.line([(90,y+150),(990,y+150)],fill=(251,243,246,70),width=2)
        txt(d,(90,1350),"숫자는 방향, 선택은 한 점",f(R,48),MUT)
    elif t<9.75:
        u=t-6.5; txt(d,(90,330),"무채색 위에",f(B,104),INK)
        txt(d,(90,465),"플레이드 한 겹",f(B,104),INK)
        a=ease((u-1)/.8)
        txt(d,(90,1080),"베이스는 조용하게",f(B,58),INK,alpha=int(255*a))
        txt(d,(90,1180),"포인트는 단 하나만",f(B,58),PINK,alpha=int(255*a))
    else:
        u=t-9.75; a=ease(u/.7)
        txt(d,(540,520),"저장해두고",f(B,104),INK,anchor="ma",alpha=int(255*a))
        txt(d,(540,650),"코디 전에 보세요",f(B,88),INK,anchor="ma",alpha=int(255*a))
        # bookmark ribbon draw
        p=ease((u-.8)/1); x=540; y=900
        d.line([(x-70,y),(x-70,y+260*p),(x,y+190*p),(x+70,y+260*p),(x+70,y)],fill=PINK+(255,),width=14,joint="curve")
        txt(d,(540,1320),"자세한 글은 프로필 링크에서",f(R,48),MUT,anchor="ma")
    d.line([(90,1520),(990,1520)],fill=(251,243,246,80),width=2)
    txt(d,(90,1550),"맥시멀리즘 한 점 코디",f(R,42),MUT)
    # grain
    arr=np.array(img).astype(np.int16); noise=np.random.default_rng(int(t*30)).normal(0,5,arr.shape[:2])[...,None]
    return Image.fromarray(np.clip(arr+noise,0,255).astype(np.uint8))
os.makedirs(OUT,exist_ok=True)
frames=[]
for i in range(FPS*DUR):
    im=frame(i/FPS); frames.append(im)
    if i in (45,135,240,330): im.save(f"{OUT}/scene_{i}.png")
frames[45].save(f"{OUT}/cover.png")
# contact sheet
sheet=Image.new("RGB",(1080,960),BG)
for j,i in enumerate((45,135,240,330)):
    sheet.paste(frames[i].resize((270,480)),((j%4)*270,(j//4)*480))
sheet=sheet.resize((1080,480)); sheet.save(f"{OUT}/contact_sheet.png")
# audio synth pad + ticks
sr=44100; tt=np.arange(sr*DUR)/sr; audio=np.zeros_like(tt)
for start,freq in [(0,220),(3.25,261.6),(6.5,329.6),(9.75,392)]:
    m=(tt>=start)&(tt<start+3.25); env=np.sin(np.pi*(tt[m]-start)/3.25)**2
    audio[m]+=0.12*env*np.sin(2*np.pi*freq*tt[m])+0.06*env*np.sin(2*np.pi*freq*1.5*tt[m])
for start in [0.5,1.5,3.8,4.4,5.0,7.5,10.5]:
    m=(tt>=start)&(tt<start+0.12); audio[m]+=0.18*np.exp(-(tt[m]-start)*30)*np.sin(2*np.pi*880*tt[m])
import wave,struct
with wave.open(f"{OUT}/audio.wav","wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
    wf.writeframes(b"".join(struct.pack("<h",int(max(-1,min(1,x))*30000)) for x in audio))
# encode via pipe
proc=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{OUT}/audio.wav","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-shortest",f"{OUT}/motion_maximalism_v2.mp4"],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
for im in frames: proc.stdin.write(im.tobytes())
proc.stdin.close(); proc.wait()
print("done",proc.returncode)
