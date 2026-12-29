// run_engine.mjs — 브라우저와 같은 engine/radio-engine.js 를 Node 로 돌려 시나리오별 12곡과 시간을 잰다.
// stdin: { tracks, scenarios, repeats, seed }
// stdout: { classifyMs, tagIndex, scenarios:[...], totalMs }
import fs from "node:fs";
import { classifyAll, recommend, fitRate } from "../engine/radio-engine.js";

const input = JSON.parse(fs.readFileSync(0, "utf8"));
const tracks = input.tracks;
const scenarios = input.scenarios;
const repeats = input.repeats || 7;
const seed = input.seed || 1;

const c0 = performance.now();
const classified = classifyAll(tracks);
const classifyMs = performance.now() - c0;

// Python 벤치마크가 같은 기준으로 Baseline 을 재도록 태그 요약을 함께 내보낸다.
const tagIndex = {};
for (const t of classified) {
  tagIndex[t.id] = [t.tags.times.join("|"), t.tags.moods.join("|"), t.tags.vocal, t.tags.instrumental ? "1" : "0"];
}

const t0 = performance.now();
const out = [];
for (const sc of scenarios) {
  const prefs = { time: sc.time, mood: sc.mood, vocal: sc.vocal || "상관없음", genre: sc.genre || "상관없음", arrangement: sc.arrangement || "상관없음" };
  const times = [];
  let res = null;
  for (let r = 0; r < repeats; r += 1) {
    const s = performance.now();
    res = recommend(classified, prefs, { seed, count: 12 });
    times.push(performance.now() - s);
  }
  out.push({
    id: sc.id,
    poolSize: res.poolSize,
    relaxed: res.relaxed,
    ignored: res.ignored,
    songs: res.songs.map((x) => x.id),
    titles: res.songs.map((x) => x.title),
    fitStrict: fitRate(res.songs, prefs, []),
    fitApplied: fitRate(res.songs, prefs, res.ignored),
    elapsedMs: times,
  });
}
const totalMs = performance.now() - t0;
process.stdout.write(JSON.stringify({ classifyMs, tagIndex, scenarios: out, totalMs }));
