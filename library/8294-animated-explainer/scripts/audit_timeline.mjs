#!/usr/bin/env node
import { readFileSync } from "node:fs";
import path from "node:path";

const args = process.argv.slice(2);
const strict = args.includes("--strict");
const files = args.filter((a) => !a.startsWith("--"));

if (files.length < 2) {
  console.error("usage: node audit_timeline.mjs <film.config.json> <shotplan.json> [timings.json] [--strict]");
  process.exit(2);
}

const read = (p) => JSON.parse(readFileSync(path.resolve(p), "utf8"));
const config = read(files[0]);
const planRaw = read(files[1]);
const timings = files[2] ? read(files[2]) : null;
const partial = planRaw.partial === true;
const scenes = (Array.isArray(planRaw) ? planRaw : planRaw.scenes ?? []).slice().sort((a, b) => a.start - b.start);

const errors = [];
const warnings = [];
const required = ["scene", "start", "end", "narration", "visual", "dominant_color", "camera", "transition_in", "transition_out", "sfx"];
const duration = Number(config.duration_s);
const fps = Number(config.fps ?? 60);
const maxDead = Number(config.retention?.max_dead_zone_s ?? 4);
const tol = 0.02;

if (!scenes.length) errors.push("shot plan contains no scenes");

for (const [i, s] of scenes.entries()) {
  for (const key of required) {
    if (s[key] === undefined || s[key] === null || s[key] === "") {
      errors.push(`scene ${s.scene ?? i + 1}: missing ${key}`);
    }
  }
  if (!(s.end > s.start)) errors.push(`scene ${s.scene ?? i + 1}: end <= start`);
  if (s.end - s.start < 0.6) warnings.push(`scene ${s.scene ?? i + 1}: shorter than 0.6 s`);
  if (i === 0 && Math.abs(s.start) > tol) errors.push(`first scene starts at ${s.start}, expected 0`);
  if (i > 0 && Math.abs(s.start - scenes[i - 1].end) > tol) {
    errors.push(`gap or overlap between scene ${scenes[i - 1].scene} end ${scenes[i - 1].end} and scene ${s.scene} start ${s.start}`);
  }
  if (!Array.isArray(s.sfx)) errors.push(`scene ${s.scene ?? i + 1}: sfx must be an array`);

  const late = s.start + (s.end - s.start) * 0.6;
  const sync = Array.isArray(s.sync_words) ? s.sync_words : [];
  const hasLate = sync.some((w) => Number(w.at) >= late);
  if (!sync.length) {
    warnings.push(`scene ${s.scene ?? i + 1}: no sync_words, so VO-sync and dead-zone checks are weak`);
  } else if (!hasLate && !s.beat_after_60) {
    warnings.push(`scene ${s.scene ?? i + 1}: no sync word after 60% (${late.toFixed(2)} s)`);
  }
  for (const w of sync) {
    if (w.at < s.start - tol || w.at > s.end + tol) {
      errors.push(`scene ${s.scene ?? i + 1}: sync word "${w.word ?? w.w}" at ${w.at} is outside the scene`);
    }
  }
}

const last = scenes[scenes.length - 1];
if (!partial && last && Math.abs(last.end - duration) > tol) {
  errors.push(`last scene ends at ${last.end}, expected ${duration}`);
}
if (partial) warnings.push("partial plan: duration tiling and word budget checks are skipped");

const words = scenes.reduce((n, s) => n + String(s.narration ?? "").trim().split(/\s+/).filter(Boolean).length, 0);
const wps = Number(config.voice?.wpm ?? 150) / 60;
const minWords = Math.round(duration * Math.min(wps, 2.0));
const maxWords = Math.round(duration * Math.max(wps, 3.0));
if (!partial) {
  if (words < minWords) warnings.push(`${words} words is light for ${duration} s (target ${minWords}–${maxWords})`);
  if (words > maxWords) errors.push(`${words} words exceeds the ${maxWords}-word budget for ${duration} s at this pace`);
}

const beats = [];
for (const s of scenes) {
  beats.push({ t: s.start, id: `scene ${s.scene}` });
  for (const w of s.sync_words ?? []) beats.push({ t: Number(w.at), id: `word "${w.word ?? w.w}"` });
}
beats.sort((a, b) => a.t - b.t);
if (beats.length > 1) {
  for (let i = 1; i < beats.length; i++) {
    const gap = beats[i].t - beats[i - 1].t;
    if (gap > maxDead) {
      warnings.push(`dead zone ${gap.toFixed(1)} s between ${beats[i - 1].id} and ${beats[i].id}`);
    }
  }
}

if (timings) {
  const total = Number(timings.total_s ?? timings.total ?? 0);
  if (total && Math.abs(total - duration) > 2.0) {
    errors.push(`narration total ${total} s differs from film duration ${duration} s by more than 2 s`);
  }
  const timingScenes = timings.scenes ?? [];
  for (const ts of timingScenes) {
    const plan = scenes.find((s) => String(s.scene) === String(ts.id));
    if (!plan) warnings.push(`timings scene ${ts.id} has no shot-plan entry`);
    else if (Math.abs(Number(ts.start) - plan.start) > 0.1 || Math.abs(Number(ts.end) - plan.end) > 0.1) {
      warnings.push(`scene ${ts.id} timings ${ts.start}–${ts.end} drifted from plan ${plan.start}–${plan.end}`);
    }
  }
}

const report = {
  ok: errors.length === 0,
  strict,
  duration_s: duration,
  fps,
  scenes: scenes.length,
  words,
  word_budget: [minWords, maxWords],
  frames: Math.round(duration * fps),
  errors,
  warnings
};

console.log(JSON.stringify(report, null, 2));

const failed = errors.length > 0 || (strict && warnings.length > 0);
process.exit(failed ? 1 : 0);
