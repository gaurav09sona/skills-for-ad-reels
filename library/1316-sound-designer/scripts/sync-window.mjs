// Sync window in frames. Usage: node sync-window.mjs <fps> [lead ms] [lag ms]
// Defaults: sound early 45 ms, sound late 125 ms (ITU-R BT.1359-1
// detectability, S38). Prints frames to one decimal for both sides.
import { pathToFileURL } from 'node:url';

const r1 = (x) => Math.round(x * 10) / 10;

export function syncWindow(fps, lead = 45, lag = 125) {
  if (!(fps > 0)) throw new Error('fps must be above 0');
  const frameMs = 1000 / fps;
  return {
    frameMs: r1(frameMs),
    leadFrames: r1(lead / frameMs),
    lagFrames: r1(lag / frameMs),
  };
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) {
  const [fps, lead, lag] = process.argv.slice(2).map(Number);
  try {
    const w = syncWindow(fps, lead || 45, lag || 125);
    console.log(`1 frame ${w.frameMs} ms; sound early limit `
      + `${w.leadFrames} frames; sound late limit ${w.lagFrames} frames`);
  } catch (e) { console.error(e.message); process.exit(1); }
}
