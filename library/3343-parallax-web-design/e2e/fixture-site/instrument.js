// Test instrumentation loaded BEFORE any module code runs (classic script).
// Counts concurrent requestAnimationFrame callbacks and concurrent frame
// fetches so the e2e suite can assert the scheduler and loader budgets.
(() => {
  let rafPending = 0;
  window.__maxRafPending = 0;
  const origRaf = window.requestAnimationFrame.bind(window);
  const origCancel = window.cancelAnimationFrame.bind(window);
  const live = new Set();
  window.requestAnimationFrame = (cb) => {
    rafPending++;
    window.__maxRafPending = Math.max(window.__maxRafPending, rafPending);
    const id = origRaf((t) => {
      rafPending--;
      live.delete(id);
      cb(t);
    });
    live.add(id);
    return id;
  };
  window.cancelAnimationFrame = (id) => {
    if (live.delete(id)) rafPending--;
    origCancel(id);
  };

  const isFrameUrl = (u) => /frames\/(desktop|mobile)\//.test(String(u)) || /missing-desktop\//.test(String(u));
  let fetchInflight = 0;
  window.__maxFrameFetch = 0;
  window.__frameRequests = 0;
  const origFetch = window.fetch.bind(window);
  window.fetch = async (url, opts) => {
    const frame = isFrameUrl(url);
    if (frame) {
      window.__frameRequests++;
      fetchInflight++;
      window.__maxFrameFetch = Math.max(window.__maxFrameFetch, fetchInflight);
    }
    try {
      return await origFetch(url, opts);
    } finally {
      if (frame) fetchInflight--;
    }
  };

  // CLS + long-task observers for the performance-budget tests.
  window.__cls = 0;
  window.__maxLongTask = 0;
  try {
    new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        if (!entry.hadRecentInput) window.__cls += entry.value;
      }
    }).observe({ type: "layout-shift", buffered: true });
  } catch { /* unsupported */ }
  try {
    new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        window.__maxLongTask = Math.max(window.__maxLongTask, entry.duration);
      }
    }).observe({ type: "longtask", buffered: true });
  } catch { /* unsupported */ }
})();
