// tooltip.js — one shared floating tooltip for d3 views (the "hover a node, read its
// attributes" idiom from Distill's graph-description figure). Vega charts get tooltips
// for free from charts.js; this brings the same detail-on-hover to GraphView /
// MatrixView / TokenStrip / any hand-built d3 marks.
//
// Direct use:
//   import { getTip } from './tooltip.js';
//   const tip = getTip(d3);
//   sel.on('mouseenter', (e, d) => tip.show(e, `<b>${d.name}</b><br>degree ${d.deg}`))
//      .on('mousemove',  (e)    => tip.move(e))
//      .on('mouseleave', ()     => tip.hide());
//
// Or just pass `tooltip: (d) => html` to GraphView / MatrixView — they wire it up.
// One singleton element per page; safe to call getTip() from many views.

import { tokens } from './figure-kit.js';

let tip = null;

export function getTip(d3) {
  if (tip && document.body.contains(tip.el.node())) return tip;

  const el = d3.select('body').append('div')
    .attr('class', 'fig-tooltip')
    .style('position', 'fixed')
    .style('z-index', 1000)
    .style('pointer-events', 'none')
    .style('opacity', 0)
    .style('max-width', '260px')
    .style('padding', '6px 10px')
    .style('background', '#fff')
    .style('border', `1px solid ${tokens.grid}`)
    .style('border-radius', '6px')
    .style('box-shadow', '0 2px 8px rgba(0,0,0,0.12)')
    .style('font-family', tokens.font)
    .style('font-size', '12px')
    .style('line-height', '1.45')
    .style('color', tokens.ink);

  const place = (event) => {
    const pad = 12;
    const r = el.node().getBoundingClientRect();
    // flip to the left/top of the cursor near the viewport edge
    let x = event.clientX + pad, y = event.clientY + pad;
    if (x + r.width > window.innerWidth - 4) x = event.clientX - r.width - pad;
    if (y + r.height > window.innerHeight - 4) y = event.clientY - r.height - pad;
    el.style('left', x + 'px').style('top', y + 'px');
  };

  tip = {
    el,
    show(event, html) {
      if (html == null || html === '') return this.hide();
      el.html(html).style('opacity', 1);
      place(event);
      return tip;
    },
    move(event) { if (+el.style('opacity') > 0) place(event); return tip; },
    hide() { el.style('opacity', 0); return tip; },
  };
  return tip;
}
