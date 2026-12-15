// Refresh cadence on a screen. Usage:
//   node refresh-cadence.mjs <refreshHz> <fps> [fromFps]
// Prints refreshes per frame, whether whole, and the repeat pattern
// over one cycle. With fromFps, the speed ratio, pitch in cents and
// tempo factor if the picture were retimed from fromFps to fps.
import { pathToFileURL } from 'node:url';

const gcd = (a, b) => (b ? gcd(b, a % b) : a);

export function cadence(refresh, fps) {
  if (!(refresh > 0 && fps > 0)) throw new Error('rates above 0');
  const ratio = refresh / fps;
  const whole = Number.isInteger(ratio);
  const n = Number.isInteger(refresh) && Number.isInteger(fps)
    ? fps / gcd(refresh, fps) : Math.round(fps);
  const pattern = [];
  for (let i = 0; i < n; i++) {
    pattern.push(Math.floor((i + 1) * ratio + 1e-9)
      - Math.floor(i * ratio + 1e-9));
  }
  return { ratio, whole, pattern };
}

export function speedChange(from, to) {
  const r = to / from;
  return { ratio: r, cents: Math.round(1200 * Math.log2(r) * 10) / 10 };
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) {
  const [refresh, fps, from] = process.argv.slice(2).map(Number);
  try {
    const c = cadence(refresh, fps);
    let out = `${c.ratio} refreshes per frame, `
      + `${c.whole ? 'whole' : 'not whole'}; repeat pattern `
      + c.pattern.join(', ');
    if (from) {
      const s = speedChange(from, fps);
      out += `; retime ${from} to ${fps}: speed x${s.ratio.toFixed(4)}, `
        + `pitch ${s.cents} cents, tempo x${s.ratio.toFixed(4)}`;
    }
    console.log(out);
  } catch (e) { console.error(e.message); process.exit(1); }
}
