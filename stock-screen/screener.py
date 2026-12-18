#!/usr/bin/env python3
"""공개 데이터 기반 주식 검증 대기열 스크리너.

계정 로그인, 잔고·보유·거래 정보를 사용하지 않는다.
확정적 매수·매도 권유나 수익 보장을 하지 않는다.
관심종목은 검증 대기열로만 다룬다.

사용법:
  python3 screener.py watchlist.example.csv
  python3 screener.py watchlist.json --out output/report.md

입력 컬럼(CSV/JSON 공통):
  code, name, market_cap_eok, revenue_growth_pct, op_margin_pct,
  roe_pct, debt_ratio_pct, per, pos_52w_pct, volume_change_pct,
  trend_score(0-10, 선택), volatility_pct(선택),
  dart1..dart5 (0/0.5/1, DART 5필터), source, checked_at, recheck_at
"""
import argparse
import csv
import json
import pathlib
import sys


def clamp(v, lo=0.0, hi=10.0):
    return max(lo, min(hi, v))


def num(row, key, default=None):
    v = row.get(key, "")
    if v is None or v == "":
        return default
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def score_tenbagger(r):
    """성장·수익성·재무·밸류·수급 각 0-10, 가중 평균."""
    parts = {}

    g = num(r, "revenue_growth_pct")
    parts["성장"] = None if g is None else clamp(g / 3.0)  # 30% 성장 = 10점

    om = num(r, "op_margin_pct")
    roe = num(r, "roe_pct")
    prof = [x for x in [None if om is None else clamp(om / 2.0),
                        None if roe is None else clamp(roe / 2.0)] if x is not None]
    parts["수익성"] = sum(prof) / len(prof) if prof else None

    debt = num(r, "debt_ratio_pct")
    parts["재무"] = None if debt is None else clamp(10 - debt / 30.0)  # 부채 0%=10, 300%=0

    per = num(r, "per")
    parts["밸류"] = None if per is None or per <= 0 else clamp(12 - per / 2.0)  # PER 4=10, 24=0

    vol = num(r, "volume_change_pct")
    parts["수급"] = None if vol is None else clamp(5 + vol / 20.0)

    weights = {"성장": 0.30, "수익성": 0.25, "재무": 0.20, "밸류": 0.15, "수급": 0.10}
    avail = {k: v for k, v in parts.items() if v is not None}
    if not avail:
        return None, parts
    total_w = sum(weights[k] for k in avail)
    score = sum(avail[k] * weights[k] for k in avail) / total_w
    return round(score, 2), parts


def score_swing(r):
    """추세·과열(역점수)·변동성 각 0-10. 진입 판단이 아니라 검증 우선순위 참고값."""
    parts = {}

    trend = num(r, "trend_score")
    parts["추세"] = None if trend is None else clamp(trend)

    pos = num(r, "pos_52w_pct")  # 52주 위치 0-100
    # 중간 구간(40-75) 우대, 고점 과열(90+) 감점
    if pos is None:
        parts["과열역점수"] = None
    elif pos >= 90:
        parts["과열역점수"] = 2.0
    elif pos >= 75:
        parts["과열역점수"] = 6.0
    elif pos >= 40:
        parts["과열역점수"] = 9.0
    elif pos >= 20:
        parts["과열역점수"] = 6.0
    else:
        parts["과열역점수"] = 4.0

    vola = num(r, "volatility_pct")
    parts["변동성"] = None if vola is None else clamp(10 - abs(vola - 3.0) * 1.5)

    weights = {"추세": 0.45, "과열역점수": 0.35, "변동성": 0.20}
    avail = {k: v for k, v in parts.items() if v is not None}
    if not avail:
        return None, parts
    total_w = sum(weights[k] for k in avail)
    score = sum(avail[k] * weights[k] for k in avail) / total_w
    return round(score, 2), parts


DART_LABELS = [
    "dart1 매출·이익 성장 확인",
    "dart2 현금흐름 양호",
    "dart3 부채·유동성 문제 없음",
    "dart4 지배구조·공시 이슈 없음",
    "dart5 사업 모델 지속성",
]


def dart_score(r):
    vals = []
    for i in range(1, 6):
        v = num(r, f"dart{i}")
        vals.append(v)
    if all(v is None for v in vals):
        return None, vals
    total = sum(v or 0 for v in vals)
    return round(total, 2), vals


def gate(dart):
    if dart is None:
        return "미평가 (DART 5필터 입력 필요)"
    if dart >= 3.5:
        return "후보 유지 (3.5점 이상)"
    return "제거 후보 (3.5점 미만, 승인 후 적용)"


def load(path):
    p = pathlib.Path(path)
    if p.suffix.lower() == ".json":
        data = json.loads(p.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else data.get("rows", [])
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def fmt(v):
    return "미확인" if v is None else f"{v:.1f}"


def build_report(rows, source_name):
    lines = []
    lines.append("# 주식 검증 대기열 리포트")
    lines.append("")
    lines.append(f"- 입력 파일: `{source_name}`")
    lines.append("- 성격: 검증 대기열 정리용. 확정적 매수·매도 권유 아님, 수익 보장 아님.")
    lines.append("- 품질 점수(텐버거/스윙)와 진입 판단은 분리한다. 이 리포트는 진입 판단을 하지 않는다.")
    lines.append("- 게이트: DART 5필터 합산 3.5점 이상 후보 유지, 미만 제거 후보(승인 후 적용).")
    lines.append("")

    results = []
    for r in rows:
        tb, tb_parts = score_tenbagger(r)
        sw, sw_parts = score_swing(r)
        dart, dart_vals = dart_score(r)
        results.append((r, tb, tb_parts, sw, sw_parts, dart, dart_vals))

    results.sort(key=lambda x: (x[1] is None, -(x[1] or 0)))

    lines.append("## 요약표")
    lines.append("")
    lines.append("| 코드 | 종목명 | 텐버거 점수 | 스윙 점수 | DART 5필터 | 게이트 |")
    lines.append("|---|---|---|---|---|---|")
    for r, tb, _, sw, _, dart, _ in results:
        lines.append(
            f"| {r.get('code','')} | {r.get('name','')} | {fmt(tb)} | {fmt(sw)} | "
            f"{'미평가' if dart is None else f'{dart:.1f} / 5'} | {gate(dart)} |"
        )
    lines.append("")

    for r, tb, tb_parts, sw, sw_parts, dart, dart_vals in results:
        lines.append(f"## {r.get('name','')} ({r.get('code','')})")
        lines.append("")
        lines.append(f"- 텐버거 품질 점수: {fmt(tb)} / 10 "
                     f"(성장 {fmt(tb_parts['성장'])}, 수익성 {fmt(tb_parts['수익성'])}, "
                     f"재무 {fmt(tb_parts['재무'])}, 밸류 {fmt(tb_parts['밸류'])}, 수급 {fmt(tb_parts['수급'])})")
        lines.append(f"- 스윙 참고 점수: {fmt(sw)} / 10 "
                     f"(추세 {fmt(sw_parts['추세'])}, 과열역점수 {fmt(sw_parts['과열역점수'])}, "
                     f"변동성 {fmt(sw_parts['변동성'])})")
        lines.append(f"- DART 5필터: {'미평가' if dart is None else f'{dart:.1f} / 5'} → {gate(dart)}")
        for label, v in zip(DART_LABELS, dart_vals):
            lines.append(f"  - {label}: {'미확인' if v is None else v}")
        lines.append(f"- 출처: {r.get('source') or '미기재'}")
        lines.append(f"- 확인일: {r.get('checked_at') or '미기재'} / 재검증일: {r.get('recheck_at') or '미기재'}")
        lines.append("- 확인: 입력 수치 기준 계산 결과")
        lines.append("- 추정: 점수 가중치와 구간 기준은 운영 가설, 성과로 검증 필요")
        lines.append("- 미확인: 원문 공시 대조 전 항목은 확정으로 쓰지 않는다")
        lines.append("- 반대 해석: 성장·수급 점수가 높아도 테마 과열이면 가격 게이트에서 탈락할 수 있다")
        lines.append("")

    lines.append("## 다음 단계")
    lines.append("")
    lines.append("1. 시장 조치 확인 → 테마 vs 실적 분리 → DART 원문 대조 → 가격/과열 게이트 순으로 검증")
    lines.append("2. 제거 후보는 목록으로 보고하고 승인 후에만 적용")
    lines.append("3. 공개 콘텐츠에는 보유 종목명을 넣지 않고 공시 읽기 방법 중심으로 작성")
    lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="공개 데이터 기반 주식 검증 대기열 스크리너")
    ap.add_argument("input", help="입력 CSV 또는 JSON 파일")
    ap.add_argument("--out", default="output/report.md", help="리포트 출력 경로")
    args = ap.parse_args()

    rows = load(args.input)
    if not rows:
        print("입력 행이 없습니다.", file=sys.stderr)
        return 1
    report = build_report(rows, args.input)
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report, encoding="utf-8")
    print(f"리포트 생성: {out} ({len(rows)}개 종목)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
