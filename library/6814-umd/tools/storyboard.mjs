// Reads the single ```shots JSON block in storyboard.md. The block is the machine-readable part of the storyboard.
const MODES = ['2D', '3D', 'blend', 'footage'];
const PRODUCT_ONLY = ['productLink', 'modeReason']; // filmed shots have no product verb to derive motion from
const FIELDS = ['id', 'startSec', 'endSec', 'mode', 'modeReason', 'claim', 'layout', 'camera', 'transitionOut', 'productLink', 'payoff'];

export function parseStoryboard(markdown) {
  const lines = markdown.split('\n');
  const start = lines.findIndex((l) => /^```shots\s*$/.test(l));
  if (start < 0) throw new Error('storyboard has no ```shots block');
  const end = lines.findIndex((l, i) => i > start && /^```\s*$/.test(l));
  if (end < 0) throw new Error(`the \`\`\`shots block starting at line ${start + 1} is never closed`);
  let shots;
  try {
    shots = JSON.parse(lines.slice(start + 1, end).join('\n'));
  } catch (e) {
    throw new Error(`invalid JSON in the shots block starting at line ${start + 1}: ${e.message}`);
  }
  if (!Array.isArray(shots)) throw new Error(`the shots block at line ${start + 1} must be a JSON array`);
  shots.forEach((s, i) => {
    for (const f of FIELDS) {
      if (s.mode === 'footage' && PRODUCT_ONLY.includes(f)) continue;
      if (s[f] === undefined) throw new Error(`shot ${s.id ?? `#${i + 1}`} is missing "${f}"`);
    }
    if (!MODES.includes(s.mode)) throw new Error(`shot ${s.id}: mode must be one of ${MODES.join(', ')}, got "${s.mode}"`);
    for (const h of s.holds ?? []) {
      if (!Number.isFinite(h.from) || !Number.isFinite(h.to) || h.to <= h.from) throw new Error(`shot ${s.id}: a hold needs numbers "from" and "to" in seconds`);
      if (!h.why) throw new Error(`shot ${s.id}: a hold needs a reason in "why"`);
      if (h.from < s.startSec - 0.01 || h.to > s.endSec + 0.01) throw new Error(`shot ${s.id}: the hold ${h.from} to ${h.to} is not inside the shot`);
    }
  });
  return shots;
}
