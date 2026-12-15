// Reverb tail and delay arithmetic. Usage:
//   node mix-space.mjs tail <rt60 s> <gap s> <send dB> [pre-delay s]
//   node mix-space.mjs max-rt60 <gap s> <send dB> [limit dB] [pre s]
//   node mix-space.mjs note <bpm> [length: 1 quarter, 0.75 dotted 8th]
// The tail falls 60 dB over rt60 after the pre-delay; level is dB
// against the dry voice. The 25 dB limit is a [judgment] start.
import { pathToFileURL } from 'node:url';

const r1 = (x) => Math.round(x * 10) / 10;
const LIMIT_DB = 25;

function need(cond, msg) {
  if (!cond) throw new Error(msg);
}

export function tailAtNext(rt60, gap, sendDb, pre = 0.02) {
  need(rt60 > 0, 'rt60 must be above 0');
  need(gap >= 0 && pre >= 0, 'gap and pre-delay cannot be negative');
  const decaying = Math.max(0, gap - pre);
  const level = sendDb - (60 * decaying) / rt60;
  return { level: r1(level), fits: -level >= LIMIT_DB };
}

export function maxRt60(gap, sendDb, limit = LIMIT_DB, pre = 0.02) {
  const room = limit + sendDb; // dB the tail may still fall
  need(gap > pre, 'gap must be longer than the pre-delay');
  need(room > 0, 'the send is already under the limit: any decay fits');
  return r1((60 * (gap - pre)) / room);
}

export function noteMs(bpm, length = 1) {
  need(bpm > 0, 'bpm must be above 0');
  need(length > 0, 'note length must be above 0');
  return r1((60000 / bpm) * length);
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) {
  const [cmd, ...a] = process.argv.slice(2);
  const n = a.map(Number);
  try {
    if (cmd === 'tail') {
      const t = tailAtNext(...n);
      console.log(`tail ${t.level} dB at next line; `
        + `${t.fits ? 'fits' : `over the ${LIMIT_DB} dB limit`}`);
    } else if (cmd === 'max-rt60') {
      console.log(`longest decay that fits: ${maxRt60(...n)} s`);
    } else if (cmd === 'note') {
      console.log(`${noteMs(...n)} ms`);
    } else throw new Error('usage: tail | max-rt60 | note');
  } catch (e) { console.error(e.message); process.exit(1); }
}
