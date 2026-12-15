// plot-view.js — continuous XY plot: the workhorse for "math" figures (loss
// landscapes, posteriors, phase portraits, supply-demand curves). Fills the gap the
// discrete components (graph/matrix/token) and Vega stats charts don't cover:
// continuous functions/fields with DIRECT MANIPULATION on the canvas.
//
//   const pv = new PlotView(d3, { sel:'#fig', xDomain:[-2,2], yDomain:[-1,1],
//     f: (x,y) => x*x + 20*y*y,          // optional: renders filled contours
//     onClick: (x,y) => restart(x,y),    // click anywhere (data coords)
//     readout: (x,y,v) => `f = ${v.toFixed(2)}` });  // hover tooltip on the canvas
//
//   pv.line('mean', pts, { color, width, dash });     // pts: [{x,y}]
//   pv.band('ci', pts, { color, opacity });           // pts: [{x,lo,hi}]
//   pv.points('obs', pts, { r, color, tooltip:(d)=>html, onClick:(d)=>… });
//   pv.remove('ci');
//
// Overlays are keyed by id (call again with the same id to update), drawn in call
// order, and clipped to the plot area. Interactive points get class "node" and the
// canvas hit-rect gets data-probe, so tools/probe.py drives both automatically.

import { tokens, conventions } from './figure-kit.js';
import { getTip } from './tooltip.js';

let uid = 0;

export class PlotView {
  constructor(d3, { sel, totalWidth = 520, totalHeight = 330, margin = null,
                    xDomain = [0, 1], yDomain = [0, 1], f = null,
                    resolution = 110, levels = 12, filled = true,
                    onClick = null, readout = null } = {}) {
    this.d3 = d3; this.f = f; this.levels = levels; this.filled = filled;
    this.onClick = onClick; this.readout = readout; this.resolution = resolution;
    const root = (typeof sel === 'string' ? d3.select(sel) : sel);
    const c = this.c = conventions(d3, { sel: root, totalWidth, totalHeight,
      margin: margin || { top: 8, right: 10, bottom: 28, left: 38 } });
    this.x = c.x.domain(xDomain);
    this.y = c.y.domain(yDomain);

    const clip = `pv-clip-${++uid}`;
    c.svg.append('defs').append('clipPath').attr('id', clip)
      .append('rect').attr('width', c.width).attr('height', c.height);
    this.gField = c.g.append('g').attr('clip-path', `url(#${clip})`);

    c.g.append('g').attr('transform', `translate(0,${c.height})`)
      .call(d3.axisBottom(this.x).ticks(6).tickSize(3)).call(styleAxis);
    c.g.append('g').call(d3.axisLeft(this.y).ticks(5).tickSize(3)).call(styleAxis);

    // hit-rect BELOW the overlays: dots keep their own pointer events, empty
    // canvas falls through to here
    const hit = c.g.append('rect').attr('width', c.width).attr('height', c.height)
      .attr('fill', 'transparent').attr('data-probe', '')
      .style('cursor', onClick ? 'crosshair' : 'default');
    const tip = readout ? getTip(d3) : null;
    const toData = (e) => {
      const [px, py] = d3.pointer(e, hit.node());
      return [this.x.invert(px), this.y.invert(py)];
    };
    hit.on('mousemove', (e) => {
        if (!tip) return;
        const [dx, dy] = toData(e);
        tip.show(e, this.readout(dx, dy, this.f ? this.f(dx, dy) : null));
      })
      .on('mouseleave', () => tip && tip.hide())
      .on('click', (e) => {
        if (!this.onClick) return;
        const [dx, dy] = toData(e);
        this.onClick(dx, dy);
      });

    this.gOverlay = c.g.append('g').attr('clip-path', `url(#${clip})`);
    this._layers = new Map();

    if (f) this.renderField();
  }

  // filled contour rendering of f over the current domains
  renderField() {
    const { d3, c } = this;
    const nx = this.resolution, ny = Math.max(20, Math.round(nx * c.height / c.width));
    const [x0, x1] = this.x.domain(), [y0, y1] = this.y.domain();
    const values = new Float64Array(nx * ny);
    let vmin = Infinity, vmax = -Infinity;
    for (let j = 0; j < ny; j++) {
      for (let i = 0; i < nx; i++) {
        // sample row-major from the TOP so grid y matches screen y (no flip needed)
        const v = this.f(x0 + (i + 0.5) / nx * (x1 - x0), y1 - (j + 0.5) / ny * (y1 - y0));
        values[j * nx + i] = v;
        if (v < vmin) vmin = v; if (v > vmax) vmax = v;
      }
    }
    const contours = d3.contours().size([nx, ny]).thresholds(this.levels)(values);
    const proj = d3.geoTransform({
      point(px, py) { this.stream.point(px * c.width / nx, py * c.height / ny); },
    });
    const geo = d3.geoPath(proj);
    const t = d3.scaleSqrt().domain([vmin, vmax]).range([0.05, 0.72]);
    this.gField.selectAll('path').data(contours).join('path')
      .attr('d', geo)
      .attr('fill', this.filled ? (d) => d3.interpolateBlues(t(d.value)) : 'none')
      .attr('stroke', this.filled ? 'rgba(255,255,255,0.55)' : tokens.grid)
      .attr('stroke-width', 0.7);
  }

  _layer(id) {
    if (!this._layers.has(id)) this._layers.set(id, this.gOverlay.append('g'));
    return this._layers.get(id);
  }

  line(id, pts, { color = tokens.blueDark, width = 2, dash = null, opacity = 1 } = {}) {
    const line = this.d3.line().x((d) => this.x(d.x)).y((d) => this.y(d.y));
    return this._layer(id).selectAll('path').data([pts]).join('path')
      .attr('d', line).attr('fill', 'none')
      .attr('stroke', color).attr('stroke-width', width).attr('stroke-opacity', opacity)
      .attr('stroke-dasharray', dash)
      .attr('stroke-linejoin', 'round').attr('stroke-linecap', 'round');
  }

  band(id, pts, { color = tokens.blueSoft, opacity = 0.4 } = {}) {
    const area = this.d3.area().x((d) => this.x(d.x))
      .y0((d) => this.y(d.lo)).y1((d) => this.y(d.hi));
    return this._layer(id).selectAll('path').data([pts]).join('path')
      .attr('d', area).attr('fill', color).attr('fill-opacity', opacity).attr('stroke', 'none');
  }

  points(id, pts, { r = 4, color = tokens.ink, stroke = '#fff',
                    tooltip = null, onClick = null } = {}) {
    const tip = tooltip ? getTip(this.d3) : null;
    const d3 = this.d3;
    return this._layer(id).selectAll('circle').data(pts).join('circle')
      .attr('class', 'node')
      .attr('cx', (d) => this.x(d.x)).attr('cy', (d) => this.y(d.y))
      .attr('r', r).attr('fill', color).attr('stroke', stroke).attr('stroke-width', 1.2)
      .style('cursor', (tooltip || onClick) ? 'pointer' : null)
      .on('mouseenter', function (e, d) {
        d3.select(this).attr('r', r * 1.5);
        if (tip) tip.show(e, tooltip(d));
      })
      .on('mousemove', (e) => tip && tip.move(e))
      .on('mouseleave', function () {
        d3.select(this).attr('r', r);
        if (tip) tip.hide();
      })
      .on('click', (e, d) => {
        if (!onClick) return;
        e.stopPropagation();   // don't fall through to the canvas onClick
        onClick(d);
      });
  }

  remove(id) {
    const g = this._layers.get(id);
    if (g) { g.remove(); this._layers.delete(id); }
  }
}

function styleAxis(g) {
  g.selectAll('text').attr('fill', tokens.inkSoft).attr('font-size', 10);
  g.selectAll('line').attr('stroke', tokens.grid);
  g.select('.domain').attr('stroke', tokens.grid);
}
