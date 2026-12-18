#!/usr/bin/env python3
# SM town 카드뉴스 시안 3종 x 8장 — v7 규격
# 1080x1350, 여백 80/100, 정보 40px+, 한 줄 18자 이내, 액센트 장당 1회(핵심 숫자),
# 하단 25% 원장 행/예고로 채움, 그레인+비네트, 한 폰트 가족(Noto Sans CJK, 눈썹만 Serif v3 규격)
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1350
MX, MY = 80, 100
SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
SANSB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
OUT = os.path.dirname(os.path.abspath(__file__))

def F(path, size): return ImageFont.truetype(path, size)
def hx(c): return tuple(int(c[i:i+2], 16) for i in (1, 3, 5))

PALETTES = {
    "clay":   dict(bg="#F6F0E6", ink="#241A14", acc="#A64228", hair="#D8CBB8"),
    "noct":   dict(bg="#0C111A", ink="#F3EDE3", acc="#C79A54", hair="#2A3242"),
    "field":  dict(bg="#F7F6F2", ink="#1C211E", acc="#1F5C4D", hair="#D5D8D2"),
}

def grain_vignette(img, seed):
    random.seed(seed)
    noise = Image.effect_noise((W, H), 14).convert("L")
    img = Image.blend(img, Image.merge("RGB", (noise, noise, noise)), 0.045)
    vig = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(vig)
    d.ellipse([-W*0.35, -H*0.3, W*1.35, H*1.3], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(180))
    dark = Image.new("RGB", (W, H), (0, 0, 0))
    return Image.composite(img, Image.blend(img, dark, 0.30), vig)

def wrap(draw, text, font, maxw):
    lines, cur = [], ""
    for ch in text:
        if draw.textlength(cur + ch, font=font) > maxw and cur:
            lines.append(cur); cur = ch
        else:
            cur += ch
    if cur: lines.append(cur)
    return lines

def card(pal, eyebrow, title_lines, big, big_label, rows, note, page, seed,
         strike=None, offset=False):
    """rows: [(label, value)] 원장 행 — 하단까지 채움. big: 액센트 숫자(장당 1어긋남)"""
    p = PALETTES[pal]
    img = Image.new("RGB", (W, H), hx(p["bg"]))
    d = ImageDraw.Draw(img)
    ink, acc, hair = hx(p["ink"]), hx(p["acc"]), hx(p["hair"])
    x0 = MX + (36 if offset else 0)  # 비대칭 어긋남(표지)
    # 헤더
    d.text((MX, MY - 46), "SM town", font=F(SANSB, 30), fill=ink)
    dt = "2026.12.17"
    d.text((W - MX - d.textlength(dt, font=F(SANS, 28)), MY - 44), dt, font=F(SANS, 28), fill=ink)
    d.line([(MX, MY - 2), (W - MX, MY - 2)], fill=hair, width=2)
    y = MY + 44
    d.text((x0, y), eyebrow, font=F(SERIF, 34), fill=acc if False else ink)
    # 눈썹 밑 짧은 액센트 선은 쓰지 않음(액센트는 숫자 1회만)
    y += 74
    for i, line in enumerate(title_lines):
        size = 92 if len(line) <= 9 else 76
        d.text((x0, y), line, font=F(SANSB, size), fill=ink)
        y += int(size * 1.22)
    if strike:
        # 취소선 어긋남: 제목 첫 줄 위 액센트 취소선 1회
        tw = d.textlength(title_lines[0], font=F(SANSB, 92 if len(title_lines[0]) <= 9 else 76))
        sy = MY + 44 + 74 + 52
        d.line([(x0 - 6, sy), (x0 + tw + 6, sy)], fill=acc, width=7)
    y += 26
    if big:
        size = 190 if len(big) <= 5 else (150 if len(big) <= 7 else 118)
        d.text((x0 - 4, y), big, font=F(SANSB, size), fill=acc)
        y += int(size * 1.30)
        if big_label:
            d.text((x0, y), big_label, font=F(SANS, 42), fill=ink)
            y += 66
    y += 18
    # 원장 행: 남은 공간을 균등 분배해 하단 25% 방치 금지
    footer_y = H - MY + 6
    note_h = 118 if note else 0
    avail = footer_y - note_h - y
    if rows:
        rh = max(84, avail // len(rows))
        for label, value in rows:
            d.line([(MX, y), (W - MX, y)], fill=hair, width=2)
            d.text((MX, y + rh/2 - 27), label, font=F(SANS, 40), fill=ink)
            vw = d.textlength(value, font=F(SANSB, 44))
            d.text((W - MX - vw, y + rh/2 - 29), value, font=F(SANSB, 44), fill=ink)
            y += rh
        d.line([(MX, y), (W - MX, y)], fill=hair, width=2)
    if note:
        ny = footer_y - note_h + 22
        for line in wrap(d, note, F(SANS, 40), W - 2*MX):
            d.text((MX, ny), line, font=F(SANS, 40), fill=ink)
            ny += 56
    # 푸터
    d.line([(MX, footer_y + 34), (W - MX, footer_y + 34)], fill=hair, width=2)
    d.text((MX, footer_y + 52), "저장해두고 마감 전에 확인하세요", font=F(SANS, 30), fill=ink)
    pg = f"{page} / 8"
    d.text((W - MX - d.textlength(pg, font=F(SANS, 30)), footer_y + 52), pg, font=F(SANS, 30), fill=ink)
    return grain_vignette(img, seed)

# 각 카드: (eyebrow, title_lines, big, big_label, rows, note, opts)
DRAFTS = {
"A_연말마감캘린더": ("clay", [
    ("연말 마감 캘린더", ["12월에", "사라지는 것", "두 가지"], "2개", "적립과 신청, 놓치면 끝납니다",
     [("탄소중립포인트 2배", "12.20"), ("겨울 난방비 신청", "12.31")],
     "다음 장부터 날짜순으로 정리합니다", dict(offset=True)),
    ("핵심 숫자", ["가장 가까운", "마감부터"], "12.20", "탄소중립포인트 2배 마지막 날",
     [("챙길 것", "텀블러 적립"), ("조건", "앱 연동 후 실천"), ("주의", "가입만으론 안 쌓임")],
     "연동 여부를 먼저 확인하세요", {}),
    ("조건", ["누가", "챙겨야 할까"], None, None,
     [("텀블러 사용자", "탄소포인트"), ("난방비 부담 가구", "에너지바우처"), ("둘 다 해당", "날짜순 처리")],
     "하나라도 해당되면 저장하세요", {}),
    ("비교", ["마감 둘,", "성격은 다릅니다"], None, None,
     [("12.20", "적립 마감"), ("12.31", "신청 마감"), ("공통점", "지나면 소급 어려움")],
     "적립과 신청, 순서가 다릅니다", {}),
    ("방법", ["오늘 할 일은", "연동 확인부터"], None, None,
     [("1순위", "포인트 앱 연동"), ("2순위", "난방비 신청 확인"), ("마지막", "캘린더에 표시")],
     "전부 하려다 전부 놓칩니다", {}),
    ("반례", ["연말에 하면", "늦는 이유"], None, None,
     [("앱 미연동", "적립 안 됨"), ("서류 누락", "신청 지연"), ("마감일 접속", "몰림 주의")],
     "마감일 당일은 여유가 없습니다", {}),
    ("순서", ["이번 주", "체크 순서"], None, None,
     [("오늘", "앱 연동 확인"), ("주말", "텀블러 적립"), ("다음 주", "난방비 신청")],
     "날짜순이 가장 단순합니다", {}),
    ("마무리", ["저장하고", "하나씩 지우세요"], "2개", "다 지우면 올해 마감 완료",
     [("자세한 글", "프로필 링크"), ("확인할 것", "대상·연동 여부")],
     "댓글로 남은 마감을 알려주세요", {}),
]),
"B_연말정산미리보기": ("noct", [
    ("연말정산 미리보기", ["환급액,", "미리 보는", "마지막 날"], "12.18", "홈택스 미리보기 마감",
     [("확인 가능", "예상 환급액"), ("주의", "확정 아님"), ("바꿀 수 있는 것", "연말까지")],
     "다음 장에서 숫자부터 봅니다", dict(offset=True)),
    ("핵심 숫자", ["공제율", "세 구간"], "40%", "급여 25% 초과분 최고 구간",
     [("기본 구간", "15%"), ("중간 구간", "30%"), ("초과 구간", "40%")],
     "어느 구간인지가 먼저입니다", {}),
    ("조건", ["아직 바꿀 수", "있는 것"], None, None,
     [("연금저축", "연말까지"), ("주택 관련", "연말까지"), ("카드 사용", "연말까지")],
     "미리보기 뒤에도 조정 가능합니다", {}),
    ("비교", ["미리보기와", "확정은 다릅니다"], None, None,
     [("미리보기", "추정치"), ("확정 신고", "실제 금액"), ("차이 원인", "연말 지출 변동")],
     "숫자를 확정으로 읽지 마세요", {}),
    ("방법", ["확인 순서", "네 단계"], "4단계", "홈택스에서 바로 확인",
     [("1", "홈택스 접속"), ("2", "미리보기 메뉴"), ("3", "예상액 확인"), ("4", "조정 항목 체크")],
     "10분이면 충분합니다", {}),
    ("반례", ["환급이 적다고", "실망하기 전에"], None, None,
     [("원인 1", "이미 낸 세금이 적음"), ("원인 2", "공제 항목 누락"), ("원인 3", "구간 미달")],
     "적은 환급이 나쁜 건 아닙니다", {}),
    ("순서", ["마감 전", "체크 순서"], None, None,
     [("오늘", "예상액 확인"), ("이번 주", "조정 가능 항목"), ("연말", "최종 점검")],
     "확인 → 조정 → 점검 순서입니다", {}),
    ("마무리", ["저장하고", "오늘 확인하세요"], "12.18", "지나면 미리보기는 끝납니다",
     [("자세한 글", "프로필 링크"), ("확인할 것", "예상액·조정 항목")],
     "확인한 예상액을 댓글로 남겨주세요", {}),
]),
"C_특별관비교": ("field", [
    ("특별관 비교", ["IMAX 없는", "둠스데이,", "어디서 볼까"], "0곳", "국내 IMAX 상영 없음",
     [("이유", "듄 IMAX 독점"), ("대안", "SCREENX·4DX"), ("또 다른 대안", "돌비·광음")],
     "다음 장에서 관별로 비교합니다", dict(offset=True)),
    ("핵심 숫자", ["IMAX는", "듄이 가져갔습니다"], "3주", "듄 파트 3 IMAX 독점 기간",
     [("둠스데이", "IMAX 없음"), ("듄 파트 3", "IMAX 독점"), ("그래서", "특별관 선택이 중요")],
     "관 선택이 관람 경험을 바꿉니다", {}),
    ("조건", ["관 고르기 전", "조건 셋"], None, None,
     [("화면 몰입", "SCREENX"), ("움직임·효과", "4DX"), ("사운드", "돌비·광음")],
     "무엇을 중시하느냐가 기준입니다", {}),
    ("비교", ["특별관", "한눈 비교"], None, None,
     [("SCREENX", "3면 확장"), ("4DX", "체감 효과"), ("돌비 시네마", "명암·사운드"), ("광음시네마", "사운드 특화")],
     "정답은 취향과 좌석입니다", {}),
    ("방법", ["예매 순서", "이렇게"], "3단계", "관 → 시간 → 좌석 순서",
     [("1", "특별관 종류 선택"), ("2", "상영 시간 확인"), ("3", "중앙 좌석 확보")],
     "인기 회차는 빨리 찹니다", {}),
    ("반례", ["쿠키영상,", "기다리지 마세요"], "0개", "일반관 쿠키영상 없음",
     [("일반관", "쿠키 없음"), ("인피니티 비전관", "쿠키 1개"), ("마지막", "글귀 암시만")],
     "직접 관람으로 확인했습니다", {}),
    ("순서", ["관람 전", "체크 순서"], None, None,
     [("예매", "특별관·좌석"), ("상영 시간", "149분"), ("등급", "12세 이상")],
     "러닝타임이 기니 화장실 먼저", {}),
    ("마무리", ["저장하고", "관부터 고르세요"], "3곳", "SCREENX·4DX·돌비 중 선택",
     [("자세한 글", "프로필 링크"), ("선택 기준", "화면·효과·사운드")],
     "어느 관에서 보실 건가요", {}),
]),
}

for name, (pal, cards) in DRAFTS.items():
    folder = os.path.join(OUT, name)
    os.makedirs(folder, exist_ok=True)
    imgs = []
    for i, (eb, title, big, bl, rows, note, opts) in enumerate(cards, 1):
        img = card(pal, eb, title, big, bl, rows, note, i, seed=hash(name) % 9999 + i, **opts)
        img.save(os.path.join(folder, f"card_{i:02d}.png"))
        imgs.append(img)
    # 콘택트시트 4x2
    tw, th = 420, 525
    sheet = Image.new("RGB", (tw*4 + 50, th*2 + 30), (30, 30, 30))
    for i, im in enumerate(imgs):
        sheet.paste(im.resize((tw, th)), (10 + (i % 4)*(tw+10), 10 + (i//4)*(th+10)))
    sheet.save(os.path.join(folder, "contact_sheet.png"))
    print(name, "done")
print("ALL DONE")
