// Shorts engine: a 1080×1920 stage where everything is a pure function of time t.
// GSAP master timeline seek(t) + video layers (JPEG frame sequences) + captions + sound-effect cues.
//   ?still   → driven by tools/render.mjs (window.__scene.render(t) + __sceneReady())
//   ?t=12.3  → frozen at that time (for checks and screenshots)
//   no query → preview: click to play with the reel's audio
(function () {
  const Q = new URLSearchParams(location.search);
  const Z = (window.Z = {});
  Z.Q = Q;

  // ---------- helpers ----------
  Z.$ = (s, r = document) => r.querySelector(s);
  Z.$$ = (s, r = document) => [...r.querySelectorAll(s)];
  Z.el = (tag, cls, html, parent) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (html != null) n.innerHTML = html;
    if (parent) parent.appendChild(n);
    return n;
  };
  // Turkish-safe matching: lowercase with the tr locale and fold ı→i, so at('OpenAI') and at('ışık') both work
  const norm = (s) => s.toLocaleLowerCase('tr').replace(/ı/g, 'i').replace(/[.,!?;:“”"…]/g, '').replace(/’/g, "'");
  Z.norm = norm;

  // ---------- timeline ----------
  Z.load = async () => {
    const r = await fetch('timeline.json', { cache: 'no-store' });
    Z.TL = await r.json();
    Z.FPS = Z.TL.fps || 30;
    Z.end = Z.TL.end;
    Z.seg = Object.fromEntries(Z.TL.segs.map((s) => [s.id, s]));
    Z.W = Z.TL.words;
    return Z.TL;
  };
  // start time of a spoken word: at('scroll') first match; at('scroll', 2) second; at('scroll', 1, 'b') only in segment b
  Z.at = (word, n = 1, segId = null, after = -1) => {
    const k = norm(word);
    let c = 0;
    for (const w of Z.W) {
      if (segId && w.seg !== segId) continue;
      if (w.s < after) continue;
      if (norm(w.w).startsWith(k) && ++c === n) return w.s;
    }
    console.warn('at: not found', word, n, segId);
    (window.__missing = window.__missing || []).push(word);
    return 0;
  };
  Z.atEnd = (word, n = 1, segId = null) => {
    const k = norm(word);
    let c = 0;
    for (const w of Z.W) {
      if (segId && w.seg !== segId) continue;
      if (norm(w.w).startsWith(k) && ++c === n) return w.e;
    }
    (window.__missing = window.__missing || []).push(word);
    return 0;
  };

  // ---------- video layers ----------
  // bind(img, layer, [segId…]): inside a bound segment the image shows that moment's source frame;
  // outside, the nearest segment's edge frame (so a layer that is fading out never jumps).
  // Z.remap[layer] = (t, frame) => frame lets a scene show b-roll from other source times.
  const vids = [];
  Z.bind = (img, layer, segIds) => { vids.push({ img, layer, segs: segIds, cur: '' }); return img; };
  Z.remap = {};
  const frameFor = (v, t) => {
    let best = null, bd = 1e9;
    for (const id of v.segs) {
      const s = Z.seg[id];
      if (t >= s.o0 && t < s.o1) { best = s; bd = 0; break; }
      const d = t < s.o0 ? s.o0 - t : t - s.o1;
      if (d < bd) { bd = d; best = s; }
    }
    const tt = Math.min(Math.max(t, best.o0), best.o1 - 0.001);
    return Math.round((best.a + (tt - best.o0)) * Z.FPS);
  };
  const decodes = [];
  Z.setSrc = (img, url) => { if (img.dataset.u !== url) { img.dataset.u = url; img.src = url; decodes.push(img.decode().catch(() => {})); } };
  const updVideos = (t) => {
    for (const v of vids) {
      let f = v.segs.length ? frameFor(v, t) : 0;
      if (Z.remap[v.layer]) f = Z.remap[v.layer](t, f);
      if (f != null && Z.frameFix) f = Z.frameFix(v.layer, t, f);   // e.g. keep another take's frames out of a piece's air
      if (f == null) continue;
      const url = `media/${v.layer}/${String(f).padStart(6, '0')}.jpg`;
      if (url !== v.cur) { v.cur = url; v.img.src = url; decodes.push(v.img.decode().catch(() => {})); }
    }
  };

  // ---------- captions ----------
  // 1–3 words per chunk, split at punctuation, segment edges and pauses. Words light up as they are said.
  // opt.hot = words drawn in the accent colour; opt.serif = words set in the display serif (italic) for emphasis.
  Z.captions = (opt = {}) => {
    const maxCh = opt.maxCh || 16, maxW = opt.maxW || 3;
    const hot = opt.hot || [], serif = opt.serif || [], skip = opt.skip || [];
    const chunks = [];
    let cur = null;
    for (const w of Z.W) {
      const startNew = !cur || cur.words.length >= maxW || (cur.text + ' ' + w.w).length > maxCh ||
        /[.,!?]$/.test(cur.words[cur.words.length - 1].w) || w.seg !== cur.seg || w.s - cur.e > 0.35;
      if (startNew) { cur = { words: [], text: '', s: w.s, e: w.e, seg: w.seg }; chunks.push(cur); }
      cur.words.push(w); cur.text = cur.text ? cur.text + ' ' + w.w : w.w; cur.e = w.e;
    }
    for (let i = 0; i < chunks.length; i++) {
      const n = chunks[i + 1];
      chunks[i].hold = n ? Math.min(n.s, chunks[i].e + 0.4) : chunks[i].e + 0.4;
    }
    const box = opt.el;
    const has = (list, w) => list.some((h) => norm(w).startsWith(norm(h)));
    let last = null;
    Z.capAt = (t) => (skip.some(([a, b]) => t >= a && t < b) ? null : chunks.find((c) => t >= c.s - 0.02 && t < c.hold) || null);
    Z.updCaps = (t) => {
      const c = Z.capAt(t);
      if (c !== last) {
        last = c;
        box.innerHTML = c ? c.words.map((w) => `<span class="${has(hot, w.w) ? 'hot' : ''} ${has(serif, w.w) ? 'serif' : ''}">${w.w.replace(/,$/, '')}</span>`).join(' ') : '';
        box.classList.toggle('on', !!c);
      }
      if (c) {
        const sp = box.children;
        c.words.forEach((w, i) => sp[i] && sp[i].classList.toggle('said', t >= w.s - 0.03));
        box.style.setProperty('--k', Math.min(1, (t - c.s + 0.02) / 0.12).toFixed(3));
      }
    };
    Z.chunks = chunks;
    return chunks;
  };

  // ---------- sound effects ----------
  // Z.sfx(t, name, dB = 0, dur) → render.mjs writes sfx.json, tools/mix.py mixes them under the voice.
  // t is the moment the sound should HIT (mix.py aligns the file's peak to it).
  Z.SFX = [];
  Z.sfx = (t, n, g = 0, d = null) => {
    if (!(t >= 0) || Z.SFX.some((c) => c.n === n && Math.abs(c.t - t) < 0.06)) return;
    Z.SFX.push({ t: +t.toFixed(3), n, g, d });
  };

  // ---------- render ----------
  Z.master = gsap.timeline({ paused: true });
  Z.hooks = [];
  Z.render = (t) => {
    t = Math.max(t, 0.0005); // GSAP skips sets at exactly 0
    Z.master.seek(Math.min(t, Z.master.duration()), false);
    for (const h of Z.hooks) h(t);
    updVideos(t);
    if (Z.updCaps) Z.updCaps(t);
  };
  Z.ready = async () => {
    const ps = decodes.splice(0);
    await Promise.race([Promise.all(ps), new Promise((r) => setTimeout(r, 4000))]);
  };

  // Under lang="tr", CSS uppercase turns "Microsoft" into "MİCROSOFT". English names inside uppercase text are
  // wrapped in lang="en" spans automatically. Extend Z.EN_WORDS per project.
  Z.EN_WORDS = ['Anthropic', 'GitHub', 'Claude', 'Design', 'Frontend', 'Scrollcraft', 'Taste', 'Skill', 'Skills', 'Windows', 'Microsoft',
    'TypeScript', 'JavaScript', 'Android', 'Medium', 'Awwwards', 'Pinterest', 'Figma', 'Gemini', 'Opus', 'Fable', 'Sonnet', 'Haiku', 'Pear', 'Whisper', 'YouTube', 'Python', 'Earshot', 'Remotion', 'Premiere', 'CapCut', 'Skill'];
  const enFix = (root) => {
    const EN = new RegExp(`(?<!\\p{L})(${Z.EN_WORDS.join('|')})(?!\\p{L})`, 'gu');
    const tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    const todo = [];
    for (let n = tw.nextNode(); n; n = tw.nextNode()) {
      const p = n.parentElement;
      if (!p || !/i/i.test(n.textContent) || p.closest('[lang=en]')) continue;
      EN.lastIndex = 0;
      if (!EN.test(n.textContent) || getComputedStyle(p).textTransform !== 'uppercase') continue;
      todo.push(n);
    }
    todo.forEach((n) => {
      const sp = document.createElement('span');
      sp.innerHTML = n.textContent.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(EN, '<span lang="en">$1</span>');
      n.replaceWith(...sp.childNodes);
    });
  };

  Z.start = async () => {
    await document.fonts.ready;
    const stage = Z.$('#stage');
    const fit = () => {
      if (Q.has('still')) return;
      const s = Math.min(innerWidth / 1080, innerHeight / 1920);
      stage.style.transform = `translate(${(innerWidth - 1080 * s) / 2}px, ${(innerHeight - 1920 * s) / 2}px) scale(${s})`;
    };
    fit(); addEventListener('resize', fit);
    enFix(stage);
    new MutationObserver((ms) => ms.forEach((m) => { const r = m.type === 'characterData' ? m.target.parentElement : m.target; if (r && r.isConnected) enFix(r); }))
      .observe(stage, { childList: true, subtree: true, characterData: true });
    window.__scene = { end: Z.end, render: Z.render, SFX: Z.SFX };
    window.__sceneReady = Z.ready;
    if (Q.has('still')) return;
    if (Q.has('t')) { Z.render(+Q.get('t')); return; }
    const au = new Audio(Q.get('audio') || 'mix.wav');
    au.onerror = () => { au.src = 'audio.wav'; };
    addEventListener('click', () => { au.currentTime = 0; au.play(); });
    const loop = () => { Z.render(au.currentTime || 0); requestAnimationFrame(loop); };
    loop();
  };
})();
