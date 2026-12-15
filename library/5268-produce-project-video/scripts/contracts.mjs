// M1 — the readings every stage must share. One ajv setup for every contract
// under schema/ (manifest, EDL, audio plan, review record), plus the brand,
// typography and privacy-mask interpretations that BOTH renderers must apply
// identically: the first rework found render-draft ignoring clips[].masks and
// dumping typography role objects into CSS as "[object Object]" precisely
// because each renderer read the contracts its own way. Anything two stages
// read lives here, exactly once.
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import Ajv2020 from 'ajv/dist/2020.js';
import addFormats from 'ajv-formats';
import YAML from 'yaml';

const root = path.dirname(path.dirname(fileURLToPath(import.meta.url)));

const compiled = new Map();
const validatorFor = (schemaFile) => {
  if (!compiled.has(schemaFile)) {
    const ajv = new Ajv2020.default({ allErrors: true, strict: true, strictRequired: false });
    addFormats.default(ajv);
    compiled.set(schemaFile, ajv.compile(JSON.parse(readFileSync(path.join(root, 'schema', schemaFile), 'utf8'))));
  }
  return compiled.get(schemaFile);
};

// Returns every violation as a printable line; empty array means valid.
export const schemaProblems = (schemaFile, doc) => {
  const validate = validatorFor(schemaFile);
  if (validate(doc)) return [];
  return validate.errors.map((e) => `${e.instancePath || '/'}: ${e.message}`);
};

export const loadYaml = (docPath) => YAML.parse(readFileSync(docPath, 'utf8'));

// The EDL's caption field, read the one way every renderer must read it: a
// plain string renders as written, a per-language map needs an explicit tag.
// Caption language is a per-output manifest decision — inferring it would
// be exactly the presumption the skill forbids.
export const captionFor = (clip, lang) => {
  if (clip.caption === undefined) return null;
  if (typeof clip.caption === 'string') return clip.caption;
  if (!lang) {
    throw new Error(`clip ${clip.id} has a per-language caption map (${Object.keys(clip.caption).join(', ')}) — pass --caption-lang; caption language is a manifest decision, never inferred`);
  }
  if (clip.caption[lang] === undefined) {
    throw new Error(`clip ${clip.id} has no "${lang}" caption (available: ${Object.keys(clip.caption).join(', ')})`);
  }
  return clip.caption[lang];
};

// Throws listing every problem at once — callers decide how to exit.
export const loadValidated = (schemaFile, docPath) => {
  const doc = loadYaml(docPath);
  const problems = schemaProblems(schemaFile, doc);
  if (problems.length) {
    throw new Error(`${docPath} does not satisfy schema/${schemaFile}\n${problems.map((p) => `  FAIL  ${p}`).join('\n')}`);
  }
  return doc;
};

const r3 = (n) => Math.round(n * 1000) / 1000;

export const rgba = (hex, alpha) => {
  const n = parseInt(hex.slice(1), 16);
  return `rgba(${(n >> 16) & 255}, ${(n >> 8) & 255}, ${n & 255}, ${alpha})`;
};

// ------------------------------------------------------------------ brand --
// Fallbacks when the manifest declares no brand token. Deliberately neutral —
// near-black, near-white, mid-grey, generic font keywords. No project's brand
// (the first cut leaked Route's palette and fonts here) may live in code.
export const NEUTRAL_BRAND = {
  ink: '#111111',
  paper: '#f5f5f5',
  accent: '#777777',
  sans: 'system-ui',
  mono: 'monospace',
};

export const brandColors = (brand) => {
  const c = brand?.colors ?? {};
  return {
    ink: c.ink ?? NEUTRAL_BRAND.ink,
    paper: c.paper ?? NEUTRAL_BRAND.paper,
    // Only the EXPLICIT accent role counts. The first cut fell back through
    // accent ?? cyan ?? blue — a silent creative choice about which brand
    // colour headlines the cards. The manifest says accent, or the render
    // gets neutral grey and the manifest gets fixed.
    accent: c.accent ?? NEUTRAL_BRAND.accent,
  };
};

// CSS generic family keywords must NOT be quoted — "system-ui" in quotes is a
// family named system-ui, which resolves to nothing.
const GENERIC_FAMILIES = new Set(['system-ui', 'ui-sans-serif', 'ui-serif', 'ui-monospace',
  'sans-serif', 'serif', 'monospace', 'cursive', 'fantasy']);
export const cssFamily = (...families) =>
  families.filter(Boolean).map((f) => (GENERIC_FAMILIES.has(f) ? f : JSON.stringify(f))).join(', ');

// A typography role is either a bare family string or a pinned object
// {family, file, opsz, letter_spacing_em}. Everything
// downstream reads THIS normalised shape — never the raw manifest value, which
// is exactly how an object role ended up in CSS as "[object Object]".
// Pinnedness is three separate facts, not one boolean: file_pinned (the bytes
// travel with the composition), metrics_pinned (BOTH opsz and tracking
// fixed), and reproducible only when all three hold — the parity build's
// width drift needed file AND optical size AND tracking to close, so two of
// three still drifts and must never read as reproducible.
export const normaliseFont = (role, value) => {
  const spec = typeof value === 'string' ? { family: value } : { ...(value ?? {}) };
  const file = spec.file ?? null;
  const opsz = spec.opsz ?? null;
  const letterSpacing = spec.letter_spacing_em === undefined || spec.letter_spacing_em === null
    ? null : spec.letter_spacing_em;
  return {
    role,
    family: spec.family,
    file,
    opsz,
    letter_spacing_em: letterSpacing,
    file_pinned: Boolean(file),
    metrics_pinned: opsz !== null && letterSpacing !== null,
    reproducible: Boolean(file) && opsz !== null && letterSpacing !== null,
  };
};

export const brandFonts = (manifest) => {
  const fonts = {};
  for (const [role, value] of Object.entries(manifest.brand?.typography ?? {})) {
    fonts[role] = normaliseFont(role, value);
  }
  return fonts;
};

// ----------------------------------------------------------- EDL semantics --
// Every semantic fact about an EDL that the schema cannot express, in ONE
// shared function: in/out ordering, unique story order, in-range against the
// declared source duration, mask-region geometry, bookend numbers. The
// second review produced compositions from a zero-span clip under
// --no-render in BOTH renderers, because each entry point ran its own
// subset of these checks at its own time. render-draft, render-final and
// edl-tools extract all call this before any early return (--no-render
// included): a plan that fails here must never become a composition,
// rendered or not.
const maskGeometryProblems = (clip) => {
  const problems = [];
  (clip.masks ?? []).forEach((m, i) => {
    const tag = `clip ${clip.id} mask[${i}] ("${m.mask_id}")`;
    if (!(m.w > 0) || !(m.h > 0)) problems.push(`${tag}: zero-area region (w=${m.w}, h=${m.h}) covers nothing`);
    if (m.x + m.w > 1.0001 || m.y + m.h > 1.0001) {
      problems.push(`${tag}: region extends past the frame (x+w=${r3(m.x + m.w)}, y+h=${r3(m.y + m.h)})`);
    }
  });
  return problems;
};

export const edlSemanticProblems = (edl) => {
  const problems = [];
  const orders = new Set();
  for (const clip of edl.clips) {
    if (!(clip.end_s > clip.start_s)) {
      problems.push(`clip ${clip.id}: end_s (${clip.end_s}) must exceed start_s (${clip.start_s})`);
    }
    if (edl.source.duration_seconds && clip.end_s > edl.source.duration_seconds) {
      problems.push(`clip ${clip.id}: end_s (${clip.end_s}) exceeds source duration (${edl.source.duration_seconds})`);
    }
    if (orders.has(clip.order)) problems.push(`clip ${clip.id}: duplicate order ${clip.order}`);
    orders.add(clip.order);
    problems.push(...maskGeometryProblems(clip));
  }
  for (const key of ['open_s', 'close_s']) {
    const v = edl.bookends?.[key];
    if (v !== undefined && (!Number.isFinite(v) || v < 0)) {
      problems.push(`bookends.${key} (${v}) must be a finite, non-negative number of seconds`);
    }
  }
  return problems;
};

// ---------------------------------------------------------- privacy masks --
// A clip's mask regions, validated BEFORE any frame is produced (the draft is
// already a leakable artifact — SKILL.md non-negotiable 5). Throws listing
// every problem: undeclared mask ids, zero-area regions (they cover nothing
// and must never count as coverage), regions extending past the frame.
export const maskRegionsFor = (clip, manifest) => {
  const declared = new Set((manifest.privacy?.masks ?? []).map((m) => m.id));
  const problems = [];
  const regions = (clip.masks ?? []).map((m, i) => {
    const tag = `clip ${clip.id} mask[${i}] ("${m.mask_id}")`;
    if (!declared.has(m.mask_id)) problems.push(`${tag}: mask_id is not declared in manifest privacy.masks`);
    // The schema declares no default style on purpose; the renderers treat
    // an omitted style as solid AND say so (style_defaulted lands in the
    // draft/final reports), so a review never mistakes a fallback for a
    // choice someone recorded.
    return { ...m, style: m.style ?? 'solid', style_defaulted: m.style === undefined };
  });
  problems.push(...maskGeometryProblems(clip));
  if (problems.length) throw new Error(problems.join('\n'));
  return regions;
};

// Masks the manifest declares for THIS EDL's recording that no clip places a
// region for. Both renderers REFUSE on these — the draft included, and first:
// draft-first means the draft is the EARLIER-exposed surface, so its privacy
// bar can never sit below the final's. The second review rendered a maskless
// draft from a manifest declaring pathways-mask, rc=0 and not a word said.
// Regions are agent work (SKILL.md privacy scan); a renderer can only stop,
// never infer one.
export const unplacedMaskProblems = (manifest, edl) => {
  const placed = new Set();
  for (const clip of edl.clips) for (const m of clip.masks ?? []) placed.add(m.mask_id);
  return (manifest.privacy?.masks ?? [])
    .filter((m) => m.applies_to === edl.source.recording_id && !placed.has(m.id))
    .map((m) => `manifest privacy mask "${m.id}" (${m.description}) applies to recording "${m.applies_to}" — this EDL's source — but no clip places a region for it: nothing would be covered`);
};

// The one way mask styles become CSS, shared by both renderers. A solid
// privacy mask must have NO transparency: the first cut used rgba(ink, 0.97)
// because 97% sat prettier over the footage — an aesthetic intuition — and
// the second review showed the covered name glyphs stay legible through
// those 3% once the frame is enlarged. Privacy semantics beat aesthetics:
// solid means alpha 1.0, exactly, and no caller may pass anything else.
// (blur remains what the schema says it is: an explicitly chosen style that
// keeps context and knowingly leaks shape.)
export const maskStyleCss = ({ ink, radiusPx, blurPx }) => `.mask { position: absolute; z-index: 2; }
      .mask.solid { background: ${rgba(ink, 1)}; border-radius: ${radiusPx}px; }
      .mask.blur { backdrop-filter: blur(${blurPx}px); background: ${rgba(ink, 0.12)}; border-radius: ${radiusPx}px; }`;

// The one way mask regions become markup. Percent-positioned so they must be
// placed inside the SAME container the footage transforms in — any zoom or
// drift then moves footage and cover together. A mask that is a sibling of a
// scaling video stays put while the content moves and leaks what it covered.
export const maskMarkup = (masks, idPrefix) => masks.map((m, i) =>
  `<div class="mask ${m.style}" id="${idPrefix}-${i}" style="left: ${r3(m.x * 100)}%; top: ${r3(m.y * 100)}%; width: ${r3(m.w * 100)}%; height: ${r3(m.h * 100)}%;"></div>`).join('');
