// app.js — 가게 라디오 화면. engine/radio-engine.js(화면·벤치마크 공용)만 부른다.
// 외부 API·키 없음. 데이터는 같은 저장소의 data/*.json, reports/benchmark.json.
import {
  TIMES, MOODS, VOCALS, ARRANGEMENTS, MOOD_HELP, TIME_HELP,
  classifyAll, recommend, playlistText, catalogSummary, fits,
} from "../engine/radio-engine.js";

const MUSICFAST_TRACK = (id) => `https://musicfast.archives.ai.kr/tracks/${id}`;
const state = {
  tracks: null, classified: null, meta: null, scenarios: [], bench: null,
  prefs: { time: "아침", mood: "잔잔", vocal: "여성", genre: "상관없음", arrangement: "상관없음" },
  seed: 1, last: null, playingId: null,
};

function h(tag, props = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (k === "class") e.className = v;
    else if (k === "text") e.textContent = v;
    else if (k.startsWith("on") && typeof v === "function") e.addEventListener(k.slice(2), v);
    else if (v === true) e.setAttribute(k, "");
    else if (v !== false && v != null) e.setAttribute(k, v);
  }
  for (const kid of kids.flat()) {
    if (kid == null || kid === false) continue;
    e.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  }
  return e;
}

const $ = (id) => document.getElementById(id);
const fmtDur = (sec) => `${Math.floor(sec / 60)}:${String(sec % 60).padStart(2, "0")}`;
const pct = (x) => `${(x * 100).toFixed(1)}%`;

function buildControls() {
  const seg = $("seg-time");
  seg.textContent = "";
  for (const t of TIMES) {
    seg.append(h("button", {
      type: "button", role: "radio", "aria-checked": String(state.prefs.time === t), "data-time": t,
      title: TIME_HELP[t], onclick: () => { state.prefs.time = t; state.seed = 1; syncControls(); run(); },
    }, t));
  }
  const chips = $("chips-mood");
  chips.textContent = "";
  for (const m of MOODS) {
    chips.append(h("button", {
      type: "button", role: "radio", "aria-checked": String(state.prefs.mood === m), "data-mood": m,
      title: MOOD_HELP[m], onclick: () => { state.prefs.mood = m; state.seed = 1; syncControls(); run(); },
    }, m));
  }
  const vocal = $("sel-vocal");
  vocal.textContent = "";
  for (const v of VOCALS) vocal.append(h("option", { value: v, selected: state.prefs.vocal === v }, v));
  vocal.addEventListener("change", () => { state.prefs.vocal = vocal.value; state.seed = 1; run(); });

  const genre = $("sel-genre");
  genre.textContent = "";
  genre.append(h("option", { value: "상관없음" }, "상관없음"));
  for (const g of state.meta.genres) genre.append(h("option", { value: g }, g));
  genre.value = state.prefs.genre;
  genre.addEventListener("change", () => { state.prefs.genre = genre.value; state.seed = 1; run(); });

  const arrange = $("sel-arrangement");
  arrange.textContent = "";
  for (const a of ARRANGEMENTS) arrange.append(h("option", { value: a }, a === "악기 중심" ? "악기 중심 (피아노·재즈·어쿠스틱)" : a));
  arrange.value = state.prefs.arrangement;
  arrange.addEventListener("change", () => { state.prefs.arrangement = arrange.value; state.seed = 1; run(); });

  const sc = $("sel-scenario");
  sc.textContent = "";
  sc.append(h("option", { value: "" }, "직접 고르기"));
  for (const s of state.scenarios) sc.append(h("option", { value: s.id }, `${s.id} · ${s.name}`));
  sc.addEventListener("change", () => {
    if (!sc.value) return;
    const s = state.scenarios.find((x) => x.id === sc.value);
    if (!s) return;
    state.prefs = { time: s.time, mood: s.mood, vocal: s.vocal || "상관없음", genre: s.genre || "상관없음", arrangement: s.arrangement || "상관없음" };
    state.seed = 1;
    syncControls();
    run();
  });
  syncControls();
}

function syncControls() {
  for (const b of $("seg-time").querySelectorAll("button")) b.setAttribute("aria-checked", String(b.dataset.time === state.prefs.time));
  for (const b of $("chips-mood").querySelectorAll("button")) b.setAttribute("aria-checked", String(b.dataset.mood === state.prefs.mood));
  $("sel-vocal").value = state.prefs.vocal;
  $("sel-genre").value = state.prefs.genre;
  $("sel-arrangement").value = state.prefs.arrangement;
  $("mood-help").textContent = `${state.prefs.mood}: ${MOOD_HELP[state.prefs.mood]}`;
}

function run() {
  if (!state.classified) return;
  const t0 = performance.now();
  const res = recommend(state.classified, state.prefs, { seed: state.seed, count: 12 });
  const ms = performance.now() - t0;
  state.last = { res, ms };
  renderResult(res, ms);
}

function renderResult(res, ms) {
  const prefs = res.applied;
  const fit = res.songs.filter((s) => fits(s, prefs, res.ignored)).length;
  $("result-title").textContent = `우리 가게 12곡 — ${prefs.time} · ${prefs.mood}`;
  $("result-sub").textContent = `MusicFast ${state.tracks.length.toLocaleString("en-US")}곡 중 조건에 맞는 ${res.songs.length}곡 · 후보 ${res.poolSize.toLocaleString("en-US")}곡 · 도출 ${ms.toFixed(2)}ms · ${state.seed}번째 섞기`;

  const badges = $("result-badges");
  badges.textContent = "";
  badges.append(h("span", { class: "badge ok" }, `조건 적합 ${fit}/${res.songs.length}`));
  badges.append(h("span", { class: "badge accent" }, `${prefs.time} · ${prefs.mood}`));
  if (prefs.vocal !== "상관없음") badges.append(h("span", { class: "badge" }, `${prefs.vocal} 보컬`));
  if (prefs.genre !== "상관없음") badges.append(h("span", { class: "badge" }, prefs.genre));
  if (prefs.arrangement !== "상관없음") badges.append(h("span", { class: "badge" }, prefs.arrangement));

  const note = $("relax-note");
  if (res.relaxed.length) {
    note.hidden = false;
    note.textContent = `후보가 12곡보다 적어 '${res.relaxed.join("·")}' 조건을 풀었습니다. 조건을 줄이면 12곡 모두에 딱 맞출 수 있어요.`;
  } else {
    note.hidden = true;
    note.textContent = "";
  }

  const wrap = $("songs");
  wrap.textContent = "";
  res.songs.forEach((s, i) => {
    const cover = h("img", {
      class: "song-cover", src: s.cover, width: "56", height: "56", loading: "lazy", decoding: "async",
      alt: `${s.title} 앨범 커버`,
    });
    cover.addEventListener("error", () => { cover.style.visibility = "hidden"; });
    const tags = h("div", { class: "song-tags" },
      h("span", { class: "tag time" }, prefs.time),
      h("span", { class: "tag" }, prefs.mood),
      h("span", { class: "tag" }, `${s.tags.vocal} 보컬`),
      s.free ? h("span", { class: "tag free" }, "전체 감상 무료") : null,
      s.tags.instrumental ? h("span", { class: "tag" }, "악기 편곡") : null,
    );
    const playBtn = h("button", {
      type: "button", "data-play": s.id, "aria-pressed": String(state.playingId === s.id),
      onclick: () => playTrack(s, playBtn),
    }, state.playingId === s.id ? "재생 중" : "42초 미리듣기 ▶");
    wrap.append(h("article", { class: "song", "data-song": s.id },
      cover,
      h("div", { class: "song-body" },
        h("div", { class: "song-top" },
          h("span", { class: "song-no" }, String(i + 1).padStart(2, "0")),
          h("h3", { class: "song-title" }, s.title),
        ),
        h("p", { class: "song-meta" }, `${s.genre} · ${fmtDur(s.durationSec)} · ${s.seriesLabel}`),
        tags,
        h("p", { class: "hint" }, s.reason),
        h("div", { class: "song-actions" },
          playBtn,
          h("a", { href: MUSICFAST_TRACK(s.id), target: "_blank", rel: "noopener" }, "MusicFast에서 보기 ↗"),
        ),
      ),
    ));
  });
}

const audio = $("preview-audio");
function playTrack(s, btn) {
  const player = $("player");
  player.hidden = false;
  $("player-title").textContent = s.title;
  $("player-link").href = MUSICFAST_TRACK(s.id);
  if (state.playingId === s.id && !audio.paused) {
    audio.pause();
    return;
  }
  state.playingId = s.id;
  for (const b of document.querySelectorAll("[data-play]")) b.setAttribute("aria-pressed", String(b.dataset.play === s.id));
  if (btn) btn.textContent = "재생 중";
  audio.src = s.preview;
  audio.play().catch(() => {
    $("player-title").textContent = `${s.title} — 미리듣기를 재생할 수 없어요. MusicFast에서 들어 보세요.`;
  });
}
audio.addEventListener("pause", () => {
  for (const b of document.querySelectorAll("[data-play]")) {
    if (b.dataset.play === state.playingId) { b.setAttribute("aria-pressed", "false"); b.textContent = "42초 미리듣기 ▶"; }
  }
});
audio.addEventListener("error", () => {
  if (state.playingId) $("player-title").textContent = "미리듣기를 불러오지 못했어요. MusicFast에서 들어 보세요.";
});

function renderBench() {
  const b = state.bench;
  if (!b) return;
  $("stat-total").textContent = b.corpus.tracks.toLocaleString("en-US");
  $("stat-pick").textContent = "12곡";
  $("stat-fit").textContent = `${Math.round(b.after.fitRate * 100)}%`;
  $("stat-ms").textContent = `${b.timing.medianMs.toFixed(1)}ms`;
  $("stat-sc").textContent = `${b.after.completeScenarios}/${b.after.scenarios}`;

  const body = $("bench-body");
  body.textContent = "";
  const rows = [
    ["단순 Baseline ① 차트 상위 12곡", pct(b.before.chartTop12FitRate), "0 / " + b.after.scenarios, "인기순 그대로", false],
    ["단순 Baseline ② 장르 하나만 보고 앞 12곡", pct(b.before.genreFilterFitRate), "—", "시간·분위기·보컬 무시", false],
    ["가게 라디오 (engine/radio-engine.js)", pct(b.after.fitRate), `${b.after.completeScenarios} / ${b.after.scenarios}`, `12곡 도출 중앙 ${b.timing.medianMs}ms`, true],
  ];
  for (const [name, fitRate, comp, note, best] of rows) {
    body.append(h("tr", { class: best ? "best" : "" }, h("td", {}, name), h("td", {}, fitRate), h("td", {}, comp), h("td", {}, note)));
  }
  $("b-median").textContent = `${b.timing.medianMs} ms`;
  $("b-p95").textContent = `${b.timing.p95Ms} ms`;
  $("b-scan").textContent = `평균 ${b.before.scanAvgExamined}곡`;
  $("b-diversity").textContent = `${b.after.distinctSeries}개 시리즈`;
  document.querySelector("#bench-cards .bench-card:nth-child(1) small").textContent = `30초 예산의 ${b.timing.budgetUsedPct}%`;
  document.querySelector("#bench-cards .bench-card:nth-child(2) small").textContent = `${b.timing.runs}회 실행`;
  document.querySelector("#bench-cards .bench-card:nth-child(3) small").textContent = `최대 ${b.before.scanMaxExamined.toLocaleString("en-US")}곡 · 5초 가정 시 ${b.before.scanAvgMinutesAt5s}분`;
  document.querySelector("#bench-cards .bench-card:nth-child(4) small").textContent = `서로 다른 시리즈 · 장르 ${b.after.distinctGenres}개`;

  const scBody = $("sc-body");
  scBody.textContent = "";
  for (const r of b.rows) {
    const cond = [r.time, r.mood, r.vocal !== "상관없음" ? r.vocal : null, r.genre !== "상관없음" ? r.genre : null].filter(Boolean).join(" · ");
    scBody.append(h("tr", {},
      h("td", {}, r.id),
      h("td", {}, `${r.name} — ${cond}`),
      h("td", {}, String(r.poolSize)),
      h("td", {}, pct(r.chartFit)),
      h("td", {}, pct(r.genreFilterFit)),
      h("td", {}, pct(r.afterFit)),
    ));
  }

  // 전→후 띠도 실측값으로 채운다.
  const cells = document.querySelectorAll(".strip-cell .strip-v");
  if (cells.length === 4) {
    cells[0].textContent = "1,117곡 → 12곡";
    cells[1].textContent = `${b.before.scanAvgMinutesAt5s}분 → ${b.timing.medianMs < 1 ? b.timing.medianMs.toFixed(1) + "ms" : b.timing.medianMs + "ms"}`;
    cells[2].textContent = `${pct(b.before.chartTop12FitRate)} → ${pct(b.after.fitRate)}`;
    cells[3].textContent = `${b.after.scenarios}개 · ${b.after.completeScenarios}/${b.after.scenarios}`;
    const cellsBlk = document.querySelectorAll(".strip-cell");
    cellsBlk.forEach((c, i) => {
      const v = cells[i];
      const plain = v.textContent;
      const parts = plain.split(" → ");
      v.textContent = "";
      if (parts.length === 2) {
        v.append(h("s", {}, parts[0]), document.createTextNode(" → " + parts[1]));
      } else v.textContent = plain;
    });
  }
}

function renderLeadMagnet() {
  const list = $("lead-magnet-list");
  list.textContent = "";
  for (const t of state.meta.licence.leadMagnet) {
    list.append(h("li", {}, h("a", { href: MUSICFAST_TRACK(t.id), target: "_blank", rel: "noopener" }, t.title), ` — ${t.role}`));
  }
}

async function loadJson(path) {
  const r = await fetch(path, { cache: "no-cache" });
  if (!r.ok) throw new Error(`${path} ${r.status}`);
  return r.json();
}

async function init() {
  try {
    const [tracks, meta, scenarios, bench] = await Promise.all([
      loadJson("./data/tracks.json"), loadJson("./data/meta.json"), loadJson("./data/scenarios.json"), loadJson("./reports/benchmark.json"),
    ]);
    state.tracks = tracks;
    state.meta = meta;
    state.scenarios = scenarios;
    state.bench = bench;
    state.classified = classifyAll(tracks);
    const sum = catalogSummary(state.classified);
    buildControls();
    renderBench();
    renderLeadMagnet();
    $("load-note").textContent = `MusicFast ${sum.total.toLocaleString("en-US")}곡을 불러왔어요 — 아침 ${sum.byTime["아침"]} · 오후 ${sum.byTime["오후"]} · 밤 ${sum.byTime["밤"]}곡. 조건을 고르면 바로 12곡을 뽑습니다.`;
    $("btn-run").disabled = false;
    run();
  } catch (err) {
    $("load-note").textContent = `데이터를 불러오지 못했어요: ${err.message}`;
  }
}

$("controls").addEventListener("submit", (e) => { e.preventDefault(); state.seed = 1; run(); });
$("btn-shuffle").addEventListener("click", () => { state.seed += 1; run(); });
$("btn-copy").addEventListener("click", async () => {
  if (!state.last) return;
  const text = playlistText(state.last.res.songs, state.last.res.applied);
  try {
    await navigator.clipboard.writeText(text);
    $("load-note").textContent = "12곡 목록을 복사했어요. 메모장·문자에 붙여 넣어 보세요.";
  } catch {
    $("load-note").textContent = "클립보드에 접근할 수 없어요. 곡 카드의 제목을 직접 복사해 주세요.";
  }
});
$("btn-run").disabled = true;

init();
