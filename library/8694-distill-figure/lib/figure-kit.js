// figure-kit.js — core helpers for Distill-style interactive figures (d3 v7, zero-build ESM).
//
// Provides: design tokens, deterministic RNG, a small d3-jetpack-compatible ergonomics
// layer (.at / .st / .translate / .appendMany / conventions), and layout helpers.
//
// Why this file exists: the original Distill GNN repo leans heavily on d3-jetpack
// (`.at()`, `.st()`, `.appendMany`, `d3.conventions`) which DO NOT EXIST in d3 v7.
// We re-implement the small useful subset here so figure code reads like the originals
// while running on a modern, CDN-importable d3.

// ---------------------------------------------------------------------------
// Design tokens — a restrained, Distill-flavored palette. Use these everywhere
// instead of ad-hoc hex so every figure feels like part of one family.
// ---------------------------------------------------------------------------
export const tokens = {
  bg:        'rgb(255, 254, 247)',   // warm paper background (Distill chart bg)
  ink:       '#2a2a2a',              // primary text / strokes
  inkSoft:   '#6b6b6b',              // secondary text
  grid:      '#d9d9d9',              // faint gridlines / matrix borders
  blue:      '#2b8cbe',              // primary accent
  blueDark:  '#08589e',             // emphasis / hover accent
  blueSoft:  'rgb(179, 201, 204)',  // muted fill (CIRC_FILL_BL)
  red:       'rgb(241, 85, 85)',    // CIRC_FILL_RD
  yellow:    '#edc949',             // warm highlight
  // categorical scheme (d3 schemeDark2-ish) for nodes/series
  cat: ['#1b9e77', '#d95f02', '#7570b3', '#e7298a', '#66a61e', '#e6ab02', '#a6761d', '#666666'],
  font:      "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif",
  mono:      "'SF Mono', 'Roboto Mono', Menlo, Consolas, monospace",
};

export const color = (i) => tokens.cat[i % tokens.cat.length];

// ---------------------------------------------------------------------------
// Deterministic RNG — reproducible figures => stable screenshots in the
// render/critique loop. Seed once; same seed => same picture, forever.
// ---------------------------------------------------------------------------
export function makeRng(seed = 0x9e3779b9) {
  let s = seed >>> 0;
  const next = () => {
    // mulberry32
    s |= 0; s = (s + 0x6D2B79F5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  next.int = (n) => Math.floor(next() * n);
  next.pick = (arr) => arr[next.int(arr.length)];
  next.range = (n) => Array.from({ length: n }, () => next());
  return next;
}

// ---------------------------------------------------------------------------
// Small utilities mirrored from the original utils.ts
// ---------------------------------------------------------------------------
export const range = (n) => Array.from({ length: n }, (_, i) => i);
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

export function oneSwap(a, rng = Math.random) {
  const i = Math.floor(rng() * a.length);
  const j = Math.floor(rng() * a.length);
  [a[i], a[j]] = [a[j], a[i]];
  return a;
}

// ---------------------------------------------------------------------------
// d3-jetpack ergonomics for d3 v7. Call installKit(d3) ONCE after importing d3.
// Adds to the selection prototype:
//   .at({attr: val | fn})        -> set many attributes
//   .st({prop: val | fn})        -> set many styles (camelCase ok; px auto-added)
//   .translate([x,y] | (d)=>...) -> transform: translate(...)
//   .appendMany(tag, data)       -> data-join + append in one call
// Returns d3 for chaining.
// ---------------------------------------------------------------------------
const PX_PROPS = new Set([
  'width', 'height', 'top', 'left', 'right', 'bottom', 'fontSize', 'borderRadius',
  'margin', 'padding', 'gap', 'strokeWidth',
]);
const camelToKebab = (s) => s.replace(/[A-Z]/g, (m) => '-' + m.toLowerCase());

export function installKit(d3) {
  const proto = d3.selection.prototype;
  if (proto.__kitInstalled) return d3;
  proto.__kitInstalled = true;

  proto.at = function (obj) {
    for (const k in obj) this.attr(camelToKebab(k), obj[k]);
    return this;
  };
  proto.st = function (obj) {
    for (const k in obj) {
      const v = obj[k];
      const wrap = (val) =>
        typeof val === 'number' && PX_PROPS.has(k) ? val + 'px' : val;
      this.style(camelToKebab(k), typeof v === 'function' ? (d, i, n) => wrap(v(d, i, n)) : wrap(v));
    }
    return this;
  };
  proto.translate = function (xy) {
    const f = typeof xy === 'function' ? xy : () => xy;
    return this.attr('transform', (d, i, n) => {
      const p = f(d, i, n);
      return `translate(${p[0]},${p[1]})`;
    });
  };
  proto.appendMany = function (tag, data) {
    return this.selectAll(tag.split('.')[0])
      .data(data)
      .join(tag.split('.')[0])
      .classed(tag.split('.').slice(1).join(' '), tag.includes('.'));
  };
  return d3;
}

// ---------------------------------------------------------------------------
// conventions(d3, opts) — responsive SVG with margins, à la d3.conventions.
// Uses viewBox so the figure scales fluidly to its container width.
// Returns { svg, g, width, height, totalWidth, totalHeight, x, y } where
// width/height are the inner (plot) dimensions.
// ---------------------------------------------------------------------------
export function conventions(d3, {
  sel,
  totalWidth = 720,
  totalHeight = 420,
  margin = { top: 20, right: 20, bottom: 30, left: 40 },
} = {}) {
  const width = totalWidth - margin.left - margin.right;
  const height = totalHeight - margin.top - margin.bottom;

  const svg = sel.append('svg')
    .attr('viewBox', `0 0 ${totalWidth} ${totalHeight}`)
    .attr('width', '100%')
    .style('max-width', totalWidth + 'px')
    .style('height', 'auto')
    .style('display', 'block')
    .style('overflow', 'visible')
    .style('font-family', tokens.font);

  const g = svg.append('g')
    .attr('transform', `translate(${margin.left},${margin.top})`);

  return {
    svg, g, width, height, totalWidth, totalHeight, margin,
    x: d3.scaleLinear().range([0, width]),
    y: d3.scaleLinear().range([height, 0]),
  };
}

// Resolve a target into a d3 selection (accepts selector string, element, or selection).
export function resolve(d3, target) {
  if (typeof target === 'string') return d3.select(target);
  if (target && target.node) return target;        // already a selection
  return d3.select(target);                          // element
}
