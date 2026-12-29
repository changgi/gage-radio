---
name: verify
description: "gage-radio 변경이 실제로 동작하는지 E2E로 확인한다. 구문 검사 → 로컬 HTTP 서버 실행 → 화면·데이터 200 → 단위 시험 · 벤치마크 게이트 · 문서 수치 대조 → 수치 목표 비교. 시험만으로 통과라고 말하지 않는다."
---

# verify — 실제로 돌려서 확인한다

변경을 끝냈다고 말하기 전에 이 스킬을 쓴다. 절차와 수치는 같은 폴더의 `verify.recipe.json` 에 있다.

## 규칙

1. 레시피의 `build`(구문 검사) → `launch`(`python3 -m http.server 8799`) → `checks` 순서대로 **실제로 실행**한다. 단위 시험만으로 대신하지 않는다.
2. 한 번에 돌리려면 저장소 뿌리에서:
   `PATH=/workspace/tools/node22/bin:$PATH python3 /workspace/.aidt/skills/agentic-repo-standard/scripts/repo_standard.py run --project . --out .verify`
3. **건너뜀(skip)은 통과가 아니다.** 서버가 안 떴거나(health 200 없음) 확인 명령을 못 돌렸으면 FAIL 로 보고한다.
4. `budgets` 의 숫자 목표를 넘으면 FAIL 이다. `ci_p90_minutes` 처럼 관문이 직접 재지 못하는 목표는 «못 잼(N/A)» 으로 남기고 통과로 세지 않는다.
5. 실패하면 고치고 `checks` 를 다시 돌린다. 결과는 `.verify/verify-report.json` · `.verify/verify-report.md` 에 남는다.

## 이 저장소의 확인 항목

| 이름 | 명령 | 통과 조건 |
| --- | --- | --- |
| `index-200` | `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8799/` | `200` |
| `engine-200` | `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8799/engine/radio-engine.js` | `200` |
| `tracks-200` | `curl -s http://127.0.0.1:8799/data/tracks.json \| head -c 16` | `[{"id":"0001-sae` |
| `unit-tests` | `node --test tests/*.test.mjs` | exit 0 · `pass 14` |
| `benchmark-gate` | `python3 scripts/benchmark.py --gate` | exit 0 · `PASS` |
| `doc-sync` | `python3 scripts/verify_doc_sync.py --gate` | exit 0 · `어긋남 0` |

브라우저가 있는 환경이면 화면 E2E(`python3 tests/e2e_ui.py --base http://127.0.0.1:8799 --serve --shots docs/screenshots`) 27검사도 돌린다 — 12곡 추천·다시 섞기·미리듣기·390px 가로 넘침 0·터치 44px을 실제 Chromium 으로 확인한다. 레시피의 필수 확인은 아니다(Chromium 이 없는 CI 에서도 레시피는 통과해야 하므로).

## 수치 목표

`budgets` 는 레시피를 고칠 때만 바꾼다. 바꾸면 이유를 한 줄 적는다.

- `ready_ms` 1500 — 로컬 `http.server` 기동 실측은 수백 ms 이라 여유를 둔 선.
- `ci_p90_minutes` 10 — `.github/workflows/ci.yml` 의 `timeout-minutes: 10` 이자 관측된 CI 실행의 여유 한도.
