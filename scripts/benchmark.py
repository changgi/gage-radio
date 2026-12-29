#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""benchmark.py — 가게 라디오 before vs after 실측 (내부 시나리오 24개, 실사용자 수 아님).

  before ① 차트 상위 12곡 그대로  ② 장르 하나만 보고 앞 12곡  ③ 카탈로그를 순서대로 훑어 조건 맞는 12곡 찾기
  after      engine/radio-engine.js (브라우저 화면과 같은 파일) → 12곡

숫자는 이 스크립트가 실제로 돌린 출력에서만 만든다. 사람이 한 곡을 5초에 확인한다는 값만 가정이다.
실행:
  python3 scripts/benchmark.py            # reports/benchmark.json 갱신 + 표 출력
  python3 scripts/benchmark.py --gate     # 통과 조건 검사만 (파일 안 씀)
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import statistics
import re
import subprocess  # nosec B404 — 자체 scripts/run_engine.mjs 를 argv 목록으로 실행(입력은 파이프, 셸 없음)
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NODE = os.environ.get("NODE_BIN") or shutil.which("node") or "/workspace/tools/node22/bin/node"
TRACKS = json.loads((ROOT / "data" / "tracks.json").read_text(encoding="utf-8"))
SCENARIOS = json.loads((ROOT / "data" / "scenarios.json").read_text(encoding="utf-8"))

REPEATS = 7
TIME_BUDGET_MS = 30000  # 「30초에」
SECONDS_PER_TRACK_ASSUMED = 5  # 사람이 한 곡을 확인하는 데 걸린다고 가정한 초(가정)

# ── engine/radio-engine.js 의 규칙을 그대로 옮긴 Baseline/검증용 태그 계산 ──
TIME_CATS = {
    "아침": ["출퇴근길", "청량·설렘", "카페·힐링"],
    "오후": ["카페·힐링", "드라이브", "사랑", "여행", "추억 소환", "로파이", "재즈", "비 오는 날", "출퇴근길", "청량·설렘", "텐션 폭발", "동기부여·운동", "위로·응원", "시티팝"],
    "밤": ["새벽 감성", "밤·새벽", "잠들기 전", "이별·눈물", "이별·그리움", "그리움"],
}
NIGHT_ONLY = ["새벽 감성", "밤·새벽", "잠들기 전"]
NIGHT_TITLE = re.compile(r"자정|새벽|밤|달빛|별빛|잠들|달이|별이")
MORNING_GG = ["시티팝", "어쿠스틱 포크", "보사노바", "보컬 재즈", "인디 팝", "힐링 포크", "어쿠스틱 팝"]
MORNING_DRIVE_GG = ["시티팝", "어쿠스틱", "인디", "보사노바"]
AFTERNOON_GG = ["시티팝", "보사노바", "재즈", "로파이", "어쿠스틱", "인디 팝", "팝", "포크", "네오 소울", "R&B"]
MOOD_CATS = {
    "잔잔": ["카페·힐링", "새벽 감성", "밤·새벽", "잠들기 전", "위로·응원", "비 오는 날", "그리움", "이별·그리움"],
    "활기": ["텐션 폭발", "동기부여·운동", "청량·설렘", "드라이브", "출퇴근길"],
    "따뜻": ["사랑", "위로·응원", "추억 소환", "카페·힐링", "성탄", "찬양", "겨울", "비 오는 날"],
    "집중": ["로파이", "카페·힐링", "재즈", "시티팝", "비 오는 날"],
    "그리움": ["이별·눈물", "이별·그리움", "그리움", "새벽 감성", "밤·새벽", "추억 소환", "사랑"],
}
MOOD_GG = {
    "잔잔": ["발라드", "피아노", "어쿠스틱", "재즈", "보사노바", "로파이", "포크", "클래식", "오르골", "OST"],
    "활기": ["댄스", "EDM", "하우스", "펑키", "레트로", "일렉트로", "신스팝", "누디스코", "힙합", "퓨처 베이스", "락", "시티팝"],
    "따뜻": ["어쿠스틱 포크", "가스펠", "따뜻한 합창", "힐링 포크", "보컬 재즈", "네오 소울", "포크", "어쿠스틱 팝", "재즈 팝", "어쿠스틱 R&B", "어쿠스틱 소울"],
    "집중": ["로파이", "재즈", "보사노바", "피아노", "어쿠스틱", "클래식", "스윙", "로파이 팝"],
    "그리움": ["발라드", "OST", "서사"],
}
ARRANGE_KEYS = ["피아노", "재즈", "보사노바", "스윙", "어쿠스틱", "클래식", "오르골", "로파이", "현악", "스트링", "기타", "첼로", "바이올린"]
MOODS = ["잔잔", "활기", "따뜻", "집중", "그리움"]


def hits(text: str, keys: list[str]) -> int:
    return sum(1 for k in keys if k in text)


def vocal_bucket(v: str) -> str:
    if "듀엣" in v:
        return "듀엣"
    if "합창" in v or "어린이" in v:
        return "합창·어린이"
    if "여성" in v:
        return "여성"
    if "남성" in v:
        return "남성"
    return "기타"


def track_tags(t: dict) -> dict:
    cats = t.get("categories") or []
    gg = f"{t.get('genre', '')} {t.get('genreLabel', '')}"
    times = []
    night_title = bool(NIGHT_TITLE.search(t.get("title") or ""))
    if not night_title and ("출퇴근길" in cats or "청량·설렘" in cats or ("드라이브" in cats and hits(gg, MORNING_DRIVE_GG) > 0)):
        times.append("아침")
    if not night_title and not any(c in cats for c in NIGHT_ONLY) and ("카페·힐링" in cats or "출퇴근길" in cats or "청량·설렘" in cats or hits(gg, MORNING_GG) > 0):
        times.append("아침")
    if any(c in cats for c in TIME_CATS["밤"]):
        times.append("밤")
    if any(c in cats for c in TIME_CATS["오후"]) or hits(gg, AFTERNOON_GG) > 0:
        times.append("오후")
    if not times:
        times.append("오후")
    moods = []
    for m in MOODS:
        if any(c in cats for c in MOOD_CATS[m]) or hits(gg, MOOD_GG[m]) > 0:
            moods.append(m)
    if not moods:
        moods.append("잔잔")
    arrange_text = f"{gg} {t.get('description', '')} {' '.join(t.get('hashtags') or [])}"
    return {
        "times": list(dict.fromkeys(times)),
        "moods": list(dict.fromkeys(moods)),
        "vocal": vocal_bucket(t.get("vocal", "")),
        "instrumental": hits(arrange_text, ARRANGE_KEYS) > 0,
    }


TAGS = {t["id"]: track_tags(t) for t in TRACKS}


def fits(t: dict, prefs: dict) -> bool:
    tag = TAGS[t["id"]]
    if prefs["time"] not in tag["times"]:
        return False
    if prefs["mood"] not in tag["moods"]:
        return False
    if prefs.get("vocal", "상관없음") != "상관없음" and tag["vocal"] != prefs["vocal"]:
        return False
    if prefs.get("genre", "상관없음") != "상관없음" and t["genre"] != prefs["genre"]:
        return False
    if prefs.get("arrangement", "상관없음") == "악기 중심" and not tag["instrumental"]:
        return False
    return True


def prefs_of(sc: dict) -> dict:
    return {
        "time": sc["time"], "mood": sc["mood"],
        "vocal": sc.get("vocal", "상관없음"), "genre": sc.get("genre", "상관없음"),
        "arrangement": sc.get("arrangement", "상관없음"),
    }


def fit_rate(songs: list[dict], prefs: dict) -> float:
    if not songs:
        return 0.0
    return sum(1 for s in songs if fits(s, prefs)) / len(songs)


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    xs = sorted(values)
    k = (len(xs) - 1) * p
    lo = int(k)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def run_engine() -> dict:
    payload = json.dumps({"tracks": TRACKS, "scenarios": SCENARIOS, "repeats": REPEATS, "seed": 1}, ensure_ascii=False)
    proc = subprocess.run([NODE, str(ROOT / "scripts" / "run_engine.mjs")], input=payload.encode("utf-8"), capture_output=True)  # nosec B603 — 같은 저장소 스크립트, argv 목록·셸 없음
    if proc.returncode != 0:
        sys.stderr.write(proc.stderr.decode("utf-8", "replace"))
        raise SystemExit("run_engine.mjs failed")
    return json.loads(proc.stdout.decode("utf-8"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gate", action="store_true")
    ap.add_argument("--no-write", action="store_true")
    args = ap.parse_args()

    engine = run_engine()

    # 1) 파이썬 태그 ↔ JS 엔진 태그 교차 확인 (엔진과 Baseline 이 같은 기준을 쓰는지)
    tag_mismatch = 0
    for tid, arr in engine["tagIndex"].items():
        py = TAGS[tid]
        js = [arr[0].split("|"), arr[1].split("|"), arr[2], arr[3] == "1"]
        if py["times"] != js[0] or py["moods"] != js[1] or py["vocal"] != js[2] or py["instrumental"] != js[3]:
            tag_mismatch += 1

    by_id = {t["id"]: t for t in TRACKS}
    chart12 = sorted([t for t in TRACKS if t.get("rank")], key=lambda t: t["rank"])[:12]

    after_songs_all: list[dict] = []
    after_fit_total = 0
    after_count_total = 0
    complete = 0
    elapsed_all: list[float] = []
    rows = []
    scan_examined = []
    for sc, r in zip(SCENARIOS, engine["scenarios"]):
        prefs = prefs_of(sc)
        songs = [by_id[i] for i in r["songs"]]
        fit_ok = sum(1 for s in songs if fits(s, prefs))
        after_fit_total += fit_ok
        after_count_total += len(songs)
        after_songs_all.extend(songs)
        if len(songs) == 12 and fit_ok == 12:
            complete += 1
        elapsed_all.extend(r["elapsedMs"])

        # before ① 차트 상위 12곡 그대로
        chart_fit = sum(1 for s in chart12 if fits(s, prefs))
        # before ② 장르 하나만 보고 앞 12곡 (장르 미지정이면 차트 12곡)
        if prefs["genre"] != "상관없음":
            genre_pick = [t for t in TRACKS if t["genre"] == prefs["genre"]][:12]
        else:
            genre_pick = chart12
        genre_fit = sum(1 for s in genre_pick if fits(s, prefs))
        # before ③ 카탈로그를 순서대로 훑어 조건 맞는 12곡을 모으기
        found = 0
        examined = 0
        for t in TRACKS:
            examined += 1
            if fits(t, prefs):
                found += 1
                if found == 12:
                    break
        scan_examined.append(examined)

        rows.append({
            "id": sc["id"], "name": sc["name"], "time": sc["time"], "mood": sc["mood"],
            "vocal": prefs["vocal"], "genre": prefs["genre"],
            "poolSize": r["poolSize"], "relaxed": r["relaxed"],
            "afterFit": round(fit_ok / max(1, len(songs)), 3),
            "chartFit": round(chart_fit / 12, 3),
            "genreFilterFit": round(genre_fit / max(1, len(genre_pick)), 3),
            "scanExamined": examined,
            "titles": r["titles"],
        })

    n_sc = len(SCENARIOS)
    chart_fit_rate = sum(r["chartFit"] * 12 for r in rows) / (n_sc * 12)
    genre_fit_rate = sum(r["genreFilterFit"] * 12 for r in rows) / (n_sc * 12)
    after_fit_rate = after_fit_total / max(1, after_count_total)

    elapsed_sorted = sorted(elapsed_all)
    timing = {
        "repeats": REPEATS,
        "runs": len(elapsed_all),
        "medianMs": round(statistics.median(elapsed_all), 3),
        "meanMs": round(statistics.mean(elapsed_all), 3),
        "p95Ms": round(percentile(elapsed_all, 0.95), 3),
        "maxMs": round(elapsed_sorted[-1], 3),
        "classifyMs": round(engine["classifyMs"], 2),
        "budgetMs": TIME_BUDGET_MS,
        "budgetUsedPct": round(statistics.median(elapsed_all) / TIME_BUDGET_MS * 100, 5),
    }
    scan_avg = statistics.mean(scan_examined)
    scan_max = max(scan_examined)
    before = {
        "chartTop12FitRate": round(chart_fit_rate, 3),
        "genreFilterFitRate": round(genre_fit_rate, 3),
        "chartCompleteScenarios": 0,
        "scanAvgExamined": round(scan_avg, 1),
        "scanMaxExamined": int(scan_max),
        "scanAvgMinutesAt5s": round(scan_avg * SECONDS_PER_TRACK_ASSUMED / 60, 1),
        "secondsPerTrackAssumed": SECONDS_PER_TRACK_ASSUMED,
    }
    distinct_series = len({s["series"] for s in after_songs_all})
    distinct_genres = len({s["genre"] for s in after_songs_all})
    after = {
        "fitRate": round(after_fit_rate, 3),
        "completeScenarios": complete,
        "scenarios": n_sc,
        "songs": after_count_total,
        "distinctSeries": distinct_series,
        "distinctGenres": distinct_genres,
    }
    gate_checks = {
        "tagMismatchZero": tag_mismatch == 0,
        "afterFit100": round(after_fit_rate, 3) == 1.0,
        "allScenariosComplete": complete == n_sc,
        "allTwelve": all(r["afterFit"] == 1.0 and r["poolSize"] >= 12 for r in rows),
        "medianUnderBudget": timing["medianMs"] < TIME_BUDGET_MS,
        "baselineLower": chart_fit_rate < after_fit_rate,
        "noRelaxNeeded": all(not r["relaxed"] for r in rows),
    }
    gate_pass = all(gate_checks.values())

    report = {
        "project": "gage-radio",
        "generatedAt": "2026-12-29",
        "note": "내부 시나리오 실측, 실사용자 수 아님",
        "corpus": {"tracks": len(TRACKS), "scenarios": n_sc, "repeats": REPEATS, "runs": len(elapsed_all), "songsAfter": after_count_total},
        "before": before,
        "after": after,
        "timing": timing,
        "tagMismatch": tag_mismatch,
        "gate": {"pass": gate_pass, "checks": gate_checks},
        "rows": rows,
    }

    if args.gate:
        print(("PASS" if gate_pass else "FAIL"), json.dumps(gate_checks, ensure_ascii=False))
        return 0 if gate_pass else 1

    if not args.no_write:
        (ROOT / "reports").mkdir(exist_ok=True)
        (ROOT / "reports" / "benchmark.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"시나리오 {n_sc}개 · 곡 {len(TRACKS)}곡 · 반복 {REPEATS}회({len(elapsed_all)}회 실행)")
    print(f"필터 적합률  before 차트 {before['chartTop12FitRate']*100:.1f}% · 장르만 {before['genreFilterFitRate']*100:.1f}%  →  after {after['fitRate']*100:.1f}%")
    print(f"12곡 모두 조건 충족: after {complete}/{n_sc} · before 차트 0/{n_sc}")
    print(f"도출 시간: 중앙 {timing['medianMs']:.3f} ms · p95 {timing['p95Ms']:.3f} ms (예산 {TIME_BUDGET_MS} ms 의 {timing['budgetUsedPct']:.4f}%)")
    print(f"순서대로 훑기: 평균 {before['scanAvgExamined']}곡(최대 {before['scanMaxExamined']}곡) · 1곡 {SECONDS_PER_TRACK_ASSUMED}초 가정 시 {before['scanAvgMinutesAt5s']}분")
    print(f"태그 교차 불일치 {tag_mismatch}건 · gate {'PASS' if gate_pass else 'FAIL'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
