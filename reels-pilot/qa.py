#!/usr/bin/env python3
"""자동 QA: spec 규칙 + ffprobe + 라우드니스/무음. 발행 없음."""
import json, re, subprocess, sys
from pathlib import Path

BANNED = ["glitch", "scramble", "wave"]  # B-10 우선

def check(spec_path):
    spec = json.loads(Path(spec_path).read_text())
    out = Path(spec_path).parent / "output"
    fails, warns = [], []
    if spec.get("info_px", 0) < 40: fails.append("info_px < 40")
    if not spec.get("sources"): fails.append("sources 없음 (출처 없는 숫자 금지)")
    for s in spec.get("sources", []):
        if not s.get("url") or not s.get("checked_at"): fails.append(f"source 불완전: {s.get('claim')}")
        if "재확인" in s.get("url", ""): warns.append(f"발행 전 원문 재확인 필요: {s.get('claim')}")
    if spec["scenes"][0]["seconds"] < 2.0: fails.append("첫 장면 0~2초 고정 미달 (B-10)")
    for sc in spec["scenes"]:
        eff = sc.get("effect", "").lower()
        if any(b in eff for b in BANNED): fails.append(f"금지 효과: {sc.get('effect')}")
        texts = [sc.get("title", ""), sc.get("sub", ""), sc.get("label", "")] + sc.get("lines", []) + [r[1] for r in sc.get("rows", [])]
        for t in texts:
            for line in str(t).split("\n"):
                if len(line.replace(" ", "")) > 18: warns.append(f"한 줄 18자 초과 가능: {line}")
    if spec.get("example_numbers") and "예시" not in spec.get("caption", ""):
        fails.append("예시 숫자인데 캡션에 예시 표시 없음")
    if "blog.naver.com" not in spec.get("caption", ""): warns.append("캡션에 블로그 링크 없음")
    video = out / "reel.mp4"
    if not video.exists():
        fails.append("reel.mp4 없음 — render.py 먼저 실행")
    else:
        probe = subprocess.run(["ffprobe", "-v", "quiet", "-select_streams", "v:0",
            "-show_entries", "stream=width,height,r_frame_rate:format=duration",
            "-of", "json", str(video)], capture_output=True, text=True)
        info = json.loads(probe.stdout)
        st = info["streams"][0]
        if (st["width"], st["height"]) != (1080, 1920): fails.append(f"해상도 {st['width']}x{st['height']}")
        dur = float(info["format"]["duration"])
        print(f"video: {st['width']}x{st['height']} {dur:.1f}s")
        loud = subprocess.run(["ffmpeg", "-i", str(video), "-af", "loudnorm=print_format=json",
            "-f", "null", "-"], capture_output=True, text=True)
        m = re.search(r'"input_i"\s*:\s*"(-?[\d.]+)"', loud.stderr)
        if m:
            lufs = float(m.group(1)); print(f"loudness: {lufs:.2f} LUFS")
            if not (-16 <= lufs <= -12): warns.append(f"라우드니스 {lufs:.1f} LUFS (목표 -14)")
        sil = subprocess.run(["ffmpeg", "-i", str(video), "-af", "silencedetect=noise=-50dB:d=1",
            "-f", "null", "-"], capture_output=True, text=True)
        if "silence_start" in sil.stderr: warns.append("1초 이상 무음 구간 있음")
    for w in warns: print("WARN:", w)
    for f in fails: print("FAIL:", f)
    print("QA PASS" if not fails else "QA FAIL")
    return 0 if not fails else 1

if __name__ == "__main__":
    sys.exit(check(sys.argv[1] if len(sys.argv) > 1 else "examples/yearend/spec.json"))
