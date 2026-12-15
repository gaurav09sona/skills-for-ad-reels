import { seededRandom } from './motion';

/**
 * Surface stocks (§2). "They almost never use solid colors — everything is
 * mapped to a texture", and textures are sourced deliberately, "like a chef
 * picking the right ingredient". These are the stocks to pick from.
 *
 * All deterministic: seeded PRNG or a fixed feTurbulence seed, no Math.random,
 * so the same seed renders the same fibre every time.
 *
 *  fibre   — short random fibres. Neutral cartridge paper. (the original)
 *  laid    — laid + chain lines. Archival, letterpress, official document.
 *  kraft   — coarse flecks and inclusions. Recycled board, zine, samizdat.
 *  canvas  — woven crosshatch. Book cloth, board backing.
 *  mottle  — soft cloudy density variation. Aged stock, foxing, damp.
 *  crumple — streaky anisotropic creasing. Paper that has been folded.
 */
export type SurfaceTexture =
  | 'fibre'
  | 'laid'
  | 'kraft'
  | 'canvas'
  | 'mottle'
  | 'crumple';

/** The two that are built from an SVG filter rather than a repeating tile. */
export const FILTER_TEXTURES: SurfaceTexture[] = ['mottle', 'crumple'];

const svgUrl = (size: number, body: string) =>
  `data:image/svg+xml;utf8,${encodeURIComponent(
    `<svg xmlns="http://www.w3.org/2000/svg" width="${size}" height="${size}">${body}</svg>`,
  )}`;

/**
 * Deterministic paper fibre noise as an inline SVG data URL.
 *
 * Same algorithm the Surface layer uses for the page (§2), exposed so objects
 * lying ON the page can carry their own stock. A document with no texture of
 * its own reads as a screenshot pasted onto paper rather than a clipping cut
 * out of it — "they almost never use solid colors, everything is mapped to a
 * texture" applies to the evidence too, not just the background.
 */
export const paperNoiseUrl = (seed: number, size = 256, count = 900): string => {
  const rnd = seededRandom(seed);
  let rects = '';
  for (let i = 0; i < count; i++) {
    const x = (rnd() * size).toFixed(1);
    const y = (rnd() * size).toFixed(1);
    const w = (0.6 + rnd() * 1.8).toFixed(1);
    const h = (0.4 + rnd() * 0.9).toFixed(1);
    const o = (rnd() * 0.5).toFixed(2);
    const dark = rnd() > 0.5;
    rects += `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${
      dark ? '#000' : '#fff'
    }" opacity="${o}"/>`;
  }
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${size}" height="${size}">${rects}</svg>`;
  return `data:image/svg+xml;utf8,${encodeURIComponent(svg)}`;
};

/** Laid paper: fine laid lines close together, chain lines far apart. */
export const laidUrl = (seed: number, size = 288): string => {
  const rnd = seededRandom(seed);
  let b = '';
  for (let y = 0; y < size; y += 3) {
    const o = (0.1 + rnd() * 0.16).toFixed(2);
    b += `<rect x="0" y="${y}" width="${size}" height="1" fill="#000" opacity="${o}"/>`;
  }
  for (let x = 0; x < size; x += 48) {
    const o = (0.16 + rnd() * 0.1).toFixed(2);
    b += `<rect x="${x}" y="0" width="1.6" height="${size}" fill="#000" opacity="${o}"/>`;
  }
  return svgUrl(size, b);
};

/** Kraft / recycled board: coarse flecks plus the odd dark inclusion. */
export const kraftUrl = (seed: number, size = 256): string => {
  const rnd = seededRandom(seed);
  let b = '';
  for (let i = 0; i < 520; i++) {
    const x = (rnd() * size).toFixed(1);
    const y = (rnd() * size).toFixed(1);
    const r = (0.5 + rnd() * 2.4).toFixed(2);
    const o = (rnd() * 0.55).toFixed(2);
    b += `<ellipse cx="${x}" cy="${y}" rx="${r}" ry="${(+r * (0.5 + rnd())).toFixed(
      2,
    )}" fill="${rnd() > 0.42 ? '#000' : '#fff'}" opacity="${o}"/>`;
  }
  // inclusions — the visible bits of pulp that make it read as recycled
  for (let i = 0; i < 22; i++) {
    const x = (rnd() * size).toFixed(1);
    const y = (rnd() * size).toFixed(1);
    const w = (2 + rnd() * 7).toFixed(1);
    b += `<rect x="${x}" y="${y}" width="${w}" height="${(0.8 + rnd() * 1.4).toFixed(
      1,
    )}" fill="#000" opacity="${(0.3 + rnd() * 0.35).toFixed(2)}" transform="rotate(${(
      rnd() * 180
    ).toFixed(0)} ${x} ${y})"/>`;
  }
  return svgUrl(size, b);
};

/** Book cloth: a woven crosshatch with enough wobble to avoid a moiré grid. */
export const canvasUrl = (seed: number, size = 240): string => {
  const rnd = seededRandom(seed);
  let b = '';
  for (let y = 0; y < size; y += 4) {
    const o = (0.12 + rnd() * 0.2).toFixed(2);
    b += `<rect x="0" y="${y + (rnd() * 0.6).toFixed(2)}" width="${size}" height="1.7" fill="#000" opacity="${o}"/>`;
  }
  for (let x = 0; x < size; x += 4) {
    const o = (0.1 + rnd() * 0.18).toFixed(2);
    b += `<rect x="${x + (rnd() * 0.6).toFixed(2)}" y="0" width="1.7" height="${size}" fill="#000" opacity="${o}"/>`;
  }
  return svgUrl(size, b);
};

/**
 * feTurbulence parameters for the two filter-driven stocks.
 *
 * `slope`/`intercept` are the §2 note in practice: strength comes from a CURVE
 * on the texture's luminance, not from dialling opacity down — the remap keeps
 * the tint clean instead of muddying it.
 */
export const TURBULENCE: Record<
  'mottle' | 'crumple',
  { baseFrequency: string; numOctaves: number; slope: number; intercept: number }
> = {
  mottle: { baseFrequency: '0.008', numOctaves: 3, slope: 0.34, intercept: 0.66 },
  // anisotropic: stretched along x, so the noise reads as creases, not clouds
  crumple: { baseFrequency: '0.003 0.02', numOctaves: 2, slope: 0.4, intercept: 0.6 },
};

/**
 * A torn-paper outline as an SVG path, for clip-path.
 *
 * §4's edge treatment applied to a physical object: the perimeter is walked and
 * every point pushed in or out by a seeded amount, so the card reads as
 * scissors-cut rather than die-cut. Unlike a hand-drawn MARK this does not boil
 * — a piece of paper does not get redrawn each frame, so the seed is fixed and
 * the edge holds still.
 */
export const roughRectPath = (
  w: number,
  h: number,
  amp: number,
  seed: number,
  step = 26,
): string => {
  const rnd = seededRandom(seed);
  const pts: Array<[number, number]> = [];
  const jig = () => (rnd() * 2 - 1) * amp;

  const nx = Math.max(2, Math.round(w / step));
  const ny = Math.max(2, Math.round(h / step));

  for (let i = 0; i < nx; i++) pts.push([(i / nx) * w, jig()]);
  for (let i = 0; i < ny; i++) pts.push([w + jig(), (i / ny) * h]);
  for (let i = nx; i > 0; i--) pts.push([(i / nx) * w, h + jig()]);
  for (let i = ny; i > 0; i--) pts.push([jig(), (i / ny) * h]);

  return (
    pts
      .map((p, i) => `${i === 0 ? 'M' : 'L'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`)
      .join(' ') + ' Z'
  );
};
