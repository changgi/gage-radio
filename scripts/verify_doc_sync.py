#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_doc_sync.py — 문서에 적은 수치가 reports/benchmark.json 과 같은지 대조한다.

    python3 scripts/verify_doc_sync.py          # 표로 보여 준다
    python3 scripts/verify_doc_sync.py --gate   # 어긋나면 종료코드 1 · 통과 시 "어긋남 0"
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def fmt_int(n: int) -> str:
    return f"{n:,}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gate", action="store_true")
    args = ap.parse_args()

    b = json.loads((ROOT / "reports" / "benchmark.json").read_text(encoding="utf-8"))
    chart = f"{b['before']['chartTop12FitRate'] * 100:.1f}%"
    genre = f"{b['before']['genreFilterFitRate'] * 100:.1f}%"
    after = f"{b['after']['fitRate'] * 100:.1f}%"
    median = f"{b['timing']['medianMs']} ms"
    p95 = f"{b['timing']['p95Ms']} ms"
    scan = f"{b['before']['scanAvgExamined']}"
    scan_max = fmt_int(b["before"]["scanMaxExamined"])
    minutes = f"{b['before']['scanAvgMinutesAt5s']}"
    complete = f"{b['after']['completeScenarios']} / {b['after']['scenarios']}"
    runs = str(b["timing"]["runs"])
    series = f"{b['after']['distinctSeries']}"
    genres = f"{b['after']['distinctGenres']}"

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    bench = (ROOT / "BENCHMARK_REPORT.md").read_text(encoding="utf-8")
    product = (ROOT / "docs" / "PRODUCT.md").read_text(encoding="utf-8")
    index = (ROOT / "index.html").read_text(encoding="utf-8")

    checks = [
        ("README.md", "제목", readme.splitlines()[0] == "# 1,100곡 중 우리 가게 12곡, 30초에 — 가게 라디오"),
        ("README.md", "차트 적합률", chart in readme),
        ("README.md", "장르만 적합률", genre in readme),
        ("README.md", "후 적합률", after in readme),
        ("README.md", "중앙값", median in readme),
        ("README.md", "p95", p95 in readme),
        ("README.md", "훑기 평균", f"{scan}곡" in readme),
        ("README.md", "훑기 최대", scan_max in readme),
        ("README.md", "훑기 분", f"{minutes}분" in readme),
        ("README.md", "24/24", complete in readme),
        ("README.md", "반복 횟수", runs in readme),
        ("README.md", "시리즈", f"시리즈 **{series}개**" in readme),
        ("README.md", "장르", f"장르 **{genres}개**" in readme),
        ("BENCHMARK_REPORT.md", "차트 적합률", chart in bench),
        ("BENCHMARK_REPORT.md", "장르만 적합률", genre in bench),
        ("BENCHMARK_REPORT.md", "후 적합률", after in bench),
        ("BENCHMARK_REPORT.md", "중앙값", median in bench),
        ("BENCHMARK_REPORT.md", "p95", p95 in bench),
        ("BENCHMARK_REPORT.md", "훑기 평균", f"{scan}곡" in bench),
        ("BENCHMARK_REPORT.md", "훑기 최대", f"{scan_max}곡" in bench),
        ("BENCHMARK_REPORT.md", "훑기 분", f"{minutes}분" in bench),
        ("BENCHMARK_REPORT.md", "24/24", "24 / 24" in bench),
        ("BENCHMARK_REPORT.md", "반복 횟수", f"{runs}회" in bench),
        ("docs/PRODUCT.md", "차트 적합률", chart in product),
        ("docs/PRODUCT.md", "후 적합률", after in product),
        ("docs/PRODUCT.md", "중앙값", median in product),
        ("index.html", "차트 적합률", chart in index),
        ("index.html", "장르만 적합률", genre in index),
        ("index.html", "중앙값", b["timing"]["medianMs"].__str__() in index),
        ("index.html", "p95", b["timing"]["p95Ms"].__str__() in index),
        ("index.html", "훑기 평균", scan in index),
        ("index.html", "훑기 분", f"{minutes}분" in index),
        ("index.html", "24/24", complete in index),
        ("index.html", "OG 이미지", "https://changgi.github.io/gage-radio/docs/screenshots/og-cover.png" in index),
        ("index.html", "벤치 데이터 경로", "reports/benchmark.json" in index or "reports/benchmark.json" in (ROOT / "app" / "app.js").read_text(encoding="utf-8")),
    ]

    bad = 0
    for file, name, ok in checks:
        if not ok:
            bad += 1
            print(f"어긋남  {file} · {name}")
    if bad:
        print(f"\n어긋남 {bad}건")
        return 1
    print(f"문서 대조 {len(checks)}항목 · 어긋남 0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
