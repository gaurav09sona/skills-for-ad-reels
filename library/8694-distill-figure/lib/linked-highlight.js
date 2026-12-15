// linked-highlight.js — the single most important interaction in Distill figures:
// hover/select one representation and ALL linked views light up together
// (e.g. text <-> adjacency matrix <-> graph in the original text-as-graph.ts).
//
// Usage:
//   const store = createHighlightStore();
//   store.subscribe(({hover, select}) => { /* re-paint a view */ });
//   store.setHover({node: 3});   // or null to clear
//   store.toggleSelect({node: 3});
//
// The payload shape is up to you — pass whatever identifies the focused thing
// (e.g. {node}, {edge:[i,j]}, {cell:[r,c]}, {series}). Views compare against it.

export function createHighlightStore() {
  const listeners = new Set();
  const state = { hover: null, select: null };

  const emit = () => listeners.forEach((fn) => fn(state, store));

  const store = {
    get state() { return state; },
    subscribe(fn) { listeners.add(fn); fn(state, store); return () => listeners.delete(fn); },
    setHover(v) {
      if (sameRef(state.hover, v)) return;
      state.hover = v; emit();
    },
    clearHover() { store.setHover(null); },
    setSelect(v) { state.select = v; emit(); },
    toggleSelect(v) {
      state.select = sameRef(state.select, v) ? null : v;
      emit();
    },
  };
  return store;
}

// Shallow structural compare so setHover({node:3}) twice doesn't re-emit.
function sameRef(a, b) {
  if (a === b) return true;
  if (!a || !b || typeof a !== 'object' || typeof b !== 'object') return false;
  const ka = Object.keys(a), kb = Object.keys(b);
  if (ka.length !== kb.length) return false;
  return ka.every((k) => JSON.stringify(a[k]) === JSON.stringify(b[k]));
}

// Convenience: is `target` the currently hovered/selected thing for key `k`?
export function matches(state, k, value) {
  const h = state.hover && state.hover[k];
  const s = state.select && state.select[k];
  const eq = (x) => JSON.stringify(x) === JSON.stringify(value);
  return { hover: h !== undefined && eq(h), select: s !== undefined && eq(s) };
}
