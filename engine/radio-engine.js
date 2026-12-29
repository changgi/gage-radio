// radio-engine.js — 가게 라디오의 곡 분류·조건 필터·12곡 추천 엔진.
// 브라우저(app/app.js)와 Node 벤치마크(scripts/run_engine.mjs)가 같은 파일을 쓴다.
// 외부 호출 없음. 같은 (카탈로그, 조건, seed) 입력이면 항상 같은 12곡이 나온다.

export const TIMES = ["아침", "오후", "밤"];
export const MOODS = ["잔잔", "활기", "따뜻", "집중", "그리움"];
export const VOCALS = ["상관없음", "여성", "남성", "듀엣", "합창·어린이"];
export const ARRANGEMENTS = ["상관없음", "악기 중심"];

export const MOOD_HELP = {
  "잔잔": "피아노·발라드·어쿠스틱처럼 낮게 깔리는 소리",
  "활기": "시티팝·댄스·드라이브처럼 텐션이 있는 소리",
  "따뜻": "어쿠스틱 포크·소울·가스펠처럼 포근한 소리",
  "집중": "재즈·보사노바·로파이처럼 일에 방해되지 않는 소리",
  "그리움": "발라드·OST처럼 생각에 잠기게 하는 소리",
};

export const TIME_HELP = {
  "아침": "문 열기 전~오전, 출근길·청량한 곡",
  "오후": "낮 시간 손님이 오가는 시간",
  "밤": "해 질 무렵~마감, 차분하고 여운 남는 곡",
};

const TIME_CATS = {
  "아침": ["출퇴근길", "청량·설렘", "카페·힐링"],
  "오후": ["카페·힐링", "드라이브", "사랑", "여행", "추억 소환", "로파이", "재즈", "비 오는 날", "출퇴근길", "청량·설렘", "텐션 폭발", "동기부여·운동", "위로·응원", "시티팝"],
  "밤": ["새벽 감성", "밤·새벽", "잠들기 전", "이별·눈물", "이별·그리움", "그리움"],
};
const NIGHT_ONLY = ["새벽 감성", "밤·새벽", "잠들기 전"];
// 제목이 밤·자정을 말하는 곡은 아침 후보에서 뺀다 (예: 「자정의 재즈 클럽」이 아침 1번으로 오지 않게).
const NIGHT_TITLE = /자정|새벽|밤|달빛|별빛|잠들|달이|별이/;
const MORNING_GG = ["시티팝", "어쿠스틱 포크", "보사노바", "보컬 재즈", "인디 팝", "힐링 포크", "어쿠스틱 팝"];
const MORNING_DRIVE_GG = ["시티팝", "어쿠스틱", "인디", "보사노바"];
const AFTERNOON_GG = ["시티팝", "보사노바", "재즈", "로파이", "어쿠스틱", "인디 팝", "팝", "포크", "네오 소울", "R&B"];

const MOOD_CATS = {
  "잔잔": ["카페·힐링", "새벽 감성", "밤·새벽", "잠들기 전", "위로·응원", "비 오는 날", "그리움", "이별·그리움"],
  "활기": ["텐션 폭발", "동기부여·운동", "청량·설렘", "드라이브", "출퇴근길"],
  "따뜻": ["사랑", "위로·응원", "추억 소환", "카페·힐링", "성탄", "찬양", "겨울", "비 오는 날"],
  "집중": ["로파이", "카페·힐링", "재즈", "시티팝", "비 오는 날"],
  "그리움": ["이별·눈물", "이별·그리움", "그리움", "새벽 감성", "밤·새벽", "추억 소환", "사랑"],
};
const MOOD_GG = {
  "잔잔": ["발라드", "피아노", "어쿠스틱", "재즈", "보사노바", "로파이", "포크", "클래식", "오르골", "OST"],
  "활기": ["댄스", "EDM", "하우스", "펑키", "레트로", "일렉트로", "신스팝", "누디스코", "힙합", "퓨처 베이스", "락", "시티팝"],
  "따뜻": ["어쿠스틱 포크", "가스펠", "따뜻한 합창", "힐링 포크", "보컬 재즈", "네오 소울", "포크", "어쿠스틱 팝", "재즈 팝", "어쿠스틱 R&B", "어쿠스틱 소울"],
  "집중": ["로파이", "재즈", "보사노바", "피아노", "어쿠스틱", "클래식", "스윙", "로파이 팝"],
  "그리움": ["발라드", "OST", "서사"],
};

// '악기 중심' — 설명·장르 라벨에 악기 편곡이 드러나는 곡. (카탈로그에 '연주곡' 표시가 없어 이름을 이렇게 붙였다)
const ARRANGE_KEYS = ["피아노", "재즈", "보사노바", "스윙", "어쿠스틱", "클래식", "오르골", "로파이", "현악", "스트링", "기타", "첼로", "바이올린"];

const hasIn = (s, k) => String(s).indexOf(k) !== -1;
const arrHas = (arr, v) => arr.indexOf(v) !== -1;

export function vocalBucket(vocal) {
  const v = String(vocal || "");
  if (hasIn(v, "듀엣")) return "듀엣";
  if (hasIn(v, "합창") || hasIn(v, "어린이")) return "합창·어린이";
  if (hasIn(v, "여성")) return "여성";
  if (hasIn(v, "남성")) return "남성";
  return "기타";
}

function hits(text, keys) {
  let n = 0;
  for (const k of keys) if (hasIn(text, k)) n += 1;
  return n;
}

function unique(arr) {
  return [...new Set(arr)];
}

/** 곡 하나의 시간대·분위기·보컬·악기 편곡 태그를 계산한다. */
export function trackTags(track) {
  const cats = track.categories || [];
  const gg = `${track.genre || ""} ${track.genreLabel || ""}`;
  const desc = track.description || "";
  const has = (c) => arrHas(cats, c);
  const times = [];
  const nightTitle = NIGHT_TITLE.test(track.title || "");
  if (!nightTitle && (has("출퇴근길") || has("청량·설렘") || (has("드라이브") && hits(gg, MORNING_DRIVE_GG) > 0))) times.push("아침");
  if (!nightTitle && !NIGHT_ONLY.some(has) && (has("카페·힐링") || has("출퇴근길") || has("청량·설렘") || hits(gg, MORNING_GG) > 0)) times.push("아침");
  if (TIME_CATS["밤"].some(has)) times.push("밤");
  if (TIME_CATS["오후"].some(has) || hits(gg, AFTERNOON_GG) > 0) times.push("오후");
  if (times.length === 0) times.push("오후");

  const moods = [];
  for (const m of MOODS) {
    const c = MOOD_CATS[m].filter(has).length;
    const g = hits(gg, MOOD_GG[m]);
    if (c > 0 || g > 0) moods.push(m);
  }
  if (moods.length === 0) moods.push("잔잔");

  const arrangeText = `${gg} ${desc} ${(track.hashtags || []).join(" ")}`;
  return {
    times: unique(times),
    moods: unique(moods),
    vocal: vocalBucket(track.vocal),
    instrumental: hits(arrangeText, ARRANGE_KEYS) > 0,
  };
}

/** 카탈로그 전체에 태그를 붙여 새 배열로 돌려준다(원본 변형 없음). */
export function classifyAll(tracks) {
  return tracks.map((t) => ({ ...t, tags: trackTags(t) }));
}

/** 한 곡이 (풀린 조건을 뺀) 요청 조건을 모두 만족하는가. */
export function fits(track, prefs, ignore = []) {
  const tag = track.tags || trackTags(track);
  const skip = new Set(ignore);
  if (!skip.has("time") && !arrHas(tag.times, prefs.time)) return false;
  if (!skip.has("mood") && !arrHas(tag.moods, prefs.mood)) return false;
  if (!skip.has("vocal") && prefs.vocal && prefs.vocal !== "상관없음" && tag.vocal !== prefs.vocal) return false;
  if (!skip.has("genre") && prefs.genre && prefs.genre !== "상관없음" && track.genre !== prefs.genre) return false;
  if (!skip.has("arrangement") && prefs.arrangement === "악기 중심" && !tag.instrumental) return false;
  return true;
}

function poolFor(classified, prefs, ignore) {
  return classified.filter((t) => fits(t, prefs, ignore));
}

const RELAX_ORDER = ["arrangement", "vocal", "genre", "mood", "time"];
const RELAX_LABEL = { arrangement: "악기 편곡", vocal: "보컬", genre: "장르", mood: "분위기", time: "시간대" };

function mulberry32(seed) {
  let a = (seed >>> 0) || 1;
  return function () {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / (2 ** 32);
  };
}

function baseScore(track, prefs, rng) {
  const tag = track.tags;
  let score = 0;
  const cats = track.categories || [];
  score += 3 * MOOD_CATS[prefs.mood].filter((c) => arrHas(cats, c)).length;
  score += 2 * MOOD_GG[prefs.mood].filter((k) => hasIn(`${track.genre} ${track.genreLabel}`, k)).length;
  if (track.free) score += 4;
  if (track.rank) score += Math.max(0, 26 - track.rank);
  if (prefs.arrangement === "악기 중심" && tag.instrumental) score += 6;
  if (prefs.genre && prefs.genre !== "상관없음" && track.genre === prefs.genre) score += 8;
  if (prefs.vocal && prefs.vocal !== "상관없음" && tag.vocal === prefs.vocal) score += 4;
  if (track.durationSec >= 150 && track.durationSec <= 240) score += 2;
  score += rng() * 3;
  return score;
}

function reasonFor(track, prefs) {
  const t = track.tags;
  const parts = [`${prefs.time} · ${prefs.mood}`, `${t.vocal} 보컬`, track.genre];
  if (prefs.arrangement === "악기 중심" && t.instrumental) parts.push("악기 편곡");
  return parts.join(" · ");
}

/**
 * 조건에 맞는 12곡을 고른다.
 * 풀이 12곡보다 작으면 arrangement → vocal → genre → mood → time 순서로 조건을 풀고 relaxed 에 남긴다.
 */
export function recommend(classified, prefsIn, opts = {}) {
  const count = opts.count || 12;
  const seed = opts.seed == null ? 1 : opts.seed;
  const prefs = {
    time: prefsIn.time || "오후",
    mood: prefsIn.mood || "잔잔",
    vocal: prefsIn.vocal || "상관없음",
    genre: prefsIn.genre || "상관없음",
    arrangement: prefsIn.arrangement || "상관없음",
  };
  const ignore = [];
  let pool = poolFor(classified, prefs, ignore);
  const relaxed = [];
  for (const dim of RELAX_ORDER) {
    if (pool.length >= count) break;
    if (dim === "arrangement" && prefs.arrangement === "상관없음") continue;
    if (dim === "vocal" && prefs.vocal === "상관없음") continue;
    if (dim === "genre" && prefs.genre === "상관없음") continue;
    ignore.push(dim);
    relaxed.push(RELAX_LABEL[dim]);
    pool = poolFor(classified, prefs, ignore);
  }

  const rng = mulberry32(seed * 0x9e3779b1 + 12345);
  const scored = pool.map((t) => ({ t, score: baseScore(t, prefs, rng) }));
  const seriesUsed = new Map();
  const genreUsed = new Map();
  const picked = [];
  while (picked.length < count && scored.length > 0) {
    let best = -1;
    let bestVal = -Infinity;
    for (let i = 0; i < scored.length; i += 1) {
      const s = scored[i];
      if (s.used) continue;
      const pen = 10 * (seriesUsed.get(s.t.series) || 0) + 5 * (genreUsed.get(s.t.genre) || 0);
      const val = s.score - pen;
      if (val > bestVal) { bestVal = val; best = i; }
    }
    if (best < 0) break;
    const s = scored[best];
    s.used = true;
    seriesUsed.set(s.t.series, (seriesUsed.get(s.t.series) || 0) + 1);
    genreUsed.set(s.t.genre, (genreUsed.get(s.t.genre) || 0) + 1);
    picked.push({
      ...s.t,
      score: Math.round(s.score * 10) / 10,
      reason: reasonFor(s.t, prefs),
      applied: { ...prefs, ignore: [...ignore] },
    });
  }

  return {
    requested: prefs,
    applied: prefs,
    ignored: ignore,
    relaxed,
    poolSize: pool.length,
    songs: picked,
  };
}

/** 12곡 중 (풀리지 않은) 요청 조건을 모두 만족하는 곡의 비율. */
export function fitRate(songs, prefs, ignore = []) {
  if (!songs.length) return 0;
  const ok = songs.filter((s) => fits(s, prefs, ignore)).length;
  return ok / songs.length;
}

/** 12곡을 복사·인쇄용 글 한 장으로. */
export function playlistText(songs, prefs) {
  const head = `가게 라디오 — ${prefs.time} · ${prefs.mood}${prefs.vocal !== "상관없음" ? ` · ${prefs.vocal} 보컬` : ""}${prefs.genre !== "상관없음" ? ` · ${prefs.genre}` : ""}`;
  const lines = songs.map((s, i) => `${String(i + 1).padStart(2, "0")}. ${s.title} — ${s.genre} · ${s.tags.vocal} 보컬 (${Math.floor(s.durationSec / 60)}:${String(s.durationSec % 60).padStart(2, "0")})`);
  return [head, ...lines, `미리듣기·라이선스: https://musicfast.archives.ai.kr/license`].join("\n");
}

/** 화면·시험용 요약: 시간대별·분위기별 곡 수. */
export function catalogSummary(classified) {
  const byTime = {};
  const byMood = {};
  for (const tm of TIMES) byTime[tm] = 0;
  for (const md of MOODS) byMood[md] = 0;
  const byVocal = {};
  for (const t of classified) {
    for (const k of t.tags.times) byTime[k] += 1;
    for (const k of t.tags.moods) byMood[k] += 1;
    byVocal[t.tags.vocal] = (byVocal[t.tags.vocal] || 0) + 1;
  }
  return { total: classified.length, byTime, byMood, byVocal };
}
