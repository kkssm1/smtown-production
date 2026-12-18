#!/usr/bin/env python3
"""spec.json -> 1080x1920 릴스 mp4 + 커버 + 컨택트시트. 발행 없음."""
import json, math, subprocess, sys, wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
PALETTES = {
    "Clay Ledger": ("#F6F0E6", "#241A14", "#A64228"),
    "Ledger Nocturne": ("#0C111A", "#F3EDE3", "#C79A54"),
    "Signal Bloom": ("#17101F", "#FBF3F6", "#E0507B"),
    "Field Notes": ("#F7F6F2", "#1C211E", "#1F5C4D"),
}
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
_font_cache = {}
def font(size, bold=True):
    key = (size, bold)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(FONT if bold else FONT_R, size)
    return _font_cache[key]
def ease_out(t): return 1 - (1 - t) ** 3

def base(pal):
    bg, ink, acc = pal
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    d.line([(80, 180), (1000, 180)], fill=acc, width=4)
    d.text((80, 110), "SM town 노트", font=font(36), fill=ink)
    d.line([(80, H - 220), (1000, H - 220)], fill=acc, width=3)
    d.text((80, H - 180), "마감 전에 저장하는 생활 정보", font=font(36, False), fill=ink)
    return img, d

def center(d, text, y, f, fill, spacing=18):
    for line in text.split("\n"):
        w = d.textlength(line, font=f)
        d.text(((W - w) / 2, y), line, font=f, fill=fill)
        y += f.size + spacing
    return y

def frame(spec, scene, t):
    """t: 장면 내 0..1"""
    pal = PALETTES[spec["palette"]]; bg, ink, acc = pal
    img, d = base(pal)
    info = spec.get("info_px", 44)
    typ = scene["type"]
    anim = min(1.0, t / 0.35)  # 등장 35% 뒤 정지 홀드 (B-10)
    e = ease_out(anim)
    if typ == "cover_hold":
        y = 560 + int((1 - e) * 60)
        center(d, scene["title"], y, font(118), ink)
        center(d, spec["key_number"], 980, font(200), acc)
        center(d, scene.get("sub", ""), 1280, font(info, False), ink)
    elif typ == "rolling":
        center(d, scene["label"], 520, font(64), ink)
        val = int(scene["from"] + (scene["to"] - scene["from"]) * e)
        center(d, f"{val:,}{scene.get('unit','')}", 760, font(220), acc)
        center(d, scene.get("sub", ""), 1120, font(info, False), ink)
    elif typ == "table":
        center(d, scene["title"], 420, font(76), ink)
        y = 640
        for i, (a, b) in enumerate(scene["rows"]):
            row_t = max(0.0, min(1.0, (t - i * 0.07) / 0.3))
            x = 120 + int((1 - ease_out(row_t)) * 80)
            if i == 0 and row_t > 0.9:
                d.rounded_rectangle([100, y - 18, 980, y + 96], 24, outline=acc, width=4)
            d.text((x, y), a, font=font(56), fill=acc if i == 0 else ink)
            d.text((x + 280, y + 6), b, font=font(info, False), fill=ink)
            y += 150
    elif typ == "counterexample":
        center(d, scene["title"], 480, font(68), ink)
        y = 760
        for i, line in enumerate(scene["lines"]):
            d.text((140, y), line, font=font(info, False), fill=ink)
            if t > 0.4 + i * 0.12:
                wrong = line.split("≠")[0].strip() if "≠" in line else line
                w = d.textlength(wrong, font=font(info, False))
                p = min(1.0, (t - 0.4 - i * 0.12) / 0.2)
                d.line([(140, y + 30), (140 + w * p, y + 30)], fill=acc, width=4)
            y += 130
    elif typ == "summary_hold":
        center(d, scene["title"], 640, font(92), ink)
        # Bookmark Fill
        bx, by = W // 2 - 45, 1080
        d.polygon([(bx, by), (bx + 90, by), (bx + 90, by + 140), (bx + 45, by + 100), (bx, by + 140)],
                  fill=acc if e > 0.6 else None, outline=acc, width=5)
        center(d, scene.get("sub", ""), 1340, font(info, False), ink)
    d.text((80, H - 300), scene.get("effect", ""), font=font(32, False), fill=ink)
    return img

def make_audio(path, seconds):
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi",
        "-i", f"sine=frequency=220:duration={seconds}",
        "-f", "lavfi", "-i", f"sine=frequency=330:duration={seconds}",
        "-filter_complex", "[0][1]amix=inputs=2,volume=0.25,afade=t=in:d=0.5,afade=t=out:st={}:d=0.5".format(max(0, seconds - 0.5)),
        "-ac", "2", str(path)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def main(spec_path):
    spec = json.loads(Path(spec_path).read_text())
    out = Path(spec_path).parent / "output"; out.mkdir(exist_ok=True)
    total = sum(s["seconds"] for s in spec["scenes"])
    audio = out / "pad.wav"; make_audio(audio, total)
    video = out / "reel.mp4"
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-i", str(audio), "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-af", "loudnorm=I=-14:TP=-1:LRA=11", "-shortest", str(video)],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    covers = []
    for scene in spec["scenes"]:
        n = int(scene["seconds"] * FPS)
        for i in range(n):
            img = frame(spec, scene, i / max(1, n - 1))
            proc.stdin.write(img.tobytes())
        covers.append(frame(spec, scene, 1.0))
    proc.stdin.close(); proc.wait()
    covers[0].save(out / "cover.png")
    sheet = Image.new("RGB", (W // 2 * len(covers), H // 2), "white")
    for i, c in enumerate(covers):
        sheet.paste(c.resize((W // 2, H // 2)), (i * W // 2, 0))
    sheet.save(out / "contact_sheet.png")
    print(f"rendered {video} {total:.1f}s cover+contact_sheet in {out}")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "examples/yearend/spec.json")
