#!/usr/bin/env python3
"""승인 게이트 체크리스트 생성. 발행 명령은 출력만 하고 실행하지 않는다."""
import json, sys
from pathlib import Path

def main(spec_path):
    spec = json.loads(Path(spec_path).read_text())
    out = Path(spec_path).parent / "output"
    lines = [f"# 승인 게이트 — {spec['topic']}", "",
        "- [ ] 자동 QA PASS (qa.py)",
        "- [ ] 팩트·권리 원문 확인, 기준 시각 기록",
        "- [ ] 회색조 위계 / 폰 실물 / 0.5초 회상 3검",
        "- [ ] 지지 게이트 7 검수",
        "- [ ] 신성민 최종 승인",
        "- [ ] 발행 후 게시 목록 대조 (403이어도 재시도 전 확인), URL 기록",
        "- [ ] 24h/72h 저장·전송·프로필·블로그 전환 기록", "",
        "## 캡션", spec.get("caption", ""), "",
        "## 발행 명령 (승인 후에만, 직접 실행)",
        "```bash",
        f"/opt/hatch/bin/instagram-cli post-feed --account-id <smtown.note> --file {out/'reel.mp4'} --cover {out/'cover.png'} --caption '<위 캡션>'",
        "```"]
    p = out / "APPROVAL.md"; p.write_text("\n".join(lines))
    print(f"gate checklist: {p} (발행 실행 안 함)")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "examples/yearend/spec.json")
