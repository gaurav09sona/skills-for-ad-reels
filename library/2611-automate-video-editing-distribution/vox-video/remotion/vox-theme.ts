/**
 * Vox design tokens — mirrors references/design-tokens.md (v0.1 PROPOSAL).
 * The style contract's "One system" law (§0): never hardcode a colour, font,
 * or duration in a scene file. If a value is missing here, add it here first.
 */
import { FONT_FAMILIES } from './fonts';

export const COLORS = {
  paper: '#F4ECD8',
  paperBright: '#FBF6EA',
  ink: '#1C1A17',
  inkSoft: '#5A554C',
  accentYellow: '#FFD21E',
  accentRed: '#D0311E',
  bgTintBlack: '#232120',
} as const;

/**
 * Family names come from ./fonts, which reads them back off the loader — a
 * hand-typed family that doesn't match the registered one falls back silently
 * (e.g. 'Source Serif 4' is registered as 'Source Serif Four').
 */
export const FONTS = {
  /** our voice — statements, stats, labels. NEVER tilted. */
  sans: `'${FONT_FAMILIES.sans}', '${FONT_FAMILIES.sansAlt}', sans-serif`,
  sansWeight: 800,
  /** quoted voice — quotes, archival */
  serif: `'${FONT_FAMILIES.serif}', Georgia, serif`,
  serifWeight: 600,
  /** metadata — dates, file numbers, coordinates */
  mono: `'${FONT_FAMILIES.mono}', 'SF Mono', monospace`,
  monoWeight: 500,
} as const;

/** All durations in frames, assuming 30fps base. Scale with fps/30 if needed. */
export const TIMING = {
  elementIn: 16, // 12–20f window (§5 corrected: fast elements, slow cameras)
  highlighter: 10, // 8–12f
  barStagger: 3, // 2–4f
  punchSec: 0.5, // 0.4–0.6s, ease in AND out
  boilFps: 12, // hand-drawn jitter rate
  tiltMaxDeg: 3, // evidence only; type never tilts
  ambientDriftPct: 1.5, // 1–2% linear over the full hold
  parallax: { bg: 1.02, fg: 1.05 },
} as const;

/**
 * Layer 3 Gesture — chalk line quality (§4, §7b).
 *
 * The hand's deviation is LOW FREQUENCY. Per-vertex random offsets read as a
 * jagged polygon, not as a drawn line, so the wobble is a sum of a few
 * harmonics around the stroke instead. Roughness lives in RoughEdge; this is
 * the geometry and the pigment.
 */
export const GESTURE = {
  /** chalk never lays down flat colour */
  strokeOpacity: 0.86,
  /** RoughEdge alpha breakup — pigment skipping the low spots in the paper */
  tooth: 0.45,
  /** soft dust halo the stick leaves either side of the line */
  dust: { widthMul: 2.6, opacity: 0.16, blurPx: 5 },
  /** hand wobble as radius fraction, per harmonic. Sum = max deviation (~2.4%) */
  wobble: { h1: 0.013, h2: 0.007, h3: 0.0035 },
  /** a hand-drawn ellipse is tilted and a little uneven — statically, not per frame */
  lopsided: { deg: 2.5, pct: 0.03 },
  /** the hand pulls out slightly coming round, so the stroke is a shallow spiral */
  spiral: 0.012,
  /** underline geometry, in px */
  stroke: { bowPx: 3, wobblePx: 1.6, overshoot: 0.02 },
} as const;

export const TEXTURE = {
  grainOpacity: 0.13,
  paperGrainStrength: 0.12,
  halftone: {
    newsprint: { cell: 4.2, angle: 15, contrast: 1.35 },
    accent: { cell: 4.6, angle: 22, contrast: 1.5 },
  },
} as const;

export const SHADOWS = {
  /** hard, short, no blur — evidence sits ON the page */
  evidence: '6px 8px 0 rgba(28,26,23,0.18)',
  /** soft, down-right, low opacity — paper cutouts (§7c) */
  cutout: 'drop-shadow(4px 6px 6px rgba(28,26,23,0.30))',
} as const;

/** 12-col grid @1920 — PROPOSED, see design-tokens.md open questions */
export const GRID = {
  margin: 96,
  gutter: 24,
  cols: 12,
} as const;

export const VOX = { COLORS, FONTS, TIMING, GESTURE, TEXTURE, SHADOWS, GRID } as const;
