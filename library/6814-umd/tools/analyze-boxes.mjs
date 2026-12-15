// Analyses per-frame text bounding boxes collected by a route adapter (see routes/). Pure and route-neutral.
// Findings are reported once per box (or pair) with the FIRST offending frame, not once per frame.
const isHero = (b) => b.id.startsWith('hero:');
const isBg = (b) => b.id.startsWith('bg:'); // deliberate backdrop type: never collides with text or blocks the hero
const globToRe = (g) => new RegExp('^' + g.split('*').map((x) => x.replace(/[.+?^${}()|[\]\\]/g, '\\$&')).join('.*') + '$');
const HERO_BLOCK_SHARE = 0.15; // unverified starting value: share of the hero's area that other boxes may cover
const area = (a, b) => Math.max(0, Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x)) * Math.max(0, Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y));
const overlap = (a, b) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;

export function analyzeBoxes({ width, height, safe, minHeightPct, frames, expected, allow = [] }) {
  for (const a of allow) if (!String(a.reason ?? '').trim()) throw new Error(`allow entry for "${a.id}" needs a written reason`);
  const allowRe = allow.map((a) => ({ ...a, re: globToRe(a.id) }));
  const allowed = (id, frame) => allowRe.some((a) => a.re.test(id) && frame >= a.fromFrame && frame <= a.toFrame);
  const findings = [];
  const seen = new Set();
  const once = (key, f) => { if (!seen.has(key)) { seen.add(key); findings.push(f); } };
  const sorted = [...frames].sort((a, b) => a.frame - b.frame);

  for (const fr of sorted) {
    for (const b of fr.boxes) {
      if (isHero(b) || isBg(b) || allowed(b.id, fr.frame)) continue;
      if (b.x < 0 || b.y < 0 || b.x + b.w > width || b.y + b.h > height) {
        once(`clip:${b.id}`, { id: '0.5', severity: 4, message: `text "${b.id}" is clipped by the frame edge`, evidence: `frame ${fr.frame} box ${b.id}` });
      } else if (safe && (b.y < safe.top || b.y + b.h > height - safe.bottom || b.x < safe.left || b.x + b.w > width - safe.right)) {
        once(`safe:${b.id}`, { id: '0.5', severity: 4, message: `text "${b.id}" enters the safe-area margin`, evidence: `frame ${fr.frame} box ${b.id}` });
      }
      if (minHeightPct && b.h < (minHeightPct / 100) * height) {
        once(`small:${b.id}`, { id: '1.15', severity: 3, message: `text "${b.id}" is ${((b.h / height) * 100).toFixed(1)}% of frame height, under ${minHeightPct}%`, evidence: `frame ${fr.frame} box ${b.id}` });
      }
    }
    for (const h of fr.boxes.filter(isHero)) {
      for (const b of fr.boxes.filter((x) => !isHero(x) && !isBg(x) && !allowed(x.id, fr.frame))) {
        if (h.w * h.h > 0 && area(h, b) / (h.w * h.h) > HERO_BLOCK_SHARE) {
          once(`focus:${h.id}:${b.id}`, { id: 'focus-blocked', severity: 4, message: `"${b.id}" covers more than ${HERO_BLOCK_SHARE * 100}% of the hero "${h.id}"`, evidence: `frame ${fr.frame} boxes ${h.id},${b.id}` });
        }
      }
    }
    const texts = fr.boxes.filter((x) => !isHero(x) && !isBg(x) && !allowed(x.id, fr.frame));
    for (let i = 0; i < texts.length; i++) {
      for (let j = i + 1; j < texts.length; j++) {
        if (overlap(texts[i], texts[j])) {
          const [p, q] = [texts[i].id, texts[j].id].sort();
          once(`ovl:${p}:${q}`, { id: '0.6', severity: 4, message: `text "${p}" and "${q}" overlap`, evidence: `frame ${fr.frame} boxes ${p},${q}` });
        }
      }
    }
  }

  if (expected && sorted.length) {
    const last = sorted[sorted.length - 1];
    for (const [id, text] of Object.entries(expected)) {
      const b = last.boxes.find((x) => x.id === id);
      if (!b || b.text !== text) {
        findings.push({ id: '0.7', severity: 4, message: `final text of "${id}" is ${JSON.stringify(b?.text ?? null)}, expected ${JSON.stringify(text)}`, evidence: `frame ${last.frame} box ${id}` });
      }
    }
  }
  return findings;
}
