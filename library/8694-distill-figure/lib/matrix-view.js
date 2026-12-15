// matrix-view.js — adjacency matrix / heatmap renderer with row+column labels and
// linked hover (generalized from shuffle.ts + text-as-graph.ts makeAdjMat).
//
//   const mv = new MatrixView(d3, { sel:'#fig', store, rowLabels, colLabels });
//   mv.setData(values2d);                      // number[][] OR boolean[][]
//   mv.setData(values2d, {domain:[0,1]});      // continuous heatmap
//
// Hovering a cell sets store {cell:[r,c]} AND {node:r}/{node:c}, so a matrix and a
// graph/text view light up together. `colorScale` optional; defaults to blue ramp
// for numbers, blue/white for booleans.

import { tokens, conventions } from './figure-kit.js';
import { getTip } from './tooltip.js';

export class MatrixView {
  constructor(d3, { sel, store = null, rowLabels = [], colLabels = [],
                    cell = 26, labelGap = 6, colorScale = null, diagLabels = false,
                    tooltip = null } = {}) {
    this.d3 = d3; this.store = store; this.cell = cell; this.labelGap = labelGap;
    this.rowLabels = rowLabels; this.colLabels = colLabels; this.colorScale = colorScale;
    // tooltip: ({r, c, v}) => html string — floating detail card on cell hover.
    this.tooltip = tooltip;
    // diagLabels: place node labels ON the diagonal (the permutation-matrix idiom from
    // Distill's shuffle figure) instead of as rotated top + side headers.
    this.diagLabels = diagLabels;
    this.root = (typeof sel === 'string' ? d3.select(sel) : sel);
    if (store) store.subscribe(() => this.paint());
  }

  setData(values, { domain } = {}) {
    this.values = values;
    const d3 = this.d3;
    const n = values.length, m = values[0].length;
    if (!this.colorScale) {
      const flat = values.flat();
      const isBool = flat.every((v) => v === true || v === false || v === 0 || v === 1);
      if (isBool) this.colorScale = (v) => (v ? tokens.blue : '#fff');
      else {
        const dom = domain || [Math.min(...flat), Math.max(...flat)];
        const lin = d3.scaleLinear().domain(dom).range([0, 1]);
        this.colorScale = (v) => d3.interpolateBlues(lin(v));
      }
    }
    // label margins
    const lblLen = (arr) => Math.max(0, ...arr.map((s) => String(s).length)) * 6.5 + this.labelGap;
    const left = this.diagLabels ? 4 : lblLen(this.rowLabels.length ? this.rowLabels : []) + 8;
    const top = this.diagLabels ? 4 : lblLen(this.colLabels.length ? this.colLabels : []) + 8;
    this.root.selectAll('*').remove();
    const c = conventions(d3, {
      sel: this.root,
      totalWidth: m * this.cell + left + 8,
      totalHeight: n * this.cell + top + 8,
      margin: { top, right: 8, bottom: 8, left },
    });
    this.c = c; this.n = n; this.m = m;
    this.render();
  }

  render() {
    const { d3, c, cell } = this;
    const cells = [];
    this.values.forEach((row, r) => row.forEach((v, col) => cells.push({ r, c: col, v })));

    this.cellSel = c.g.selectAll('rect.cell').data(cells).join('rect')
      .attr('class', 'cell')
      .attr('x', (d) => d.c * cell).attr('y', (d) => d.r * cell)
      .attr('width', cell - 1).attr('height', cell - 1)
      .attr('stroke', tokens.grid).attr('stroke-width', 0.5)
      .style('cursor', (this.store || this.tooltip) ? 'pointer' : 'default');

    if (this.store || this.tooltip) {
      const { store } = this;
      const tip = this.tooltip ? getTip(d3) : null;
      this.cellSel
        .on('mouseenter', (e, d) => {
          if (store) store.setHover({ cell: [d.r, d.c], node: d.r, col: d.c });
          if (tip) tip.show(e, this.tooltip(d));
        })
        .on('mousemove', (e) => { if (tip) tip.move(e); })
        .on('mouseleave', () => {
          if (store) store.clearHover();
          if (tip) tip.hide();
        });
    }

    if (this.diagLabels) {
      // labels sit on the diagonal cells (rowLabels === colLabels === node order)
      c.g.selectAll('text.diag').data(this.rowLabels).join('text').attr('class', 'diag')
        .attr('x', (d, i) => i * cell + cell / 2).attr('y', (d, i) => i * cell + cell / 2)
        .attr('dy', '0.34em').attr('text-anchor', 'middle')
        .attr('font-size', Math.min(13, cell * 0.5)).attr('font-family', tokens.font)
        .attr('fill', tokens.ink).attr('pointer-events', 'none').text((d) => d);
    } else {
      // column labels (rotated) + row labels
      c.g.selectAll('text.col').data(this.colLabels).join('text').attr('class', 'col')
        .attr('transform', (d, i) => `translate(${i * cell + cell / 2 - 4},${-this.labelGap}) rotate(-90)`)
        .attr('font-size', 11).attr('font-family', tokens.font).attr('fill', tokens.inkSoft).text((d) => d);
      c.g.selectAll('text.row').data(this.rowLabels).join('text').attr('class', 'row')
        .attr('x', -this.labelGap).attr('y', (d, i) => i * cell + cell / 2)
        .attr('dy', '0.34em').attr('text-anchor', 'end')
        .attr('font-size', 11).attr('font-family', tokens.font).attr('fill', tokens.inkSoft).text((d) => d);
    }

    this.paint();
  }

  paint() {
    if (!this.cellSel) return;
    const st = this.store ? this.store.state : { hover: null };
    const h = st.hover || {};
    const hr = h.cell ? h.cell[0] : (h.node != null ? h.node : null);
    const hc = h.cell ? h.cell[1] : (h.col != null ? h.col : null);
    this.cellSel
      .attr('fill', (d) => this.colorScale(d.v))
      .attr('stroke', (d) => (d.r === hr && d.c === hc) ? tokens.blueDark : tokens.grid)
      .attr('stroke-width', (d) => (d.r === hr && d.c === hc) ? 2.5 : 0.5)
      .attr('opacity', (d) => {
        if (hr == null && hc == null) return 1;
        return (d.r === hr || d.c === hc) ? 1 : 0.45;
      });
    this.c.g.selectAll('text.col').attr('font-weight', (d, i) => i === hc ? 700 : 400)
      .attr('fill', (d, i) => i === hc ? tokens.ink : tokens.inkSoft);
    this.c.g.selectAll('text.row').attr('font-weight', (d, i) => i === hr ? 700 : 400)
      .attr('fill', (d, i) => i === hr ? tokens.ink : tokens.inkSoft);
  }
}
