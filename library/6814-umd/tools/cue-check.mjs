// Compares the hard cuts in a finished film with the beats in its cue map. The film's audio must be the mapped track:
// run cue_map.py on the FINAL mix, not on the original song, if the music was trimmed, joined or moved.
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { cutTimes } from './join-profile.mjs';

const TOLERANCE = 2; // frames
// In 13 studied motion-design films (product films and reels) at most 45% of hard cuts sat within 2 frames of a beat.
// A tighter lock suits a music-led edit (an AMV, a music video), where the cut is the beat; elsewhere it reads as metronomic.
const LOCKED = 0.6;

export function compareCuts({ cuts, cues, fps = 30, half = false, tolerance = TOLERANCE }) {
  const beats = cues.filter((c) => c.role === 'beat').map((c) => c.t).sort((a, b) => a - b);
  if (beats.length < 2) throw new Error('the cue map has no beats to compare with');
  const marks = half ? beats.flatMap((t, i) => (i + 1 < beats.length ? [t, (t + beats[i + 1]) / 2] : [t])) : beats;
  const rows = cuts.map((t) => {
    const near = marks.reduce((a, b) => (Math.abs(b - t) < Math.abs(a - t) ? b : a));
    return { cut: t, cue: Math.round(near * 1000) / 1000, offFrames: Math.round((t - near) * fps * 10) / 10 };
  });
  const on = rows.filter((r) => Math.abs(r.offFrames) <= tolerance);
  const gap = (marks[marks.length - 1] - marks[0]) / (marks.length - 1);
  const offs = rows.map((r) => r.offFrames).sort((a, b) => a - b);
  return {
    cuts: rows.length, onCue: on.length,
    share: rows.length ? Math.round((on.length / rows.length) * 100) / 100 : null,
    byChance: Math.round(Math.min(1, (2 * tolerance + 1) / (gap * fps)) * 100) / 100, // what random cuts would score
    medianOffset: offs.length ? offs[offs.length >> 1] : null,
    beatsUsed: Math.round((new Set(on.map((r) => r.cue)).size / marks.length) * 100) / 100,
    lockedToBeat: rows.length >= 8 && on.length / rows.length > LOCKED,
    rows,
  };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const a = process.argv.slice(2);
  const ci = a.indexOf('--cues');
  const input = a.find((x, i) => !x.startsWith('--') && a[i - 1] !== '--cues');
  if (!input || ci < 0) { console.error('usage: cue-check.mjs <film> --cues <cues.json of the final mix> [--half]   (--half also counts the points midway between beats)'); process.exit(2); }
  try {
    const r = compareCuts({ cuts: await cutTimes({ input }), cues: JSON.parse(readFileSync(a[ci + 1], 'utf8')).cues, half: a.includes('--half') });
    for (const x of r.rows) console.log(`${x.cut.toFixed(2)}s  ${Math.abs(x.offFrames) <= TOLERANCE ? 'on ' : 'OFF'}  ${x.offFrames > 0 ? '+' : ''}${x.offFrames} frames from ${x.cue}s`);
    console.log(`${r.onCue} of ${r.cuts} hard cuts are within ${TOLERANCE} frames of a beat (random cuts would manage about ${Math.round(r.byChance * 100)}%). Median offset ${r.medianOffset} frames. Beats used: ${Math.round(r.beatsUsed * 100)}%.`);
    if (r.lockedToBeat) console.log(`Most cuts sit on the beat grid. Right for a music-led edit (AMV, music video); in a product film or reel it reads as metronomic (studied films: at most 45%). Move some cuts to accents, phrase points and motion peaks.`);
    console.log('An off cut is only a fault if it was meant to land. Soft joins are not judged. Whether it feels right needs ears.');
  } catch (e) { console.error(e.message); process.exit(1); }
}
