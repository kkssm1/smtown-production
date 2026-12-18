from PIL import Image, ImageDraw, ImageFont
import os
W,H=1080,1920
BG=(12,17,26); TYPE=(243,237,227); ACC=(199,154,84); MUT=(170,165,155)
OUT=os.path.dirname(os.path.abspath(__file__))
B="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
R="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
def f(p,s): return ImageFont.truetype(p,s,index=1)  # KR
def base(eyebrow):
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    d.text((80,110),"SM town",font=f(B,34),fill=TYPE)
    d.text((W-80,110),"2026.12.17",font=f(R,32),fill=MUT,anchor="ra")
    d.line([(80,175),(W-80,175)],fill=(60,65,75),width=2)
    d.text((80,230),eyebrow,font=f(B,40),fill=MUT)
    d.text((80,H-150),"SM town | 생활 • 혜택 • 트렌드 노트",font=f(R,32),fill=MUT)
    return im,d
def center(d,y,text,font,fill=TYPE):
    d.text((W//2,y),text,font=font,fill=fill,anchor="ma")
# Scene1 hook 0-3s
im,d=base("연말 마감 · 두 날짜")
center(d,520,"12월 18일",f(B,170),ACC)
center(d,730,"지나면 못 봅니다",f(B,104))
center(d,920,"연말정산 미리보기",f(R,64),MUT)
d.line([(W//2-120,1080),(W//2+120,1080)],fill=ACC,width=6)
center(d,1160,"그리고 12월 20일",f(B,72))
center(d,1270,"텀블러 600원 마감",f(R,56),MUT)
im.save(f"{OUT}/scene_01.png")
# Scene2 number
im,d=base("핵심 숫자 하나")
center(d,500,"텀블러 한 잔",f(B,96))
center(d,660,"600원",f(B,240),ACC)
center(d,980,"평소 300원의 2배",f(R,64),MUT)
center(d,1120,"12월 20일까지만",f(B,72))
im.save(f"{OUT}/scene_02.png")
# Scene3 method checklist
im,d=base("오늘 할 일 3가지")
rows=[("1","홈택스 미리보기","12.18 마감"),("2","탄소포인트 가입","누리집+기업 연동"),("3","텀블러 챙기기","12.20까지 2배")]
y=520
for n,t,s in rows:
    d.text((100,y),n,font=f(B,90),fill=ACC if n=="1" else TYPE)
    d.text((230,y+5),t,font=f(B,68),fill=TYPE)
    d.text((230,y+95),s,font=f(R,48),fill=MUT)
    d.line([(80,y+180),(W-80,y+180)],fill=(60,65,75),width=2)
    y+=260
im.save(f"{OUT}/scene_03.png")
# Scene4 CTA
im,d=base("마무리 · 전환")
center(d,560,"저장해두고",f(B,130))
center(d,730,"마감 전에 보세요",f(B,104))
center(d,920,"12.18 · 12.20",f(B,96),ACC)
center(d,1100,"자세한 글은 프로필 링크에서",f(R,52),MUT)
im.save(f"{OUT}/scene_04.png")
print("done")
