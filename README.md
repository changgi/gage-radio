# 1,100곡 중 우리 가게 12곡, 30초에 — 가게 라디오

> 동네 카페 사장님이 **시간대·분위기·보컬·장르**만 고르면, MusicFast 실제 카탈로그 **1,117곡**에서 우리 가게에 맞는 **12곡**을 골라 미리듣기 링크와 라이선스 안내까지 붙여 주는 정적 웹앱. 2026 「AI 불씨」 타산지석 9호.

- 라이브: https://changgi.github.io/gage-radio/
- 저장소: https://github.com/changgi/gage-radio
- 실측 전문: [BENCHMARK_REPORT.md](BENCHMARK_REPORT.md) · 증빙: [EVIDENCE.md](EVIDENCE.md)

## 한눈에

- **대상 1인**: 김선주(48) — 서울 연남동 골목 커피 사장님, 오픈 3년 차. 아침 8시 문 열기 전 1,100곡 목록을 내리며 3시간짜리 플레이리스트를 고르다 지치고, 매장에서 틀어도 되는 곡인지 늘 불안하다.
- **한 가지 일만**: 곡을 고르고 **미리듣기**까지. 결제·계약 대행, 자동 재생, 로그인, 외부 API·키 없음.
- **실제 데이터**: MusicFast 공개 카탈로그 1,117곡(Vol.01~10 1,000곡 + aim100 100곡 + 가요 5 + 성탄 10 + Tunee 2)의 메타데이터. 가사·LRC·음원 파일은 넣지 않았다.
- **규칙표 한 장**: `engine/radio-engine.js` 가 `categories`·`genreLabel`·`vocal` 을 읽어 시간대·분위기·보컬·악기 편곡 태그를 붙이고, 조건에 맞는 12곡을 고른다. 화면과 벤치마크가 같은 파일을 쓴다.

## 30초 데모 (화면 순서 그대로)

1. **우리 가게 라디오 맞추기** — 시간대(아침·오후·밤) · 분위기(잔잔·활기·따뜻·집중·그리움) · 보컬(여성·남성·듀엣·합창·어린이) · 장르 63종 · 편곡 취향(악기 중심)을 고르고 `12곡 뽑기`. 가게 예시 24개(시나리오 S01~S24)로 한 번에 채울 수도 있다.
2. **12곡 카드** — 곡마다 번호·제목·장르·길이·태그·추천 이유와 `42초 미리듣기 ▶`(MusicFast 공개 프리뷰) · `MusicFast에서 보기 ↗`. `다시 섞기`는 seed 만 바꿔 같은 조건에서 다른 12곡을 deterministic 하게 뽑는다. `목록 복사`는 12곡을 문자·메모용 한 글로.
3. **라이선스 안내** — 42초 미리듣기 무료 / 매장 재생은 BGM Business 패스(₩49,900/월·₩399,000/년) 필요 / 2026-12-29 현재 상업 라이선스는 오픈 준비중 / 번들 5종 / 무료 상업용 BGM 3곡 / AI 제작 고지. MusicFast `/license`(2026-12-27 v1)를 그대로 옮겼다.
4. **실측표** — 아래 표와 시나리오 24개 전체 표(펼치기).

## 실측 결과 — before → after (내부 시나리오 24개 · 1,117곡 · 7회 반복 = 168회 실행)

| 시스템 | 필터 적합률 | 12곡 모두 조건 충족한 시나리오 | 비고 |
| --- | ---: | ---: | --- |
| 단순 Baseline ① 차트 상위 12곡 그대로 | 7.6% | 0 / 24 | 인기순 그대로 |
| 단순 Baseline ② 장르 하나만 보고 앞 12곡 | 49.6% | — | 시간·분위기·보컬 무시 |
| **가게 라디오 (`engine/radio-engine.js`)** | **100.0%** | **24 / 24** | 12곡 도출 중앙 **0.158 ms** · p95 0.767 ms |

- **필터 적합률** = 12곡을 뽑았을 때 요청한 시간대·분위기·보컬·장르를 **모두** 만족하는 곡의 비율. 추천 288곡(24×12) 전부 적합, 조건을 풀어야 했던 시나리오 0개.
- **도출 시간**: 중앙 0.158 ms · 평균 1.456 ms · p95 0.767 ms · 최대 103.61 ms(JIT 첫 호출). 「30초 예산」의 **0.00053%**. 카탈로그 1회 분류에 135.69 ms.
- **사람이 순서대로 훑으면**: 조건에 맞는 12곡을 모으려면 평균 **353.4곡**(최대 1,004곡)을 봐야 한다. 한 곡 5초 가정 시 **29.5분**.
- **다양성**: 추천 288곡이 서로 다른 시리즈 **14개** · 장르 **48개**에 걸쳐 있다.
- **교차 확인**: 1,117곡 태그를 JS 엔진과 Python 벤치마크로 각각 계산해 **불일치 0건**.
- **내부 시나리오 실측이며 실사용자 수가 아니다.** 29.5분은 한 곡 5초 가정에 기댄 계산이다. 자세한 정의·시나리오별 표는 [BENCHMARK_REPORT.md](BENCHMARK_REPORT.md).

## 가게 라디오가 고르는 방법

```
1,117곡  ─▶ 시간대 태그  (아침 · 오후 · 밤)
            분위기 태그  (잔잔 · 활기 · 따뜻 · 집중 · 그리움)
            보컬 묶음    (여성 · 남성 · 듀엣 · 합창·어린이)
            악기 편곡    (설명·장르의 피아노·재즈·어쿠스틱 같은 키워드)
         ─▶ 조건 필터  → 후보가 12곡보다 적으면 편곡 → 보컬 → 장르 → 분위기 → 시간대 순으로 하나씩 풀고 화면에 알림
         ─▶ 점수: 분위기 키워드 일치 · 무료 곡 · 차트 순위(1~24) · 장르/보컬 일치 · 길이 2:30~4:00
         ─▶ 다양성 감점: 같은 시리즈 2곡째 −10, 같은 장르 −5  ·  seed 로 결정적 jitter
         ─▶ 12곡 + 태그 + 추천 이유 + 미리듣기 링크
```

## 구조

```
index.html                  화면 (GitHub Pages main / root)
app/app.js · app/styles.css 화면 애플리케이션 · 디자인 토큰
engine/radio-engine.js      곡 태그·조건 필터·12곡 추천·플레이리스트 글 (화면·Node 공용)
data/tracks.json            MusicFast 실제 카탈로그 1,117곡 메타데이터 (가사·LRC 제외, 991 KB)
data/meta.json              카탈로그 요약 · 라이선스 안내(2026-12-27 v1)
data/scenarios.json         가게 시나리오 24개
reports/benchmark.json      실측 결과 (스크립트가 생성)
scripts/build_data.py       MusicFast 원본 → data/*.json
scripts/benchmark.py        before vs after 실측 · --gate
scripts/run_engine.mjs      Node 에서 engine 을 시나리오 24×7회 실행
scripts/make_og.py          공유 카드 1200×630 생성
scripts/verify_doc_sync.py  문서 수치 ↔ reports/benchmark.json 대조
tests/engine.test.mjs       단위 시험 14개 (node:test)
tests/e2e_ui.py             Chromium 화면 시험 27개 (Playwright)
docs/PRODUCT.md · DESIGN.md · SECURITY.md · WEEKLY_MAINTENANCE.md · screenshots/
.claude/skills/verify/      verify 스킬 + verify.recipe.json (agentic-repo-standard)
```

## 빠른 명령

```bash
node --test tests/*.test.mjs                    # 단위 시험 14개
python3 scripts/benchmark.py                    # 실측 → reports/benchmark.json
python3 scripts/benchmark.py --gate             # 게이트 7검사 (파일 안 씀)
python3 scripts/verify_doc_sync.py --gate       # 문서 수치 ↔ 실측 대조
python3 tests/e2e_ui.py --base http://127.0.0.1:8799 --serve --shots docs/screenshots   # 27검사 + 캡처
python3 scripts/make_og.py                      # 공유 카드 → docs/screenshots/og-cover.png
python3 -m http.server 8799                     # 로컬에서 화면 열기
```

## 데이터·라이선스

- 카탈로그 출처: MusicFast (`https://musicfast.archives.ai.kr/charts`), 1,117곡 · 무료 15곡 · 장르 63종. 원본 `catalog.json`(2026-12-26T16:19:31+00:00)에서 가사·LRC·오디오 경로를 뺀 메타데이터만 MIT 저장소에 포함했다. 곡의 권리는 AiM(MusicFast)에 있다.
- 미리듣기는 MusicFast가 공개한 42초 프리뷰(`musicfast-previews` 공개 버킷)를 브라우저에서 스트리밍한다. 네트워크가 없으면 재생 대신 곡 페이지 링크를 보여 준다.
- 라이선스 안내는 `https://musicfast.archives.ai.kr/license` (v1, 2026-12-27) 요약이며 계약서 원문이 우선한다. 이 앱은 결제·계약·법률 자문을 하지 않는다.

## 만든 과정 (AI와 대화해 만든)

장르 하나만 보고 앞 12곡을 자르는 초안부터 시작했는데, 시간대·분위기·보컬까지 요구하면 12곡 중 절반만 조건에 맞았다(장르만 거른 기준 49.6%). 시나리오를 짜다 “밤 · 따뜻 · 듀엣 · 네오 소울”처럼 네 조건을 겹치면 후보가 3곡뿐인 조합도 만났다 — 그래서 조건을 풀 때는 편곡 → 보컬 → 장르 → 분위기 → 시간대 순으로 풀고 무엇을 풀었는지 남기게 했고, 실측 시나리오 24개는 후보가 12곡 이상인 조합으로 골랐다. 첫 기본 추천 1번이 「자정의 재즈 클럽」으로 올라온 것을 보고 제목이 밤을 말하는 곡은 아침에서 빼는 규칙을 더했다. 태그 규칙은 `engine/radio-engine.js` 한 곳에 두고 Python 벤치마크가 같은 규칙을 옮겨 1,117곡을 교차 확인(불일치 0건)했다. 전체 기록은 [BENCHMARK_REPORT.md](BENCHMARK_REPORT.md) · [EVIDENCE.md](EVIDENCE.md).

## 한계·면책

내부 시나리오 24개 실측이며 실제 카페 사장님 수나 매출 개선 수치가 아니다. 분위기·시간대 분류는 사람이 듣고 판정한 것이 아니라 MusicFast 메타데이터의 키워드 규칙으로 붙인 태그이고, 카탈로그에 ‘연주곡’ 표시가 없어 ‘악기 중심’ 편곡은 장르·설명의 악기 키워드로 고른다. 미리듣기 42초는 외부 공개 버킷을 쓰므로 네트워크가 필요하다. 라이선스 안내는 2026-12-27 v1 요약이고 매장 재생·상업 이용 허락 여부와 계약 조건은 MusicFast 라이선스 원문으로 확인해야 하며, 이 앱은 결제·계약·법률 자문을 대행하지 않는다.

## 경계

- 서버·외부 API·키·유료 크레딧 0. 브라우저에서 결정적으로 실행된다.
- 자동 결제·구독·계약·메시지 발송을 하지 않는다.
- 데이터에 전화번호·이메일·주소 같은 개인정보는 없다.

MIT License · 2026 송창기
