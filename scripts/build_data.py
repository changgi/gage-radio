#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_data.py — MusicFast 실제 카탈로그(1,117곡)에서 가게 라디오가 쓰는 메타데이터만 추린다.

원본: deliverables/musicfast/app/src/data/catalog.json (2026-12-26T16:19:31+00:00 생성, 1,117곡)
      deliverables/musicfast/app/src/data/commercial-licensing.json (2026-12-27)
출력:
  data/tracks.json      가사·LRC 를 뺀 곡 메타데이터 1,117곡 (약 1MB)
  data/meta.json        카탈로그 요약 · 라이선스 안내(라이브 /license 2026-12-27 v1 기준)
  data/scenarios.json   실측용 가게 시나리오 24개
원본 파일은 읽기만 한다.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_CATALOG = Path("/workspace/deliverables/musicfast/app/src/data/catalog.json")
SRC_LICENSE = Path("/workspace/deliverables/musicfast/app/src/data/commercial-licensing.json")

# 가게 라디오가 화면에 쓰는 필드만. 가사(lyrics)·LRC·오디오 경로는 넣지 않는다.
KEEP = [
    "id", "no", "title", "series", "seriesLabel", "genre", "genreLabel",
    "categories", "vocal", "durationSec", "accent", "description",
    "hashtags", "free", "rank", "preview", "cover",
]

SCENARIOS = [
    {"id": "S01", "name": "연남동 골목 커피 · 8시 오픈 준비", "shop": "동네 카페", "time": "아침", "mood": "잔잔", "vocal": "여성", "genre": "상관없음"},
    {"id": "S02", "name": "출근길 창가 자리 · 오피스 상권", "shop": "테이크아웃 카페", "time": "아침", "mood": "활기", "vocal": "남성", "genre": "시티팝"},
    {"id": "S03", "name": "베이커리 카페 아침 첫 손님", "shop": "베이커리 카페", "time": "아침", "mood": "따뜻", "vocal": "상관없음", "genre": "어쿠스틱 포크"},
    {"id": "S04", "name": "브런치 카페 문 열기 전", "shop": "브런치 카페", "time": "아침", "mood": "집중", "vocal": "상관없음", "genre": "보사노바"},
    {"id": "S05", "name": "북카페 아침 독서석", "shop": "북카페", "time": "아침", "mood": "잔잔", "vocal": "상관없음", "genre": "보컬 재즈"},
    {"id": "S06", "name": "대학가 카페 9시 수업 전", "shop": "대학가 카페", "time": "아침", "mood": "활기", "vocal": "듀엣", "genre": "상관없음"},
    {"id": "S07", "name": "오후 2시 카페 창가", "shop": "동네 카페", "time": "오후", "mood": "잔잔", "vocal": "여성", "genre": "상관없음"},
    {"id": "S08", "name": "오후 베이커리 카페", "shop": "베이커리 카페", "time": "오후", "mood": "따뜻", "vocal": "상관없음", "genre": "어쿠스틱 포크"},
    {"id": "S09", "name": "오피스 점심시간 테이크아웃", "shop": "테이크아웃 카페", "time": "오후", "mood": "활기", "vocal": "남성", "genre": "시티팝"},
    {"id": "S10", "name": "재택족 노트북 자리", "shop": "워크 카페", "time": "오후", "mood": "집중", "vocal": "여성", "genre": "상관없음"},
    {"id": "S11", "name": "비 오는 날 오후 카페", "shop": "동네 카페", "time": "오후", "mood": "그리움", "vocal": "상관없음", "genre": "발라드"},
    {"id": "S12", "name": "소울 카페 오후 라운지", "shop": "카페 라운지", "time": "오후", "mood": "따뜻", "vocal": "여성", "genre": "네오 소울"},
    {"id": "S13", "name": "카페 재즈 오후 타임", "shop": "카페 라운지", "time": "오후", "mood": "집중", "vocal": "상관없음", "genre": "보컬 재즈"},
    {"id": "S14", "name": "동네 카페 오후 손님 많은 시간", "shop": "동네 카페", "time": "오후", "mood": "잔잔", "vocal": "남성", "genre": "상관없음"},
    {"id": "S15", "name": "주말 오후 가족 손님", "shop": "동네 카페", "time": "오후", "mood": "활기", "vocal": "듀엣", "genre": "상관없음"},
    {"id": "S16", "name": "힐링 카페 오후", "shop": "힐링 카페", "time": "오후", "mood": "따뜻", "vocal": "상관없음", "genre": "힐링 포크"},
    {"id": "S17", "name": "저녁 7시 마감 전 카페", "shop": "동네 카페", "time": "밤", "mood": "잔잔", "vocal": "여성", "genre": "발라드"},
    {"id": "S18", "name": "밤 9시 늦은 손님 발라드", "shop": "동네 카페", "time": "밤", "mood": "그리움", "vocal": "남성", "genre": "발라드"},
    {"id": "S19", "name": "와인 한 잔의 밤 카페", "shop": "카페 바", "time": "밤", "mood": "따뜻", "vocal": "상관없음", "genre": "네오 소울"},
    {"id": "S20", "name": "늦은 밤 조용한 카페", "shop": "동네 카페", "time": "밤", "mood": "잔잔", "vocal": "남성", "genre": "상관없음"},
    {"id": "S21", "name": "밤 카페 라운지 소울 타임", "shop": "카페 라운지", "time": "밤", "mood": "집중", "vocal": "상관없음", "genre": "네오 소울"},
    {"id": "S22", "name": "금요일 밤 활기찬 카페", "shop": "동네 카페", "time": "밤", "mood": "활기", "vocal": "여성", "genre": "상관없음"},
    {"id": "S23", "name": "여행 감성 인디 카페", "shop": "인디 카페", "time": "오후", "mood": "잔잔", "vocal": "상관없음", "genre": "인디 포크"},
    {"id": "S24", "name": "자정 전 여운 남는 카페", "shop": "동네 카페", "time": "밤", "mood": "그리움", "vocal": "여성", "genre": "상관없음"},
]


def main() -> int:
    catalog = json.loads(SRC_CATALOG.read_text(encoding="utf-8"))
    tracks = []
    for t in catalog["tracks"]:
        row = {k: t.get(k) for k in KEEP}
        tracks.append(row)
    if len(tracks) != 1117 or catalog["totalTracks"] != 1117:
        raise SystemExit(f"expected 1117 tracks, got {len(tracks)}")

    genres = sorted({t["genre"] for t in tracks})
    meta = {
        "source": {
            "site": catalog["site"],
            "artist": catalog["artist"],
            "generatedFrom": re.sub(r"([A-Za-z0-9]+)-(\d{8})", r"\1 (\2)", catalog["generatedFrom"]),
            "generatedAt": catalog["generatedAt"],
            "catalogUrl": "https://musicfast.archives.ai.kr/charts",
            "licenseUrl": "https://musicfast.archives.ai.kr/license",
            "tracksIncluded": len(tracks),
            "fieldsDropped": ["lyrics", "lrc", "audioPath", "coverPath", "previewPath", "coinPrice", "previewSeconds"],
            "note": "공개된 MusicFast 카탈로그 실제 메타데이터. 가사·LRC·오디오 파일은 넣지 않았다.",
        },
        "counts": {
            "total": len(tracks),
            "free": sum(1 for t in tracks if t["free"]),
            "genres": len(genres),
            "series": len(catalog["series"]),
            "previewSeconds": catalog["previewSeconds"],
        },
        "genres": genres,
        "licence": {
            "updatedAt": "2026-12-27",
            "version": "v1",
            "summary": "42초 미리듣기는 로그인 없이 무료. 매장 재생은 개인 감상용 코인·패스가 아니라 상업 라이선스(BGM Business 패스)가 따로 필요하며, 2026-12-29 현재 상업 라이선스 상품은 오픈 준비중(사전 문의)이다.",
            "personal": {"note": "코인 잠금 해제·30일/365일 무제한 패스는 개인 감상·개인 창작물용. 매장 재생·광고·앱·게임에는 상업 라이선스가 따로 필요."},
            "commercialPasses": [
                {"name": "BGM Creator 패스", "target": "1인 크리에이터·유튜버·숏폼·팟캐스트", "krwMonth": 14900, "krwYear": 99000, "usdMonth": 14.99, "usdYear": 99},
                {"name": "BGM Business 패스", "target": "매장·기업·광고·앱·게임·행사", "krwMonth": 49900, "krwYear": 399000, "usdMonth": 49.99, "usdYear": 399},
            ],
            "bundles": {"count": 5, "krwEach": 12900, "usdEach": 12.99, "krwThree": 29900, "usdThree": 29.99, "note": "무드별 30곡 팩, 크리에이터 1채널 상업 이용"},
            "leadMagnet": [
                {"id": "0001-saebyeok-du-siui-piano", "title": "새벽 두 시의 피아노", "role": "잔잔한 피아노 발라드"},
                {"id": "0201-beotkkotgil-cheotbeonjjae", "title": "벚꽃길 첫 번째", "role": "밝은 어쿠스틱 포크"},
                {"id": "0701-geu-jangmyeoneseo-dasi-manna", "title": "그 장면에서 다시 만나", "role": "웅장한 오케스트라 발라드"},
            ],
            "status": "상업 라이선스 상품은 2026-12-29 현재 오픈 준비중 — 이 앱은 결제하지 않고 미리듣기 링크와 안내만 한다.",
            "aiNotice": "모든 음원은 생성형 AI로 제작되었으며, 게시 플랫폼이 AI 고지를 요구하면 이용자가 설정에서 표시한다.",
        },
    }
    out = ROOT / "data"
    out.mkdir(exist_ok=True)
    (out / "tracks.json").write_text(json.dumps(tracks, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "scenarios.json").write_text(json.dumps(SCENARIOS, ensure_ascii=False, indent=2), encoding="utf-8")
    print("tracks", len(tracks), "genres", len(genres), "scenarios", len(SCENARIOS))
    print("tracks.json bytes", (out / "tracks.json").stat().st_size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
