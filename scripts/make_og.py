#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""make_og.py — 공유 카드(1200×630)를 reports/benchmark.json 수치로 그린다 → docs/screenshots/og-cover.png"""
from __future__ import annotations

import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    b = json.loads((ROOT / "reports" / "benchmark.json").read_text(encoding="utf-8"))
    html = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>
    * {{ box-sizing: border-box; margin: 0; }}
    body {{ width: 1200px; height: 630px; background: #2a1e15; color: #f7efe2; font-family: "Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",sans-serif; padding: 64px 72px; display: grid; grid-template-rows: auto 1fr auto; }}
    .eyebrow {{ color: #e8b27a; font-size: 24px; font-weight: 700; }}
    h1 {{ font-family: "Nanum Myeongjo","Noto Serif KR",Georgia,serif; font-size: 62px; line-height: 1.18; margin-top: 18px; letter-spacing: -0.01em; white-space: nowrap; }}
    h1 span {{ color: #f0a35c; }}
    .row {{ display: flex; gap: 20px; margin-top: 40px; }}
    .cell {{ background: #3a2a1e; border: 1px solid #5b4532; border-radius: 18px; padding: 22px 26px; flex: 1; }}
    .k {{ font-size: 20px; color: #cdbfa9; }}
    .v {{ font-family: "Nanum Myeongjo","Noto Serif KR",Georgia,serif; font-size: 34px; font-weight: 700; margin-top: 6px; white-space: nowrap; }}
    .v small {{ font-size: 20px; color: #cdbfa9; font-weight: 400; }}
    .foot {{ display: flex; justify-content: space-between; align-items: center; font-size: 22px; color: #cdbfa9; }}
    .badge {{ background: #1f5d45; color: #dff0e6; padding: 8px 16px; border-radius: 12px; font-weight: 700; }}
    </style></head><body>
    <div><div class="eyebrow">2026 AI 불씨 타산지석 9호 · 동네 카페 사장님을 위한</div>
    <h1>1,100곡 중 우리 가게 <span>12곡</span>, 30초에</h1></div>
    <div class="row">
      <div class="cell"><div class="k">조건 적합률</div><div class="v">{b['before']['chartTop12FitRate']*100:.1f}% → {b['after']['fitRate']*100:.0f}%</div></div>
      <div class="cell"><div class="k">도출 시간</div><div class="v">{b['timing']['medianMs']} ms <small>30초 예산</small></div></div>
      <div class="cell"><div class="k">내부 시나리오</div><div class="v">{b['after']['scenarios']}개 · {b['after']['completeScenarios']}/{b['after']['scenarios']}</div></div>
    </div>
    <div class="foot"><span>가게 라디오 — MusicFast 1,117곡 실제 카탈로그 · 내부 시나리오 실측</span><span class="badge">changgi.github.io/gage-radio</span></div>
    </body></html>"""
    out = ROOT / "docs" / "screenshots" / "og-cover.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"])
        page = browser.new_page(viewport={"width": 1200, "height": 630})
        page.set_content(html, wait_until="load")
        page.screenshot(path=str(out))
        browser.close()
    print("wrote", out, out.stat().st_size, "bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
