# gage-radio — 증빙 (EVIDENCE.md)

> 이 저장소의 주장 하나하나가 어디서 나왔는지 적는다. 확인일 2026-12-29.

## 1. 데이터 출처 — MusicFast 공개 카탈로그 1,117곡

| 항목 | 값 | 확인 방법 |
| --- | --- | --- |
| 원본 파일 | `deliverables/musicfast/app/src/data/catalog.json` (5,646,125 B, `generatedAt` 2026-12-26T16:19:31+00:00) | 로컬 사본을 읽어 확인 |
| 곡 수 | **1,117** (`totalTracks`, `tracks.length`) | `python3 scripts/build_data.py` 출력 `tracks 1117` |
| 구성 | Vol.01~10 1,000 · aim100 100 · 가요 5 · 성탄(3+7) 10 · Tunee 2 | `catalog_summary.json` `bySeries` |
| 무료 곡 | 15곡 (`free: true`) | `data/meta.json` `counts.free` |
| 장르 | 63종 | `data/meta.json` `genres.length` |
| 저장소에 넣은 것 | 제목·번호·시리즈·장르·분류·보컬·길이·설명·해시태그·무료·순위·미리듣기 주소·커버 주소 (`data/tracks.json`, 991,222 B) | `scripts/build_data.py` 의 `KEEP` 목록 |
| 저장소에 안 넣은 것 | `lyrics` · `lrc` · `audioPath` · `coverPath` · `previewPath` · `coinPrice` · `previewSeconds` | 같은 파일 `fieldsDropped` |
| 라이브 대조 | `https://musicfast.archives.ai.kr/api/health` → `"tracks":1117` (2026-12-29 확인) | curl |

`data/tracks.json` 의 `preview`·`cover` 주소는 모두 MusicFast 공개 버킷(`https://oxmahiukcsptjjrufuaz.supabase.co/storage/v1/object/public/musicfast-previews/…` · `musicfast-covers/…`) 하나다 — 단위 시험으로 1,117곡 전부 확인. 42초 프리뷰는 2026-12-29 curl 로 `200 audio/mpeg 336,358 B` 를 확인했다.

## 2. 라이선스 안내 출처 — MusicFast `/license` v1 (2026-12-27)

라이브 `https://musicfast.archives.ai.kr/license` 본문에서 그대로 옮겼다.

- 42초 미리듣기는 로그인 없이 무료. 코인 잠금 해제·30일/365일 무제한 패스는 **개인 감상·개인 창작물용**이며 매장 재생·광고·앱·게임에는 상업 라이선스가 따로 필요.
- **BGM Business 패스** — 매장·기업·광고·앱·게임·행사, 5석, $49.99/월 · ₩49,900/월, $399/년 · ₩399,000/년. **오픈 준비중 · 사전 문의**.
- BGM Creator 패스 — 1인 크리에이터, $14.99/월 · ₩14,900/월, $99/년 · ₩99,000/년. 오픈 준비중.
- 플레이리스트 번들 5종 — 30곡 팩, $12.99 · ₩12,900/개, 3개 $29.99 · ₩29,900. 1채널 상업 이용.
- 무료 상업용 BGM 3곡 — 「새벽 두 시의 피아노」(`0001`) · 「벚꽃길 첫 번째」(`0201`) · 「그 장면에서 다시 만나」(`0701`). 세 곡 모두 카탈로그 `free: true` 확인.
- AI 제작 고지 — 모든 음원은 생성형 AI 제작. 원음 재판매·재배포·스트리밍 등록, Content ID 등록, AI 학습 금지.
- 2026-12-29 확인: 상업 라이선스 상품은 아직 Polar 체크아웃이 열리지 않아 결제 불가.

데이터 사본: `deliverables/musicfast/app/src/data/commercial-licensing.json`(2026-12-27) · 요약은 `data/meta.json` `licence`.

## 3. 실측 증빙 — `reports/benchmark.json`

`python3 scripts/benchmark.py` 한 번의 실행이 만든 파일이다. 핵심 값:

| 항목 | 값 |
| --- | ---: |
| 시나리오 · 곡 · 반복 | 24개 · 1,117곡 · 7회(168회 실행) |
| Baseline ① 차트 12곡 적합률 | 7.6% (12곡 모두 충족 0/24) |
| Baseline ② 장르만 보고 앞 12곡 적합률 | 49.6% |
| 가게 라디오 적합률 | **100.0%** (288/288곡, 24/24 시나리오) |
| 도출 시간 중앙 · 평균 · p95 · 최대 | 0.158 ms · 1.456 ms · 0.767 ms · 103.61 ms |
| 카탈로그 분류 시간 | 135.69 ms |
| 30초 예산 대비 | 0.00053% |
| 순서대로 훑기 평균 · 최대 | 353.4곡 · 1,004곡 (한 곡 5초 가정 시 29.5분) |
| 다양성 | 시리즈 14개 · 장르 48개 |
| JS↔Python 태그 불일치 | 0건 |
| 게이트 7검사 | PASS |

전체 시나리오 표는 [BENCHMARK_REPORT.md](BENCHMARK_REPORT.md) §3, 원본은 `reports/benchmark.json`.

## 4. 화면 시험 — `docs/screenshots/e2e-results.json`

`python3 tests/e2e_ui.py --base http://127.0.0.1:8799 --serve --shots docs/screenshots --json docs/screenshots/e2e-results.json` 결과 **27/27 통과**. Chromium(headless) 실브라우저.

- 첫 화면: h1 하나 · 12곡 카드 · 조건 적합 12/12 · 콘솔 오류 0
- 조건 바꾸기: 밤·그리움 → 12곡 적합 12/12 · 시나리오 S02 → 장르 시티팝·보컬 남성 적용
- 다시 섞기: 횟수 증가 + 목록 변경
- 미리듣기: 플레이어 표시 + `musicfast-previews` mp3 주소
- 라이선스: 무료 BGM 3곡 목록 · BGM Business 안내 · 실측표 3행 · 시나리오 24행
- 390×844: `scrollWidth - clientWidth = 0` · 터치 대상 ≥44px · 한계 절 존재

라이브 재확인: `e2e-results-live.json` 27/27(2026-12-29, https://changgi.github.io/gage-radio/).

캡처: `docs/screenshots/01-hero-desktop.png` · `02-demo-desktop.png` · `03-licence-desktop.png` · `04-bench-desktop.png` · `05-hero-390.png` · `06-demo-390.png` · `og-cover.png`(1200×630, `scripts/make_og.py`).

## 5. 단위 시험 — `tests/engine.test.mjs` (14개)

`node --test tests/*.test.mjs` → **14 pass / 0 fail**. 카탈로그 1,117곡·가사 없음, vocalBucket, 태그 부착, 「자정의 재즈 클럽」 아침 제외, fits, 시나리오 24개 12곡·12/12 적합, 같은 seed 같은 12곡·다른 seed 다른 12곡, 조건 풀기 순서(악기 편곡→보컬→장르), 합창·어린이 보컬 풀기, 시리즈 쏠림 없음, playlistText, 원본 불변, 미리듣기·커버 호스트.

## 6. 표준·품질 게이트

| 게이트 | 결과 | 파일 |
| --- | --- | --- |
| `agentic-repo-standard` lint | 100.0 PASS | `.verify/lint.json` · `.verify/lint.md` |
| `agentic-repo-standard` run | PASS (7/7 확인) | `.verify/verify-report.md` |
| ui-craft (`verify_ui_craft.py --strict --gate`) | 100.0 A+ | `docs/ui-craft-local.json` · `docs/ui-craft-live.json` |
| slop_scan (`--gate`) | 0건 | `docs/slop-scan.json` |
| NextSAST | 0건 | `docs/nextsast.json` |
| GitHub Actions CI | gitleaks · 구문 · 단위 14 · 벤치마크 게이트 · 문서 대조 (`ci.yml`) + 로컬 서버 200 (`http-check.yml`) — 둘 다 success | `.github/workflows/ci.yml` · `.github/workflows/http-check.yml` |
| 라이브 Pages | `https://changgi.github.io/gage-radio/` HTTP 200 · Pages `built` (main / root) · 실브라우저 e2e 27/27 · ui-craft live 100.0 A+ | `docs/screenshots/e2e-results-live.json` · `docs/ui-craft-live.json` |

## 7. 이 증빙이 말하지 않는 것

- 실사용자 수·실제 카페 매출·만족도는 재지 않았다. 24개 시나리오는 우리가 만든 내부 시나리오다.
- “아침 카페에 어울리는가”는 사람 청취로 검증하지 않았다. 태그는 메타데이터 키워드 규칙이다.
- 29.5분은 한 곡 5초 가정이다.
