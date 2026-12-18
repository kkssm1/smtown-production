#!/usr/bin/env python3
import math, os, random, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W,H=1080,1350
BG=(246,240,230); INK=(36,26,20); ACC=(166,66,40); MUT=(122,106,94); LINE=(213,201,186); CARD=(252,248,240)
OUT=os.path.dirname(os.path.abspath(__file__))
B="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
R="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
def f(sz,bold=True): return ImageFont.truetype(B if bold else R,sz)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def base(page,label):
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im,"RGBA")
    # vignette-ish corner glow
    for i in range(60):
        a=int(10*(1-i/60)); d.ellipse([-300-i*8,-350-i*8,500-i*8,450-i*8],fill=(255,252,244,a))
    # grain
    rnd=random.Random(7)
    for _ in range(2600):
        x,y=rnd.randrange(W),rnd.randrange(H); v=rnd.choice([(0,0,0,14),(255,255,255,18)])
        d.point((x,y),fill=v)
    d.text((80,64),"생활·혜택·트렌드·케이팝 노트",font=f(24,False),fill=MUT)
    d.text((W-80,64),f"{page:02d} / 08",font=f(24),fill=MUT,anchor="ra")
    d.line([(80,112),(W-80,112)],fill=LINE,width=2)
    d.text((80,132),label,font=f(28),fill=ACC)
    # next-page preview fills bottom ledger zone
    nxt={1:"다음 · 오늘 마감 12.18",2:"다음 · 12.20 포인트 2배",3:"다음 · 날짜표 한 번에",
         4:"다음 · 오늘 할 일 3가지",5:"다음 · 헷갈리는 반례",6:"다음 · 저장용 요약표",
         7:"다음 · 저장하고 마감 전 확인"}.get(page)
    if nxt:
        d.line([(80,H-228),(W-80,H-228)],fill=LINE,width=2)
        d.text((80,H-200),nxt,font=f(40),fill=INK)
    # bottom ledger
    d.line([(80,H-118),(W-80,H-118)],fill=LINE,width=2)
    d.text((80,H-92),"기준 2026.12.18 · 날짜순 치트시트",font=f(26,False),fill=MUT)
    d.text((W-80,H-92),"넘겨서 확인 →" if page<8 else "저장해 두세요",font=f(26),fill=MUT,anchor="ra")
    return im,d

def wrap(d,text,font,maxw):
    lines=[]; cur=""
    for ch in text:
        if d.textlength(cur+ch,font=font)>maxw and cur: lines.append(cur); cur=ch
        else: cur+=ch
    if cur: lines.append(cur)
    return lines

def para(d,x,y,text,sz=44,bold=False,color=INK,lh=1.45,maxw=920):
    font=f(sz,bold)
    for line in text.split("\n"):
        for wline in wrap(d,line,font,maxw):
            d.text((x,y),wline,font=font,fill=color); y+=sz*lh
    return y

def rows(d,x,y,items,rh=118,sz=42,progress=None,highlight=-1):
    for i,(a,b) in enumerate(items):
        p=1 if progress is None else ease((progress-i*0.07)/0.45)
        if p<=0: continue
        off=int((1-p)*46); yy=y+i*rh
        if i==highlight:
            d.rounded_rectangle([x-24,yy-14,W-56,yy+rh-24],radius=18,fill=(166,66,40,26))
        d.text((x+off,yy),a,font=f(sz),fill=ACC if i==highlight else INK)
        d.text((x+230+off,yy),b,font=f(sz,False),fill=INK)
        d.line([(x,yy+rh-16),(W-80,yy+rh-16)],fill=LINE,width=2)
    return y+len(items)*rh

# ---- pages (t in seconds; static pages ignore t) ----
def p1(t=9):
    im,d=base(1,"연말 마감 치트시트")
    para(d,80,240,"12.31 전에\n사라지는 것",96,True,lh=1.18)
    d.text((80,520),"4",font=f(300),fill=ACC)
    d.text((300,700),"가지, 날짜순으로",font=f(52,False),fill=INK)
    rows(d,80,830,[("12.18","연말정산 미리보기"),("12.20","탄소포인트 2배"),("12.28","배당 마지막 매수"),("12.31","에너지바우처 신청")],rh=66,sz=40)
    return im

def p2(t):
    im,d=base(2,"두 번째 표지 · 오늘 마감")
    para(d,80,250,"오늘 지나면\n못 봅니다",88,True,lh=1.2)
    # big date + circle annotation draw
    d.text((80,520),"12.18",font=f(230),fill=ACC)
    p=ease((t-0.35)/0.9)
    if p>0:
        bbox=[56,500,640,800]
        d.arc(bbox,start=-90,end=-90+360*p,fill=INK,width=7)
    para(d,80,850,"연말정산 미리보기\n홈택스에서 오늘까지",48,False,lh=1.5)
    para(d,80,1030,"예상 환급액, 1월 전에 확인",42,False,MUT)
    return im

def p3(t):
    im,d=base(3,"12.20 · 포인트 2배")
    para(d,80,250,"텀블러 한 잔이",72,True)
    p=ease((t-0.35)/1.0)
    val=int(round(300+300*p))
    d.text((80,420),f"{val}원",font=f(220),fill=ACC)
    para(d,80,720,"탄소중립포인트 전 항목 2배\n12월 20일까지 실천분",48,False,lh=1.5)
    para(d,80,920,"예산 소진 시 조기 마감 가능\n가입·참여기업 연동 먼저",42,False,MUT,lh=1.5)
    return im

def p4(t):
    im,d=base(4,"날짜표 · 한 번에 보기")
    para(d,80,240,"마감은\n이 순서입니다",80,True,lh=1.2)
    prog=max(0,t-0.3)
    rows(d,80,560,[("12.18","연말정산 미리보기"),("12.20","탄소포인트 2배"),("12.28","배당 마지막 매수"),("12.31","에너지바우처 신청")],
         rh=128,sz=44,progress=prog,highlight=0 if t>1.5 else -1)
    return im

def p5(t):
    im,d=base(5,"오늘 할 일 3가지")
    para(d,80,240,"오늘은\n이것만 하세요",80,True,lh=1.2)
    items=["홈택스 미리보기 열기","텀블러·전자영수증 챙기기","바우처 대상인지 확인"]
    for i,it in enumerate(items):
        yy=560+i*150
        d.rounded_rectangle([80,yy,150,yy+70],radius=14,outline=INK,width=5)
        p=ease((t-0.4-i*0.45)/0.35)
        if p>0:
            # check draw two segments
            pts=[(94,yy+38),(114,yy+56),(140,yy+16)]
            if p<0.5:
                x=pts[0][0]+(pts[1][0]-pts[0][0])*p*2; y=pts[0][1]+(pts[1][1]-pts[0][1])*p*2
                d.line([pts[0],(x,y)],fill=ACC,width=9)
            else:
                x=pts[1][0]+(pts[2][0]-pts[1][0])*(p-0.5)*2; y=pts[1][1]+(pts[2][1]-pts[1][1])*(p-0.5)*2
                d.line([pts[0],pts[1]],fill=ACC,width=9); d.line([pts[1],(x,y)],fill=ACC,width=9)
        d.text((190,yy+6),it,font=f(46),fill=INK)
    para(d,80,1040,"배당은 28일, 신청은 31일",42,False,MUT)
    return im

def p6(t=9):
    im,d=base(6,"반례 · 헷갈리는 것")
    para(d,80,240,"전부\n12.31은 아닙니다",80,True,lh=1.2)
    rows(d,80,540,[("배당","기준일 옮긴 회사는 예외"),("바우처","신청 12.31 · 사용 내년 5.31"),("미리보기","닫혀도 지출은 12.31까지")],rh=140,sz=42)
    para(d,80,1010,"종목 기준일은 DART 공시로 확인",42,False,MUT)
    return im

def p7(t=9):
    im,d=base(7,"요약 치트시트 · 저장용")
    para(d,80,230,"이 장만\n저장하세요",80,True,lh=1.2)
    rows(d,80,520,[("12.18","미리보기 · 홈택스"),("12.20","포인트 2배 · 텀블러 600원"),("12.28","배당 매수 · 29일 배당락"),("12.31","바우처 신청 · 사용 5.31")],rh=128,sz=42)
    return im

def p8(t=9):
    im,d=base(8,"마무리")
    # bookmark
    d.polygon([(80,250),(190,250),(190,430),(135,380),(80,430)],fill=ACC)
    para(d,240,270,"마감 전에\n저장해 두세요",76,True,lh=1.25)
    para(d,80,560,"날짜가 지나면\n제목부터 틀려집니다",52,False,lh=1.5)
    para(d,80,780,"자세한 글은 프로필 링크에서\nblog.naver.com/kkssm1",44,False,MUT,lh=1.55)
    rows(d,80,980,[("오늘","12.18 미리보기"),("다음","12.20 포인트 2배")],rh=86,sz=42)
    return im

PAGES=[p1,p2,p3,p4,p5,p6,p7,p8]
MOTION={2,3,4,5}
FPS=30; DUR=3.0

def save_static():
    for i,fn in enumerate(PAGES,1):
        fn(9).save(f"{OUT}/page_{i:02d}.png")
    # contact sheet
    thumbs=[fn(9).resize((360,450)) for fn in PAGES]
    sheet=Image.new("RGB",(360*4+50,450*2+30),(255,255,255))
    for i,th in enumerate(thumbs):
        sheet.paste(th,(10+(i%4)*370,10+(i//4)*460))
    sheet.save(f"{OUT}/contact_sheet.png")

def render_motion(idx):
    fn=PAGES[idx-1]; frames=f"{OUT}/frames_{idx:02d}"; os.makedirs(frames,exist_ok=True)
    n=int(FPS*DUR)
    for k in range(n):
        fn(k/FPS).save(f"{frames}/f{k:04d}.png")
    out=f"{OUT}/page_{idx:02d}_motion.mp4"
    subprocess.run(["ffmpeg","-y","-framerate",str(FPS),"-i",f"{frames}/f%04d.png",
        "-f","lavfi","-i","anullsrc=channel_layout=stereo:sample_rate=44100",
        "-c:v","libx264","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-shortest",out],
        check=True,capture_output=True)
    subprocess.run(["rm","-rf",frames],check=True)
    return out

def preview():
    # concat: static 1.4s, motion 3s, static 1.4s
    parts=[]
    for i,fn in enumerate(PAGES,1):
        if i in MOTION:
            parts.append(f"{OUT}/page_{i:02d}_motion.mp4")
        else:
            out=f"{OUT}/_prev_{i:02d}.mp4"
            subprocess.run(["ffmpeg","-y","-loop","1","-i",f"{OUT}/page_{i:02d}.png",
                "-f","lavfi","-i","anullsrc=channel_layout=stereo:sample_rate=44100",
                "-t","1.4","-r","30","-c:v","libx264","-crf","18","-pix_fmt","yuv420p","-c:a","aac",out],
                check=True,capture_output=True)
            parts.append(out)
    lst=f"{OUT}/_list.txt"
    open(lst,"w").write("\n".join(f"file '{p}'" for p in parts))
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",lst,"-c","copy",
        f"{OUT}/preview_hybrid_carousel.mp4"],check=True,capture_output=True)
    for p in parts:
        if "_prev_" in p: os.remove(p)
    os.remove(lst)

if __name__=="__main__":
    save_static()
    for i in sorted(MOTION): print(render_motion(i))
    preview()
    print("done")
