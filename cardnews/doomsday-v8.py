from PIL import Image,ImageDraw,ImageFont
import os
W,H=1080,1350;BG=(250,248,245);INK=(17,24,39);AMBER=(180,83,9);BURG=(110,20,35);GRAY=(107,114,128);TEAL=(22,78,74);LINE=(220,215,208)
B="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc";R="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
base=os.path.expanduser("~/workspace/instagram-operation/doomsday");out=f"{base}/cards_v8";os.makedirs(out,exist_ok=True)
def F(bold,s):return ImageFont.truetype(B if bold else R,s)
def canvas(): 
 im=Image.new("RGB",(W,H),BG);return im,ImageDraw.Draw(im)
def footer(d,n):
 d.line([(80,1210),(1000,1210)],fill=LINE,width=2);d.text((80,1235),"SM town",font=F(True,28),fill=INK);d.rectangle([(80,1275),(104,1279)],fill=AMBER);d.text((950,1235),f"{n} / 8",font=F(False,28),fill=GRAY)
def fill(src,bw,bh,fx=.5,fy=.5):
 im=Image.open(src).convert("RGB");sc=max(bw/im.width,bh/im.height);im=im.resize((int(im.width*sc),int(im.height*sc)));x=int((im.width-bw)*fx);y=int((im.height-bh)*fy);return im.crop((x,y,x+bw,y+bh))
#1
im,d=canvas();im.paste(fill(f"{base}/press_doom.jpg",W,660),(0,0));d=ImageDraw.Draw(im);d.text((80,610),"Photo courtesy of Marvel",font=F(False,24),fill=(255,255,255))
d.text((72,715),"둠스데이는",font=F(True,92),fill=INK);d.text((68,820),"IMAX",font=F(True,190),fill=INK);d.line([(60,970),(640,880)],fill=AMBER,width=11)
d.text((690,905),"로 볼 수",font=F(True,64),fill=BURG);d.text((690,985),"없다.",font=F(True,64),fill=BURG);d.text((80,1095),"12월 16일 한국 세계 최초 개봉",font=F(False,36),fill=GRAY);footer(d,1);im.save(f"{out}/card_01.png")
#2
im,d=canvas();d.text((80,120),"예매 1위",font=F(True,44),fill=AMBER);d.text((72,260),"113만",font=F(True,300),fill=INK);d.line([(80,610),(1000,610)],fill=TEAL,width=6)
d.text((80,680),"1,136,068명 · 예매율 70.0%",font=F(True,54),fill=INK);d.text((80,790),"둠스데이 사전 예매",font=F(False,40),fill=GRAY);d.text((80,880),"12월 13일 오전 기준",font=F(False,34),fill=GRAY);footer(d,2);im.save(f"{out}/card_02.png")
#3
im,d=canvas();d.text((80,140),"왜 IMAX가 없나",font=F(True,72),fill=INK);d.line([(80,250),(220,250)],fill=AMBER,width=8)
d.text((80,380),"듄: 파트 3가",font=F(True,88),fill=INK);d.text((80,500),"IMAX를 3주 독점한다.",font=F(True,72),fill=TEAL)
d.text((80,700),"그래서 둠스데이는",font=F(False,44),fill=GRAY);d.text((80,780),"다른 특별관을 골라야 한다.",font=F(False,44),fill=GRAY);footer(d,3);im.save(f"{out}/card_03.png")
#4 table
im,d=canvas();d.text((80,110),"둠스데이 특별관",font=F(True,72),fill=INK);d.line([(80,215),(220,215)],fill=AMBER,width=8)
rows=[("CGV","SCREENX · 4DX · Dolby Atmos"),("메가박스","Dolby Cinema"),("롯데시네마","수퍼플렉스 · 광음시네마")]
y=330
for a,b in rows:
 d.line([(80,y),(1000,y)],fill=LINE,width=2);d.text((80,y+35),a,font=F(True,48),fill=INK);d.text((80,y+110),b,font=F(False,42),fill=GRAY);y+=230
d.line([(80,y),(1000,y)],fill=LINE,width=2);footer(d,4);im.save(f"{out}/card_04.png")
#5 dune
im,d=canvas();im.paste(fill(f"{base}/press_dune_chani.jpg",W,700,.5,.4),(0,0));d=ImageDraw.Draw(im);d.text((80,650),"사진제공=워너브러더스코리아",font=F(False,26),fill=(255,255,255))
d.text((80,760),"듄: 파트 3는",font=F(True,92),fill=INK);d.text((80,885),"IMAX 필름으로 찍었다.",font=F(True,66),fill=TEAL)
d.text((80,1030),"예매 33만 9,883명 · 예매율 21.0%",font=F(True,42),fill=INK);d.text((80,1110),"12월 13일 오전 기준",font=F(False,30),fill=GRAY);footer(d,5);im.save(f"{out}/card_05.png")
#6 compare
im,d=canvas();d.text((80,110),"두 영화, 한눈에",font=F(True,72),fill=INK);d.line([(80,215),(220,215)],fill=AMBER,width=8)
rows=[("개봉","12월 16일","12월 16일"),("러닝타임","149분 36초","150분 7초"),("관람등급","12세 이상","12세 이상"),("IMAX","없음","3주 독점"),("쿠키영상","1개 · 크레딧 끝","없음")]
d.text((430,300),"둠스데이",font=F(True,36),fill=GRAY);d.text((740,300),"듄 파트 3",font=F(True,36),fill=GRAY);y=380
for a,b,c in rows:
 d.line([(80,y),(1000,y)],fill=LINE,width=2);d.text((80,y+30),a,font=F(True,40),fill=INK);d.text((430,y+30),b,font=F(False,40),fill=INK);d.text((740,y+30),c,font=F(False,40),fill=INK);y+=135
footer(d,6);im.save(f"{out}/card_06.png")
#7 schedule
im,d=canvas();d.text((80,110),"연말 일정",font=F(True,72),fill=INK);d.line([(80,215),(220,215)],fill=AMBER,width=8)
rows=[("12월 16일","둠스데이 · 듄 파트 3 개봉"),("12월 18일","천천히 강렬하게 파트 2"),("12월 25일","천천히 강렬하게 파트 3"),("12월 28일","두번째 시그널 최종회")]
y=330
for a,b in rows:
 d.line([(80,y),(1000,y)],fill=LINE,width=2);d.text((80,y+30),a,font=F(True,42),fill=AMBER);d.text((80,y+95),b,font=F(False,44),fill=INK);y+=200
footer(d,7);im.save(f"{out}/card_07.png")
#8
im,d=canvas();d.text((80,260),"여러분은",font=F(True,96),fill=INK);d.text((80,390),"어떤 특별관에서",font=F(True,96),fill=INK);d.text((80,520),"보실 건가요?",font=F(True,96),fill=BURG)
d.line([(80,700),(1000,700)],fill=LINE,width=2);d.text((80,760),"댓글로 골라주세요.",font=F(False,44),fill=GRAY);d.text((80,850),"저장해두면 예매할 때 편합니다.",font=F(False,40),fill=GRAY);footer(d,8);im.save(f"{out}/card_08.png")
print(out)
