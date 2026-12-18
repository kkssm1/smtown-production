#!/usr/bin/env python3
"""추가 모션 요소 34종 전부 예시 영상 (720x900, 30fps, 장면당 1.1초)
번호는 추가 요소 기준 01~34로 표기 (기존 글자효과 12종 뒤 13~46에 대응)."""
import math, subprocess, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W,H,FPS,SCENE=720,900,30,33
BG=(12,17,26); INK=(243,237,227); SUB=(156,163,175); ACC=(199,154,84)
ROSE=(224,80,123); TEAL=(45,212,191); LINE=(55,65,81); CARD=(24,32,47)
BOLD="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
REG="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
def F(s,b=True): return ImageFont.truetype(BOLD if b else REG,int(s))
def ease(t): return 1-(1-max(0,min(1,t)))**3
def clamp(t): return max(0,min(1,t))
def center(d,y,text,font,fill=INK,cx=W/2):
    w=d.textlength(text,font=font); d.text((cx-w/2,y),text,font=font,fill=fill); return w
def partial_line(d,pts,p,fill,width=7):
    segs=[math.dist(pts[i],pts[i+1]) for i in range(len(pts)-1)]
    total=sum(segs); target=total*clamp(p); acc=0
    for i in range(len(pts)-1):
        if acc+segs[i]<=target:
            d.line([pts[i],pts[i+1]],fill=fill,width=width); acc+=segs[i]
        else:
            r=(target-acc)/segs[i] if segs[i] else 0
            x=pts[i][0]+(pts[i+1][0]-pts[i][0])*r; y=pts[i][1]+(pts[i+1][1]-pts[i][1])*r
            d.line([pts[i],(x,y)],fill=fill,width=width); break

SCENES=[
 ("Rolling Numbers","자리 숫자가 굴러 확정"),
 ("Count-Up","0부터 목표까지 셈"),
 ("Odometer","계기판 릴 회전"),
 ("Countdown Tick","남은 날 한 칸씩 감소"),
 ("Delta Pop","증감 배지 튀어 붙기"),
 ("Price Slash","옛 가격 취소선 + 새 가격"),
 ("Rank Swap","순위 행 자리 교체"),
 ("Underline Draw","펜으로 밑줄 긋기"),
 ("Circle Annotation","핵심 숫자 동그라미"),
 ("Check Draw","체크 획순 드로잉"),
 ("Strikethrough Draw","틀린 정보에 줄 긋기"),
 ("Margin Note","여백 메모 붙이기"),
 ("Stamp Pop","도장 쾅 찍기"),
 ("Bar Grow","막대가 값까지 성장"),
 ("Line Draw","꺾은선 드로잉"),
 ("Donut Sweep","원형 비율 채우기"),
 ("Progress Fill","남은 기간 진행 바"),
 ("Row Sweep","표 한 행만 빛나기"),
 ("Scale Compare","크기 나란히 비교"),
 ("Shared Element Morph","같은 숫자가 다음 장면으로"),
 ("Card Stack","카드 겹쳐 쌓기"),
 ("Calendar Flip","달력 페이지 넘기기"),
 ("Before/After Wipe","경계선 쓸리며 전후 교체"),
 ("Receipt Print","영수증 뽑혀 나오기"),
 ("Ticket Tear","절취선 따라 티켓 분리"),
 ("Spotlight Dim","한곳만 밝히기"),
 ("Magnifier Zoom","일부 확대해 보여주기"),
 ("Parallax Layers","배경·전경 다른 속도"),
 ("Ken Burns","사진 천천히 줌·팬"),
 ("Route Draw","경로 그리기 + 핀"),
 ("Bookmark Fill","저장 CTA 채움"),
 ("Cursor Tap","버튼 누르기"),
 ("Marquee","하단 띠 문구 흐름"),
 ("Particle Burst","점 한 번 터지기"),
]
assert len(SCENES)==34
random.seed(7)
PARTICLES=[(random.uniform(0,2*math.pi),random.uniform(90,240),random.choice([ACC,ROSE,TEAL,INK])) for _ in range(42)]

def frame(idx,t):
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img,"RGBA")
    name,desc=SCENES[idx]
    d.text((48,40),"SM TOWN · MOTION PLUS 34",font=F(19),fill=SUB)
    d.text((W-150,40),f"{idx+1:02d} / 34",font=F(22),fill=ACC)
    d.text((48,76),f"{idx+1:02d} {name}",font=F(38),fill=INK)
    d.text((48,130),desc,font=F(26,False),fill=SUB)
    d.line([(48,182),(W-48,182)],fill=LINE,width=2)
    # progress
    d.rectangle([48,196,W-48,204],fill=LINE)
    d.rectangle([48,196,48+max(8,(W-96)*(idx+t)/34),204],fill=ACC)
    p=ease(clamp(t/0.72)); cy=500

    if idx==0:
        val=int(28900-4000*p); center(d,cy-80,f"{val:,}원",F(92),ACC if p>=1 else INK)
        center(d,cy+60,"28,900원 → 24,900원",F(30,False),SUB)
    elif idx==1:
        center(d,cy-90,f"{int(600*p)}원",F(116),ACC); center(d,cy+70,"텀블러 포인트 2배",F(30,False),SUB)
    elif idx==2:
        digits="1407057"; start="1136068"
        for i,(a,b) in enumerate(zip(start,digits)):
            x=92+i*78; d.rounded_rectangle([x,cy-90,x+64,cy+30],10,fill=CARD,outline=LINE,width=2)
            # rolling strip: show intermediate digit moving up
            cur=int(a)+(int(b)-int(a))*p; base=math.floor(cur); frac=cur-base
            for k in range(-1,3):
                dig=str((base+k)%10); y=cy-78+(k-frac)*62
                if cy-92<y<cy-40: center(d,y,dig,F(52),ACC if p>=1 else INK,cx=x+32)
        center(d,cy+70,"예매 관객수 누적",F(30,False),SUB)
    elif idx==3:
        for i,lab in enumerate(["D-3","D-2","D-1"]):
            x=110+i*180; active=(p*3>i)
            d.rounded_rectangle([x,cy-80,x+140,cy+40],16,fill=ROSE if i==2 and p>=1 else CARD,outline=ACC if active else LINE,width=3)
            center(d,cy-48,lab,F(52),INK if active else SUB,cx=x+70)
        center(d,cy+80,"12.31 마감",F(32),SUB)
    elif idx==4:
        center(d,cy-150,"라임 컬러 검색",F(40),INK)
        s=0.4+0.6*p+(0.12*math.sin(p*math.pi) if p<1 else 0)
        bw,bh=340*s,120*s
        d.rounded_rectangle([W/2-bw/2,cy-50,W/2+bw/2,cy-50+bh],60,fill=TEAL)
        center(d,cy-50+bh/2-42*s,"+623%",F(72*s),BG)
        center(d,cy+120,"증감 배지는 숫자 옆에",F(28,False),SUB)
    elif idx==5:
        txt="54,850원"; f=F(64); w=d.textlength(txt,font=f); x=(W-w)/2
        d.text((x,cy-150),txt,font=f,fill=SUB); d.line([(x-8,cy-112),(x-8+(w+16)*p,cy-112)],fill=ROSE,width=7)
        if t>0.5:
            q=ease(clamp((t-0.5)/0.4)); center(d,cy-10,"43,900원",F(88*(0.9+0.1*q)),ACC)
            center(d,cy+110,"쿠폰 적용가",F(28,False),SUB)
    elif idx==6:
        rows=[("수아레",0),("디미트리블랙",1),("무신사스탠다드",2)]
        # row1 (index1) moves to top, row0 down one
        pos=[0,1,2]
        pos[0]=0+1*p; pos[1]=1-1*p
        for i,(lab,_) in enumerate(rows):
            y=cy-130+pos[i]*96
            d.rounded_rectangle([110,y,610,y+76],14,fill=CARD,outline=ACC if i==1 and p>=1 else LINE,width=3)
            d.text((140,y+16),f"{int(round(pos[i]))+1}",font=F(40),fill=ACC)
            d.text((200,y+16),lab,font=F(36),fill=INK)
    elif idx==7:
        txt="12월 28일 마지막 매수일"; f=F(44); w=d.textlength(txt,font=f); x=(W-w)/2
        d.text((x,cy-30),txt,font=f,fill=INK); d.line([(x,cy+42),(x+w*p,cy+42)],fill=ACC,width=7)
    elif idx==8:
        center(d,cy-140,"마지막 매수일",F(36),SUB)
        txt="12.28"; f=F(124); w=d.textlength(txt,font=f); x=(W-w)/2
        d.text((x,cy-60),txt,font=f,fill=INK)
        d.arc([x-38,cy-78,x+w+38,cy+104],start=-90,end=-90+360*p,fill=ROSE,width=8)
    elif idx==9:
        for i,it in enumerate(["조건 확인","신청 완료","저장하기"]):
            y=cy-140+i*100; q=clamp((t-i*0.2)/0.35)
            d.rounded_rectangle([150,y,198,y+48],10,outline=LINE,width=3)
            if q>0: partial_line(d,[(159,y+25),(171,y+38),(191,y+10)],q,TEAL,7)
            d.text((226,y+2),it,font=F(40),fill=INK if q>=1 else SUB)
    elif idx==10:
        txt="쿠키 영상 1개"; f=F(58); w=d.textlength(txt,font=f); x=(W-w)/2
        d.text((x,cy-130),txt,font=f,fill=SUB); d.line([(x-10,cy-92),(x-10+(w+20)*p,cy-92)],fill=ROSE,width=8)
        if t>0.55:
            center(d,cy+10,"일반관 0개",F(72),ACC); center(d,cy+110,"반례는 줄 긋고 바로잡기",F(28,False),SUB)
    elif idx==11:
        center(d,cy-120,"12.28 마지막 매수일",F(48),INK,cx=330)
        d.line([(90,cy-40),(560,cy-40)],fill=LINE,width=2)
        nx=470-60*p
        d.rounded_rectangle([nx,cy+10,nx+210,cy+130],14,fill=(199,154,84,40),outline=ACC,width=3)
        d.text((nx+20,cy+28),"단, 기준일 옮긴",font=F(27),fill=ACC)
        d.text((nx+20,cy+70),"회사는 예외",font=F(27),fill=ACC)
        d.line([(430,cy-40),(nx+30,cy+10)],fill=ACC,width=3)
    elif idx==12:
        center(d,cy-170,"연말 배당",F(44),INK); center(d,cy-100,"12.28 마지막 매수일",F(40),SUB)
        if t>0.3:
            q=clamp((t-0.3)/0.28); s=1.7-0.7*ease(q)
            stamp=Image.new("RGBA",(320,140),(0,0,0,0)); sd=ImageDraw.Draw(stamp)
            sd.rounded_rectangle([8,8,312,132],18,outline=ROSE+(255,),width=8)
            tw=sd.textlength("확 정",font=F(68)); sd.text(((320-tw)/2,26),"확 정",font=F(68),fill=ROSE+(255,))
            stamp=stamp.resize((int(320*s),int(140*s))).rotate(8,expand=True,resample=Image.BICUBIC)
            img.paste(stamp,(int(W/2-stamp.width/2),int(cy+10)),stamp)
    elif idx==13:
        for i,(lab,v) in enumerate([("A",0.55),("B",0.78),("C",1.0),("D",0.4)]):
            y=cy-160+i*88; q=ease(clamp((t-i*0.11)/0.6))
            d.text((90,y),lab,font=F(34),fill=SUB)
            if v*q>0.02: d.rounded_rectangle([150,y+4,150+430*v*q,y+40],8,fill=ACC if i==2 else LINE)
    elif idx==14:
        pts=[(110,cy+110),(240,cy+30),(360,cy+70),(480,cy-60),(610,cy-130)]
        for gy in range(cy-140,cy+141,70): d.line([(90,gy),(630,gy)],fill=(35,45,60),width=1)
        partial_line(d,pts,p,TEAL,7)
        for i,(x,y) in enumerate(pts):
            if p>=i/4: d.ellipse([x-11,y-11,x+11,y+11],fill=INK)
        center(d,cy+175,"흐름은 사실만, 권유 없이",F(28,False),SUB)
    elif idx==15:
        box=[W/2-155,cy-185,W/2+155,cy+125]
        d.arc(box,start=-90,end=270,fill=LINE,width=44)
        if p>0: d.arc(box,start=-90,end=-90+360*0.764*p,fill=ACC,width=44)
        center(d,cy-80,f"{76.4*p:.1f}%",F(78),INK); center(d,cy+165,"예매 점유율",F(28,False),SUB)
    elif idx==16:
        center(d,cy-140,"신청 기간",F(36),SUB)
        d.rounded_rectangle([110,cy-50,610,cy+10],30,outline=LINE,width=3)
        if p>0: d.rounded_rectangle([115,cy-45,115+490*0.82*p,cy+5],25,fill=TEAL)
        center(d,cy+50,"12.31 마감 · 남은 기간 표시",F(30,False),SUB)
    elif idx==17:
        rows=[("수아레","54,850원"),("디미트리블랙","43,900원"),("무신사스탠다드","39,900원"),("엔티비씨","49,900원")]
        sweep=clamp(t/0.8)*4
        for i,(a,b) in enumerate(rows):
            y=cy-170+i*88; hot=abs(sweep-(i+0.5))<0.55 or (p>=1 and i==1)
            d.rounded_rectangle([90,y,630,y+70],12,fill=(199,154,84,70) if hot else CARD,outline=ACC if hot else LINE,width=3 if hot else 1)
            d.text((120,y+14),a,font=F(32),fill=INK); 
            w=d.textlength(b,font=F(32)); d.text((600-w,y+14),b,font=F(32),fill=ACC if hot else SUB)
    elif idx==18:
        for i,(lab,val,r) in enumerate([("200g",0.55,72),("400g",1.0,128)]):
            cx=210+i*300; rr=r*(0.3+0.7*p)
            d.ellipse([cx-rr,cy-rr,cx+rr,cy+rr],fill=TEAL if i else LINE)
            center(d,cy-26,lab,F(44),BG if i else INK,cx=cx)
        center(d,cy+180,"같은 기준, 크기만 비교",F(28,False),SUB)
    elif idx==19:
        # number moves from big center to table cell
        cx=W/2+(500-W/2)*p; yy=(cy-190)+(cy+60-(cy-190))*p; size=110-62*p
        # table appears
        d.rounded_rectangle([90,cy+30,630,cy+170],14,fill=CARD,outline=LINE,width=2)
        d.line([(90,cy+100),(630,cy+100)],fill=LINE,width=2); d.line([(360,cy+30),(360,cy+170)],fill=LINE,width=2)
        d.text((120,cy+48),"마지막 매수일",font=F(30),fill=SUB)
        center(d,yy,"12.28",F(size),ACC,cx=cx)
        if p<0.5: center(d,cy-60,"표지 숫자",F(28,False),SUB)
    elif idx==20:
        labels=["한 점 코디 1","한 점 코디 2","한 점 코디 3"]; cols=[ROSE,TEAL,ACC]
        for i in range(3):
            q=ease(clamp((t-i*0.18)/0.45)); x=150+i*36; y=cy-170+i*36+(1-q)*-160
            d.rounded_rectangle([x,y,x+360,y+300],22,fill=CARD,outline=cols[i],width=4)
            center(d,y+110,labels[i],F(40),INK,cx=x+180)
            center(d,y+175,f"0{i+1}",F(54),cols[i],cx=x+180)
    elif idx==21:
        # calendar page flip: old page folds away to right
        d.rounded_rectangle([190,cy-200,530,cy+180],18,fill=(243,237,227),outline=LINE,width=2)
        d.rectangle([190,cy-200,530,cy-120],fill=ROSE)
        center(d,cy-182,"12월",F(44),INK)
        center(d,cy-60,"18",F(130),BG)
        if p<1:
            fold=int(340*(1-p))
            if fold>8:
                d.polygon([(530-fold,cy-200),(530,cy-200),(530,cy+180),(530-fold,cy+180)],fill=(220,210,198))
                if fold>120: center(d,cy-60,"17",F(110),SUB,cx=530-fold/2)
        center(d,cy+215,"마감 전날 → 마감일",F(28,False),SUB)
    elif idx==22:
        # before/after wipe
        d.rounded_rectangle([90,cy-190,630,cy+170],20,fill=(70,74,82))
        bx=90+455*p
        d.rounded_rectangle([90,cy-190,bx,cy+170],20,fill=(23,16,31))
        if bx>180:
            center(d,cy-80,"한 점",F(76),ROSE,cx=(90+bx)/2)
            center(d,cy+30,"로열베리",F(32),INK,cx=(90+bx)/2)
        if bx<560: center(d,cy-40,"무채색",F(44),SUB,cx=(bx+630)/2)
        d.line([(bx,cy-200),(bx,cy+180)],fill=ACC,width=6)
        d.ellipse([bx-24,cy-24,bx+24,cy+24],fill=ACC); center(d,cy-20,"↔",F(30),BG,cx=bx)
    elif idx==23:
        h=int(360*p)
        d.rectangle([210,cy-200,510,cy-200+h],fill=(246,240,230))
        # zigzag bottom
        if h>20:
            pts=[]
            for x in range(210,511,25): pts.append((x,cy-200+h+(10 if (x//25)%2 else 0)))
            d.polygon(pts+[(510,cy-200+h-6),(210,cy-200+h-6)],fill=(246,240,230))
        lines=[("텀블러 적립","600원"),("바우처","148,000원"),("합계","저장")]
        for i,(a,b) in enumerate(lines):
            y=cy-165+i*86
            if y<cy-215+h:
                d.text((240,y),a,font=F(28),fill=BG)
                w=d.textlength(b,font=F(28)); d.text((480-w,y),b,font=F(28),fill=BG)
                d.line([(240,y+44),(480,y+44)],fill=(200,190,175),width=2)
        d.rounded_rectangle([180,cy-235,540,cy-195],10,fill=CARD,outline=LINE,width=2)
        center(d,cy-228,"RECEIPT",F(24),SUB)
    elif idx==24:
        gap=70*p
        # left stub / right ticket
        d.rounded_rectangle([90-gap/2,cy-120,250-gap/2,cy+120],16,fill=TEAL)
        d.rounded_rectangle([250+gap/2,cy-120,630+gap/2,cy+120],16,fill=CARD,outline=ACC,width=3)
        for y in range(cy-110,cy+111,26):
            d.line([(250-gap/2,y),(250-gap/2,y+13)],fill=BG,width=4)
        center(d,cy-30,"12.25",F(44),BG,cx=170-gap/2)
        center(d,cy-60,"크리스마스 팬사인회",F(38),INK,cx=440+gap/2)
        center(d,cy+10,"당첨 30명",F(34),ACC,cx=440+gap/2)
    elif idx==25:
        rows=["지원금 신청","포인트 적립","12.28 마지막 매수일","직구 비교"]
        for i,r in enumerate(rows):
            y=cy-170+i*92
            d.rounded_rectangle([100,y,620,y+72],12,fill=CARD)
            d.text((130,y+16),r,font=F(34),fill=INK)
        # dim overlay with spotlight hole on row 3
        overlay=Image.new("RGBA",(W,H),(0,0,0,0))
        ImageDraw.Draw(overlay).rectangle([0,220,W,H],fill=(0,0,0,int(185*p)))
        od=ImageDraw.Draw(overlay)
        od.rounded_rectangle([92,cy+6,628,cy+86],16,fill=(0,0,0,0))
        img.paste(Image.alpha_composite(img.convert("RGBA"),overlay).convert("RGB"),(0,0))
        d=ImageDraw.Draw(img,"RGBA")
        d.rounded_rectangle([92,cy+6,628,cy+86],16,outline=ACC,width=4)
    elif idx==26:
        center(d,cy-170,"약관 한 줄을 확대",F(34),SUB)
        txt="기준일이 옮겨진 회사는 예외입니다"
        center(d,cy-90,txt,F(30,False),SUB)
        lx=180+360*p; ly=cy+40
        # lens
        d.ellipse([lx-130,ly-130,lx+130,ly+130],fill=(24,32,47,235),outline=ACC,width=8)
        center(d,ly-42,"예외",F(84),ACC,cx=lx)
        d.line([(lx+92,ly+92),(lx+180,ly+200)],fill=ACC,width=18)
    elif idx==27:
        # layers move at different speeds
        for i in range(5):
            x=(i*190-80*p)%(W+160)-80
            d.ellipse([x,cy-220,x+120,cy-100],fill=(45,212,191,70))
        for i in range(4):
            x=(i*230-180*p)%(W+200)-100
            d.polygon([(x,cy+120),(x+110,cy-40),(x+220,cy+120)],fill=(55,65,81,180))
        center(d,cy-40,"깊이감",F(92),INK)
        center(d,cy+165,"배경은 느리게, 글자는 또렷하게",F(28,False),SUB)
    elif idx==28:
        # photo frame ken burns: inner scene scales
        d.rounded_rectangle([90,cy-210,630,cy+190],20,outline=LINE,width=3)
        s=1+0.22*p; cx=W/2-30*p
        # sky gradient bands clipped approx by frame rect redraw border later
        for i in range(12):
            y=cy-210+i*34; col=(int(20+i*6),int(35+i*5),int(60+i*4))
            d.rectangle([94,y,626,y+34],fill=col)
        sun_r=62*s; sx=cx+130; sy=cy-90
        d.ellipse([sx-sun_r,sy-sun_r,sx+sun_r,sy+sun_r],fill=ACC)
        d.polygon([(90,cy+190),(300*s-40,cy-10),(520,cy+190)],fill=(28,45,40))
        d.polygon([(300,cy+190),(520*s-80,cy+30),(630,cy+190)],fill=(18,32,30))
        d.rounded_rectangle([90,cy-210,630,cy+190],20,outline=LINE,width=3)
        center(d,cy+215,"무료 스톡 정물 표지",F(28,False),SUB)
    elif idx==29:
        pts=[(110,cy+140),(230,cy+20),(330,cy+90),(470,cy-70),(600,cy-150)]
        for gx in range(90,631,90): d.line([(gx,cy-190),(gx,cy+180)],fill=(30,40,54),width=1)
        for gy in range(cy-180,cy+181,90): d.line([(90,gy),(630,gy)],fill=(30,40,54),width=1)
        partial_line(d,pts,p,ROSE,7)
        for i,(x,y) in enumerate(pts):
            if p>=i/4:
                d.ellipse([x-14,y-14,x+14,y+14],fill=ACC if i==4 else INK)
        if p>=1:
            d.polygon([(600,cy-205),(575,cy-160),(625,cy-160)],fill=ROSE)
            center(d,cy-255,"성수 팝업",F(32),INK,cx=600)
    elif idx==30:
        x,y=W/2,cy-170
        poly=[(x-72,y),(x+72,y),(x+72,y+220),(x,y+155),(x-72,y+220)]
        d.polygon(poly,outline=ACC,width=8)
        if p>0: d.polygon(poly,fill=ACC+(int(255*p),))
        center(d,cy+110,"저장해두고 마감 전에 보세요",F(34),INK)
    elif idx==31:
        d.rounded_rectangle([160,cy-70,560,cy+50],60,fill=ACC if p>0.75 else CARD,outline=ACC,width=3)
        center(d,cy-38,"프로필 링크에서 보기",F(38),BG if p>0.75 else INK)
        cx=620-260*p; cyy=cy+190-150*p
        d.polygon([(cx,cyy),(cx,cyy+72),(cx+20,cyy+54),(cx+34,cyy+88),(cx+52,cyy+80),(cx+38,cyy+48),(cx+66,cyy+48)],fill=INK,outline=BG)
        if p>0.75:
            r=20+70*(p-0.75)/0.25; d.ellipse([360-r,cy-10-r,360+r,cy-10+r],outline=TEAL,width=5)
    elif idx==32:
        center(d,cy-120,"일정 요약",F(44),INK)
        d.rectangle([0,cy-20,W,cy+70],fill=CARD)
        d.line([(0,cy-20),(W,cy-20)],fill=ACC,width=3); d.line([(0,cy+70),(W,cy+70)],fill=ACC,width=3)
        txt="12.18 연말정산 마감 · 12.20 포인트 2배 · 12.28 마지막 매수일 · "
        f=F(36); tw=d.textlength(txt,font=f); off=-(t*tw*0.9)%tw
        for k in range(3): d.text((off+k*tw,cy+2),txt,font=f,fill=INK)
        center(d,cy+130,"하단 띠는 천천히",F(28,False),SUB)
    elif idx==33:
        center(d,cy-60,"적립 완료",F(84),INK)
        center(d,cy+50,"600원",F(64),ACC)
        for ang,dist,col in PARTICLES:
            r=dist*p; x=W/2+math.cos(ang)*r; y=cy-20+math.sin(ang)*r*0.75
            rad=max(2,9*(1-p*0.5))
            d.ellipse([x-rad,y-rad,x+rad,y+rad],fill=col+(int(255*(1-p*0.35)),))
    # footer
    center(d,H-58,f"{idx+1:02d} {name}",F(24),SUB)
    return img

base=os.path.expanduser("~/workspace/instagram-operation/motion-elements-plus")
out=os.path.join(base,"motion_plus_34_examples.mp4")
proc=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),
 "-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p","-crf","20",out],
 stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
for idx in range(34):
    for f in range(SCENE):
        proc.stdin.write(frame(idx,f/SCENE).tobytes())
proc.stdin.close(); proc.wait()
# contact sheet 6 cols x 6 rows, final frame each (34 cells)
cols,rows=6,6; tw,th=W//3,H//3
sheet=Image.new("RGB",(cols*tw,rows*th),(0,0,0))
for i in range(34):
    im=frame(i,0.99).resize((tw,th))
    sheet.paste(im,((i%cols)*tw,(i//cols)*th))
sheet.save(os.path.join(base,"contact_sheet_34.png"))
frame(0,0.99).save(os.path.join(base,"cover_34.png"))
print(out, os.path.getsize(out), "duration", 34*SCENE/FPS)
