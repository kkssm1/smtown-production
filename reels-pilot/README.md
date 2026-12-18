# SM town 파일럿 릴스 자동화 템플릿

원고 JSON 1장 → 릴스/클립 렌더 → 자동 QA → 승인 게이트. **발행은 자동화하지 않는다.**

## 사용법
```bash
cd ~/workspace/tools/reels-pilot
python3 render.py examples/yearend/spec.json
python3 qa.py examples/yearend/spec.json
python3 gate.py examples/yearend/spec.json   # 승인 체크리스트 생성, 발행 명령은 출력만
```

## 규칙 (연구 보고 2026-12-18 기준)
- 1080×1920, 30fps, 정보·표 40px 이상, 한 줄 한글 18자 이내
- 액센트는 핵심 숫자 하나, 장당 어긋남 1개, 효과는 이름으로 표기
- B-10: 0~2초 핵심 고정, 등장 후 정지 홀드, 자모 분해·글리치 금지
- 출처 없는 숫자 금지: spec.sources에 claim/url/checked_at 필수
- 예시 숫자는 spec.example_numbers=true + 캡션에 예시 표시
- 나레이션은 자연 톤 고정, 무음 시청 전제 자막 병행
- 발행: 신성민 승인 + 지지 게이트 7 후에만. 발행 뒤 게시 목록 대조, 403이어도 재시도 전 확인
- Trial Reels는 팔로워 200명 도달 후 MANUAL 졸업부터

## 장면 타입
cover_hold / rolling / table / counterexample / summary_hold
팔레트: Clay Ledger, Ledger Nocturne, Signal Bloom, Field Notes
