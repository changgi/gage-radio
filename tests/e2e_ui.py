#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""e2e_ui.py — 가게 라디오 화면을 실제 Chromium 으로 몰고 추천·섞기·라이선스·390px 를 확인한다.

    python3 tests/e2e_ui.py --base http://127.0.0.1:8799 --shots docs/screenshots

실패가 하나라도 있으면 종료코드 1. 결과 JSON 은 --json 경로에 쓴다.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=os.environ.get("BASE", "http://127.0.0.1:8799"))
    ap.add_argument("--shots", default="")
    ap.add_argument("--json", default="")
    ap.add_argument("--serve", action="store_true", help="저장소 루트를 직접 HTTP 로 띄워 시험한다(편의)")
    args = ap.parse_args()
    base = args.base.rstrip("/")
    shots = Path(args.shots) if args.shots else None
    if shots:
        shots.mkdir(parents=True, exist_ok=True)

    server = None
    if args.serve:
        import http.server
        import socketserver
        import threading
        root = str(Path(__file__).resolve().parents[1])

        class Handler(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *a, **kw):
                super().__init__(*a, directory=root, **kw)

            def log_message(self, *a):
                pass

        socketserver.TCPServer.allow_reuse_address = True
        server = socketserver.TCPServer(("127.0.0.1", int(args.base.rsplit(":", 1)[-1])), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()

    results = []

    def note(ok: bool, name: str, detail: str = ""):
        results.append({"ok": bool(ok), "name": name, "detail": detail})
        print(("PASS  " if ok else "FAIL  ") + name + (f" — {detail}" if detail else ""))

    console_errors: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"])
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        page = ctx.new_page()
        page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: console_errors.append(str(e)))

        page.goto(base + "/", wait_until="domcontentloaded")
        page.wait_for_selector(".song", timeout=15000)

        note(page.locator("h1").count() == 1, "h1 하나", str(page.locator("h1").count()))
        note("1,100곡 중 우리 가게 12곡" in page.locator("h1").inner_text(), "h1 제목", page.locator("h1").inner_text())
        note(page.locator(".song").count() == 12, "첫 화면 12곡 카드", str(page.locator(".song").count()))
        note(page.locator("#stat-total").inner_text() == "1,117", "카탈로그 1,117곡", page.locator("#stat-total").inner_text())
        note("1,117곡을 불러왔어요" in page.locator("#load-note").inner_text(), "불러오기 안내", page.locator("#load-note").inner_text()[:50])
        note("조건 적합 12/12" in page.locator("#result-badges").inner_text(), "기본 조건 적합 12/12", page.locator("#result-badges").inner_text())
        note(page.locator(".song-actions a").first.get_attribute("href").startswith("https://musicfast.archives.ai.kr/tracks/"), "MusicFast 곡 링크")

        shot_names = []
        if shots:
            for name, sel in [("01-hero-desktop.png", "#top"), ("02-demo-desktop.png", "#demo"), ("03-licence-desktop.png", "#licence"), ("04-bench-desktop.png", "#bench")]:
                page.locator(sel).scroll_into_view_if_needed()
                page.wait_for_timeout(200)
                page.screenshot(path=str(shots / name))
                shot_names.append(name)
            page.evaluate("window.scrollTo(0, 0)")

        # 밤 · 그리움으로 바꾸면 제목·12곡이 바뀐다
        page.locator('#seg-time button[data-time="밤"]').click()
        page.locator('#chips-mood button[data-mood="그리움"]').click()
        page.wait_for_function("document.getElementById('result-title').textContent.indexOf('밤 · 그리움') !== -1")
        note(page.locator(".song").count() == 12, "밤·그리움 12곡", str(page.locator(".song").count()))
        note("조건 적합 12/12" in page.locator("#result-badges").inner_text(), "밤·그리움 적합 12/12", page.locator("#result-badges").inner_text())
        titles_night = page.locator(".song-title").all_inner_texts()

        # 가게 시나리오 예시 S02 (아침·활기·남성·시티팝)
        page.select_option("#sel-scenario", "S02")
        page.wait_for_function("document.getElementById('result-title').textContent.indexOf('아침 · 활기') !== -1")
        note(page.locator('#sel-genre').input_value() == "시티팝", "시나리오 S02 장르 적용", page.locator("#sel-genre").input_value())
        note(page.locator('#sel-vocal').input_value() == "남성", "시나리오 S02 보컬 적용", page.locator("#sel-vocal").input_value())
        note(page.locator(".song").count() == 12 and "조건 적합 12/12" in page.locator("#result-badges").inner_text(), "S02 12곡 적합")
        page.wait_for_timeout(300)

        # 다시 섞기 → 도출 번호가 오르고, 목록이 달라진다
        page.select_option("#sel-scenario", "")
        page.locator('#seg-time button[data-time="아침"]').click()
        page.locator('#chips-mood button[data-mood="잔잔"]').click()
        page.select_option("#sel-vocal", "여성")
        page.select_option("#sel-arrangement", "상관없음")
        page.wait_for_timeout(200)
        before = page.locator(".song-title").all_inner_texts()
        page.locator("#btn-shuffle").click()
        page.wait_for_timeout(200)
        after = page.locator(".song-title").all_inner_texts()
        note("1번째 섞기" in page.locator("#result-sub").inner_text() or "2번째 섞기" in page.locator("#result-sub").inner_text(), "다시 섞기 횟수", page.locator("#result-sub").inner_text()[-20:])
        note(before != after, "다시 섞기로 목록 변경", f"{before[0]} → {after[0]}")

        # 미리듣기 버튼 → 플레이어 표시 + preview mp3 주소
        page.locator(".song-actions button").first.click()
        note(page.locator("#player").is_visible(), "플레이어 표시", "")
        src = page.locator("#preview-audio").get_attribute("src") or ""
        note(".mp3" in src and "musicfast-previews" in src, "미리듣기 mp3 주소", src[-40:])
        note("MusicFast에서 보기" in page.locator("#player-link").inner_text(), "플레이어 링크")
        page.wait_for_timeout(500)

        # 라이선스·실측
        note(page.locator("#lead-magnet-list li").count() == 3, "무료 BGM 3곡 목록", str(page.locator("#lead-magnet-list li").count()))
        note("BGM Business" in page.locator("#licence").inner_text(), "매장 재생 라이선스 안내")
        note(page.locator("#bench-body tr").count() == 3, "실측표 3행", str(page.locator("#bench-body tr").count()))
        note(page.locator("#sc-body tr").count() == 24, "시나리오 표 24행", str(page.locator("#sc-body tr").count()))
        note("100.0%" in page.locator("#bench-body").inner_text(), "실측표 적합률 100.0%")
        note("내부 시나리오 실측" in page.locator("#bench").inner_text(), "내부 시나리오 실측 명시")
        note("한계" in page.locator("#limits").inner_text(), "한계 절 존재")

        # 390px 좁은 화면 — 가로 넘침 0
        page.set_viewport_size({"width": 390, "height": 844})
        page.wait_for_timeout(400)
        over = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        note(over <= 0, "390px 가로 넘침 0", f"scrollWidth-clientWidth={over}")
        touched = page.evaluate("""() => {
          const bad = [];
          for (const el of document.querySelectorAll('button, a, select, summary')) {
            const r = el.getBoundingClientRect();
            if (r.width === 0 || r.height === 0) continue;
            if (r.height < 43.5 || r.width < 43.5) bad.push((el.textContent || el.id || el.tagName).trim().slice(0, 20) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height));
          }
          return bad.slice(0, 12);
        }""")
        note(len(touched) == 0, "터치 대상 ≥44px", "; ".join(touched[:6]))
        if shots:
            page.evaluate("window.scrollTo(0, 0)")
            page.wait_for_timeout(200)
            page.screenshot(path=str(shots / "05-hero-390.png"))
            page.evaluate("document.getElementById('demo').scrollIntoView({block: 'start'})")
            page.wait_for_timeout(200)
            page.screenshot(path=str(shots / "06-demo-390.png"))
            shot_names += ["05-hero-390.png", "06-demo-390.png"]
        page.set_viewport_size({"width": 1440, "height": 900})
        page.wait_for_timeout(200)

        note(len(console_errors) == 0, "콘솔 오류 0", "; ".join(console_errors[:3]))
        browser.close()
    if server:
        server.shutdown()

    failed = [r for r in results if not r["ok"]]
    print(f"\n{len(results) - len(failed)}/{len(results)} 통과")
    if args.json:
        Path(args.json).write_text(json.dumps({"base": base, "passed": len(results) - len(failed), "total": len(results), "results": results, "console_errors": console_errors, "shots": shot_names}, ensure_ascii=False, indent=2), encoding="utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
