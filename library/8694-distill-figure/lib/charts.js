// charts.js — Vega-Lite wrapper for statistical panels (scatter / box / line / bar).
// INTERACTIVE BY DEFAULT: tooltips, hover emphasis, click-to-select, legend highlight,
// and optional interval brushing — plus callbacks so selections drive the rest of the page.
//
// Requires vega, vega-lite, vega-embed on the page (use the explicit /build/ URLs from
// templates/figure.html — the bare `npm/vega@5` URL 400s).
//
//   scatter(d3, { sel, data, x:'x', y:'y', color:'group',
//                 tooltipFields:['name'],          // extra fields in the tooltip
//                 zoom:true, onZoom:(domains)=>..., // drag=pan, wheel=zoom (vs brush)
//                 brush:true, onBrush:(sel)=>...,  // drag to select a region
//                 onClick:(datum)=>..., onHover:(datum|null)=>... });
//   line(d3,    { sel, data, x:'step', y:'loss', color:'run' });  // curves/time series
//   bar(d3,     { sel, data, x:'method', y:'accuracy' });
//   boxplot(d3, { sel, data, x:'arch', y:'score' });
//   spec(d3,    { sel, spec, onClick, onHover, onBrush });  // raw Vega-Lite + handlers
//
// All helpers return the vega-embed result promise (await it for `.view`).

import { tokens } from './figure-kit.js';

const THEME = {
  background: 'transparent',
  font: tokens.font,
  axis: { labelColor: tokens.inkSoft, titleColor: tokens.ink, gridColor: '#eee', domainColor: tokens.grid },
  view: { stroke: 'transparent' },
  range: { category: tokens.cat },
};

async function embed(sel, spec, { onBrush, onClick, onHover, onZoom } = {}) {
  const el = (typeof sel === 'string' ? document.querySelector(sel) : (sel.node ? sel.node() : sel));
  if (!window.vegaEmbed || !window.vega) {
    el.innerHTML = `<div style="font-family:${tokens.font};color:${tokens.red};padding:8px">
      Vega not loaded. Use the explicit build URLs in &lt;head&gt; (the bare
      <code>npm/vega@5</code> URL 400s):<br>
      &lt;script src="https://cdn.jsdelivr.net/npm/vega@5/build/vega.min.js"&gt;&lt;/script&gt;<br>
      &lt;script src="https://cdn.jsdelivr.net/npm/vega-lite@5/build/vega-lite.min.js"&gt;&lt;/script&gt;<br>
      &lt;script src="https://cdn.jsdelivr.net/npm/vega-embed@6/build/vega-embed.min.js"&gt;&lt;/script&gt;</div>`;
    return null;
  }
  // Resolve width:'container' to a measured pixel width. A flex/grid panel with no
  // intrinsic content can collapse to 0 (→ a 0-wide chart); fall back to a default.
  const fixWidth = (sp) => {
    if (sp.width == null || sp.width === 'container') {
      const measured = Math.round(el.getBoundingClientRect().width || el.clientWidth || 0);
      sp.width = measured > 60 ? measured : 360;
    }
  };
  const s = { config: THEME, ...spec };
  if (!s.hconcat && !s.vconcat && !s.concat) fixWidth(s);

  const result = await window.vegaEmbed(el, s, { actions: false, renderer: 'svg', tooltip: true });
  const view = result && result.view;
  if (view) {
    if (onBrush) {
      try { view.addSignalListener('brush', (n, v) => onBrush(v)); } catch (e) {}
    }
    if (onZoom) {
      // 'grid' is the scales-bound interval; its signal carries the visible {x,y} domains
      try { view.addSignalListener('grid', (n, v) => onZoom(v)); } catch (e) {}
    }
    if (onClick) view.addEventListener('click', (e, item) => { if (item && item.datum) onClick(item.datum); });
    if (onHover) view.addEventListener('mouseover', (e, item) => onHover(item && item.datum ? item.datum : null));
  }
  return result;
}

// Build the tooltip channel from the obvious fields plus any extras.
function tooltipFor(x, y, color, extra = []) {
  const t = [{ field: x, type: 'quantitative' }, { field: y, type: 'quantitative' }];
  if (color) t.push({ field: color, type: 'nominal' });
  extra.forEach((f) => t.push({ field: f }));
  return t;
}

export function scatter(d3, { sel, data, x = 'x', y = 'y', color = null,
                              brush = false, zoom = false, width = 'container', height = 320,
                              logX = false, logY = false, xTitle = null, yTitle = null,
                              tooltipFields = [], legendHighlight = true, size = 70,
                              onBrush, onClick, onHover, onZoom } = {}) {
  // zoom (drag-to-pan + wheel-to-zoom) and brush (drag-to-select) both use drag, so they
  // are mutually exclusive. Zoom wins if both are asked for.
  if (zoom) brush = false;
  const enc = {
    x: { field: x, type: 'quantitative', scale: logX ? { type: 'log' } : { zero: false },
         ...(xTitle ? { title: xTitle } : {}) },
    y: { field: y, type: 'quantitative', scale: logY ? { type: 'log' } : { zero: false },
         ...(yTitle ? { title: yTitle } : {}) },
    tooltip: tooltipFor(x, y, color, tooltipFields),
  };
  if (color) enc.color = { field: color, type: 'nominal', legend: { orient: 'right' } };

  const params = [{ name: 'hover', select: { type: 'point', on: 'pointerover', clear: 'pointerout' } }];
  if (zoom) params.push({ name: 'grid', select: { type: 'interval', encodings: ['x', 'y'] }, bind: 'scales' });
  if (brush) params.push({ name: 'brush', select: { type: 'interval' } });
  const useLegend = legendHighlight && color;
  if (useLegend) params.push({ name: 'legSel', select: { type: 'point', fields: [color] }, bind: 'legend' });

  // opacity: brushed/legend-selected points stay solid, others fade
  const ops = [];
  if (brush) ops.push({ param: 'brush', value: 0.9 });
  if (useLegend) ops.push({ param: 'legSel', value: 0.85 });
  enc.opacity = ops.length ? { condition: ops, value: 0.12 } : { value: 0.78 };
  // hover: enlarge the pointed-at mark
  enc.size = { condition: { param: 'hover', empty: false, value: size * 2.2 }, value: size };

  const spec = { width, height, data: { values: data },
    mark: { type: 'circle' }, params, encoding: enc };
  return embed(sel, spec, { onBrush, onClick, onHover, onZoom });
}

// Multi-series line chart (training curves, time series, scaling laws). Interactive
// by default: hover any vertex → it enlarges + tooltip; legend click isolates a series.
export function line(d3, { sel, data, x = 'x', y = 'y', color = null,
                           width = 'container', height = 300,
                           logX = false, logY = false, xTitle = null, yTitle = null,
                           xType = 'quantitative', interpolate = 'monotone',
                           tooltipFields = [], legendHighlight = true,
                           colorDomain = null, colorRange = null,
                           onClick, onHover } = {}) {
  const encXY = {
    x: { field: x, type: xType, scale: logX ? { type: 'log' } : { zero: false },
         ...(xTitle ? { title: xTitle } : {}) },
    y: { field: y, type: 'quantitative', scale: logY ? { type: 'log' } : { zero: false },
         ...(yTitle ? { title: yTitle } : {}) },
  };
  // colorDomain/colorRange pin series colors (e.g. to match linked d3-view node colors)
  const colorEnc = color ? { field: color, type: 'nominal', legend: { orient: 'right' },
    ...(colorDomain || colorRange
      ? { scale: { ...(colorDomain ? { domain: colorDomain } : {}), ...(colorRange ? { range: colorRange } : {}) } }
      : {}) } : undefined;

  const params = [{ name: 'hover', select: { type: 'point', on: 'pointerover', nearest: true, clear: 'pointerout' } }];
  const useLegend = legendHighlight && color;
  if (useLegend) params.push({ name: 'legSel', select: { type: 'point', fields: [color] }, bind: 'legend' });
  const seriesOpacity = useLegend
    ? { condition: { param: 'legSel', value: 1 }, value: 0.15 }
    : { value: 1 };

  const spec = {
    width, height, data: { values: data },
    encoding: { ...encXY, ...(colorEnc ? { color: colorEnc } : {}) },
    layer: [
      { mark: { type: 'line', interpolate, strokeWidth: 2 },
        encoding: { opacity: seriesOpacity } },
      // vertex dots carry the tooltip + hover emphasis (circle => .mark-symbol,
      // which probe.py targets)
      { params,
        mark: { type: 'circle' },
        encoding: {
          size: { condition: { param: 'hover', empty: false, value: 180 }, value: 40 },
          opacity: seriesOpacity,
          tooltip: tooltipFor(x, y, color, tooltipFields),
        } },
    ],
  };
  return embed(sel, spec, { onClick, onHover });
}

// Bar chart / categorical comparison. Tooltips + hover emphasis by default.
export function bar(d3, { sel, data, x = 'label', y = 'value', color = null,
                          horizontal = false, width = 'container', height = 300,
                          xTitle = null, yTitle = null, sort = null,
                          colorDomain = null, colorRange = null, legend = true,
                          tooltipFields = [], onClick, onHover } = {}) {
  // xTitle/yTitle: '' hides the axis title (Vega needs an explicit null)
  const cat = { field: x, type: 'nominal', ...(sort ? { sort } : {}),
                ...(xTitle != null ? { title: xTitle || null } : {}),
                axis: { labelAngle: horizontal ? 0 : -30 } };
  const qty = { field: y, type: 'quantitative',
                ...(yTitle != null ? { title: yTitle || null } : {}) };
  const enc = horizontal ? { y: cat, x: qty } : { x: cat, y: qty };
  enc.tooltip = [{ field: x, type: 'nominal' }, { field: y, type: 'quantitative' },
                 ...tooltipFields.map((f) => ({ field: f }))];
  // colorDomain/colorRange pin bar colors (e.g. to match a linked d3 view), like line()
  enc.color = color
    ? { field: color, type: 'nominal', legend: legend ? { orient: 'right' } : null,
        ...(colorDomain || colorRange
          ? { scale: { ...(colorDomain ? { domain: colorDomain } : {}), ...(colorRange ? { range: colorRange } : {}) } }
          : {}) }
    : { value: tokens.blue };
  enc.opacity = { condition: { param: 'hover', empty: false, value: 1 }, value: 0.82 };
  const spec = {
    width, height, data: { values: data },
    params: [{ name: 'hover', select: { type: 'point', on: 'pointerover', clear: 'pointerout' } }],
    mark: { type: 'bar', cornerRadiusEnd: 2 },
    encoding: enc,
  };
  return embed(sel, spec, { onClick, onHover });
}

export function boxplot(d3, { sel, data, x = 'group', y = 'value',
                             width = 'container', height = 320, onClick } = {}) {
  const spec = {
    width, height, data: { values: data },
    mark: { type: 'boxplot', extent: 'min-max', size: 26 },
    encoding: {
      x: { field: x, type: 'nominal', axis: { labelAngle: -30 } },
      y: { field: y, type: 'quantitative', scale: { zero: false } },
      color: { field: x, type: 'nominal', legend: null },
      tooltip: [{ field: x, type: 'nominal' }, { field: y, type: 'quantitative', aggregate: 'median' }],
    },
  };
  return embed(sel, spec, { onClick });
}

export function spec(d3, { sel, spec, onBrush, onClick, onHover, onZoom } = {}) {
  return embed(sel, spec, { onBrush, onClick, onHover, onZoom });
}
