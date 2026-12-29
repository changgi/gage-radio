# AGENTS.md — gage-radio

가게 라디오(1,100곡 중 우리 가게 12곡, 30초에). MusicFast 실제 카탈로그 1,117곡에서 시간대·분위기·보컬·장르 조건으로 우리 가게에 맞는 12곡을 고르고, 미리듣기 링크와 라이선스 안내를 함께 보여 주는 정적 웹앱.

## 빠른 명령

```bash
node --test tests/*.test.mjs                   # 단위 시험 14개 (node:test)
python3 scripts/benchmark.py                   # 실측 → reports/benchmark.json
python3 scripts/benchmark.py --gate            # 게이트 7검사 (파일 안 씀)
python3 scripts/verify_doc_sync.py --gate      # 문서 수치 ↔ 실측 대조
python3 tests/e2e_ui.py --base http://127.0.0.1:8799 --serve --shots docs/screenshots   # 화면 시험 27개
python3 scripts/build_data.py                  # MusicFast 원본 → data/*.json
python3 scripts/make_og.py                     # 공유 카드 1200×630
python3 -m http.server 8799                    # 로컬 서버 (http://127.0.0.1:8799/)
```

## 작업 규칙

- 분류·필터·점수 로직은 `engine/radio-engine.js` 한 곳에서만 바꾼다. 화면(`app/app.js`)과 벤치마크(`scripts/run_engine.mjs`)가 같은 파일을 부른다 — 한쪽에만 로직을 두지 않는다.
- 태그 규칙을 바꾸면 `scripts/benchmark.py` 의 `track_tags()`(같은 규칙의 파이썬 사본)도 함께 고치고 `python3 scripts/benchmark.py` 로 교차 불일치 0건을 확인한다. `BENCHMARK_REPORT.md` · `README.md` · `docs/PRODUCT.md` · `index.html` 수치를 함께 고친 뒤 `verify_doc_sync.py --gate` 로 확인한다.
- 의존성 0 을 지킨다(Node 20+ 표준 라이브러리, 브라우저 표준 API). 외부 API·키·LLM 호출·결제를 추가하지 않는다.
- 데이터에서 온 문자열은 `textContent` / `setAttribute` 로만 화면에 넣는다(`innerHTML` 금지).
- `data/tracks.json` 은 MusicFast 원본 `catalog.json` 에서 가사·LRC·오디오 경로를 뺀 것만 둔다. 곡 권리는 AiM(MusicFast)에 있다.
- 커밋 전 `node --test tests/*.test.mjs` · `benchmark.py --gate` · `verify_doc_sync.py --gate` 를 돌린다. 화면을 고쳤으면 화면 시험 27개도 돌린다.

<!-- agentic-repo-standard:start -->
## 원칙 문서와 verify (먼저 읽을 것)

판단이 갈리면 아래 문서가 기준이다. 새 기능 · 버그 수정 전에 읽는다.

- `docs/PRODUCT.md` — 무엇을 왜 만드는가, 하지 않는 것, 성공 지표
- `DESIGN.md` — 색 · 글꼴 · 간격 · 컴포넌트 · 접근성 규칙 (`design-md` 스킬)
- `docs/SECURITY.md` — 자산 · 행위자 · 신뢰 경계 · 위협(STRIDE) · 비밀 관리
- `.claude/skills/verify/SKILL.md` — 끝내기 전에 `verify.recipe.json` 대로 **실제로 실행**해 확인한다. 건너뜀은 통과가 아니다.
<!-- agentic-repo-standard:end -->
