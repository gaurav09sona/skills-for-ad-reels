// graph-view.js — node/edge graph renderer (generalized from utils.makeGraph +
// shuffle.ts / text-as-graph.ts). Lays out nodes (circular by default or supplied
// positions), draws edges + labeled nodes, and wires hover into a highlight store.
//
//   import { GraphView } from './graph-view.js';
//   const gv = new GraphView(d3, { sel: '#fig', store, totalWidth: 300, totalHeight: 300 });
//   gv.setData({ nodes: [{id:0,label:'A'}, ...], links: [{source:0,target:1}, ...] });
//
// `store` is an optional createHighlightStore() — hovering a node sets {node:id},
// and the view repaints itself to reflect external hover/select too.

import { tokens, color, conventions } from './figure-kit.js';
import { getTip } from './tooltip.js';

export class GraphView {
  constructor(d3, { sel, store = null, totalWidth = 300, totalHeight = 300,
                    radius = 13, directed = false, labels = true,
                    edgeColor = tokens.inkSoft, force = false, draggable = null,
                    charge = -300, linkDistance = 40, onNodeClick = null,
                    tooltip = null, settle = false } = {}) {
    this.d3 = d3; this.store = store; this.directed = directed; this.radius = radius;
    this.labels = labels; this.edgeColor = edgeColor;
    // tooltip: (node) => html string — shows a floating detail card on hover.
    this.tooltip = tooltip;
    // settle = compute the force layout synchronously (300 ticks) before first paint:
    // deterministic resting state for screenshots, no settle-in wobble. Drag still works.
    this.settle = settle;
    // force = run a d3-force layout (nodes find their own positions); draggable defaults
    // to true when force is on. onNodeClick overrides the default click→toggleSelect.
    this.force = force; this.draggable = draggable == null ? !!force : draggable;
    this.charge = charge; this.linkDistance = linkDistance; this.onNodeClick = onNodeClick;
    const root = (typeof sel === 'string' ? d3.select(sel) : sel);
    const c = conventions(d3, { sel: root, totalWidth, totalHeight,
                                margin: { top: radius + 4, right: radius + 4, bottom: radius + 4, left: radius + 4 } });
    this.c = c;
    if (directed) addArrowMarker(d3, c.svg);
    this.gEdges = c.g.append('g').attr('class', 'edges');
    this.gNodes = c.g.append('g').attr('class', 'nodes');
    if (store) store.subscribe(() => this.paint());
  }

  setData({ nodes, links }) {
    const { c } = this;
    // Circular layout if x/y not provided.
    nodes.forEach((n, i) => {
      if (n.x == null) {
        const a = (i / nodes.length) * 2 * Math.PI - Math.PI / 2;
        n.x = c.width / 2 + Math.cos(a) * (c.width / 2 - this.radius * 1.5);
        n.y = c.height / 2 + Math.sin(a) * (c.height / 2 - this.radius * 1.5);
      }
    });
    const byId = new Map(nodes.map((n) => [n.id, n]));
    links.forEach((l) => { l._s = byId.get(l.source); l._t = byId.get(l.target); });
    this.nodes = nodes; this.links = links.filter((l) => l._s && l._t);
    this.render();
    if (this.force) this._startForce();
  }

  _startForce() {
    const { d3, c } = this;
    if (this.simulation) this.simulation.stop();
    this.simulation = d3.forceSimulation(this.nodes)
      .force('charge', d3.forceManyBody().strength(this.charge))
      .force('link', d3.forceLink(this.links).id((d) => d.id).distance(this.linkDistance))
      .force('x', d3.forceX(c.width / 2))
      .force('y', d3.forceY(c.height / 2))
      .on('tick', () => this._ticked());
    if (this.settle) {
      this.simulation.stop();
      this.simulation.tick(300);
      this._ticked();
    }
    if (this.draggable) this._attachDrag();
  }

  _ticked() {
    this.nodeG.attr('transform', (n) => `translate(${n.x},${n.y})`);
    this.edgeSel
      .attr('x1', (l) => l.source.x).attr('y1', (l) => l.source.y)
      .attr('x2', (l) => l.target.x).attr('y2', (l) => l.target.y);
  }

  _attachDrag() {
    const { d3 } = this, sim = this.simulation;
    this.nodeG.call(d3.drag()
      .on('start', (e, d) => { if (!e.active) sim.alphaTarget(0.2).restart(); d.fx = d.x; d.fy = d.y; })
      .on('drag', (e, d) => { d.fx = e.x; d.fy = e.y; })
      .on('end', (e, d) => { if (!e.active) sim.alphaTarget(0); d.fx = null; d.fy = null; }));
  }

  render() {
    const { d3, radius } = this;
    this.edgeSel = this.gEdges.selectAll('line').data(this.links).join('line')
      .attr('x1', (l) => l._s.x).attr('y1', (l) => l._s.y)
      .attr('x2', (l) => l._t.x).attr('y2', (l) => l._t.y)
      .attr('stroke', this.edgeColor).attr('stroke-width', 1.5)
      .attr('marker-end', this.directed ? 'url(#gv-arrow)' : null);

    const g = this.gNodes.selectAll('g.node').data(this.nodes, (n) => n.id).join((enter) => {
      const ge = enter.append('g').attr('class', 'node').style('cursor', 'pointer');
      ge.append('circle').attr('r', radius).attr('stroke', tokens.ink).attr('stroke-width', 1.5);
      ge.append('text').attr('text-anchor', 'middle').attr('dy', '0.34em')
        .attr('font-size', radius).attr('font-family', tokens.font).attr('pointer-events', 'none');
      return ge;
    });
    g.attr('transform', (n) => `translate(${n.x},${n.y})`);
    // Shrink label font so multi-char labels fit inside the node (or hide labels).
    g.select('text')
      .text((n) => this.labels ? (n.label ?? n.id) : '')
      .attr('font-size', (n) => {
        const len = String(n.label ?? n.id).length;
        return Math.max(8, Math.min(radius, (2 * radius - 4) / (len * 0.6)));
      });
    this.nodeG = g;

    const { store } = this;
    const tip = this.tooltip ? getTip(this.d3) : null;
    g.on('mouseenter', (e, n) => {
       if (store) store.setHover({ node: n.id });
       if (tip) tip.show(e, this.tooltip(n));
     })
     .on('mousemove', (e) => { if (tip) tip.move(e); })
     .on('mouseleave', () => {
       if (store) store.clearHover();
       if (tip) tip.hide();
     })
     .on('click', (e, n) => {
       if (this.onNodeClick) this.onNodeClick(n, e);
       else if (store) store.toggleSelect({ node: n.id });
     });
    this.paint();
  }

  paint() {
    if (!this.nodeG) return;
    const st = this.store ? this.store.state : { hover: null, select: null };
    const hov = st.hover && st.hover.node;
    const sel = st.select && st.select.node;
    // d3.forceLink replaces link.source/target ids with node objects — always
    // compare by id so hover emphasis works in both static and force layouts.
    const idOf = (v) => (v && typeof v === 'object') ? v.id : v;
    const touches = (l) => idOf(l.source) === hov || idOf(l.target) === hov;
    const neigh = new Set();
    if (hov != null) this.links.forEach((l) => {
      if (idOf(l.source) === hov) neigh.add(idOf(l.target));
      if (idOf(l.target) === hov) neigh.add(idOf(l.source));
    });

    this.nodeG.select('circle')
      .attr('fill', (n) => n.color || (n.group != null ? color(n.group) : tokens.blueSoft))
      .attr('stroke', (n) => (n.id === hov || n.id === sel) ? tokens.blueDark : (n.stroke || tokens.ink))
      .attr('stroke-width', (n) => (n.id === hov || n.id === sel) ? 3 : 1.5)
      .attr('opacity', (n) => (hov == null || n.id === hov || neigh.has(n.id)) ? 1 : 0.35);

    this.edgeSel
      .attr('stroke', (l) => touches(l) ? tokens.blueDark : tokens.inkSoft)
      .attr('stroke-width', (l) => touches(l) ? 2.5 : 1.5)
      .attr('opacity', (l) => (hov == null || touches(l)) ? 1 : 0.2);
  }
}

function addArrowMarker(d3, svg) {
  svg.append('defs').append('marker')
    .attr('id', 'gv-arrow').attr('viewBox', '0 -5 10 10')
    .attr('refX', 18).attr('refY', 0).attr('markerWidth', 6).attr('markerHeight', 6)
    .attr('orient', 'auto')
    .append('path').attr('d', 'M0,-5L10,0L0,5').attr('fill', tokens.inkSoft);
}
