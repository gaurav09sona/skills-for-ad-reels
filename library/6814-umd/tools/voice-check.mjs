// Checks for a spoken (voice-over or TTS) track. Pure functions; times are seconds.
// Thresholds are starting values (research: finished video runs about 125 to 150 wpm; flagged unverified).
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const MAX_WPM = 170; // whole piece, pauses included: the published range is an average, so one quick line does not break it
const MAX_CHARS_PER_SECOND = 20; // one line; also the ceiling for captions
const MAX_WORDS_PER_LINE = 28;
const MIN_BREATH = 0.15;

const wordCount = (t) => String(t).trim().split(/\s+/).filter(Boolean).length;
const norm = (t) => String(t).toLowerCase().replace(/[^\p{L}\p{N}\s']/gu, ' ').split(/\s+/).filter(Boolean);

export function checkVoice({ lines, shots = [] }) {
  const findings = [];
  const add = (id, severity, message, evidence) => findings.push({ id, severity, message, evidence });
  const sorted = [...lines].sort((a, b) => a.start - b.start);
  for (const l of sorted) {
    const n = wordCount(l.text);
    const dur = l.end - l.start;
    const cps = String(l.text).trim().length / dur;
    if (dur > 0 && cps > MAX_CHARS_PER_SECOND) add('line-too-fast', 3, `line ${l.id} runs at ${Math.round(cps)} characters per second; over ${MAX_CHARS_PER_SECOND} is hard to follow or caption`, `voice line ${l.id}`);
    if (n > MAX_WORDS_PER_LINE) add('run-on-line', 2, `line ${l.id} has ${n} words in one breath; write discrete cues so each on-screen piece can land on its word`, `voice line ${l.id}`);
    const shot = l.shot && shots.find((s) => s.id === l.shot);
    if (shot && (l.start < shot.startSec - 1e-6 || l.end > shot.endSec + 1e-6)) add('voice-outside-shot', 3, `line ${l.id} (${l.start}s to ${l.end}s) runs outside shot ${shot.id} (${shot.startSec}s to ${shot.endSec}s)`, `voice line ${l.id}`);
  }
  if (sorted.length) {
    const span = Math.max(...sorted.map((l) => l.end)) - sorted[0].start;
    const wpm = (sorted.reduce((n, l) => n + wordCount(l.text), 0) / span) * 60;
    if (span > 0 && wpm > MAX_WPM) add('voice-too-fast', 3, `the voice runs at ${Math.round(wpm)} wpm overall; finished video usually sits around 125 to 150`, 'voice, whole piece');
  }
  for (let i = 1; i < sorted.length; i++) {
    const gap = sorted[i].start - sorted[i - 1].end;
    if (gap < 0) add('voice-overlap', 3, `lines ${sorted[i - 1].id} and ${sorted[i].id} overlap by ${(-gap).toFixed(2)}s`, `voice lines ${sorted[i - 1].id},${sorted[i].id}`);
    else if (gap < MIN_BREATH) add('no-breath', 2, `only ${gap.toFixed(2)}s between lines ${sorted[i - 1].id} and ${sorted[i].id}; add a pause`, `voice lines ${sorted[i - 1].id},${sorted[i].id}`);
  }
  return findings;
}

// words: the flat [{id,text,start,end}] shape used by caption pipelines, in seconds.
export function validateWords(words) {
  const findings = [];
  const add = (id, severity, message, evidence) => findings.push({ id, severity, message, evidence });
  words.forEach((w, i) => {
    if (w.end < w.start) add('words-end-before-start', 3, `word "${w.text}" ends before it starts`, `word ${w.id ?? i}`);
    if (i > 0 && w.start < words[i - 1].start) add('words-out-of-order', 3, `word "${w.text}" starts before the previous word`, `word ${w.id ?? i}`);
  });
  if (words.length > 1 && words[words.length - 1].end > 600) add('words-look-like-ms', 3, 'word times look like milliseconds; this tool expects seconds (a caption type in milliseconds must be divided by 1000)', 'words.json');
  return findings;
}

export function findCue(words, phrase, { after = 0 } = {}) {
  const target = norm(phrase);
  if (!target.length) return null;
  const toks = words.flatMap((w) => norm(w.text).map((t) => ({ t, start: w.start })));
  for (let i = 0; i + target.length <= toks.length; i++) {
    if (toks[i].start < after) continue;
    if (target.every((t, k) => toks[i + k].t === t)) return toks[i].start;
  }
  return null;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [file, shotsFile] = process.argv.slice(2);
  if (!file) { console.error('usage: voice-check.mjs <voice.json> [shots.json]   (voice.json: {"lines":[{id,text,start,end,shot?,words?}]})'); process.exit(2); }
  const v = JSON.parse(readFileSync(file, 'utf8'));
  const shots = shotsFile ? JSON.parse(readFileSync(shotsFile, 'utf8')) : v.shots ?? [];
  const f = [...checkVoice({ lines: v.lines, shots }), ...v.lines.flatMap((l) => (l.words ? validateWords(l.words) : []))];
  for (const x of f) console.log(`[${x.severity}] ${x.id}: ${x.message}`);
  console.log(f.length ? `${f.length} finding(s)` : 'no voice findings');
  process.exit(f.some((x) => x.severity >= 3) ? 1 : 0);
}
