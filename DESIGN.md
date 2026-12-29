# gage-radio — 디자인 규칙 (DESIGN.md)

> 화면의 색 · 글꼴 · 간격 · 컴포넌트를 이 문서의 토큰만으로 정한다. 토큰은 `app/styles.css` 의 `:root` 에 있다.
> 최종 갱신: 2026-12-29

## 색 (Color)

- 따뜻한 종이·나무 팔레트: 바탕 `--bg #f5efe3` · 카드 `--surface #fffdf7` · 보조 바탕 `--surface-2 #f0e7d6`, 글자 `--ink #2a2018`, 보조 글자 `--muted #6a5b4c`, 헤어라인 `--line #e0d3be` · `--line-strong #c9b89e`.
- 강조는 테라코타 하나: `--accent #a33f1c` · 진한 강조 글자 `--accent-ink #8a3315` · 옅은 강조 바탕 `--accent-soft #f7e2d6`.
- 상태색: 통과·적합 `--ok #1f5d45`(`--ok-soft #dff0e6`), 주의(조건을 푼 경우) `--warn #7a4b00`(`--warn-soft #fbeccb`).
- 상단 바·다이얼 카드·플레이어는 짙은 나무 `--header-bg #2a1e15`, 크림 글자 `--header-ink #f7efe2`, 보조 `#cdbfa9`. 그라데이션은 다이얼 띠 한 곳(아침→오후→밤)에만 쓰고, 번지는 그림자·유리 효과는 쓰지 않는다.

## 글꼴 (Font)

- 제목: `--serif` (Nanum Myeongjo → Noto Serif KR → Apple SD Gothic Neo → Georgia). 굵기 700, 자간 −0.01em, `word-break: keep-all`.
- 본문: `--sans` (Apple SD Gothic Neo → Malgun Gothic → Noto Sans KR → system-ui). 16px / 줄 높이 1.65 / 굵기 400. 640px 이하 15.5px.
- 코드·곡 번호·도구 이름: `--mono` (ui-monospace 계열). 12–13px.
- 크기 단계: h1 `clamp(32px, 5vw, 54px)`, 섹션 h2 `clamp(24px, 3.2vw, 34px)`, 결과 제목 26px, 카드 제목 18–19px, 본문 15–17px, 보조 13px, 라벨 12px. 외부 웹폰트를 내려받지 않는다(오프라인에서도 같은 모양).

## 간격 (Spacing)

- 4px 눈금: 4 · 8 · 10 · 12 · 14 · 16 · 18 · 20 · 24 · 28 · 32 · 40 · 48px. 카드 안 여백 12–22px, 카드 사이 12px, 섹션 사이 40px.
- 본문 폭 최대 1180px, 좌우 여백 24px(640px 이하 16px). 960px 이하에서 두 단 → 한 단, 390px 에서 가로 넘침 0(`overflow-x: clip`).
- 모서리: 작은 요소 8px, 카드 10–12px, 패널 14–16px. 알약(999px) 반지름은 쓰지 않는다.

## 컴포넌트 (Component)

- **버튼** `.btn` — 최소 높이 44px, 10px 모서리, 1px 헤어라인. 변형: `primary`(테라코타 — 12곡 뽑기), `ghost`(투명 — 다시 섞기·목록 복사). 호버는 색·테두리만 바뀐다(0.16s).
- **조건 컨트롤** — 시간대 `.seg` 3분할 버튼, 분위기 `.chips` 5개 버튼(선택 시 `aria-checked="true"` + `--accent-soft` 바탕), 보컬·장르·편곡 취향은 네이티브 `<select>`(높이 44px, 너비 100%).
- **곡 카드** `.song` — 56×56 커버(`width`·`height`·`alt` 지정, 로딩 실패 시 숨김) + 번호(모노) + 제목(세리프 19px) + 메타(장르·길이·시리즈) + 태그 칩(시간대·분위기·보컬·전체 감상 무료·악기 편곡) + 추천 이유 + `42초 미리듣기 ▶`·`MusicFast에서 보기 ↗`(둘 다 높이 44px).
- **플레이어** `.player` — 화면 아래 sticky 짙은 나무 띠. `42초 미리듣기` 라벨 · 곡 제목 · `<audio controls preload="none">` · MusicFast 링크. 곡을 누를 때만 소리를 불러온다.
- **다이얼 카드** `.dial-card` — 첫 화면 요약: 오늘의 카탈로그 1,117곡, 아침→오후→밤 띠, 우리 가게 12곡 · 조건 적합률 · 도출 시간 · 시나리오 24/24.
- **전→후 띠** `.strip-grid` — 4셀: 고르는 곡(1,117곡 → 12곡) · 고르는 시간(29.5분 → 0.2ms) · 조건 적합률(7.6% → 100.0%) · 내부 시나리오(24개 · 24/24). 지난 값은 `<s>` 로 긋는다.
- **표** `.bench-table` — 헤어라인만, 가장 좋은 행은 `--ok-soft`. 가장자리에서 `.table-wrap` 이 가로 스크롤.
- **배지** `.badge` — ok / accent / 기본 3종, 8px 모서리, 12px 굵기 700.

## 접근성 (Accessibility)

- 본문 대비 4.5:1 이상(`--ink #2a2018` on `--surface #fffdf7` 약 14:1, `--muted #6a5b4c` on `--surface` 약 6.4:1, `--accent-ink #8a3315` on `--accent-soft #f7e2d6` 약 6:1, `#fff7ec` on `--accent #a33f1c` 약 6:1, `--header-ink` on `--header-bg` 약 15:1).
- 키보드 초점 표시 `:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }`, 본문 건너뛰기 링크, `aria-checked`(시간대·분위기), `aria-live="polite"`(결과), `aria-pressed`(재생 버튼), `role="status"`(불러오기 안내).
- `<h1>` 은 화면에 하나. 모든 입력에 연결된 라벨. 버튼·링크·선택의 터치 높이 44px 이상(`touch-action: manipulation`).
- `prefers-reduced-motion: reduce` 에서 전환·스크롤 애니메이션을 끈다. 이미지(커버)는 `alt`·`width`·`height` 를 갖고 `loading="lazy"`.
- 인쇄(`@media print`)에서는 조작부를 숨기고 12곡 카드만 2열로 남긴다.
