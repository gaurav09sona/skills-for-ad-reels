#!/usr/bin/env node
// Edit your own footage (EDIT.md). Node + ffmpeg only, no packages.
//
//   node aroll.mjs cut   <video> <transcript.json> <out-dir>   -> cut.mp4, cuts.json, words.json
//   node aroll.mjs place <cut.mp4> <inserts.json> <out.mp4>
//
// cut: drops retakes (a phrase said again right after: the LAST take stays), spoken restart markers ("cut that",
//   "let me start again", "I messed up"), "um"/"uh" said on their own, and dead air (a pause over MAX_GAP becomes 2*PAD). cuts.json lists every removed
//   span with its reason and text, so nothing is dropped silently; words.json = the transcript on the cut timeline.
// place: inserts.json = [{"file":"insert1.mp4","at":4.2,"mode":"full"|"side"}]. "full" = the graphic fills the frame;
//   "side" = the graphic shrinks to the left (16:9) or top (9:16) and the speaker gets the rest: they share no pixels, so a
//   card is never covered and never covers the face; "over" = a transparent insert (.mov from edit-templates, a lower
//   third) on top of the speaker. Refuses inserts that overlap, run past the end or are under MIN_INSERT s.
//   The voice is the cut's own audio, normalised to -14 LUFS / -1.5 dBTP (YouTube level); an insert's sound is ignored.
// ponytail: a retake must follow within LOOKAHEAD phrases; one said later stays in (cuts.json shows no cut for it).
import { execFileSync } from "node:child_process";
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";

export const MIN_INSERT = 2.5, OPEN_FACE = 3;
export const MAX_GAP = 0.7, PAD = 0.2, BREATH = 0.5, SAME = 0.8, LOOKAHEAD = 2;
// 12-06 test: Parakeet hears "uh" as "a" ("is a no, wait, let me start that again"), and "sorry, again" restarts a line
const MARKER = /^(?:(?:oh|um|uh|ah|a|er|hmm|ok|okay|sorry|wait|no|so)\s+)*(?:cut(?: that)?|scratch that|let me (?:start|try|do|say)(?: (?:that|it))? (?:again|over)|let'?s (?:start|try) (?:that )?again|sorry (?:one more time|again)|i (?:screwed|messed) (?:that |it )?up(?: let'?s (?:restart|start again))?)$/;
const FILLER = /^(?:u+h*m+|u+h+|e+r+m*|h*m{2,}|a+h+)$/;   // um, uh, erm, hmm, ah: cut when said on their own
export const MARK_NEAR = 3, BACK = 4, BACK_S = 15;   // a restart phrase drops the phrase before it only when that one ended at most this many s before

const norm = t => t.toLowerCase().replace(/[^\p{L}\p{N}\s']/gu, " ").split(/\s+/).filter(Boolean);

// hyperframes transcribe writes a flat [{text,start,end}]; also take {words:[...]}, {segments:[{words}]} and `word` keys.
export function words(j) {
  const arr = Array.isArray(j) ? j : j.words ?? (j.segments ?? []).flatMap(s => s.words ?? []);
  return arr.map(w => ({ text: String(w.text ?? w.word ?? "").trim(), start: +w.start, end: +w.end })).filter(w => w.text && w.end >= w.start);
}

// sentence-ish phrases: break at a pause over BREATH or after . ? !
const isFill = w => FILLER.test(norm(w.text).join(" "));
export function phrases(ws) {
  const out = [];
  for (const w of ws) {
    const p = out.at(-1);   // a filler word is always its own phrase, so it can go without its neighbours
    if (p && w.start - p.end <= BREATH && !/[.?!]$/.test(p.words.at(-1).text) && !isFill(w) && !isFill(p.words.at(-1))) { p.words.push(w); p.end = w.end; }
    else out.push({ start: w.start, end: w.end, words: [w] });
  }
  for (const p of out) p.text = p.words.map(w => w.text).join(" ");
  return out;
}

function lcs(a, b) {
  const d = Array(b.length + 1).fill(0);
  for (const x of a) { let prev = 0; for (let j = 1; j <= b.length; j++) { const t = d[j]; d[j] = x === b[j - 1] ? prev + 1 : Math.max(d[j], d[j - 1]); prev = t; } }
  return d[b.length];
}
// b repeats a: close in words, or a was a short false start of b
export function same(a, b) {
  const x = norm(a), y = norm(b);
  if (!x.length || !y.length) return false;
  // most of the first take comes back, in order ("It saves time." / "It saves money." is 2 of 3: two sentences, kept)
  if (x.length >= 3 && lcs(x, y) / x.length >= SAME) return true;
  return x.length >= 2 && x.length <= 4 && x.slice(0, 3).join(" ") === y.slice(0, Math.min(3, x.length)).join(" ") && x.length <= y.length;
}

// -> { keep: [[a,b]], cuts: [{from,to,reason,text}], words: words on the new timeline }
export function plan(ws, dur) {
  const ps = phrases(ws), drop = new Map();
  ps.forEach((p, i) => {
    if (p.words.every(isFill)) { drop.set(i, "filler"); return; }
    // the marker may close the false start in one breath ("The first mistake is, no, wait, let me start that again."):
    // a phrase that ENDS in a marker after at most 8 words goes whole
    const n = norm(p.text);
    const k = n.findIndex((_, k) => k <= 8 && MARKER.test(n.slice(k).join(" ")));
    if (k >= 0) {
      drop.set(i, "restart marker");
      if (k > 0) return;   // the false start was in this same phrase
      // the take being redone: the phrase where the next line starts the same way (up to BACK phrases / BACK_S s back,
      // "The fix is boring. Level everything... | Sorry, again. | The fix is boring: level..."), else the phrase just before
      const prev = ps.slice(0, i).map((q, j) => j).filter(j => drop.get(j) !== "filler"), nx = ps[i + 1] && norm(ps[i + 1].text).slice(0, 3).join(" ");
      const from = prev.slice(-BACK).find(j => p.start - ps[j].start <= BACK_S && nx && norm(ps[j].text).slice(0, 3).join(" ") === nx);
      if (from !== undefined) { for (const j of prev) if (j >= from && !drop.has(j)) drop.set(j, "retake"); }
      else { const j = prev.at(-1); if (j !== undefined && !drop.has(j) && p.start - ps[j].end <= MARK_NEAR) drop.set(j, "retake"); }
      return;
    }
    for (let j = i + 1; j < Math.min(ps.length, i + 1 + LOOKAHEAD); j++) {
      if (!same(p.text, ps[j].text)) continue;
      // a phrase between the take and its retake goes too only when it is a short stumble (4 words or fewer); a real
      // sentence in between means the repeat is on purpose (a callback, a question asked again), so nothing is cut
      if (ps.slice(i + 1, j).every(q => norm(q.text).length <= 4)) for (let k = i; k < j; k++) if (!drop.has(k)) drop.set(k, "retake");
      break;
    }
  });
  const cuts = [], keep = [];
  ps.forEach((p, i) => { if (drop.has(i)) cuts.push({ from: p.start, to: p.end, reason: drop.get(i), text: p.text }); });
  let prev = -1;   // index of the last kept phrase
  for (const [i, p] of ps.entries()) {
    if (drop.has(i)) continue;
    const between = i - prev > 1; prev = i;   // a dropped phrase sits between this one and the last kept one: never merge over it
    // padding never reaches past halfway to the next/previous phrase (a dropped retake must not be heard)
    const a = Math.max(0, p.start - PAD, i ? (ps[i - 1].end + p.start) / 2 : 0);
    const b = Math.min(dur, p.end + PAD, i < ps.length - 1 ? (p.end + ps[i + 1].start) / 2 : dur), last = keep.at(-1);
    if (last && !between && a - last[1] <= MAX_GAP - 2 * PAD) last[1] = Math.max(last[1], b);
    else {   // a gap that only held dropped phrases is already listed by them
      if (last && !cuts.some(c => c.from < a && c.to > last[1])) cuts.push({ from: last[1], to: a, reason: "dead air", text: "" });
      keep.push([a, b]);
    }
  }
  if (keep.length && keep[0][0] > 0) cuts.push({ from: 0, to: keep[0][0], reason: "head", text: "" });
  if (keep.length && keep.at(-1)[1] < dur - 0.05) cuts.push({ from: keep.at(-1)[1], to: dur, reason: "tail", text: "" });
  const r3 = n => Math.round(n * 1000) / 1000;
  let off = 0; const moved = [];
  for (const [a, b] of keep) {
    for (const w of ws) if (w.start >= a && w.end <= b + 1e-6) moved.push({ text: w.text, start: r3(w.start - a + off), end: r3(w.end - a + off) });
    off += b - a;
  }
  cuts.sort((x, y) => x.from - y.from);
  return { keep: keep.map(([a, b]) => [r3(a), r3(b)]), cuts: cuts.map(c => ({ ...c, from: r3(c.from), to: r3(c.to) })), words: moved, length: r3(off) };
}

const probe = f => JSON.parse(execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate", "-of", "json", f], { encoding: "utf8" }));
const dur = f => +probe(f).format.duration;
const run = (args) => execFileSync("ffmpeg", ["-v", "error", "-y", ...args], { stdio: "inherit" });

function cut(video, tjson, dir) {
  mkdirSync(dir, { recursive: true });
  const p = plan(words(JSON.parse(readFileSync(tjson, "utf8"))), dur(video));
  if (!p.keep.length) throw new Error("no speech found in the transcript");
  const info = probe(video), hasA = info.streams.some(s => s.codec_type === "audio");
  const fr = (info.streams.find(s => s.codec_type === "video")?.r_frame_rate ?? "30/1").split("/"), fps = +fr[0] / (+fr[1] || 1) || 30;
  p.keep = p.keep.map(([a, b]) => [a, b].map(x => Math.round(Math.round(x * fps) / fps * 1e4) / 1e4));   // whole frames: audio and video cut at the same instant
  const parts = p.keep.map(([a, b], i) => `[0:v]trim=${a}:${b},setpts=PTS-STARTPTS[v${i}];` + (hasA ? `[0:a]atrim=${a}:${b},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=${Math.max(0, b - a - 0.01)}:d=0.01[a${i}];` : ""));
  const ins = p.keep.map((_, i) => `[v${i}]` + (hasA ? `[a${i}]` : "")).join("");
  const graph = parts.join("") + `${ins}concat=n=${p.keep.length}:v=1:a=${hasA ? 1 : 0}[v]` + (hasA ? "[a]" : "");
  writeFileSync(join(dir, "graph.txt"), graph);
  run(["-i", video, "-filter_complex_script", join(dir, "graph.txt"), "-map", "[v]", ...(hasA ? ["-map", "[a]", "-c:a", "aac", "-b:a", "192k"] : []), "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", join(dir, "cut.mp4")]);
  writeFileSync(join(dir, "cuts.json"), JSON.stringify({ kept: p.keep, length: p.length, cuts: p.cuts }, null, 2));
  writeFileSync(join(dir, "words.json"), JSON.stringify(p.words));
  const total = dur(video), removed = total - p.length, pct = 100 * removed / total, wpm = p.words.length / (p.length / 60);
  console.log(`cut.mp4 ${p.length.toFixed(1)} s (${p.keep.length} pieces); removed ${removed.toFixed(1)} s (${pct.toFixed(0)}%): ${p.cuts.filter(c => c.reason === "retake" || c.reason === "restart marker").length} retakes/markers; ${wpm.toFixed(0)} words a minute. Check cuts.json.`);
  if (pct > 45) console.log("warning: over 45% removed. Check cuts.json for good takes cut as retakes.");
  if (wpm > 190) console.log("warning: over 190 words a minute; the edit will feel rushed.");
}

// -> the inserts sorted by time; throws on anything a viewer would see as a mistake (unreadable, overlapping, cut off at the end)
export function checkInserts(list, D) {
  const it = list.map((x, i) => ({ ...x, i, at: +x.at, mode: x.mode === "face" ? "side" : x.mode ?? "full" })).map(x => ({ ...x, end: x.at + x.dur })).sort((x, y) => x.at - y.at);
  for (const x of it) {
    if (!["full", "side", "over"].includes(x.mode)) throw new Error(`insert ${x.i}: mode must be "full", "side" or "over"`);
    if (!Number.isFinite(x.dur) || x.dur <= 0) throw new Error(`insert ${x.i} (${x.file}): not a video with a length; render it to a video file (MP4, or MOV for a transparent "over" insert)`);
    if (!(x.at >= 0)) throw new Error(`insert ${x.i}: at=${x.at} is before the start`);
    if (x.dur < MIN_INSERT) throw new Error(`insert ${x.i} (${x.file}) is ${x.dur.toFixed(1)} s: under ${MIN_INSERT} s nobody can read it; render it longer`);
    if (x.end > D + 0.05) throw new Error(`insert ${x.i} (${x.file}) runs to ${x.end.toFixed(2)} s but the video ends at ${D.toFixed(2)} s: start it earlier or render it shorter`);
    // 12-06 test: a full card at 0.1 s hid the speaker for the whole hook
    if (x.mode === "full" && x.at < OPEN_FACE) throw new Error(`insert ${x.i} is "full" at ${x.at} s: the first ${OPEN_FACE} s show the face; make it "side" or start it at ${OPEN_FACE} s or later`);
  }
  for (let k = 1; k < it.length; k++)
    if (it[k].at < it[k - 1].end - 0.01) throw new Error(`insert ${it[k].i} starts at ${it[k].at} s while insert ${it[k - 1].i} runs until ${it[k - 1].end.toFixed(2)} s: one graphic at a time`);
  return it;
}

// side layout: a graphic box and a speaker box inside a 5% margin with a gap between them (16:9: graphic left 64% of the
// width; 9:16: graphic top 58% of the height)
export function sideBoxes(W, H) {
  const ev = n => Math.round(n / 2) * 2, m = ev(Math.min(W, H) * 0.05), gap = ev(m * 0.6);
  if (W > H) { const gW = ev(W * 0.64), gH = ev(gW * H / W), g = { x: m, y: ev((H - gH) / 2), w: gW, h: gH }; return { g, s: { x: m + gW + gap, y: m, w: W - 2 * m - gW - gap, h: H - 2 * m } }; }
  const gH = ev(H * 0.58), gW = ev(gH * W / H), g = { x: ev((W - gW) / 2), y: m, w: gW, h: gH };
  return { g, s: { x: m, y: m + gH + gap, w: W - 2 * m, h: H - 2 * m - gH - gap } };
}

function place(base, ijson, out) {
  const info = probe(base), v = info.streams.find(s => s.codec_type === "video"), W = v.width, H = v.height, D = +info.format.duration;
  const hasA = info.streams.some(s => s.codec_type === "audio");
  const list = checkInserts(JSON.parse(readFileSync(ijson, "utf8")).map(x => ({ ...x, dur: dur(x.file) })), D);
  for (const x of list.filter(x => x.mode === "over")) {   // a transparent overlay is laid 1:1 on the frame: a wrong size would stretch its text
    const o = probe(x.file).streams.find(s => s.codec_type === "video");
    if (o.width !== W || o.height !== H) throw new Error(`insert ${x.i} (${x.file}) is ${o.width}x${o.height}; an "over" insert must be ${W}x${H} like the video: render it at that size`);
  }
  const { g: gb, s: sb } = sideBoxes(W, H), args = ["-i", base];
  let g = "[0:v]null[b0];";
  list.forEach((x, k) => {
    args.push("-i", x.file);
    const n = k + 1, en = `enable='between(t,${x.at},${Math.min(D, x.end)})'`, src = `[${n}:v]setpts=PTS-STARTPTS+${x.at}/TB,setsar=1`;
    if (x.mode === "over") g += `${src},format=rgba[i${k}];[b${k}][i${k}]overlay=eof_action=pass:format=auto:${en}[b${n}];`;   // transparent .mov/.webm (a lower third) on the speaker
    else if (x.mode === "full") g += `${src},scale=${W}:${H}:force_original_aspect_ratio=increase,crop=${W}:${H}[i${k}];[b${k}][i${k}]overlay=eof_action=pass:${en}[b${n}];`;
    else g += `[b${k}]split=3[o${k}][bb${k}][sp${k}];[bb${k}]boxblur=30:2,eq=brightness=-0.3[d${k}];`
      + `${src},scale=${gb.w}:${gb.h}:force_original_aspect_ratio=decrease[g${k}];`
      + `[sp${k}]scale=${sb.w}:${sb.h}:force_original_aspect_ratio=increase,crop=${sb.w}:${sb.h}[s${k}];`   // centre crop keeps the face
      + `[o${k}][d${k}]overlay=${en}[u${k}];[u${k}][g${k}]overlay=${gb.x}+(${gb.w}-w)/2:${gb.y}+(${gb.h}-h)/2:eof_action=pass:${en}[w${k}];[w${k}][s${k}]overlay=${sb.x}:${sb.y}:${en}[b${n}];`;
  });
  g += `[b${list.length}]null[v]` + (hasA ? ";[0:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" : "");
  const gf = out + ".graph.txt";
  writeFileSync(gf, g);
  run([...args, "-filter_complex_script", gf, "-map", "[v]", ...(hasA ? ["-map", "[a]", "-c:a", "aac", "-b:a", "192k"] : []), "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-t", String(D), out]);
  console.log(`${out}: ${list.length} inserts on ${D.toFixed(1)} s (${list.filter(x => x.mode === "full").length} full, ${list.filter(x => x.mode === "side").length} side by side, ${list.filter(x => x.mode === "over").length} over), voice at -14 LUFS`);
}

if (import.meta.url === `file://${process.argv[1]}` || process.argv[1]?.endsWith("aroll.mjs")) {
  const [cmd, a, b, c] = process.argv.slice(2);
  if (cmd === "cut" && c) cut(a, b, c);
  else if (cmd === "place" && c) place(a, b, c);
  else { console.error("usage: node aroll.mjs cut <video> <transcript.json> <out-dir> | place <cut.mp4> <inserts.json> <out.mp4>"); process.exit(2); }
}
