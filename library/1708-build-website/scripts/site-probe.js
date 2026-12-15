/* site-probe.js — take stock of how a reference website moves and looks.
   Open the site in the browser (desktop width, about 1440 x 900), then run this whole
   file through the browser's JavaScript tool. It returns one JSON string:

     libs       animation libraries and techniques in use (GSAP, Lenis, canvas, video …)
     keyframes  every named CSS animation with its definition (the site's motion vocabulary)
     running    what is animating right now: name, element, duration, whether it loops
     easings    the most used cubic-bezier curves
     sticky     pinned elements (a tall wrapper with a sticky child means a scroll scene)
     sections   each section's heading, position and height (very tall = pinned scene)
     type       fonts, heading sizes, weight and tracking
     colours    page, text and button colours
     copy       headings and button labels in page order

   Then scroll through and take a screenshot wherever "sections" shows a tall or pinned
   block, because scroll scenes only reveal themselves in motion. Borrow techniques and
   proportions; never copy a site's wording, artwork, logo or exact look. */
(() => {
  const out = {};
  const cls = (e) => String(e.className && e.className.baseVal !== undefined ? e.className.baseVal : e.className).slice(0, 48);
  out.libs = {
    gsap: !!window.gsap, scrollTrigger: !!window.ScrollTrigger,
    lenis: !!(window.lenis || window.Lenis) || document.documentElement.classList.contains('lenis'),
    framerMotion: !!document.querySelector('[data-framer-name],[data-framer-appear-id],[data-projection-id]'),
    webflow: !!window.Webflow, three: !!window.THREE,
    lottie: !!document.querySelector('lottie-player,dotlottie-player'),
    aos: !!document.querySelector('[data-aos]'),
    canvas: document.querySelectorAll('canvas').length,
    video: [...document.querySelectorAll('video')].map((v) => ({ file: (v.currentSrc || '').split('/').pop().slice(0, 40), loop: v.loop, autoplay: v.autoplay, scrubbed: !v.autoplay && !v.loop && v.paused })),
    scripts: [...document.scripts].map((s) => (s.src || '').split('/').pop().split('?')[0]).filter((s) => /gsap|lenis|motion|anime|aos|splide|swiper|locomotive|three|lottie|rive/i.test(s)),
  };
  const keyframes = {}, easings = {};
  for (const sheet of document.styleSheets) {
    let rules; try { rules = sheet.cssRules; } catch (e) { continue; }
    (function walk(list) {
      for (const r of list) {
        if (r.type === 7) keyframes[r.name] = r.cssText.replace(/\s+/g, ' ').slice(0, 300);
        else if (r.cssRules) walk(r.cssRules);
        else if (r.style) {
          const t = r.style.transitionTimingFunction || r.style.animationTimingFunction;
          if (t && t.includes('cubic')) easings[t] = (easings[t] || 0) + 1;
        }
      }
    })(rules);
  }
  out.keyframes = keyframes;
  out.easings = Object.entries(easings).sort((a, b) => b[1] - a[1]).slice(0, 8);
  const tally = {};
  document.getAnimations().forEach((a) => {
    const el = a.effect && a.effect.target, t = a.effect && a.effect.getTiming();
    const key = `${a.animationName || a.transitionProperty || 'script'} | ${el ? el.tagName.toLowerCase() + '.' + cls(el) : ''} | ${t ? Math.round(t.duration) + 'ms' + (t.iterations === Infinity ? ' loop' : '') : ''}`;
    tally[key] = (tally[key] || 0) + 1;
  });
  out.running = Object.entries(tally).slice(0, 60);
  out.sticky = [...document.querySelectorAll('body *')].filter((e) => getComputedStyle(e).position === 'sticky')
    .map((e) => `${e.tagName.toLowerCase()}.${cls(e)} h${e.offsetHeight} in parent h${e.parentElement.offsetHeight}`).slice(0, 20);
  out.sections = [...document.querySelectorAll('main > *, main section, body > section')].filter((s) => s.offsetHeight > 60).slice(0, 40)
    .map((s) => `@${Math.round(s.getBoundingClientRect().top + scrollY)} h${s.offsetHeight} ${(s.querySelector('h1,h2') || { innerText: '' }).innerText.replace(/\s+/g, ' ').slice(0, 60)}`);
  const style = (sel) => { const e = document.querySelector(sel); if (!e) return null; const s = getComputedStyle(e); return { font: s.fontFamily.slice(0, 80), size: s.fontSize, weight: s.fontWeight, tracking: s.letterSpacing, leading: s.lineHeight, colour: s.color }; };
  out.type = { body: style('body'), h1: style('h1'), h2: style('h2'), p: style('main p') };
  const btn = [...document.querySelectorAll('a,button')].find((b) => { const s = getComputedStyle(b); return s.backgroundColor !== 'rgba(0, 0, 0, 0)' && b.offsetWidth > 60 && b.offsetHeight > 24 && b.offsetHeight < 80; });
  const bs = btn && getComputedStyle(btn);
  out.colours = { page: getComputedStyle(document.body).backgroundColor, html: getComputedStyle(document.documentElement).backgroundColor, text: getComputedStyle(document.body).color, button: bs && { bg: bs.backgroundColor, text: bs.color, radius: bs.borderRadius, label: btn.innerText.trim().slice(0, 30) } };
  out.copy = { headings: [...document.querySelectorAll('h1,h2,h3')].map((h) => h.tagName + ': ' + h.innerText.replace(/\s+/g, ' ').slice(0, 100)).filter((t) => t.length > 5).slice(0, 50), buttons: [...new Set([...document.querySelectorAll('a,button')].filter((b) => b.offsetHeight > 28 && b.offsetHeight < 70).map((b) => b.innerText.trim().replace(/\s+/g, ' ')).filter((t) => t && t.length < 32))].slice(0, 24) };
  out.page = { width: innerWidth, height: innerHeight, length: document.documentElement.scrollHeight };
  return JSON.stringify(out);
})();
