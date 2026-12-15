/** Reusable reconstruction, no framework dependency. Returns component-owned cleanup.
 * Call after critical hero images are ready. Use a fixed seed for reproducible QA;
 * MoMo's observed bubble implementation used Math.random instead.
 */
const instances = new WeakMap();
export function mountMomoCampaign(root, { seed = 31415, bubbleCount = 15 } = {}) {
  instances.get(root)?.();
  let disposed = false;
  let observer;
  const created = [];
  const running = new Set();
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  const reveals = [...root.querySelectorAll('[data-momo-reveal]')];
  const originalEnhanced = root.getAttribute('data-momo-enhanced');
  const originalPaused = root.getAttribute('data-momo-paused');
  const revealedBefore = reveals.map(el => [el, el.getAttribute('data-momo-revealed')]);
  const restore = (el, name, value) => value === null ? el.removeAttribute(name) : el.setAttribute(name, value);
  function reset() {
    observer?.disconnect();
    observer = undefined;
    running.forEach(animation => animation.cancel());
    running.clear();
    created.splice(0).forEach(node => node.remove());
    revealedBefore.forEach(([el, value]) => restore(el, 'data-momo-revealed', value));
  }
  function visibility() { root.dataset.momoPaused = String(document.visibilityState === 'hidden'); }
  function initialize() {
    reset();
    if (disposed) return;
    root.dataset.momoEnhanced = String(!preference.matches);
    if (preference.matches) return;
    let state = Number(seed) >>> 0;
    const random = () => { state = (1664525 * state + 1013904223) >>> 0; return state / 4294967296; };
    const container = root.querySelector('[data-momo-bubbles]');
    const count = Math.max(0, Math.min(30, Number.isFinite(Number(bubbleCount)) ? Math.floor(Number(bubbleCount)) : 15));
    if (container) for (let i = 0; i < count; i++) {
      const rise = document.createElement('span');
      const drift = document.createElement('span');
      const core = document.createElement('span');
      rise.className = 'momo-bubble-rise';
      drift.className = 'momo-bubble-drift';
      core.className = 'momo-bubble-core';
      rise.setAttribute('aria-hidden', 'true');
      rise.style.left = `${100 * random() + 1}%`;
      rise.style.setProperty('--particle-delay', `${8 * random() - 5}s`);
      rise.style.setProperty('--particle-seconds', `${9 * random() + 7}s`);
      rise.style.setProperty('--particle-scale', String(.6 * random() + .4));
      drift.append(core); rise.append(drift); container.append(rise); created.push(rise);
    }
    if ('IntersectionObserver' in window) {
      observer = new IntersectionObserver(entries => {
        for (const entry of entries) if (entry.isIntersecting) {
          observer.unobserve(entry.target);
          entry.target.dataset.momoRevealed = 'true';
          if (!entry.target.animate) continue;
          const animation = entry.target.animate([
            { opacity: 0, transform: 'translateY(50px)' },
            { opacity: 1, transform: 'translateY(0)' }
          ], { duration: 600, delay: Math.max(0, Number(entry.target.dataset.momoOrder) || 0) * 100, easing: 'ease-out' });
          running.add(animation);
          animation.finished.then(() => running.delete(animation)).catch(() => running.delete(animation));
        }
      }, { threshold: 0.1 });
      reveals.forEach(element => observer.observe(element));
    } else reveals.forEach(element => { element.dataset.momoRevealed = 'true'; });
    visibility();
  }
  function dispose() {
    if (disposed) return;
    disposed = true;
    reset();
    preference.removeEventListener('change', initialize);
    document.removeEventListener('visibilitychange', visibility);
    restore(root, 'data-momo-enhanced', originalEnhanced);
    restore(root, 'data-momo-paused', originalPaused);
    if (instances.get(root) === dispose) instances.delete(root);
  }
  preference.addEventListener('change', initialize);
  document.addEventListener('visibilitychange', visibility);
  instances.set(root, dispose);
  initialize();
  return dispose;
}
