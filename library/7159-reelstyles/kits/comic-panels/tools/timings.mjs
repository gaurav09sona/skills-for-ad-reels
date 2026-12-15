// tools/timings.mjs <words.json>: turn word timings into audio/timings.js for engine/story.js subtitles.
// Reads any of: [{word,start,end}] · Whisper / `npx hyperframes transcribe --json` ({words:[...]} or {segments:[{words:[...]}]},
// keys word|text, start|startTime, end|endTime) · ElevenLabs alignment ({characters, character_start_times_seconds,
// character_end_times_seconds}, also under .alignment or .normalized_alignment). Prints: const TIMINGS = [...];
//   usage: node tools/timings.mjs words.json > audio/timings.js
import { readFileSync } from 'node:fs';
const j = JSON.parse(readFileSync(process.argv[2], 'utf8'));
let words = [];
const al = j.characters ? j : j.alignment || j.normalized_alignment;
if (al && al.characters) {   // ElevenLabs: characters -> words
  let cur = null;
  al.characters.forEach((ch, i) => {
    const s = al.character_start_times_seconds[i], e = al.character_end_times_seconds[i];
    if (/\s/.test(ch)) { if (cur) words.push(cur); cur = null; } else if (!cur) cur = { word: ch, start: s, end: e }; else { cur.word += ch; cur.end = e; }
  });
  if (cur) words.push(cur);
} else {
  const list = Array.isArray(j) ? j : j.words || (j.segments || []).flatMap((s) => s.words || []);
  words = list.map((w) => ({ word: String(w.word ?? w.text ?? '').trim(), start: +(w.start ?? w.startTime), end: +(w.end ?? w.endTime) }));
}
words = words.filter((w) => w.word && isFinite(w.start) && isFinite(w.end));
if (!words.length) { console.error('timings: no words found in ' + process.argv[2]); process.exit(1); }
console.log('const TIMINGS = ' + JSON.stringify(words.map((w) => ({ word: w.word, start: +w.start.toFixed(3), end: +w.end.toFixed(3) }))) + ';');
