#!/usr/bin/env python3
"""이징 소개 릴스: 카드 그리드 + 실제 움직임 결합 (1080x1920, 30fps).

일반인용 설명 원칙:
- 이징 = 같은 거리·같은 시간에서 '속도가 변하는 모양'
- 공 뒤 잔상 점 간격으로 빠름/느림을 눈으로 보여줌
- 곡선 그래프에 현재 위치 점을 함께 표시
구조: 인트로 → 그리드 시트(01-12) → 요소별(실제 움직임+카드 위치/확대)
      → 그리드 시트(13-24) → 요소별 → 아웃트로(주문 표기)
요소당 1.5초: 움직임 1.0초 + 정지 홀드 0.5초.
"""
import math, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.expanduser("~/workspace/instagram-operation/easing-intro")
os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 30
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
def F(s, b=True): return ImageFont.truetype(BOLD if b else REG, int(s))

INK = (22, 24, 40); VIOLET = (108, 76, 241); VIOLET_D = (84, 54, 200)
MUTED = (96, 104, 128); FAINT = (156, 162, 182); LINE = (216, 218, 232)
WHITE = (255, 255, 255); BG = (238, 240, 247); PANEL = (255, 255, 255)
ROSE = (224, 80, 123); TEAL = (13, 148, 136); AMBER = (217, 119, 6)
TAG_COLOR = {"기본": VIOLET, "자주 써요": TEAL, "포인트": AMBER,
             "조심히": ROSE, "원칙": (71, 84, 103)}

# ---------------- easing functions (t: 0..1 -> progress) ----------------
def clamp01(t): return max(0.0, min(1.0, t))
def e_linear(t): return t
def e_in(t): return t * t
def e_out(t): return 1 - (1 - t) ** 2
def e_inout(t): return 2 * t * t if t < .5 else 1 - ((-2 * t + 2) ** 2) / 2
def e_sine(t): return math.sin(t * math.pi / 2)
def e_quad(t): return 1 - (1 - t) ** 2
def e_cubic(t): return 1 - (1 - t) ** 3
def e_quart(t): return 1 - (1 - t) ** 4
def e_quint(t): return 1 - (1 - t) ** 5
def e_expo(t): return 1.0 if t >= 1 else 1 - 2 ** (-10 * t)
def e_circ(t): return math.sqrt(max(0.0, 1 - (t - 1) ** 2))
def e_back(t, s=1.70158):
    u = t - 1; return 1 + (s + 1) * u ** 3 + s * u ** 2
def e_anticipation(t):
    if t < .30:
        u = t / .30; return -0.15 * u * u
    u = (t - .30) / .70; return -0.15 + 1.15 * (1 - (1 - u) ** 3)
def e_spring(t):
    f = lambda x: 1 - math.exp(-6 * x) * math.cos(11 * x)
    return f(t) / f(1.0)
def e_bounce(t):
    n1, d1 = 7.5625, 2.75
    if t < 1 / d1: return n1 * t * t
    if t < 2 / d1:
        t -= 1.5 / d1; return n1 * t * t + .75
    if t < 2.5 / d1:
        t -= 2.25 / d1; return n1 * t * t + .9375
    t -= 2.625 / d1; return n1 * t * t + .984375
def e_elastic(t):
    if t in (0.0, 1.0): return t
    c4 = (2 * math.pi) / 3
    return 2 ** (-10 * t) * math.sin((t * 10 - .75) * c4) + 1
def e_step(t): return 1.0 if t >= 1 else math.floor(t * 5) / 5
def e_smooth(t): return t * t * (3 - 2 * t)
def e_hold(t):
    if t < .40: return .5 * e_cubic(t / .40)
    if t < .65: return .5
    return .5 + .5 * e_cubic((t - .65) / .35)
def e_slowmo(t):
    # fast - slow middle - fast (smoothstep inside each segment)
    if t < .30: return .45 * e_smooth(t / .30)
    if t < .70: return .45 + .10 * e_smooth((t - .30) / .40)
    return .55 + .45 * e_smooth((t - .70) / .30)
def e_gravity(t): return t * t
def e_decay(t): return (1 - math.exp(-4 * t)) / (1 - math.exp(-4))
def e_squash(t): return e_cubic(t)
def e_stagger(t): return e_cubic(clamp01(t / .76))

FUNCS = dict(linear=e_linear, easein=e_in, easeout=e_out, inout=e_inout,
             sine=e_sine, quad=e_quad, cubic=e_cubic, quart=e_quart,
             quint=e_quint, expo=e_expo, circ=e_circ, back=e_back,
             anticipation=e_anticipation, spring=e_spring, bounce=e_bounce,
             elastic=e_elastic, step=e_step, smooth=e_smooth, hold=e_hold,
             slowmo=e_slowmo, gravity=e_gravity, decay=e_decay,
             squash=e_squash, stagger=e_stagger)

# (key, English, 한글 이름, 쉬운 설명, 언제 쓰나, 태그)
ITEMS = [
 ("linear", "Linear", "리니어", "처음부터 끝까지 일정한 속도", "기계·로딩처럼 규칙적일 때", "기본"),
 ("easein", "Ease In", "이즈 인", "천천히 출발해 점점 빠르게", "화면 밖으로 나갈 때", "기본"),
 ("easeout", "Ease Out", "이즈 아웃", "빠르게 출발해 부드럽게 도착", "등장의 기본값", "자주 써요"),
 ("inout", "Ease In-Out", "이즈 인아웃", "천천히, 빠르게, 다시 천천히", "자리 이동·전환", "기본"),
 ("sine", "Sine", "사인", "물결처럼 가장 부드럽게", "페이드·배경 움직임", "자주 써요"),
 ("quad", "Quad · Power1", "쿼드", "살짝만 가속하고 감속해요", "작은 버튼·아이콘", "기본"),
 ("cubic", "Cubic · Power2", "큐빅", "무난하게 쫀득한 표준", "대부분의 등장", "자주 써요"),
 ("quart", "Quart · Power3", "쿼트", "힘 있게 착지하는 느낌", "제목이 꽂힐 때", "자주 써요"),
 ("quint", "Quint · Power4", "퀸트", "강하게 스냅, 길게 정착", "큰 숫자 강조", "포인트"),
 ("expo", "Expo", "엑스포", "폭발적으로 출발해 스르륵", "강한 첫인상", "포인트"),
 ("circ", "Circ", "서크", "원호처럼 단호하게 꺾여요", "장면 전환", "포인트"),
 ("back", "Overshoot · Back", "오버슈트", "지나쳤다 돌아와 멈춰요", "숫자·배지 확정", "포인트"),
 ("anticipation", "Anticipation", "안티시페이션", "가기 전 살짝 뒤로 당겨요", "점프·강조 전 예비동작", "원칙"),
 ("spring", "Spring", "스프링", "용수철처럼 출렁이며 정착", "카드·팝업 등장", "포인트"),
 ("bounce", "Bounce", "바운스", "공처럼 통통 튀며 도착", "재미있는 장면만", "조심히"),
 ("elastic", "Elastic", "엘라스틱", "고무줄처럼 늘어났다 진동", "엔터 장면만, 숫자 금지", "조심히"),
 ("step", "Step", "스텝", "계단처럼 뚝뚝 끊어 이동", "레트로·숫자 카운터", "포인트"),
 ("smooth", "Smoothstep", "스무스스텝", "양끝 속도 0, 매끄럽게 연결", "동작과 동작 사이", "자주 써요"),
 ("hold", "Hold", "홀드", "중간에 멈췄다 다시 움직여요", "읽을 시간을 줄 때", "자주 써요"),
 ("slowmo", "SlowMo", "슬로모", "중간 구간만 느리게", "핵심 순간 강조", "포인트"),
 ("gravity", "Gravity", "그래비티", "떨어지듯 점점 빠르게 낙하", "동전·도장 떨어뜨리기", "포인트"),
 ("decay", "Decay · Inertia", "디케이", "던진 뒤 마찰로 서서히 멈춤", "카드 던지기·스크롤", "포인트"),
 ("squash", "Squash & Stretch", "스쿼시 앤 스트레치", "눌리고 늘어나는 젤리 느낌", "캐릭터·아이콘 생동감", "원칙"),
 ("stagger", "Stagger", "스태거", "하나씩 차례로 등장해요", "표 행·목록 등장", "원칙"),
]
GROUPS = [(0, 12, "01–12", "기본 곡선"), (12, 24, "13–24", "물리감과 타이밍")]

# ---------------- helpers ----------------
def tw(d, t, f): return d.textlength(t, font=f)
def fit(text, maxw, size, bold=True):
    s = size
    while s > 18 and tw(ImageDraw.Draw(Image.new("RGB", (8, 8))), text, F(s, bold)) > maxw:
        s -= 2
    return F(s, bold)
def center(d, cx, y, t, f, fill):
    d.text((cx - tw(d, t, f) / 2, y), t, font=f, fill=fill)
def pill(d, x, y, text, fill=INK, fg=WHITE, size=27):
    f = F(size); w = tw(d, text, f) + 44
    d.rounded_rectangle([x, y, x + w, y + size + 24], (size + 24) // 2, fill=fill)
    d.text((x + 22, y + 10), text, font=f, fill=fg)
    return w
def curve_pts(fn, box, n=60, tmax=1.0):
    x0, y0, x1, y1 = box  # y0=top(1.2) y1=bottom(-0.2)
    pts = []
    for i in range(n + 1):
        t = tmax * i / n; v = fn(t)
        x = x0 + (x1 - x0) * t
        y = y1 - (y1 - y0) * ((v + 0.2) / 1.4)
        pts.append((x, y))
    return pts
def draw_curve(d, fn, box, color, width=5, tmax=1.0):
    pts = curve_pts(fn, box, tmax=tmax)
    if len(pts) > 1: d.line(pts, fill=color, width=width, joint="curve")

# ---------------- grid sheets (1080x1350, 3x4) ----------------
SHEET_W, SHEET_H = 1080, 1350
GRID_X, GRID_Y, CELL_W, CELL_H, GAP = 48, 268, 320, 252, 12
def cell_box(idx_in_sheet):
    r, c = divmod(idx_in_sheet, 3)
    x = GRID_X + c * (CELL_W + GAP); y = GRID_Y + r * (CELL_H + GAP)
    return (x, y, x + CELL_W, y + CELL_H)

def make_sheet(g):
    lo, hi, rng, label = GROUPS[g]
    img = Image.new("RGB", (SHEET_W, SHEET_H), BG)
    d = ImageDraw.Draw(img)
    pw = pill(d, 48, 52, "모션 도감 #3")
    d.text((48 + pw + 18, 62), f"이징 {rng}", font=F(28), fill=VIOLET)
    d.text((48, 122), "이징 24가지,", font=F(66), fill=INK)
    x = 48 + tw(d, "이징 24가지, ", F(66))
    # second line instead (title width)
    d.text((48, 208), "이름으로 시켜 보세요", font=F(40, False), fill=MUTED)
    t = label
    d.text((SHEET_W - 48 - tw(d, t, F(30)), 66), t, font=F(30), fill=MUTED)
    for i in range(lo, hi):
        key, en, kor, desc, use, tag = ITEMS[i]
        x0, y0, x1, y1 = cell_box(i - lo)
        d.rounded_rectangle([x0, y0, x1, y1], 24, fill=WHITE, outline=LINE, width=2)
        # curve box
        cb = (x0 + 22, y0 + 18, x1 - 22, y0 + 118)
        d.rounded_rectangle([cb[0] - 8, cb[1] - 8, cb[2] + 8, cb[3] + 8], 16, fill=(243, 242, 251))
        # arrival dashed line (v=1)
        ay = cb[3] - (cb[3] - cb[1]) * (1.2 / 1.4)
        for xx in range(int(cb[0]), int(cb[2]), 14):
            d.line([xx, ay, xx + 7, ay], fill=FAINT, width=2)
        if key == "stagger":
            for k in range(3):
                draw_curve(d, lambda t, k=k: e_cubic(clamp01((t - .12 * k) / .76)),
                           cb, VIOLET if k == 0 else (196, 186, 245), 4)
        else:
            draw_curve(d, FUNCS[key], cb, VIOLET, 5)
        d.text((x0 + 20, y0 + 136), f"{i+1:02d}", font=F(30), fill=VIOLET)
        nx = x0 + 20 + tw(d, f"{i+1:02d} ", F(30))
        d.text((nx, y0 + 138), en, font=fit(en, x1 - 16 - nx, 29), fill=INK)
        d.text((x0 + 20, y0 + 178), kor, font=fit(kor, CELL_W - 40, 27, False), fill=MUTED)
        # tag dot
        d.ellipse([x1 - 38, y0 + 20, x1 - 18, y0 + 40], fill=TAG_COLOR[tag])
    return img

SHEETS = [make_sheet(0), make_sheet(1)]
for g, s in enumerate(SHEETS):
    s.save(os.path.join(OUT, f"easing_grid_{g+1:02d}.png"))

# ---------------- element scene background ----------------
DEMO = (48, 300, 1032, 910)
TRACK_X0, TRACK_X1, TRACK_Y = 190, 860, 478
GRAPH = (150, 618, 930, 848)
SHEET_THUMB = (48, 1080, 352, 1460)      # 304x380 (sheet ratio 0.8)
CARD_BIG = (384, 1080, 1032, 1460)

def element_bg(i):
    key, en, kor, desc, use, tag = ITEMS[i]
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    pw = pill(d, 48, 52, "모션 도감 #3")
    d.text((48 + pw + 18, 62), "카드 → 실제 움직임", font=F(27), fill=VIOLET)
    t = f"{i+1:02d} / 24"
    d.text((W - 48 - tw(d, t, F(30)), 58), t, font=F(30), fill=MUTED)
    d.text((48, 126), f"{i+1:02d}", font=F(70), fill=VIOLET)
    nx = 48 + tw(d, f"{i+1:02d} ", F(70))
    d.text((nx, 134), en, font=fit(en, W - 48 - nx, 62), fill=INK)
    d.text((48, 216), f"{kor} · {desc}", font=fit(f"{kor} · {desc}", 760, 40, False), fill=MUTED)
    # tag badge
    gw = tw(d, tag, F(30)) + 44
    d.rounded_rectangle([W - 48 - gw, 210, W - 48, 268], 29, fill=TAG_COLOR[tag])
    center(d, W - 48 - gw / 2, 222, tag, F(30), WHITE)
    # demo panel
    d.rounded_rectangle(DEMO, 32, fill=PANEL, outline=LINE, width=2)
    d.text((84, 332), "실제로 움직이면", font=F(34), fill=INK)
    hint = "점 간격이 넓을수록 빨라요"
    d.text((W - 84 - tw(d, hint, F(28, False)), 338), hint, font=F(28, False), fill=MUTED)
    # track
    if key == "gravity":
        for k in range(28):
            u0, u1 = k / 28, (k + .55) / 28
            d.line([TRACK_X0 + (TRACK_X1 - TRACK_X0) * u0, 408 + 150 * u0 * u0,
                    TRACK_X0 + (TRACK_X1 - TRACK_X0) * u1, 408 + 150 * u1 * u1],
                   fill=LINE, width=5)
    else:
        d.line([TRACK_X0, TRACK_Y, TRACK_X1, TRACK_Y], fill=LINE, width=6)
    d.ellipse([TRACK_X0 - 9, TRACK_Y - 9, TRACK_X0 + 9, TRACK_Y + 9], fill=FAINT)
    # target
    ty = 558 if key == "gravity" else TRACK_Y
    d.line([TRACK_X1, ty - 74, TRACK_X1, ty + 74], fill=VIOLET, width=5)
    d.polygon([(TRACK_X1, ty - 74), (TRACK_X1 + 52, ty - 52), (TRACK_X1, ty - 30)], fill=VIOLET)
    center(d, TRACK_X1, ty + 86, "도착", F(28), VIOLET)
    # graph
    d.text((150, 856), "속도 곡선", font=F(24, False), fill=FAINT)
    gx0, gy0, gx1, gy1 = GRAPH
    ay = gy1 - (gy1 - gy0) * (1.2 / 1.4)
    for xx in range(gx0, gx1, 16):
        d.line([xx, ay, xx + 8, ay], fill=FAINT, width=2)
    d.text((gx1 + 14, ay - 16), "도착선", font=F(24, False), fill=FAINT)
    d.line([gx0, gy0, gx0, gy1], fill=LINE, width=3)
    by = gy1 - (gy1 - gy0) * (0.2 / 1.4)
    d.line([gx0, by, gx1, by], fill=LINE, width=3)
    d.text((gx1 - 70, gy1 + 8), "시간 →", font=F(24, False), fill=FAINT)
    if key == "stagger":
        for k in range(3):
            draw_curve(d, lambda t, k=k: e_cubic(clamp01((t - .12 * k) / .76)),
                       GRAPH, (196, 186, 245), 4)
    else:
        draw_curve(d, FUNCS[key], GRAPH, (206, 198, 248), 5)
    # bottom: grid position + enlarged card
    d.text((48, 944), "카드 그리드에서는", font=F(40), fill=INK)
    t2 = "왼쪽 전체 시트 · 오른쪽 선택 카드"
    d.text((W - 48 - tw(d, t2, F(28, False)), 954), t2, font=F(28, False), fill=MUTED)
    g = 0 if i < 12 else 1
    thumb = SHEETS[g].resize((SHEET_THUMB[2] - SHEET_THUMB[0], SHEET_THUMB[3] - SHEET_THUMB[1]))
    img.paste(thumb, (SHEET_THUMB[0], SHEET_THUMB[1]))
    d.rounded_rectangle(SHEET_THUMB, 18, outline=LINE, width=2)
    # enlarged card drawn natively (no aspect distortion) with plain description
    bx0, by0, bx1, by1 = CARD_BIG
    d.rounded_rectangle(CARD_BIG, 24, fill=WHITE, outline=VIOLET, width=4)
    cb = (bx0 + 36, by0 + 30, bx1 - 36, by0 + 196)
    d.rounded_rectangle([cb[0] - 10, cb[1] - 10, cb[2] + 10, cb[3] + 10], 18,
                        fill=(243, 242, 251))
    ay2 = cb[3] - (cb[3] - cb[1]) * (1.2 / 1.4)
    for xx in range(int(cb[0]), int(cb[2]), 16):
        d.line([xx, ay2, xx + 8, ay2], fill=FAINT, width=2)
    if key == "stagger":
        for k in range(3):
            draw_curve(d, lambda t, k=k: e_cubic(clamp01((t - .12 * k) / .76)),
                       cb, VIOLET if k == 0 else (196, 186, 245), 6)
    else:
        draw_curve(d, FUNCS[key], cb, VIOLET, 7)
    d.ellipse([bx1 - 62, by0 + 34, bx1 - 30, by0 + 66], fill=TAG_COLOR[tag])
    d.text((bx0 + 36, by0 + 228), f"{i+1:02d}", font=F(46), fill=VIOLET)
    nx2 = bx0 + 36 + tw(d, f"{i+1:02d} ", F(46))
    d.text((nx2, by0 + 232), en, font=fit(en, bx1 - 36 - nx2, 44), fill=INK)
    d.text((bx0 + 36, by0 + 292), f"{kor} · {desc}",
           font=fit(f"{kor} · {desc}", bx1 - bx0 - 72, 36, False), fill=MUTED)
    # use line + order pill
    d.text((48, 1496), f"언제 쓰나 · {use}", font=fit(f"언제 쓰나 · {use}", W - 96, 38, False), fill=INK)
    pill(d, 48, 1562, f"주문 표기  {en}", fill=VIOLET, size=30)
    return img

BGS = [element_bg(i) for i in range(24)]

def ball(d, cx, cy, r, sx=1.0, sy=1.0, color=VIOLET):
    d.ellipse([cx - r * sx, cy - r * sy, cx + r * sx, cy + r * sy], fill=color)
    d.ellipse([cx - r * .42, cy - r * .55, cx - r * .05, cy - r * .18], fill=(255, 255, 255))

def element_frame(i, f_in_seg):
    """45 frames: 0-29 motion (1.0s), 30-44 hold."""
    key, en, kor, desc, use, tag = ITEMS[i]
    img = BGS[i].copy(); d = ImageDraw.Draw(img)
    t = clamp01(f_in_seg / 29) if f_in_seg < 30 else 1.0
    fn = FUNCS[key]
    # ghost trail (spacing = speed)
    for k in range(11):
        tt = k / 10
        if tt > t: break
        p = fn(tt)
        if key == "gravity":
            gx = TRACK_X0 + (TRACK_X1 - TRACK_X0) * tt
            gy = 408 + 150 * tt * tt
        elif key == "stagger":
            gx = TRACK_X0 + (TRACK_X1 - TRACK_X0) * e_cubic(clamp01(tt / .76)); gy = TRACK_Y
        else:
            gx = TRACK_X0 + (TRACK_X1 - TRACK_X0) * p; gy = TRACK_Y
        r = 7 + 5 * tt
        d.ellipse([gx - r, gy - r, gx + r, gy + r], fill=(206, 198, 248))
    # main ball(s)
    if key == "stagger":
        for k in range(3):
            p = e_cubic(clamp01((t - .12 * k) / .76))
            bx = TRACK_X0 + (TRACK_X1 - TRACK_X0) * p
            ball(d, bx, TRACK_Y + (k - 1) * 86, 34,
                 color=VIOLET if k == 0 else (150, 132, 240))
    elif key == "gravity":
        bx = TRACK_X0 + (TRACK_X1 - TRACK_X0) * t
        by = 408 + 150 * t * t
        ball(d, bx, by, 44)
    elif key == "squash":
        p = fn(t); bx = TRACK_X0 + (TRACK_X1 - TRACK_X0) * p
        if t < .8: sx, sy = 1.22, .84
        elif t < .95: sx, sy = .82, 1.14
        else: sx, sy = 1.0, 1.0
        ball(d, bx, TRACK_Y, 44, sx, sy)
    elif key == "bounce":
        p = fn(t); bx = TRACK_X0 + (TRACK_X1 - TRACK_X0) * p
        hop = abs(math.sin(math.pi * min(t * 2.6, 2.6))) * 64 * (1 - t)
        ball(d, bx, TRACK_Y - hop, 44)
    else:
        p = fn(t); bx = TRACK_X0 + (TRACK_X1 - TRACK_X0) * p
        ball(d, bx, TRACK_Y, 44)
    # graph progress + dot
    if key == "stagger":
        for k in range(3):
            draw_curve(d, lambda tt, k=k: e_cubic(clamp01((tt - .12 * k) / .76)),
                       GRAPH, VIOLET if k == 0 else (150, 132, 240), 6, tmax=t)
        v = e_cubic(clamp01(t / .76))
    else:
        draw_curve(d, fn, GRAPH, VIOLET, 7, tmax=t)
        v = fn(t)
    gx0, gy0, gx1, gy1 = GRAPH
    dx = gx0 + (gx1 - gx0) * t
    dy = gy1 - (gy1 - gy0) * ((v + 0.2) / 1.4)
    d.ellipse([dx - 13, dy - 13, dx + 13, dy + 13], fill=VIOLET, outline=WHITE, width=4)
    # phase chip
    if f_in_seg >= 30:
        d.rectangle([560, 326, W - 76, 392], fill=PANEL)
        label = "도착 · 정지 홀드"
        wch = tw(d, label, F(27)) + 44
        d.rounded_rectangle([W - 84 - wch, 330, W - 84, 330 + 51], 25, fill=INK)
        d.text((W - 84 - wch + 22, 340), label, font=F(27), fill=WHITE)
    # sheet highlight
    g = 0 if i < 12 else 1
    cx0, cy0, cx1, cy1 = cell_box(i - GROUPS[g][0])
    sx = (SHEET_THUMB[2] - SHEET_THUMB[0]) / SHEET_W
    sy = (SHEET_THUMB[3] - SHEET_THUMB[1]) / SHEET_H
    hx0 = SHEET_THUMB[0] + cx0 * sx; hy0 = SHEET_THUMB[1] + cy0 * sy
    hx1 = SHEET_THUMB[0] + cx1 * sx; hy1 = SHEET_THUMB[1] + cy1 * sy
    pulse = 4 + (2 if (f_in_seg // 8) % 2 else 0)
    d.rounded_rectangle([hx0 - 3, hy0 - 3, hx1 + 3, hy1 + 3], 10, outline=VIOLET, width=pulse)
    # overall progress
    d.rounded_rectangle([48, 1670, W - 48, 1682], 6, fill=LINE)
    pw = max(14, (W - 96) * (i + (f_in_seg + 1) / 45) / 24)
    d.rounded_rectangle([48, 1670, 48 + pw, 1682], 6, fill=VIOLET)
    return img

# ---------------- intro / divider / outro ----------------
def intro_frame(f, total=81):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    pw = pill(d, 48, 70, "모션 도감 #3", size=28)
    d.text((48 + pw + 18, 82), "이징 24가지", font=F(30), fill=VIOLET)
    d.text((48, 168), "‘좀 더 쫀득하게’ 말고", font=F(76), fill=INK)
    x = 48
    d.text((x, 262), "이름", font=F(88), fill=VIOLET); x += tw(d, "이름", F(88))
    d.text((x, 262), "으로 시켜 보세요", font=F(88), fill=INK)
    d.text((48, 384), "이징은 움직이는 속도의 모양입니다.", font=F(42, False), fill=MUTED)
    d.text((48, 442), "같은 거리, 같은 시간 — 느낌만 달라요.", font=F(42, False), fill=MUTED)
    # three race tracks
    t = clamp01(f / 48)
    races = [("Linear · 일정하게", e_linear, FAINT),
             ("Ease Out · 부드럽게 도착", e_out, VIOLET),
             ("Bounce · 통통 튀며 도착", e_bounce, TEAL)]
    d.rounded_rectangle([48, 540, 1032, 1120], 32, fill=WHITE, outline=LINE, width=2)
    for r, (label, fn, color) in enumerate(races):
        y = 660 + r * 168
        d.text((96, y - 78), label, font=F(36), fill=INK)
        d.line([150, y, 880, y], fill=LINE, width=6)
        d.line([880, y - 52, 880, y + 52], fill=color, width=5)
        for k in range(11):
            tt = k / 10
            if tt > t: break
            gx = 150 + 730 * fn(tt)
            d.ellipse([gx - 8, y - 8, gx + 8, y + 8], fill=(220, 222, 238))
        bx = 150 + 730 * fn(t)
        hop = abs(math.sin(math.pi * min(t * 2.6, 2.6))) * 44 * (1 - t) if r == 2 else 0
        ball(d, bx, y - hop, 38, color=color)
    steps = ["1  카드에서 이름 찾기", "2  실제 움직임 보기", "3  이름 그대로 주문하기"]
    for s_i, s in enumerate(steps):
        y = 1200 + s_i * 128
        appear = clamp01((f - 18 - s_i * 10) / 12)
        if appear <= 0: continue
        yy = y + int((1 - appear) * 36)
        d.rounded_rectangle([48, yy, 1032, yy + 104], 26, fill=WHITE, outline=LINE, width=2)
        d.text((96, yy + 26), s, font=F(46), fill=INK)
    return img

def divider_frame(g, f, total=30):
    lo, hi, rng, label = GROUPS[g]
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    pw = pill(d, 48, 70, "모션 도감 #3", size=28)
    d.text((48 + pw + 18, 82), f"이징 {rng}", font=F(30), fill=VIOLET)
    d.text((48, 150), label, font=F(76), fill=INK)
    d.text((48, 248), "카드에서 이름을 먼저 익혀 보세요", font=F(36, False), fill=MUTED)
    sheet = SHEETS[g].resize((984, 1230))
    img.paste(sheet, (48, 340))
    d.rounded_rectangle([48, 340, 1032, 1570], 24, outline=LINE, width=2)
    # highlight sweeps cells in order
    idx = min(11, int(f / total * 12))
    cx0, cy0, cx1, cy1 = cell_box(idx)
    sx, sy = 984 / SHEET_W, 1230 / SHEET_H
    d.rounded_rectangle([48 + cx0 * sx - 4, 340 + cy0 * sy - 4,
                         48 + cx1 * sx + 4, 340 + cy1 * sy + 4], 16, outline=VIOLET, width=6)
    return img

def outro_frame(f, total=72):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    pill(d, 48, 70, "모션 도감 #3", size=28)
    d.text((48, 180), "이름이 곧", font=F(88), fill=INK)
    d.text((48, 286), "주문서입니다", font=F(88), fill=VIOLET)
    d.text((48, 410), "이렇게 적으면 누구나 같은 그림을 봅니다", font=F(40, False), fill=MUTED)
    rows = [("표지 제목", "Ease Out 0.5초"),
            ("핵심 숫자", "Overshoot 작게"),
            ("표 행 등장", "Stagger 70ms"),
            ("마무리", "Hold 1초 · 정지")]
    for r, (role, name) in enumerate(rows):
        y = 540 + r * 150
        appear = clamp01((f - 8 - r * 9) / 12)
        if appear <= 0: continue
        yy = y + int((1 - appear) * 34)
        d.rounded_rectangle([48, yy, 1032, yy + 124], 26, fill=WHITE, outline=LINE, width=2)
        d.text((96, yy + 38), role, font=F(42), fill=MUTED)
        d.text((430, yy + 32), name, font=fit(name, 560, 50), fill=INK)
    # save CTA
    if f > 44:
        d.rounded_rectangle([48, 1220, 1032, 1380], 32, fill=INK)
        center(d, W // 2, 1252, "저장해 두고", F(54), WHITE)
        center(d, W // 2, 1320, "제작 전에 이름으로 골라 보세요", F(36, False), (206, 198, 248))
    return img

# ---------------- timeline ----------------
timeline = []  # (kind, index, frame_in_seg, seg_len)
for f in range(81): timeline.append(("intro", 0, f, 81))
for g in range(2):
    for f in range(30): timeline.append(("divider", g, f, 30))
    lo, hi = GROUPS[g][0], GROUPS[g][1]
    for i in range(lo, hi):
        for f in range(45): timeline.append(("item", i, f, 45))
for f in range(72): timeline.append(("outro", 0, f, 72))
TOTAL = len(timeline)
print(f"frames={TOTAL} dur={TOTAL/FPS:.1f}s")

def render_frame(entry):
    kind, idx, f, seg = entry
    if kind == "intro": return intro_frame(f, seg)
    if kind == "divider": return divider_frame(idx, f, seg)
    if kind == "outro": return outro_frame(f, seg)
    return element_frame(idx, f)

# cover + contact sheet (final hold frames)
intro_frame(80).save(os.path.join(OUT, "cover.png"))
thumbs = [element_frame(i, 44).resize((270, 480)) for i in range(24)]
sheet = Image.new("RGB", (270 * 6, 480 * 4), WHITE)
for i, th in enumerate(thumbs):
    sheet.paste(th, ((i % 6) * 270, (i // 6) * 480))
sheet.save(os.path.join(OUT, "contact_sheet.png"))

# ---------------- audio (original synth pad + tick/pop) ----------------
SR = 44100
dur = TOTAL / FPS
audio = np.zeros(int(SR * dur) + SR, dtype=np.float64)
def add_tone(start, freq0, freq1, length, amp, decay=3.0):
    n = int(SR * length); s = int(SR * start)
    t = np.arange(n) / SR
    freq = freq0 + (freq1 - freq0) * (t / length)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.exp(-decay * t / length) * np.minimum(1, t / .01)
    audio[s:s + n] += amp * np.sin(phase) * env
def add_pad(start, length, freqs, amp=.028):
    s = int(SR * start); n = min(int(SR * length), len(audio) - s)
    if n <= 0: return
    t = np.arange(n) / SR
    env = np.minimum(1, t / .4) * np.minimum(1, (length - t) / .4)
    for fr in freqs:
        audio[s:s + n] += amp * np.sin(2 * np.pi * fr * t) * env
CHORDS = [[261.6, 329.6, 392.0], [220.0, 261.6, 329.6],
          [174.6, 220.0, 261.6], [196.0, 246.9, 293.7]]
pos = 0.0
seg_starts = []
cur = None
for n_i, (kind, idx, f, seg) in enumerate(timeline):
    if f == 0:
        seg_starts.append((n_i / FPS, kind, idx))
for s_i, (start, kind, idx) in enumerate(seg_starts):
    if kind == "item":
        add_tone(start + .02, 1250, 1250, .06, .030, decay=6)
        add_tone(start + 1.0, 520, 820, .16, .045)
    elif kind in ("divider", "outro"):
        add_tone(start + .05, 660, 990, .22, .045)
    elif kind == "intro":
        add_tone(start + .1, 523, 784, .3, .045)
for c in range(int(dur // 4) + 1):
    add_pad(c * 4, 4.2, CHORDS[c % 4])
audio = audio[:int(SR * dur)]
peak = np.max(np.abs(audio))
if peak > 0: audio *= 0.53 / peak
stereo = np.stack([audio, audio], axis=1)
pcm = (np.clip(stereo, -1, 1) * 32767).astype(np.int16)
wav_path = os.path.join(OUT, "_audio.wav")
with wave.open(wav_path, "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes(pcm.tobytes())

# ---------------- encode ----------------
mp4 = os.path.join(OUT, "easing_intro_24.mp4")
proc = subprocess.Popen(
    ["ffmpeg", "-y", "-v", "error",
     "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
     "-i", wav_path,
     "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "medium",
     "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", mp4],
    stdin=subprocess.PIPE)
for entry in timeline:
    proc.stdin.write(render_frame(entry).tobytes())
proc.stdin.close(); proc.wait()
os.remove(wav_path)
print("done", mp4, os.path.getsize(mp4))
