/* Plum animated deck engine. Reads window.DECK (slides.js) and window.SCENES (scenes.js).
   Text is HTML (crisp, selectable, read by screen readers); the moving world is one p5 canvas behind it. */
{
  const C = {ink:'#232B36', ink2:'#4E5866', ink3:'#6B7480', plum:'#5B2A57', plumDeep:'#3E1C3B', plumDark:'#2A1228',
             wash:'#EFE6EE', tint:'#F3ECF2', rule:'#D5D9E0', page:'#FFFFFF', lilac:'#E6CDE3'};
  const DECK = window.DECK || {meta:{}, slides:[]};
  const SLIDES = DECK.slides;
  const META = DECK.meta || {};
  const W = 1600, H = 900;
  const stage = document.getElementById('stage');
  const notesEl = document.getElementById('notes');
  const prog = document.getElementById('progress');
  const countEl = document.getElementById('count');
  let cur = 0, shownAt = 0, walkAt = -1e9;
  let motion = !window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const inline = s => esc(s).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/\*(.+?)\*/g, '<em>$1</em>');
  const darkByDefault = l => l === 'title' || l === 'section';
  const isDark = s => s.dark !== undefined ? s.dark : darkByDefault(s.layout);

  // where the animated scene may draw, so it never sits under the words
  const REGIONS = {
    right: {x: W * 0.52, y: 0, w: W * 0.48, h: H},
    side: {x: W * 0.56, y: 80, w: W * 0.40, h: H - 160},
    band: {x: 0, y: H * 0.64, w: W, h: H * 0.36},
    full: {x: 0, y: 0, w: W, h: H, full: true},
  };
  function regionFor(s) {
    if (s.layout === 'timeline' && !s.region) return {x: 112, y: 400, w: W - 224, h: 420, timeline: true};
    const name = s.region || ({title: 'right', section: 'right', statement: 'band', quote: 'band', compare: 'band', image: 'band'}[s.layout]) || 'side';
    return Object.assign({}, REGIONS[name] || REGIONS.side);
  }

  function headingHTML(s, tag = 'h2') {
    const num = s.num ? `<span class="num">${esc(s.num)}</span>` : '';
    return s.title ? `<${tag}>${num}${inline(s.title)}</${tag}>` : '';
  }
  const paras = arr => (arr || []).map(p => `<p class="body">${inline(p)}</p>`).join('');
  const points = arr => arr && arr.length ? `<ul class="points">${arr.map((p, i) => `<li style="transition-delay:${0.25 + i * 0.18}s">${inline(p)}</li>`).join('')}</ul>` : '';

  function slideHTML(s, i) {
    const k = s.kicker ? `<p class="kicker">${inline(s.kicker)}</p>` : '';
    switch (s.layout) {
      case 'title':
        return `${k}<h1>${inline(s.title)}</h1>${s.subtitle ? `<p class="subtitle">${inline(s.subtitle)}</p>` : ''}${s.byline ? `<p class="byline">${inline(s.byline)}</p>` : ''}`;
      case 'section':
        return `${s.num ? `<p class="big">${esc(s.num)}</p>` : ''}${k}<h2>${inline(s.title)}</h2>${paras(s.body)}`;
      case 'statement':
        return `${k}<p class="statement">${inline(s.statement || s.title)}</p>${paras(s.body)}${s.source ? `<p class="source">${inline(s.source)}</p>` : ''}`;
      case 'quote':
        return `${k}<blockquote>${inline(s.quote)}</blockquote>${s.attrib ? `<p class="attrib">${inline(s.attrib)}</p>` : ''}`;
      case 'chart': {
        const d = (s.chart && s.chart.data) || [];
        const table = `<table class="sr-only"><caption>${esc(s.chart?.caption || s.title)}</caption>${d.map(r => `<tr><th>${esc(r[0])}</th><td>${esc(r[1])}${esc(s.chart?.unit || '')}</td></tr>`).join('')}</table>`;
        return `<div class="content">${k}${headingHTML(s)}${paras(s.body)}${points(s.points)}${s.chart?.caption ? `<p class="chart-caption">${inline(s.chart.caption)}</p>` : ''}</div>${table}`;
      }
      case 'timeline': {
        const items = s.timeline || [];
        const n = items.length;
        const tl = items.map((it, j) => `<div class="tl-item" style="left:${n > 1 ? 7 + (j / (n - 1)) * 86 : 50}%;transition-delay:${0.4 + j * 0.35}s"><div class="tl-year">${esc(it[0])}</div><div class="tl-text">${inline(it[1])}</div></div>`).join('');
        return `${k}${headingHTML(s)}${paras(s.body)}<div class="tl" role="list">${tl}</div>`;
      }
      case 'compare': {
        const col = c => c ? `<div class="col"><h3>${inline(c.heading)}</h3>${paras(c.body)}${c.points ? `<ul>${c.points.map(p => `<li>${inline(p)}</li>`).join('')}</ul>` : ''}</div>` : '';
        return `${k}${headingHTML(s)}<div class="cols">${col(s.left)}${col(s.right)}</div>`;
      }
      case 'image': {
        const im = s.image || {};
        return `<div class="content">${k}${headingHTML(s)}${paras(s.body)}${points(s.points)}</div><figure><img src="${esc(im.src)}" alt="${esc(im.alt)}">${im.caption ? `<figcaption>${inline(im.caption)}</figcaption>` : ''}</figure>`;
      }
      default: // bullets
        return `<div class="content">${k}${headingHTML(s)}${paras(s.body)}${points(s.points)}</div>`;
    }
  }

  // build the DOM
  SLIDES.forEach((s, i) => {
    const el = document.createElement('section');
    el.className = `slide layout-${s.layout || 'bullets'}${isDark(s) ? ' dark' : ''}${s.image && s.image.side === 'left' ? ' img-left' : ''}`;
    el.setAttribute('aria-roledescription', 'slide');
    el.setAttribute('aria-label', `${i + 1} of ${SLIDES.length}`);
    el.innerHTML = slideHTML(s, i);
    stage.appendChild(el);
  });
  const slideEls = [...stage.querySelectorAll('.slide')];

  function fit() {
    const k = Math.min(window.innerWidth / W, window.innerHeight / H);
    stage.style.transform = `translate(-50%, -50%) scale(${k})`;
  }
  window.addEventListener('resize', fit);
  fit();

  function show(i, fromNav) {
    i = Math.max(0, Math.min(SLIDES.length - 1, i));
    const forward = i > cur;
    slideEls.forEach((el, j) => el.classList.toggle('on', j === i));
    if (fromNav && forward && motion && (META.transition || 'walker') === 'walker') walkAt = performance.now();
    cur = i;
    shownAt = performance.now();
    prog.style.width = `${((i + 1) / SLIDES.length) * 100}%`;
    countEl.textContent = `${i + 1} / ${SLIDES.length}`;
    document.body.classList.toggle('dark-on', isDark(SLIDES[i]));
    notesEl.innerHTML = SLIDES[i].notes ? `<b>Notes, slide ${i + 1}.</b> ${inline(SLIDES[i].notes)}` : `<b>Slide ${i + 1}</b> has no notes.`;
    if (location.hash !== `#${i + 1}`) history.replaceState(null, '', `#${i + 1}`);
    document.title = `${SLIDES[i].title ? SLIDES[i].title.replace(/\*/g, '') + ' · ' : ''}${META.title || 'Deck'}`;
  }
  const fromHash = () => { const n = parseInt(location.hash.slice(1), 10); return isNaN(n) ? 0 : n - 1; };
  window.addEventListener('hashchange', () => { const n = fromHash(); if (n !== cur) show(n, false); });

  document.addEventListener('keydown', e => {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    const k = e.key;
    if (['ArrowRight', 'PageDown', ' ', 'Enter'].includes(k)) { e.preventDefault(); show(cur + 1, true); }
    else if (['ArrowLeft', 'PageUp', 'Backspace'].includes(k)) { e.preventDefault(); show(cur - 1, true); }
    else if (k === 'Home') show(0, true);
    else if (k === 'End') show(SLIDES.length - 1, true);
    else if (k === 'n' || k === 'N') notesEl.classList.toggle('show');
    else if (k === 'm' || k === 'M') { motion = !motion; document.body.classList.toggle('reduce', !motion); }
    else if (k === 'f' || k === 'F') { try { document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen(); } catch (_) {} }
  });
  document.getElementById('viewport').addEventListener('click', e => {
    if (e.target.closest('a,button,figure')) return;
    show(e.clientX > window.innerWidth / 2 ? cur + 1 : cur - 1, true);
  });
  let tx = null;
  document.addEventListener('touchstart', e => { tx = e.touches[0].clientX; }, {passive: true});
  document.addEventListener('touchend', e => { if (tx === null) return; const dx = e.changedTouches[0].clientX - tx; if (Math.abs(dx) > 50) show(dx < 0 ? cur + 1 : cur - 1, true); tx = null; });

  document.body.classList.toggle('reduce', !motion);

  // the animated world
  new p5(p => {
    p.setup = () => {
      const cv = p.createCanvas(W, H);
      cv.parent(stage);
      stage.insertBefore(cv.elt, stage.firstChild);
      p.textFont('Libre Franklin');
      show(fromHash(), false);
    };
    p.draw = () => {
      const s = SLIDES[cur];
      if (!s) return;
      const dark = isDark(s);
      p.background(dark ? C.plumDeep : C.page);
      const t = motion ? (performance.now() - shownAt) / 1000 : 4.0;
      const R = regionFor(s);
      R.dark = dark;
      R.soft = R.full && !dark;
      const scene = window.SCENES && (window.SCENES[s.scene] || (s.layout === 'chart' && window.SCENES.bars) || (s.layout === 'timeline' && window.SCENES.timeline));
      if (scene) { p.push(); scene(p, R, t, s, C, motion); p.pop(); }
      if (s.layout === 'timeline' && s.scene && window.SCENES.timeline && scene !== window.SCENES.timeline) {
        p.push(); window.SCENES.timeline(p, regionFor({layout:'timeline'}), t, s, C, motion); p.pop();
      }
      const wt = (performance.now() - walkAt) / 1000;
      if (motion && wt < 1.6 && window.SCENES && window.SCENES._walker) {
        const x = -80 + (W + 160) * (wt / 1.6);
        window.SCENES._walker(p, x, H - 18, 0.9, wt * 9, C, dark);
      }
      if (!motion) p.noLoop(); else if (!p.isLooping()) p.loop();
    };
    // restart the loop when motion is switched back on or the slide changes in reduced mode
    document.addEventListener('keydown', () => { p.loop(); });
    document.getElementById('viewport').addEventListener('click', () => { p.loop(); });
    window.addEventListener('hashchange', () => { p.loop(); });
  });
}
