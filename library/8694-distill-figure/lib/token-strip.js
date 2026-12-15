// token-strip.js — a row of word/token "pills" sized to their text, optionally joined
// by arrows, with linked hover. This is the recurring "text as a sequence of boxes"
// idiom from Distill's text-as-graph (and reused by attention figures). Pairs naturally
// with matrix-view.js (a token strip + its adjacency/attention matrix) and
// editable-input.js (type → rebuild the strip).
//
//   const strip = new TokenStrip(d3, { sel:'#fig', store, arrow:true });
//   strip.setData(['Graphs','are','all','around','us']);
//
// Hovering pill i sets store {node:i}; the strip also repaints to reflect external
// hover/select (e.g. from a linked matrix, which sets {node:row, col:col}).

import { tokens, makeRng } from './figure-kit.js';

const hashStr = (s) => { let h = 2166136261; for (const c of s) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; };

export class TokenStrip {
  constructor(d3, { sel, store = null, arrow = true, fontSize = 22, height = 46,
                    pad = 14, gap = 30, fill = null, mono = true } = {}) {
    this.d3 = d3; this.store = store; this.arrow = arrow; this.fontSize = fontSize;
    this.height = height; this.pad = pad; this.gap = gap; this.fill = fill; this.mono = mono;
    this.root = (typeof sel === 'string' ? d3.select(sel) : sel);
    if (store) store.subscribe(() => this.paint());
  }

  // seeded yellow (varying lightness, à la the original) unless a fill is given
  _fill(word) {
    if (this.fill) return typeof this.fill === 'function' ? this.fill(word) : this.fill;
    const r = makeRng(hashStr(word.toLowerCase()));
    return `hsl(49, 100%, ${Math.round(52 + r() * 34)}%)`;
  }

  setData(words) {
    const d3 = this.d3;
    this.words = words.map((w, i) => ({ word: w, i }));
    const font = this.mono ? tokens.mono : tokens.font;
    this.root.selectAll('*').remove();

    // temp svg to measure text widths
    const svg = this.root.append('svg').style('display', 'block').style('margin', '0 auto')
      .style('overflow', 'visible').attr('font-family', font);
    const meas = svg.append('g').attr('opacity', 0);
    this.words.forEach((d) => {
      const t = meas.append('text').attr('font-size', this.fontSize).text(d.word);
      d.tw = Math.max(this.fontSize * 0.6, t.node().getComputedTextLength());
      d.w = d.tw + this.pad * 2;
    });
    meas.remove();

    // layout left→right
    let x = 0;
    this.words.forEach((d) => { d.x = x; x += d.w + (this.arrow ? this.gap : 8); });
    const totalW = x - (this.arrow ? this.gap : 8) + 2;
    const H = this.height + 8;
    svg.attr('viewBox', `0 0 ${Math.max(totalW, 1)} ${H}`)
      .attr('width', '100%').style('max-width', totalW + 'px').style('height', 'auto');
    this.cy = 4 + this.height / 2;

    if (this.arrow) addArrow(d3, svg);

    // arrows between consecutive pills
    this.arrowSel = svg.append('g').selectAll('line')
      .data(this.arrow ? this.words.slice(0, -1) : []).join('line')
      .attr('x1', (d) => d.x + d.w + 3).attr('x2', (d, i) => this.words[i + 1].x - 5)
      .attr('y1', this.cy).attr('y2', this.cy)
      .attr('stroke', tokens.blue).attr('stroke-width', 1.5).attr('marker-end', 'url(#ts-arrow)');

    // pills
    const g = svg.selectAll('g.pill').data(this.words).join('g').attr('class', 'pill')
      .style('cursor', this.store ? 'pointer' : 'default');
    g.append('rect').attr('x', (d) => d.x).attr('y', 4)
      .attr('width', (d) => d.w).attr('height', this.height).attr('rx', 10)
      .attr('fill', (d) => this._fill(d.word)).attr('stroke', tokens.ink).attr('stroke-width', 1.3);
    g.append('text').attr('x', (d) => d.x + d.w / 2).attr('y', this.cy).attr('dy', '0.34em')
      .attr('text-anchor', 'middle').attr('font-family', font).attr('font-size', this.fontSize)
      .attr('fill', tokens.ink).attr('pointer-events', 'none').text((d) => d.word);

    if (this.store) {
      const { store } = this;
      // {node,col} both = the token index, so a linked matrix lights up the full
      // row+column cross for this token (matches Distill's text-as-graph behavior).
      g.on('mouseenter', (e, d) => store.setHover({ node: d.i, col: d.i }))
       .on('mouseleave', () => store.clearHover());
    }
    this.pillG = g;
    this.paint();
  }

  paint() {
    if (!this.pillG) return;
    const st = this.store ? this.store.state : { hover: null, select: null };
    const h = st.hover || {}, s = st.select || {};
    const hot = new Set([h.node, h.col, s.node].filter((v) => v != null));
    this.pillG.select('rect')
      .attr('stroke', (d) => hot.has(d.i) ? tokens.blueDark : tokens.ink)
      .attr('stroke-width', (d) => hot.has(d.i) ? 3 : 1.3);
    this.pillG.select('text').attr('font-weight', (d) => hot.has(d.i) ? 700 : 400);
    // emphasize the arrow on the hovered super/sub-diagonal edge
    const r = h.node, c = h.col;
    this.arrowSel
      .attr('stroke', (d) => (r != null && c != null && Math.min(r, c) === d.i && Math.abs(r - c) === 1) ? tokens.blueDark : tokens.blue)
      .attr('stroke-width', (d) => (r != null && c != null && Math.min(r, c) === d.i && Math.abs(r - c) === 1) ? 3.5 : 1.5);
  }
}

function addArrow(d3, svg) {
  svg.append('defs').append('marker').attr('id', 'ts-arrow')
    .attr('viewBox', '0 -5 10 10').attr('refX', 8).attr('refY', 0)
    .attr('markerWidth', 7).attr('markerHeight', 7).attr('orient', 'auto')
    .append('path').attr('d', 'M0,-5L10,0L0,5').attr('fill', tokens.blue);
}
