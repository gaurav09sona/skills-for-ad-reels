// annotate.js — curved "swoopy" annotation arrows + text labels, the touch that
// makes Distill figures feel hand-guided (inspired by Adam Pearce's swoopy-drag,
// MIT). Pure d3 v7, no external dep. Annotations point a label at a target point.
//
//   annotate(d3, svgOrG, [
//     { text: 'message passing', x: 120, y: 40, tx: 200, ty: 110 },  // label@(x,y) -> target(tx,ty)
//     { text: 'aggregate', x: 30, y: 200, tx: 95, ty: 150, curve: -0.4 },
//   ]);
//
// x,y = label anchor; tx,ty = arrow target; curve = bend amount (- left / + right).
// Returns the group selection so callers can restyle. Multi-line text via '\n'.

import { tokens } from './figure-kit.js';

export function annotate(d3, target, items = [], {
  color = tokens.ink, fontSize = 12, dy = 0,
} = {}) {
  const g = target.append('g').attr('class', 'annotations').attr('fill', color);
  // arrowhead marker (once per svg root)
  const node = target.node();
  const svgEl = node && (node.ownerSVGElement || (node.tagName === 'svg' ? node : null));
  const svg = svgEl ? d3.select(svgEl) : null;
  if (svg && svg.select('#annot-arrow').empty()) {
    (svg.select('defs').empty() ? svg.append('defs') : svg.select('defs'))
      .append('marker').attr('id', 'annot-arrow')
      .attr('viewBox', '0 -5 10 10').attr('refX', 8).attr('refY', 0)
      .attr('markerWidth', 6).attr('markerHeight', 6).attr('orient', 'auto')
      .append('path').attr('d', 'M0,-5L10,0L0,5').attr('fill', color);
  }

  items.forEach((a) => {
    const curve = a.curve ?? 0.25;
    // control point: midpoint pushed perpendicular to the label->target line
    const mx = (a.x + a.tx) / 2, my = (a.y + a.ty) / 2;
    const dx = a.tx - a.x, dyy = a.ty - a.y;
    const cx = mx - dyy * curve, cy = my + dx * curve;
    g.append('path')
      .attr('d', `M${a.x},${a.y} Q${cx},${cy} ${a.tx},${a.ty}`)
      .attr('fill', 'none').attr('stroke', color).attr('stroke-width', 1.2)
      .attr('marker-end', 'url(#annot-arrow)').attr('opacity', 0.8);

    const t = g.append('text')
      .attr('x', a.x).attr('y', a.y + dy)
      .attr('text-anchor', a.anchor || (a.tx > a.x ? 'end' : 'start'))
      .attr('font-family', tokens.font).attr('font-size', a.fontSize || fontSize)
      .attr('font-style', 'italic').attr('fill', color);
    String(a.text).split('\n').forEach((line, i) => {
      t.append('tspan').attr('x', a.x).attr('dy', i === 0 ? '-0.4em' : '1.1em').text(line);
    });
  });
  return g;
}
