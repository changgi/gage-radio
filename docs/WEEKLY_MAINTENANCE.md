# 주간 유지보수 (WEEKLY_MAINTENANCE.md)

> 매주 한 번, 사람이 아니라 에이전트가 돌려도 되는 점검 목록. 결과는 숫자로 적는다(예: "95 → 88 KB").
> 규칙: 읽고 재는 것만 자동으로 한다. 커밋 · 푸시 · 배포 · 삭제는 사람의 승인 뒤에 한다.
> 최종 갱신: 2026-12-29

## 체크리스트

- [ ] **죽은 코드(dead code)** — 아무도 부르지 않는 함수·내보내기·CSS 클래스 목록과 줄 수 (`engine/radio-engine.js` export 가 `app/app.js`·`tests/`·`scripts/` 에서 쓰이는지)
- [ ] **안 쓰는 의존성** — `package.json` dependencies(현재 0)와 실제 import 0건인 패키지
- [ ] **불안정 테스트(flaky)** — `node --test tests/*.test.mjs` 와 `python3 tests/e2e_ui.py --serve` 를 3번 돌려 결과가 바뀌는 검사 표시와 원인 한 줄
- [ ] **CI 시간** — `.github/workflows/ci.yml` · `http-check.yml` 최근 3회 실행 시간과 지난주 대비 증감(분)
- [ ] **번들 · 저장소 용량** — `data/tracks.json`(KB), `docs/screenshots/` 합계, 가장 큰 파일 TOP 5
- [ ] **문서 최신화** — `python3 scripts/verify_doc_sync.py --gate` 가 "어긋남 0" 인지(README·BENCHMARK_REPORT·PRODUCT·index.html 수치가 `reports/benchmark.json` 과 같은가)
- [ ] **의존성 · 보안** — 비밀 키·전화번호·개인정보 섞임 0, `data/tracks.json` 의 `preview`·`cover` 가 MusicFast 공개 버킷 호스트 하나인지(단위 시험), 외부 요청 0 유지
- [ ] **남겨 둔 표시** — 코드의 TODO·FIXME·임시 주석 개수와 늘어난 것
- [ ] **크래시 · 오류 로그** — 지난주 화면 시험의 `console_errors` 건수(`docs/screenshots/e2e-results.json`)와 재생 실패 메시지 표시 횟수
- [ ] **벤치마크 회귀** — `python3 scripts/benchmark.py --gate` 통과 여부와 필터 적합률 100.0% · 중앙값(ms)이 지난주와 같은가
- [ ] **카탈로그 최신화** — MusicFast 원본 `catalog.json` 의 `totalTracks` 와 `data/tracks.json` 길이(1,117)가 같은가, 라이선스 안내 기준일이 바뀌지 않았는가

## 보고 형식

| 항목 | 지난주 | 이번 주 | 조치(했나 / 사람이 정할 것) |
|---|---|---|---|
| 예: 필터 적합률 | — | 100.0% | 기록 시작 |
| 예: 도출 중앙값 | — | 0.158 ms | 기록 시작 |
| 예: 단위 시험 | — | 14/14 | 통과 |
| 예: 저장소 KB | — | 기록 중 | — |
