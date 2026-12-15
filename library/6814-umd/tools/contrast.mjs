// WCAG 2.x contrast for a foreground/background pair. Measure the composited colours the viewer sees
// (after opacity, overlays, lighting and blur), never the source token. Do not round a near miss up.
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

function rgb(hex) {
  const m = /^#?([0-9a-f]{3}|[0-9a-f]{6})$/i.exec(String(hex).trim());
  if (!m) throw new Error(`expected a hex colour like #1a2b3c, got "${hex}"`);
  let h = m[1];
  if (h.length === 3) h = [...h].map((c) => c + c).join('');
  return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
}
const lin = (v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
const luminance = (hex) => { const [r, g, b] = rgb(hex).map(lin); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };

export function contrastRatio(fg, bg) {
  const [a, b] = [luminance(fg), luminance(bg)].sort((x, y) => y - x);
  return (a + 0.05) / (b + 0.05);
}

// aa: body text 4.5; aaLarge: large text and non-text marks 3; aaa: 7.
export function checkPair(fg, bg) {
  const ratio = contrastRatio(fg, bg);
  return { fg, bg, ratio: Math.round(ratio * 100) / 100, aa: ratio >= 4.5, aaLarge: ratio >= 3, aaa: ratio >= 7 };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [fg, bg] = process.argv.slice(2);
  if (!fg || !bg) { console.error('usage: contrast.mjs <fg-hex> <bg-hex>'); process.exit(2); }
  try { console.log(JSON.stringify(checkPair(fg, bg))); } catch (e) { console.error(e.message); process.exit(2); }
}
