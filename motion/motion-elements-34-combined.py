#!/usr/bin/env python3
"""모션 요소 34종: 카드 그리드 + 실제 움직임 결합 영상 (1080x1920, 30fps).

구조: 인트로 → 그룹 시트(01-12/13-24/25-34) → 요소별
  상단 실제 모션 데모 + 하단 전체 시트 위치 하이라이트 & 선택 카드 확대
→ 아웃트로(주문 표기).
요소당 1.5초: 모션 재생 1.0초 + 완료 정지 홀드 0.5초.
"""
import math, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.expanduser("~/workspace/instagram-operation/motion-elements-plus")
OUT = os.path.join(BASE, "grid-motion-combined")
GRID = os.path.join(BASE, "grid-v2")
SRC_MP4 = os.path.join(BASE, "motion_plus_34_examples.mp4")
FRAMES_DIR = "/tmp/motion34_frames"
os.makedirs(OUT, exist_ok=True)
os.makedirs(FRAMES_DIR, exist_ok=True)

W, H, FPS = 1080, 1920, 30
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
def F(s, b=True): return ImageFont.truetype(BOLD if b else REG, int(s))

INK = (16, 24, 40); BLUE = (29, 111, 242); MUTED = (102, 112, 133)
FAINT = (152, 162, 179); LINE = (208, 217, 228); WHITE = (255, 255, 255)
TEAL = (20, 184, 166); ROSE = (224, 80, 123); DARK = (12, 17, 26)
GRADE_COLOR = {"A": BLUE, "B": (71, 84, 103), "C": ROSE}
GRADE_LABEL = {"A": "A 핵심", "B": "B 액센트", "C": "C 제한"}

ITEMS = [
 (1,"Rolling Numbers","롤링 넘버 · 숫자 확정","A"),
 (2,"Count-Up","카운트업 · 0부터 셈","A"),
 (3,"Odometer","오도미터 · 계기판 릴","B"),
 (4,"Countdown Tick","카운트다운 · 마감","A"),
 (5,"Delta Pop","델타 팝 · 증감 배지","A"),
 (6,"Price Slash","가격 슬래시 · 취소선","A"),
 (7,"Rank Swap","순위 스왑 · 자리 교체","B"),
 (8,"Underline Draw","밑줄 드로잉 · 핵심 표시","A"),
 (9,"Circle Annotation","동그라미 표시","A"),
 (10,"Check Draw","체크 드로잉 · 완료","A"),
 (11,"Strikethrough Draw","취소선 · 반례","A"),
 (12,"Margin Note","여백 메모 · 예외","A"),
 (13,"Stamp Pop","도장 팝 · 확정","B"),
 (14,"Bar Grow","막대 성장 · 비교","A"),
 (15,"Line Draw","선 드로잉 · 흐름","A"),
 (16,"Donut Sweep","도넛 스윕 · 비율","A"),
 (17,"Progress Fill","진행 바 · 남은 양","A"),
 (18,"Row Sweep","행 스윕 · 표 짚기","A"),
 (19,"Scale Compare","크기 비교","B"),
 (20,"Shared Element Morph","공유 요소 모프 · 연결","A"),
 (21,"Card Stack","카드 스택 · 쌓기","B"),
 (22,"Calendar Flip","달력 플립 · 날짜","B"),
 (23,"Before/After Wipe","전후 와이프","B"),
 (24,"Receipt Print","영수증 출력 · 합산","B"),
 (25,"Ticket Tear","티켓 찢기","C"),
 (26,"Spotlight Dim","스포트라이트 · 한곳만","B"),
 (27,"Magnifier Zoom","돋보기 줌 · 확대","B"),
 (28,"Parallax Layers","패럴랙스 · 깊이감","B"),
 (29,"Ken Burns","켄 번즈 · 사진 줌","B"),
 (30,"Route Draw","경로 드로잉 · 지도","B"),
 (31,"Bookmark Fill","북마크 채움 · 저장","A"),
 (32,"Cursor Tap","커서 탭 · 버튼","B"),
 (33,"Marquee","마퀴 · 하단 띠","B"),
 (34,"Particle Burst","파티클 버스트 · 축하","C"),
]
GROUPS = [(0, 12, "01–12", "숫자 확정과 표시"),
          (12, 24, "13–24", "데이터와 장면 연결"),
          (24, 34, "25–34", "공간과 행동 유도")]

# ---------- source frames ----------
if len(os.listdir(FRAMES_DIR)) < 34 * 33:
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", SRC_MP4,
                    os.path.join(FRAMES_DIR, "f_%04d.png")], check=True)
SRC = [Image.open(os.path.join(FRAMES_DIR, f"f_{i+1:04d}.png")).convert("RGB")
       for i in range(34 * 33)]
SHEETS = [Image.open(os.path.join(GRID, f"motion34_grid_{i:02d}.png")).convert("RGB")
          for i in (1, 2, 3)]

def tw(d, t, f): return d.textlength(t, font=f)
def ct(d, cx, y, t, f, fill=INK):
    d.text((cx - tw(d, t, f) / 2, y), t, font=f, fill=fill)
def fit(t, maxw, size):
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    while size > 30 and tw(d, t, F(size)) > maxw:
        size -= 2
    return F(size)
def ease(t): return 1 - (1 - max(0.0, min(1.0, t))) ** 3
def clamp(t): return max(0.0, min(1.0, t))

def background():
    img = Image.new("RGB", (W, H), (233, 239, 245))
    top, bot = (224, 233, 243), (248, 250, 252)
    px = img.load()
    for y in range(H):
        t = y / H
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        for x in range(0, W, 4):
            for dx in range(4):
                px[x + dx, y] = c
    return img
BG = background()

def pill(d, x, y, text, fill=INK, fg=WHITE, size=26):
    f = F(size); pw = tw(d, text, f) + 40
    d.rounded_rectangle([x, y, x + pw, y + 54], 27, fill=fill)
    ct(d, x + pw / 2, y + 9, text, f, fg)
    return pw

def shadow_paste(img, box, radius=28, alpha=36, blur=12, dy=8):
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        [box[0], box[1] + dy, box[2], box[3] + dy], radius=radius,
        fill=(15, 23, 42, alpha))
    return Image.alpha_composite(
        img.convert("RGBA"), sh.filter(ImageFilter.GaussianBlur(blur))).convert("RGB")

# grid cell geometry in sheet coords (from make_grid.py)
GX, GY, GAP, CW, CH = 48, 312, 16, 317, 237
def cell_box(idx):
    """idx 0-based global -> (sheet_no, box in sheet coords)"""
    if idx < 12: sheet, local = 0, idx
    elif idx < 24: sheet, local = 1, idx - 12
    else: sheet, local = 2, idx - 24
    r, c = divmod(local, 3)
    x = GX + c * (CW + GAP); y = GY + r * (CH + GAP)
    return sheet, (x, y, x + CW, y + CH)

# ---------- element static background ----------
DEMO_BOX = (48, 300, 1032, 1060)          # dark panel
DEMO_IN = (80, 335, 1000, 1025)           # 920x690 demo image
SHEET_THUMB = (48, 1170, 400, 1610)       # 352x440
CARD_BIG = (432, 1170, 1032, 1619)        # 600x449

def element_bg(idx):
    n, name, kor, grade = ITEMS[idx]
    img = BG.copy(); d = ImageDraw.Draw(img)
    pw = pill(d, 48, 52, "모션 도감 #2")
    d.text((48 + pw + 18, 62), "카드 → 실제 움직임", font=F(27), fill=BLUE)
    t = f"{idx+1:02d} / 34"
    d.text((W - 48 - tw(d, t, F(30)), 58), t, font=F(30), fill=MUTED)
    # title: blue number + english
    d.text((48, 132), f"{n:02d}", font=F(72), fill=BLUE)
    nx = 48 + tw(d, f"{n:02d}", F(72)) + 22
    d.text((nx, 138), name, font=fit(name, W - 48 - nx, 66), fill=INK)
    d.text((48, 226), kor, font=F(42, False), fill=MUTED)
    # grade badge right
    gl = GRADE_LABEL[grade]; f = F(30); gw = tw(d, gl, f) + 44
    d.rounded_rectangle([W - 48 - gw, 222, W - 48, 280], 29, fill=GRADE_COLOR[grade])
    ct(d, W - 48 - gw / 2, 234, gl, f, WHITE)
    # demo panel
    img = shadow_paste(img, DEMO_BOX, 32, 44, 14, 10)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(DEMO_BOX, 32, fill=DARK)
    # bottom section title
    d.text((48, 1096), "카드 그리드에서는", font=F(40), fill=INK)
    t2 = "위치 확인 · 카드 확대"
    d.text((W - 48 - tw(d, t2, F(32, False)), 1104), t2, font=F(32, False), fill=MUTED)
    # sheet thumbnail
    sheet_no, cbox = cell_box(idx)
    thumb = SHEETS[sheet_no].resize((352, 440), Image.LANCZOS)
    img = shadow_paste(img, SHEET_THUMB, 20, 30, 10, 6)
    img.paste(thumb, (SHEET_THUMB[0], SHEET_THUMB[1]))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(SHEET_THUMB, 20, outline=LINE, width=2)
    # enlarged card
    card = SHEETS[sheet_no].crop(cbox).resize((600, 449), Image.LANCZOS)
    img = shadow_paste(img, CARD_BIG, 24, 36, 12, 8)
    # rounded-corner mask for card
    mask = Image.new("L", (600, 449), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, 600, 449], 24, fill=255)
    img.paste(card, (CARD_BIG[0], CARD_BIG[1]), mask)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(CARD_BIG, 24, outline=BLUE, width=4)
    ct(d, (SHEET_THUMB[0] + SHEET_THUMB[2]) / 2, 1626,
       f"전체 시트 {sheet_no+1} / 3", F(30, False), MUTED)
    ct(d, (CARD_BIG[0] + CARD_BIG[2]) / 2, 1632,
       "선택한 카드 확대", F(30, False), MUTED)
    # order notation pill
    order = f"주문 표기   {n:02d} {name}"
    f = F(36); ow = tw(d, order, f) + 64
    d.rounded_rectangle([(W - ow) / 2, 1700, (W + ow) / 2, 1772], 36, fill=INK)
    ct(d, W / 2, 1714, order, f, WHITE)
    # overall progress
    d.rounded_rectangle([48, 1812, W - 48, 1824], 6, fill=LINE)
    d.rounded_rectangle([48, 1812, 48 + (W - 96) * (idx + 1) / 34, 1824], 6, fill=BLUE)
    ct(d, W / 2, 1846, "이름을 그대로 적으면 같은 움직임으로 제작됩니다",
       F(32, False), FAINT)
    return img

def element_frame(bg, idx, f_in_seg):
    """f_in_seg 0..44 (1.5s): 0..29 motion, 30..44 hold."""
    img = bg.copy()
    src_i = idx * 33 + (min(32, int(f_in_seg / 30 * 33)) if f_in_seg < 30 else 32)
    demo = SRC[src_i].crop((20, 235, 700, 745)).resize((920, 690), Image.LANCZOS)
    mask = Image.new("L", (920, 690), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, 920, 690], 24, fill=255)
    img.paste(demo, (DEMO_IN[0], DEMO_IN[1]), mask)
    d = ImageDraw.Draw(img)
    # LIVE chip
    pill(d, 76, 322, "● 실제 움직임", fill=BLUE, size=25)
    # phase bar inside panel bottom
    bx0, bx1, by = 80, 1000, 1036
    d.rounded_rectangle([bx0, by, bx1, by + 10], 5, fill=(55, 65, 81))
    if f_in_seg < 30:
        d.rounded_rectangle([bx0, by, bx0 + (bx1 - bx0) * (f_in_seg + 1) / 45, by + 10],
                            5, fill=BLUE)
    else:
        d.rounded_rectangle([bx0, by, bx0 + (bx1 - bx0) * 30 / 45, by + 10], 5, fill=BLUE)
        d.rounded_rectangle([bx0 + (bx1 - bx0) * 30 / 45, by,
                             bx0 + (bx1 - bx0) * (f_in_seg + 1) / 45, by + 10],
                            5, fill=TEAL)
        # hold chip
        t = "완료 · 정지 홀드"
        f = F(27); cw_ = tw(d, t, f) + 44
        d.rounded_rectangle([1000 - cw_, 322, 1000, 376], 27, fill=TEAL)
        ct(d, 1000 - cw_ / 2, 333, t, f, WHITE)
    # highlight pulse on sheet thumb cell
    sheet_no, cbox = cell_box(idx)
    sx = 352 / 1080; sy = 440 / 1350
    hx0 = SHEET_THUMB[0] + cbox[0] * sx; hy0 = SHEET_THUMB[1] + cbox[1] * sy
    hx1 = SHEET_THUMB[0] + cbox[2] * sx; hy1 = SHEET_THUMB[1] + cbox[3] * sy
    pulse = 1 - clamp(f_in_seg / 12) if f_in_seg < 12 else 0
    grow = 10 * pulse
    d.rounded_rectangle([hx0 - 4 - grow, hy0 - 4 - grow, hx1 + 4 + grow, hy1 + 4 + grow],
                        12, outline=BLUE, width=6 if pulse > 0 else 5)
    return img

# ---------- intro / divider / outro ----------
def intro_frame(f, total=72):
    img = BG.copy(); d = ImageDraw.Draw(img)
    pw = pill(d, 48, 70, "모션 도감 #2", size=28)
    d.text((48 + pw + 18, 82), "추가 요소 34가지", font=F(30), fill=BLUE)
    a = ease(f / 18)
    d.text((48, 170), "모션 요소 34가지,", font=F(84), fill=INK)
    x = 48
    d.text((x, 272), "카드", font=F(84), fill=BLUE); x += tw(d, "카드", F(84))
    d.text((x, 272), "와 ", font=F(84), fill=INK); x += tw(d, "와 ", F(84))
    d.text((x, 272), "실제 움직임", font=F(84), fill=BLUE)
    d.text((48, 392), "한 화면에서 바로 비교합니다", font=F(44, False), fill=MUTED)
    # three sheets rise in staggered
    for i, sheet in enumerate(SHEETS):
        p = ease(clamp((f - 10 - i * 8) / 22))
        if p <= 0: continue
        thumb = sheet.resize((320, 400), Image.LANCZOS)
        x = 48 + i * 336; y = int(560 + (1 - p) * 90)
        img = shadow_paste(img, (x, y, x + 320, y + 400), 18, int(34 * p), 10, 6)
        if p < 1:
            thumb = Image.blend(BG.crop((x, y, x + 320, y + 400)), thumb, p)
        img.paste(thumb, (x, y))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([x, y, x + 320, y + 400], 18, outline=LINE, width=2)
        ct(d, x + 160, y + 418, ["01–12", "13–24", "25–34"][i], F(34), INK)
    steps = [("1", "카드에서 이름 찾기"), ("2", "실제 움직임 보기"),
             ("3", "이름 그대로 주문하기")]
    for i, (num, t) in enumerate(steps):
        p = ease(clamp((f - 34 - i * 9) / 16))
        if p <= 0: continue
        y = 1120 + i * 150
        d.ellipse([88, y, 88 + 84, y + 84], fill=BLUE)
        ct(d, 88 + 42, y + 14, num, F(46), WHITE)
        d.text((216, y + 12), t, font=F(54), fill=INK)
    ct(d, W / 2, 1650, "요소당 1.5초 · 모션 재생 후 정지 홀드", F(36, False), MUTED)
    ct(d, W / 2, 1720, "A 핵심 17 · B 액센트 15 · C 제한 2", F(36), INK)
    return img

def divider_frame(gi, f, total=30):
    start, end, rng, label = GROUPS[gi]
    img = BG.copy(); d = ImageDraw.Draw(img)
    pw = pill(d, 48, 64, f"시트 {gi+1} / 3", size=28)
    d.text((48 + pw + 18, 76), rng, font=F(32), fill=BLUE)
    d.text((48, 150), label, font=F(76), fill=INK)
    d.text((48, 248), "카드 위치를 먼저 보고, 하나씩 실제 움직임으로 확인합니다",
           font=F(36, False), fill=MUTED)
    sheet = SHEETS[gi].resize((900, 1125), Image.LANCZOS)
    x, y = 90, 360
    img = shadow_paste(img, (x, y, x + 900, y + 1125), 24, 40, 14, 10)
    img.paste(sheet, (x, y))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x, y, x + 900, y + 1125], 24, outline=LINE, width=2)
    # highlight sweeps across cells in order
    count = end - start
    cur = min(count - 1, int(clamp(f / total) * count))
    _, cbox = cell_box(start + cur)
    sx, sy = 900 / 1080, 1125 / 1350
    d.rounded_rectangle([x + cbox[0] * sx - 5, y + cbox[1] * sy - 5,
                         x + cbox[2] * sx + 5, y + cbox[3] * sy + 5],
                        14, outline=BLUE, width=7)
    ct(d, W / 2, 1560, f"{rng} · {count}종", F(44), INK)
    ct(d, W / 2, 1640, "다음 장면부터 카드 확대와 실제 움직임이 함께 나옵니다",
       F(34, False), MUTED)
    return img

def outro_frame(f, total=66):
    img = BG.copy(); d = ImageDraw.Draw(img)
    pill(d, 48, 70, "모션 도감 #2", size=28)
    d.text((48, 180), "이름이 곧", font=F(88), fill=INK)
    d.text((48, 286), "주문서입니다", font=F(88), fill=BLUE)
    d.text((48, 420), "제작 지시에 영문 이름을 그대로 적으세요",
           font=F(42, False), fill=MUTED)
    lines = [("표지", "Rolling Numbers"), ("비교", "Bar Grow"),
             ("반례", "Strikethrough Draw"), ("마무리", "Bookmark Fill")]
    for i, (role, name) in enumerate(lines):
        p = ease(clamp((f - 8 - i * 9) / 16))
        if p <= 0: continue
        y = 560 + i * 150
        img = shadow_paste(img, (48, y, 1032, y + 118), 24, int(30 * p), 10, 6)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([48, y, 1032, y + 118], 24, fill=WHITE)
        d.text((96, y + 30), role, font=F(44), fill=MUTED)
        d.text((300, y + 24), name, font=fit(name, 660, 52), fill=INK)
        d.text((96, y + 30), "›", font=F(44), fill=BLUE)
    # grade guide
    gy = 1240
    for i, (g, t) in enumerate([("A", "핵심 17종 · 일상 무기"),
                                 ("B", "액센트 15종 · 장면 한정"),
                                 ("C", "제한 2종 · 엔터 전용")]):
        y = gy + i * 104
        d.ellipse([88, y, 88 + 68, y + 68], fill=GRADE_COLOR[g])
        ct(d, 88 + 34, y + 10, g, F(40), WHITE)
        d.text((196, y + 8), t, font=F(44), fill=INK)
    ct(d, W / 2, 1620, "한 장면 주인공 1개 · 등장 후 정지 · 읽기 홀드",
       F(36, False), MUTED)
    ct(d, W / 2, 1700, "SM town · 모션 요소 34종 카드+실제 움직임 결합본",
       F(34, False), FAINT)
    return img

# ---------- timeline ----------
INTRO, DIV, SEG, OUTRO = 72, 30, 45, 66
timeline = []          # (kind, index, frame_in_seg)
for f in range(INTRO): timeline.append(("intro", 0, f))
for gi, (start, end, _, _) in enumerate(GROUPS):
    for f in range(DIV): timeline.append(("div", gi, f))
    for idx in range(start, end):
        for f in range(SEG): timeline.append(("elem", idx, f))
for f in range(OUTRO): timeline.append(("outro", 0, f))
TOTAL = len(timeline)
print("frames", TOTAL, "duration", TOTAL / FPS)

# ---------- audio (original synth: soft pad + tick/pop) ----------
def make_audio(path):
    sr = 44100
    dur = TOTAL / FPS
    t = np.arange(int(sr * dur)) / sr
    audio = np.zeros_like(t)
    # pad chords per group section (very low)
    chords = [(220.0, 261.63, 329.63), (196.0, 246.94, 293.66),
              (174.61, 220.0, 261.63)]
    bounds = []
    pos = INTRO / FPS
    for gi, (start, end, _, _) in enumerate(GROUPS):
        bounds.append((pos, pos + (DIV + (end - start) * SEG) / FPS, gi))
        pos += (DIV + (end - start) * SEG) / FPS
    for a, b, gi in bounds:
        m = (t >= a) & (t < b)
        env = np.minimum(1, np.minimum((t[m] - a) / 0.6, (b - t[m]) / 0.6))
        for fq in chords[gi]:
            audio[m] += 0.016 * env * np.sin(2 * np.pi * fq * t[m])
    # intro/outro pad
    for a, b in [(0, INTRO / FPS), (dur - OUTRO / FPS, dur)]:
        m = (t >= a) & (t < b)
        env = np.minimum(1, np.minimum((t[m] - a) / 0.5, (b - t[m]) / 0.5))
        for fq in chords[0]:
            audio[m] += 0.016 * env * np.sin(2 * np.pi * fq * t[m])
    def blip(at, f0, f1, length, amp):
        i0 = int(at * sr); n = int(length * sr)
        if i0 + n > len(audio): n = len(audio) - i0
        tt = np.arange(n) / sr
        freq = f0 + (f1 - f0) * (tt / length)
        phase = 2 * np.pi * np.cumsum(freq) / sr
        audio[i0:i0 + n] += amp * np.sin(phase) * np.exp(-tt * 22)
    # element ticks (start) and pops (motion complete at +1.0s)
    pos = INTRO / FPS
    for gi, (start, end, _, _) in enumerate(GROUPS):
        blip(pos + 0.05, 660, 990, 0.18, 0.05)          # divider chime
        pos += DIV / FPS
        for _ in range(start, end):
            blip(pos, 1250, 1250, 0.05, 0.035)          # tick
            blip(pos + 1.0, 520, 820, 0.14, 0.06)       # complete pop
            pos += SEG / FPS
    blip(dur - OUTRO / FPS + 0.1, 523.25, 783.99, 0.3, 0.05)
    audio = audio / max(0.001, np.abs(audio).max()) * 0.42
    pcm = (audio * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

audio_path = os.path.join(OUT, "_audio.wav")
make_audio(audio_path)

# ---------- render ----------
bgs = {i: element_bg(i) for i in range(34)}
out_mp4 = os.path.join(OUT, "motion34_grid_plus_live.mp4")
proc = subprocess.Popen(
    ["ffmpeg", "-y", "-v", "error",
     "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
     "-i", "-", "-i", audio_path,
     "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "21", "-preset", "medium",
     "-af", "volume=7dB", "-c:a", "aac", "-b:a", "128k", "-shortest", out_mp4],
    stdin=subprocess.PIPE)
final_frames = {}
for kind, idx, f in timeline:
    if kind == "intro": img = intro_frame(f, INTRO)
    elif kind == "div": img = divider_frame(idx, f, DIV)
    elif kind == "outro": img = outro_frame(f, OUTRO)
    else:
        img = element_frame(bgs[idx], idx, f)
        if f == SEG - 1: final_frames[idx] = img.copy()
    proc.stdin.write(img.tobytes())
proc.stdin.close(); proc.wait()
print(out_mp4, os.path.getsize(out_mp4))

# cover = intro final; contact sheet = 34 element final frames
intro_frame(INTRO - 1, INTRO).save(os.path.join(OUT, "cover.png"))
cols, rows = 6, 6
tw_, th_ = 324, 576
sheet = Image.new("RGB", (cols * tw_, rows * th_), (0, 0, 0))
for i in range(34):
    sheet.paste(final_frames[i].resize((tw_, th_)),
                ((i % cols) * tw_, (i // cols) * th_))
sheet.save(os.path.join(OUT, "contact_sheet.png"))
os.remove(audio_path)
print("cover + contact sheet done")
