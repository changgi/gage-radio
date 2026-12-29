// tests/engine.test.mjs — 가게 라디오 엔진 단위 시험(node:test). 외부 의존성 0.
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import {
  TIMES, MOODS, VOCALS, classifyAll, trackTags, vocalBucket, fits, recommend, fitRate,
  playlistText, catalogSummary,
} from "../engine/radio-engine.js";

const has = (arr, v) => arr.indexOf(v) !== -1;
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const TRACKS = JSON.parse(fs.readFileSync(path.join(ROOT, "data/tracks.json"), "utf8"));
const SCENARIOS = JSON.parse(fs.readFileSync(path.join(ROOT, "data/scenarios.json"), "utf8"));
const CLASSIFIED = classifyAll(TRACKS);
const byId = Object.fromEntries(CLASSIFIED.map((t) => [t.id, t]));

test("카탈로그는 MusicFast 실제 1,117곡이고 가사·LRC 를 넣지 않았다", () => {
  assert.equal(TRACKS.length, 1117);
  assert.equal(new Set(TRACKS.map((t) => t.id)).size, 1117);
  assert.equal("lyrics" in TRACKS[0], false);
  assert.equal("lrc" in TRACKS[0], false);
  assert.ok(TRACKS.every((t) => t.title && t.genre && t.vocal && Array.isArray(t.categories)));
  const previewHost = "https://oxmahiukcsptjjrufuaz.supabase.co/storage/v1/object/public/musicfast-previews/";
  const coverHost = "https://oxmahiukcsptjjrufuaz.supabase.co/storage/v1/object/public/musicfast-covers/";
  assert.ok(TRACKS.every((t) => t.preview.startsWith(previewHost) && t.cover.startsWith(coverHost)));
});

test("상수 목록 — 시간대 3 · 분위기 5 · 보컬 5", () => {
  assert.deepEqual(TIMES, ["아침", "오후", "밤"]);
  assert.deepEqual(MOODS, ["잔잔", "활기", "따뜻", "집중", "그리움"]);
  assert.equal(VOCALS.length, 5);
});

test("vocalBucket — 보컬 유형을 4갈래로 묶는다", () => {
  assert.equal(vocalBucket("여성 솔로"), "여성");
  assert.equal(vocalBucket("남성 래퍼"), "남성");
  assert.equal(vocalBucket("듀엣(남녀)"), "듀엣");
  assert.equal(vocalBucket("듀엣(남녀 래퍼)"), "듀엣");
  assert.equal(vocalBucket("솔로 · 합창"), "합창·어린이");
  assert.equal(vocalBucket("어린이"), "합창·어린이");
});

test("trackTags — 모든 곡에 시간대·분위기·보컬·악기 편곡 태그가 붙는다", () => {
  for (const t of CLASSIFIED) {
    assert.ok(t.tags.times.length >= 1, t.id);
    assert.ok(t.tags.moods.length >= 1, t.id);
    assert.ok(has(["여성", "남성", "듀엣", "합창·어린이", "기타"], t.tags.vocal), t.id);
    assert.equal(typeof t.tags.instrumental, "boolean");
  }
  const sum = catalogSummary(CLASSIFIED);
  assert.equal(sum.total, 1117);
  assert.equal(Object.values(sum.byVocal).reduce((a, b) => a + b, 0), 1117);
  assert.ok(sum.byTime["아침"] > 0 && sum.byTime["오후"] > 0 && sum.byTime["밤"] > 0);
});

test("제목이 밤을 말하는 곡은 아침 태그를 받지 않는다 — 「자정의 재즈 클럽」", () => {
  const t = CLASSIFIED.find((x) => x.title === "자정의 재즈 클럽");
  assert.ok(t);
  assert.equal(has(t.tags.times, "아침"), false);
  assert.equal(has(t.tags.times, "오후"), true);
});

test("trackTags — 새벽 카테고리 곡은 밤, 출퇴근길 곡은 아침", () => {
  const dawn = CLASSIFIED.find((t) => has(t.categories, "새벽 감성"));
  assert.ok(has(dawn.tags.times, "밤"));
  const commute = CLASSIFIED.find((t) => has(t.categories, "출퇴근길") && !/자정|새벽|밤|달빛|별빛|잠들|달이|별이/.test(t.title));
  assert.ok(has(commute.tags.times, "아침"));
});

test("fits — 조건을 정확히 본다", () => {
  const t = CLASSIFIED.find((x) => has(x.tags.times, "아침") && has(x.tags.moods, "잔잔") && x.tags.vocal === "여성" && x.genre === "발라드");
  assert.ok(t, "시험용 곡이 카탈로그에 있어야 한다");
  assert.equal(fits(t, { time: "아침", mood: "잔잔", vocal: "여성", genre: "발라드", arrangement: "상관없음" }), true);
  assert.equal(fits(t, { time: "밤", mood: "잔잔", vocal: "여성", genre: "발라드", arrangement: "상관없음" }), false);
  assert.equal(fits(t, { time: "아침", mood: "잔잔", vocal: "남성", genre: "발라드", arrangement: "상관없음" }), false);
  assert.equal(fits(t, { time: "아침", mood: "잔잔", vocal: "여성", genre: "시티팝", arrangement: "상관없음" }), false);
});

test("시나리오 24개 — 전부 12곡, 12곡 모두 조건 충족, 조건을 풀지 않는다", () => {
  for (const sc of SCENARIOS) {
    const prefs = { time: sc.time, mood: sc.mood, vocal: sc.vocal, genre: sc.genre, arrangement: sc.arrangement || "상관없음" };
    const r = recommend(CLASSIFIED, prefs, { seed: 1, count: 12 });
    assert.equal(r.songs.length, 12, sc.id);
    assert.equal(new Set(r.songs.map((s) => s.id)).size, 12, sc.id);
    assert.deepEqual(r.relaxed, [], sc.id);
    assert.equal(fitRate(r.songs, prefs, r.ignored), 1, sc.id);
    assert.equal(r.songs.every((s) => fits(s, prefs)), true, sc.id);
  }
});

test("같은 조건·같은 seed 는 같은 12곡, seed 가 다르면 목록이 달라진다", () => {
  const prefs = { time: "아침", mood: "잔잔", vocal: "여성", genre: "상관없음", arrangement: "상관없음" };
  const a = recommend(CLASSIFIED, prefs, { seed: 1 });
  const b = recommend(CLASSIFIED, prefs, { seed: 1 });
  const c = recommend(CLASSIFIED, prefs, { seed: 2 });
  assert.deepEqual(a.songs.map((s) => s.id), b.songs.map((s) => s.id));
  assert.notDeepEqual(a.songs.map((s) => s.id), c.songs.map((s) => s.id));
});

test("후보가 12곡보다 적으면 편곡→보컬→장르 순서로 풀고 무엇을 풀었는지 남긴다", () => {
  const r = recommend(CLASSIFIED, { time: "밤", mood: "활기", vocal: "듀엣", genre: "정통 트로트", arrangement: "악기 중심" }, { seed: 1 });
  assert.equal(r.songs.length, 12);
  assert.deepEqual(r.relaxed, ["악기 편곡", "보컬", "장르"]);
  assert.equal(fitRate(r.songs, r.applied, r.ignored), 1);
  assert.equal(r.songs.every((s) => fits(s, r.applied, r.ignored)), true);
});

test("합창·어린이처럼 드문 보컬은 보컬 조건만 풀고 12곡을 채운다", () => {
  const r = recommend(CLASSIFIED, { time: "밤", mood: "그리움", vocal: "합창·어린이", genre: "상관없음" }, { seed: 1 });
  assert.equal(r.songs.length, 12);
  assert.deepEqual(r.relaxed, ["보컬"]);
});

test("추천 12곡에는 시리즈가 한쪽으로 쏠리지 않는다(같은 시리즈 최대 4곡)", () => {
  const r = recommend(CLASSIFIED, { time: "오후", mood: "잔잔", vocal: "상관없음", genre: "상관없음" }, { seed: 1 });
  const cnt = {};
  for (const s of r.songs) cnt[s.series] = (cnt[s.series] || 0) + 1;
  assert.ok(Math.max(...Object.values(cnt)) <= 4, JSON.stringify(cnt));
});

test("playlistText — 12곡 제목과 라이선스 주소가 한 글에 담긴다", () => {
  const r = recommend(CLASSIFIED, { time: "아침", mood: "잔잔", vocal: "여성", genre: "상관없음" }, { seed: 1 });
  const text = playlistText(r.songs, r.applied);
  const lines = text.split("\n");
  assert.equal(lines.length, 14);
  assert.ok(lines[0].indexOf("아침 · 잔잔") !== -1);
  for (const s of r.songs) assert.ok(text.indexOf(s.title) !== -1);
  assert.ok(text.indexOf("musicfast.archives.ai.kr/license") !== -1);
});

test("recommend 는 원본 카탈로그를 바꾸지 않는다", () => {
  const before = JSON.stringify(CLASSIFIED[0]);
  recommend(CLASSIFIED, { time: "아침", mood: "잔잔", vocal: "여성" }, { seed: 1 });
  assert.equal(JSON.stringify(CLASSIFIED[0]), before);
  assert.equal(trackTags(TRACKS[0]).vocal, vocalBucket(TRACKS[0].vocal));
});
