// connectors.js — draw lines/arrows BETWEEN elements that live in different sub-views,
// even when those sub-views are CSS-transformed (3D perspective, scale, rotate).
//
// It adds one overlay SVG over a container and draws into it using each target's
// on-screen position (getBoundingClientRect), so connectors line up with the projected
// geometry. This is the Distill "trace information across panels/layers" idiom
// (e.g. the layerwise-trace receptive-field cascade).
//
//   const cx = new ConnectorLayer(d3, { container: '#fig' });
//   cx.draw(elA, elB, { dashed:true, animate:true });   // elA/elB are DOM nodes
//   cx.clear();                                          // remove all connectors
//
// Because it measures live screen positions, call draw() at interaction time (not once
// at setup). Re-measure after layout changes.

import { tokens } from './figure-kit.js';

export class ConnectorLayer {
  constructor(d3, { container, zIndex = 5 } = {}) {
    this.d3 = d3;
    this.container = (typeof container === 'string' ? d3.select(container) : container);
    const node = this.container.node();
    if (getComputedStyle(node).position === 'static') this.container.style('position', 'relative');
    this.svg = this.container.append('svg')
      .attr('class', 'connector-layer')
      .style('position', 'absolute').style('top', 0).style('left', 0)
      .style('width', '100%').style('height', '100%')
      .style('pointer-events', 'none').style('overflow', 'visible')
      .style('z-index', zIndex);
    // arrowhead for optional directed connectors
    this.svg.append('defs').append('marker')
      .attr('id', 'cx-arrow').attr('viewBox', '0 -5 10 10').attr('refX', 8).attr('refY', 0)
      .attr('markerWidth', 6).attr('markerHeight', 6).attr('orient', 'auto')
      .append('path').attr('d', 'M0,-5L10,0L0,5').attr('fill', tokens.ink);
  }

  // center of a DOM element in the container's coordinate space
  center(el) {
    const r = el.getBoundingClientRect();
    const c = this.container.node().getBoundingClientRect();
    return { x: r.left + r.width / 2 - c.left, y: r.top + r.height / 2 - c.top };
  }

  draw(fromEl, toEl, { dashed = false, color = tokens.ink, width = 1,
                       opacity = 0.9, arrow = false, animate = false, duration = 800 } = {}) {
    if (!fromEl || !toEl) return null;
    const p1 = this.center(fromEl), p2 = this.center(toEl);
    const line = this.svg.append('line')
      .attr('x1', p1.x).attr('y1', p1.y)
      .attr('stroke', color).attr('stroke-width', width).attr('stroke-opacity', opacity)
      .attr('marker-end', arrow ? 'url(#cx-arrow)' : null);
    if (dashed) line.attr('stroke-dasharray', '2,3');
    if (animate) {
      line.attr('x2', p1.x).attr('y2', p1.y)
        .transition().duration(duration).ease(this.d3.easeCubicOut)
        .attr('x2', p2.x).attr('y2', p2.y);
    } else {
      line.attr('x2', p2.x).attr('y2', p2.y);
    }
    return line;
  }

  clear() { this.svg.selectAll('line').remove(); }
}
