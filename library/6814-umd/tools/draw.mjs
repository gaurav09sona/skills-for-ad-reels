// The dealer. Left alone, an agent picks the category default every time; this deals researched motion
// directions (and then joins, sound, physics) so the agent chooses among options instead of inventing the safe one.
// Deterministic for a seed; remembers recent draws in .umd/draws.json so projects do not repeat.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const FIELDS = ['id', 'name', 'fits', 'tones', 'needs', 'idea', 'blueprint', 'joins', 'sound', 'physics', 'risk', 'disagrees'];
const PALETTE_STRUCTURES = ['coloured ground', 'true white with full-colour blocks', 'dark ground lit by the product', 'two-ink print', "the product's material as the ground", 'a data palette'];

export function loadLibrary(dir = join(here, '..', 'library')) {
  const read = (f) => JSON.parse(readFileSync(join(dir, f), 'utf8'));
  return { directions: read('directions.json').directions, joins: read('joins.json').joins, sound: read('sound.json').sound, physics: read('physics.json').physics };
}

export function validateLibrary(lib) {
  const findings = [];
  const add = (id, message, evidence) => findings.push({ id, severity: 3, message, evidence });
  for (const k of ['directions', 'joins', 'sound', 'physics']) {
    const ids = lib[k].map((x) => x.id);
    if (new Set(ids).size !== ids.length) add('library-duplicate-id', `${k} has duplicate ids`, k);
  }
  for (const j of lib.joins) if (j.recipe && !existsSync(join(here, '..', 'library', j.recipe))) add('join-missing-recipe', `join ${j.id} names a recipe that does not exist: ${j.recipe}`, j.id);
  const has = (k, id) => lib[k].some((x) => x.id === id);
  for (const d of lib.directions) {
    for (const f of FIELDS) if (d[f] === undefined || d[f] === '' || (Array.isArray(d[f]) && f !== 'needs' && !d[f].length)) add('direction-missing-field', `direction ${d.id ?? '?'} is missing "${f}"`, d.id);
    for (const j of d.joins ?? []) if (!has('joins', j)) add('direction-unknown-join', `direction ${d.id} lists unknown join "${j}"`, d.id);
    for (const s of d.sound ?? []) if (!has('sound', s)) add('direction-unknown-sound', `direction ${d.id} lists unknown sound "${s}"`, d.id);
    for (const p of d.physics ?? []) if (!has('physics', p)) add('direction-unknown-physics', `direction ${d.id} lists unknown physics "${p}"`, d.id);
  }
  return findings;
}

// small seeded generator (mulberry32) so a seed always deals the same hand
function rng(seed) {
  let a = (seed >>> 0) || 1;
  return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const shuffle = (arr, r) => { const a = [...arr]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

export function deal({ library, seed = Date.now(), product, recent = [], count = 3 }) {
  const r = rng(seed);
  const notes = [];
  let pool = library.directions;
  if (product) {
    const f = pool.filter((d) => d.fits.includes(product));
    if (f.length >= count) pool = f;
    else notes.push(`no direction lists "${product}" enough times; dealing from the whole library`);
  }
  const fresh = shuffle(pool.filter((d) => !recent.includes(d.id)), r);
  const stale = shuffle(pool.filter((d) => recent.includes(d.id)), r);
  if (fresh.length < count) notes.push('not enough fresh directions; the rest were filled from recent draws');
  const directions = [...fresh, ...stale].slice(0, count);
  return { seed, directions, notes };
}

export function dealSheet({ library, directionId, seed = Date.now() }) {
  const direction = library.directions.find((d) => d.id === directionId);
  if (!direction) throw new Error(`unknown direction "${directionId}"`);
  const r = rng(seed ^ 0x9e3779b9);
  const pick = (k, ids, n) => shuffle(ids.map((id) => library[k].find((x) => x.id === id)).filter(Boolean), r).slice(0, n);
  return {
    direction,
    joins: pick('joins', direction.joins, Math.min(3, direction.joins.length)),
    sound: pick('sound', direction.sound, 1)[0],
    physics: pick('physics', direction.physics, 1)[0],
    paletteStructure: shuffle(PALETTE_STRUCTURES, r)[0],
    risk: direction.risk,
    disagrees: direction.disagrees,
  };
}

const sheetText = (s) => [
  `DIRECTION ${s.direction.id}: ${s.direction.name}`,
  `Idea: ${s.direction.idea}`,
  `Blueprint: ${s.direction.blueprint}`,
  `Risk to build first: ${s.risk}`,
  `Disagrees with the default: ${s.disagrees}`,
  `Joins dealt: ${s.joins.map((j) => `${j.id} (${j.payoff})`).join('; ')}`,
  ...(s.joins.some((j) => j.recipe) ? [`Remotion recipes to start from: ${s.joins.filter((j) => j.recipe).map((j) => `${j.id} = library/${j.recipe}`).join('; ')}`] : []),
  `Sound: ${s.sound.id}: ${s.sound.how}`,
  `Physics: ${s.physics.id}: ${s.physics.how}`,
  `Palette structure to test against the product: ${s.paletteStructure}`,
].join('\n');

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const a = process.argv.slice(2);
  const opt = (k) => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : undefined; };
  const library = loadLibrary();
  const memoFile = join(process.cwd(), '.umd', 'draws.json');
  const memo = existsSync(memoFile) ? JSON.parse(readFileSync(memoFile, 'utf8')) : { recent: [] };
  const seed = opt('--seed') ? Number(opt('--seed')) : Date.now();
  try {
    if (opt('--direction')) {
      console.log(sheetText(dealSheet({ library, directionId: opt('--direction'), seed })));
    } else {
      const d = deal({ library, seed, product: opt('--product'), recent: memo.recent });
      d.directions.forEach((x, i) => console.log(`Option ${i + 1}: ${x.id}: ${x.name}\n  Idea: ${x.idea}\n  Risk: ${x.risk}\n  Disagrees with: ${x.disagrees}\n  Needs: ${x.needs.join(', ') || 'nothing special'}\n`));
      d.notes.forEach((n) => console.log(`Note: ${n}`));
      console.log('Choose the one that can carry something only this product has (its verbs, UI, mascot, words), then run: node tools/draw.mjs --direction <id>');
      mkdirSync(dirname(memoFile), { recursive: true });
      writeFileSync(memoFile, JSON.stringify({ recent: [...memo.recent, ...d.directions.map((x) => x.id)].slice(-6) }, null, 2));
    }
  } catch (e) { console.error(e.message); process.exit(1); }
}
