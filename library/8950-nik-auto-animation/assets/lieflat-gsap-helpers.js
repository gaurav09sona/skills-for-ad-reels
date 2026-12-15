/*
  Nik-auto animation adapter for Lieflat Charts motion grammar.
  Source reference: https://github.com/larashero3-dotcom/lieflat-charts
  Lieflat Charts is available under PolyForm Noncommercial 1.0.0.
  See THIRD_PARTY_NOTICES.md for attribution and licensing details.
*/
(function (global) {
  "use strict";

  const requireGsap = () => {
    if (!global.gsap) throw new Error("Lieflat helpers require GSAP");
    return global.gsap;
  };
  const nodes = (targets) => requireGsap().utils.toArray(targets);
  const rnd = (i, k) => Math.abs(((i * 73856093) ^ (k * 19349663)) % 1000) / 1000;
  const clamp01 = (value) => Math.max(0, Math.min(1, value));

  function addDots(timeline, targets, at = 0, options = {}) {
    const { duration = 0.5, stagger = 0.012, ease = "power4.out" } = options;
    timeline.from(targets, {
      opacity: 0, scale: 0, transformOrigin: "center",
      duration, stagger, ease
    }, at);
    return timeline;
  }

  function addBars(timeline, targets, at = 0, options = {}) {
    const {
      duration = 0.75, stagger = 0.1, ease = "power4.out",
      origin = "center bottom", axis = "y"
    } = options;
    const from = axis === "x" ? { scaleX: 0 } : { scaleY: 0 };
    timeline.from(targets, {
      ...from, opacity: 0, transformOrigin: origin,
      duration, stagger, ease
    }, at);
    return timeline;
  }

  function addPathDraw(timeline, targets, at = 0, options = {}) {
    const { duration = 1.1, stagger = 0.018, ease = "power2.inOut" } = options;
    nodes(targets).forEach((pathNode, index) => {
      const length = Math.max(1, pathNode.getTotalLength());
      timeline.fromTo(pathNode, {
        strokeDasharray: length,
        strokeDashoffset: length
      }, {
        strokeDashoffset: 0,
        duration,
        ease,
        immediateRender: false
      }, Number(at) + index * stagger);
    });
    return timeline;
  }

  function addCounter(timeline, target, from, to, at = 0, options = {}) {
    const node = typeof target === "string" ? document.querySelector(target) : target;
    if (!node) throw new Error("Counter target not found");
    const {
      duration = 1.2,
      ease = "power4.out",
      format = (value) => Math.round(value).toLocaleString()
    } = options;
    const state = { value: from };
    const render = () => { node.textContent = format(state.value); };
    render();
    timeline.to(state, {
      value: to, duration, ease, onStart: render, onUpdate: render, onComplete: render
    }, at);
    return timeline;
  }

  function addPointLayout(timeline, targets, layout, at = 0, options = {}) {
    const { duration = 0.9, ease = "power2.inOut", stagger = 0 } = options;
    timeline.to(targets, {
      attr: {
        cx(index, element) {
          return layout[element.dataset.key]?.x ?? element.getAttribute("cx");
        },
        cy(index, element) {
          return layout[element.dataset.key]?.y ?? element.getAttribute("cy");
        },
        r(index, element) {
          return layout[element.dataset.key]?.r ?? element.getAttribute("r");
        }
      },
      duration, ease, stagger
    }, at);
    return timeline;
  }

  function interpolateFrames(frames, progress) {
    if (!Array.isArray(frames) || frames.length < 2) throw new Error("At least two frames are required");
    const scaled = clamp01(progress) * (frames.length - 1);
    const left = Math.min(frames.length - 2, Math.floor(scaled));
    const mix = scaled - left;
    const a = frames[left];
    const b = frames[left + 1];
    const values = {};
    const keys = new Set([...Object.keys(a.values), ...Object.keys(b.values)]);
    const rankMap = (row) => new Map(
      Object.entries(row.values)
        .sort((x, y) => y[1] - x[1])
        .map(([key], index) => [key, index])
    );
    const rankA = rankMap(a);
    const rankB = rankMap(b);
    const ranks = {};
    for (const key of keys) {
      const av = Number(a.values[key] ?? 0);
      const bv = Number(b.values[key] ?? av);
      values[key] = av + (bv - av) * mix;
      const ar = rankA.get(key) ?? keys.size - 1;
      const br = rankB.get(key) ?? ar;
      ranks[key] = ar + (br - ar) * mix;
    }
    return { label: mix < 0.5 ? a.label : b.label, values, ranks };
  }

  function addBarRace(timeline, config) {
    const {
      groups, frames, at = 0, duration = 4,
      x = 360, y = 360, width = 1240, rowHeight = 118,
      valueFormat = (value) => Math.round(value).toLocaleString()
    } = config;
    const shades = config.shades || [
      "#1C1C1A", "#4A4944", "#6A6963", "#8F8E88",
      "#B0AFA9", "#C6C5BF", "#D8D7D1"
    ];
    const groupNodes = nodes(groups);
    const periodNode = config.period
      ? (typeof config.period === "string" ? document.querySelector(config.period) : config.period)
      : null;
    const state = { progress: 0 };
    const render = () => {
      const frame = interpolateFrames(frames, state.progress);
      const order = Object.entries(frame.values).sort((a, b) => b[1] - a[1]);
      const max = Math.max(1, ...order.map(([, value]) => value));
      const ranks = new Map(order.map(([key], index) => [key, index]));
      for (const group of groupNodes) {
        const key = group.dataset.key;
        const value = Number(frame.values[key] ?? 0);
        const rank = ranks.get(key) ?? order.length;
        const bar = group.querySelector("[data-role='bar']");
        const valueNode = group.querySelector("[data-role='value']");
        const smoothRank = frame.ranks[key] ?? rank;
        const barWidth = Math.max(0, value / max * width);
        group.setAttribute("transform", `translate(${x} ${y + smoothRank * rowHeight})`);
        if (bar) {
          bar.setAttribute("width", String(barWidth));
          bar.setAttribute("fill", shades[Math.min(shades.length - 1, rank)]);
        }
        if (valueNode) {
          valueNode.setAttribute("x", String(barWidth + 24));
          valueNode.textContent = valueFormat(value);
        }
      }
      if (periodNode) periodNode.textContent = frame.label;
    };
    render();
    timeline.to(state, {
      progress: 1, duration, ease: "none",
      onStart: render, onUpdate: render, onComplete: render
    }, at);
    return timeline;
  }

  function deterministicSeries(count, seed = 1, start = 64, volatility = 9, floor = 0, ceiling = Infinity) {
    const values = [];
    let value = start;
    for (let index = 0; index < count; index += 1) {
      value = Math.max(floor, Math.min(ceiling, value + (rnd(index + 1, seed) - 0.48) * volatility));
      values.push(value);
    }
    return values;
  }

  global.NIK_LIEFLAT = {
    rnd,
    addDots,
    addBars,
    addPathDraw,
    addCounter,
    addPointLayout,
    interpolateFrames,
    addBarRace,
    deterministicSeries
  };
})(window);
