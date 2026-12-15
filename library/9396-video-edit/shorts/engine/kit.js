// Shorts kit: motion helpers shared by every reel (load after engine.js).
// Every tween is fromTo + immediateRender:false, so seeking in any order gives the same frame.
(function () {
  const Z = window.Z;
  Z.kit = (tl) => {
    const $ = Z.$;
    const A = (el, t, d, from, to, ease = 'power3.out') => tl.fromTo(el, from, { ...to, duration: d, ease, immediateRender: false }, t);
    const S = (el, t, props) => tl.set(el, props, t);
    const IN = (el, t, d = 0.45, dy = 24, ease = 'power3.out') => A(el, t, d, { opacity: 0, y: dy }, { opacity: 1, y: 0 }, ease);
    const OUT = (el, t, d = 0.28, dy = -16) => A(el, t, d, { opacity: 1, y: 0 }, { opacity: 0, y: dy }, 'power2.in');
    const clamp = gsap.utils.clamp;
    const ease = (name) => gsap.parseEase(name);
    const prog = (t, a, b) => clamp(0, 1, (t - a) / (b - a));

    // ---------- motion track with directional motion blur ----------
    // track(el, from, moves): moves = [[t0, d, {x,y,o,s}, ease], …] in time order. The element moves ONLY through
    // this track (do not tween its transform/opacity with GSAP as well). Blur follows speed (SVG feGaussianBlur x/y).
    let defs = document.getElementById('mbdefs');
    if (!defs) {
      defs = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
      defs.id = 'mbdefs'; defs.setAttribute('width', '0'); defs.setAttribute('height', '0');
      defs.style.position = 'absolute';
      document.getElementById('stage').appendChild(defs);
    }
    let fid = 0;
    const track = (el, from, moves, opt = {}) => {
      if (typeof el === 'string') el = $(el);
      const id = `mb${++fid}`;
      const f = document.createElementNS('http://www.w3.org/2000/svg', 'filter');
      f.id = id; f.setAttribute('x', '-30%'); f.setAttribute('y', '-30%'); f.setAttribute('width', '160%'); f.setAttribute('height', '160%');
      f.setAttribute('color-interpolation-filters', 'sRGB');
      const g = document.createElementNS('http://www.w3.org/2000/svg', 'feGaussianBlur');
      g.setAttribute('stdDeviation', '0 0'); f.appendChild(g); defs.appendChild(f);
      const base = { x: 0, y: 0, o: 1, s: 1, ...from };
      const at = (t) => {
        let cur = { ...base };
        for (const [t0, d, to, e] of moves) {
          if (t >= t0 + d) { cur = { ...cur, ...to }; continue; }
          if (t > t0) {
            const p = ease(e || 'power3.inOut')((t - t0) / d);
            const nx = { ...cur };
            for (const k in to) nx[k] = cur[k] + (to[k] - cur[k]) * p;
            return nx;
          }
          break;
        }
        return cur;
      };
      const kb = opt.blur ?? 0.0075;
      Z.hooks.push((t) => {
        const a = at(t), b = at(t + 1 / 60), c = at(t - 1 / 60);
        const bx = Math.min(44, Math.abs(b.x - c.x) * 30 * kb), by = Math.min(44, Math.abs(b.y - c.y) * 30 * kb);
        el.style.transform = `translate(${a.x.toFixed(2)}px, ${a.y.toFixed(2)}px) scale(${a.s.toFixed(4)})`;
        el.style.opacity = a.o.toFixed(3);
        el.style.visibility = a.o < 0.002 ? 'hidden' : 'visible';
        if (bx > 0.35 || by > 0.35) { g.setAttribute('stdDeviation', `${bx.toFixed(2)} ${by.toFixed(2)}`); el.style.filter = `url(#${id})`; }
        else el.style.filter = 'none';
      });
      return at;
    };
    // scene change: pushes in from below, pushes out upwards (the references' push transition)
    const PUSH = 420;
    const scene = (el, tIn, tOut, opt = {}) => {
      const mv = [], first = tIn <= 0.001;
      if (!first && opt.sfx !== false) Z.sfx(tIn - 0.02, opt.sfxName || 'swoosh');
      if (!first) mv.push([tIn - 0.06, opt.din ?? 0.5, { y: 0, o: 1 }, 'power3.out']);
      if (tOut != null) mv.push([tOut - 0.3, opt.dout ?? 0.34, { y: -PUSH, o: 0 }, 'power3.in']);
      return track(el, first ? { y: 0, o: 1 } : { y: opt.dy ?? PUSH, o: 0 }, mv, opt);
    };
    // whip: in from the right, out to the left (card swap inside a scene)
    const whip = (el, tIn, tOut, opt = {}) => {
      const D = opt.dist ?? 1150, mv = [], first = tIn <= 0.001;
      if (!first && opt.sfx !== false) Z.sfx(tIn + 0.02, 'whip');
      if (!first) mv.push([tIn - 0.2, 0.44, { x: 0, o: 1 }, 'power3.inOut']);
      if (tOut != null) mv.push([tOut - 0.22, 0.44, { x: -D, o: 1 }, 'power3.inOut']);
      return track(el, first ? { x: 0, o: 1 } : { x: D, o: 1 }, mv, { blur: 0.0062, ...opt });
    };
    // pop: a card rises quickly and settles
    const pop = (el, tIn, tOut, opt = {}) => {
      const mv = [[tIn, opt.din ?? 0.45, { y: 0, o: 1, s: 1 }, 'back.out(1.4)']];
      if (tOut != null) mv.push([tOut - 0.25, 0.28, { y: -60, o: 0, s: 1 }, 'power2.in']);
      if (opt.sfx) Z.sfx(tIn + 0.05, opt.sfx, opt.sfxGain || 0);
      return track(el, { y: opt.dy ?? 90, o: 0, s: opt.s0 ?? 0.94 }, mv, opt);
    };

    // ---------- background: flat dark + dot grid (+ optional sparse glyphs), drifting slowly ----------
    // bg({ color:'#050505', dot:.11, step:30, glyphs:[{x,y,html}], speed:9 })
    const bg = (opt = {}) => {
      const TILE = 540, cv = document.createElement('canvas'); cv.width = cv.height = TILE;
      const c = cv.getContext('2d');
      const step = opt.step ?? 30;
      c.fillStyle = opt.dotColor || `rgba(255,255,255,${opt.dot ?? 0.11})`;
      for (let y = step / 2; y < TILE; y += step) for (let x = step / 2; x < TILE; x += step) { c.beginPath(); c.arc(x, y, opt.r ?? 1.7, 0, Math.PI * 2); c.fill(); }
      if (opt.draw) opt.draw(c, TILE);
      const layer = document.createElement('div');
      layer.id = 'bgPat';
      layer.style.cssText = `position:absolute;left:0;top:-${TILE}px;width:1080px;height:${1920 + TILE * 2}px;background-image:url(${cv.toDataURL()});background-size:${TILE}px ${TILE}px;pointer-events:none;`;
      const stage = document.getElementById('stage'); stage.insertBefore(layer, stage.firstChild);
      const speed = opt.speed ?? 9;
      Z.hooks.push((t) => { layer.style.transform = `translateY(${-((t * speed) % TILE).toFixed(2)}px)`; });
      return layer;
    };

    // ---------- text helpers ----------
    // swap(el, [[t, html], …]): replace the text at each time with a short rise
    const swap = (el, list, dy = 22) => {
      if (typeof el === 'string') el = $(el);
      let last = null;
      Z.hooks.push((t) => {
        let cur = null, t0 = 0;
        for (const [tt, h] of list) if (t >= tt) { cur = h; t0 = tt; }
        if (cur !== last) { last = cur; el.innerHTML = cur ?? ''; }
        const p = ease('power3.out')(prog(t, t0, t0 + 0.38));
        el.style.opacity = cur == null ? 0 : (t0 <= 0.001 ? 1 : p);
        el.style.transform = `translateY(${(1 - p) * dy}px)`;
      });
    };
    // typer: types the element's text between t0 and t1 (<b> stays accent)
    const typer = (el, t0, t1, opt = {}) => {
      if (typeof el === 'string') el = $(el);
      const parts = [];
      el.innerHTML.replace(/<b>(.*?)<\/b>|([^<]+)/g, (m, hot, plain) => { parts.push({ text: hot ?? plain, hot: !!hot }); return m; });
      const total = parts.reduce((n, p) => n + p.text.length, 0);
      if (opt.sfx !== false) Z.sfx(t0, 'type', opt.gain ?? 0, Math.max(0.3, t1 - t0));
      let lastN = -1;
      Z.hooks.push((t) => {
        const n = Math.round(total * prog(t, t0, t1));
        if (n === lastN) return; lastN = n;
        let left = n, out = '';
        for (const p of parts) {
          const sh = p.text.slice(0, Math.max(0, left)); left -= p.text.length;
          const rest = p.text.slice(sh.length);
          out += (p.hot ? `<b>${sh}</b>` : sh) + (rest && sh.length < p.text.length && left < 0 && !out.includes('caret') && n > 0 ? '<i class="caret"></i>' : '') + (rest ? `<span class="ghost">${rest}</span>` : '');
        }
        el.innerHTML = out;
      });
    };
    // counter: climbs while the number is being said and lands on it (never shows a placeholder 0 for long)
    const counter = (el, t0, t1, v0, v1, fmt = (v) => Math.round(v), e = 'power2.out') => {
      if (typeof el === 'string') el = $(el);
      Z.hooks.push((t) => { const s = String(fmt(v0 + (v1 - v0) * ease(e)(prog(t, t0, t1)))); if (el.textContent !== s) el.textContent = s; });
    };

    // ---------- face circle ----------
    // face({ el:'#face', layer:'face', segs:[…], k: crop/visible ratio }) shows the speaker's camera as a circle.
    // Its size never animates on screen: it only changes while hidden (rule from reviews: never zoom the face).
    const face = (o) => {
      const wrap = typeof o.el === 'string' ? $(o.el) : o.el;
      const img = wrap.querySelector('img');
      Z.bind(img, o.layer, o.segs);
      const mv = [];
      for (const [a, b] of o.gone || []) {
        mv.push([a - 0.3, 0.28, { y: 150, o: 0 }, 'power2.in']);
        if (b != null) mv.push([b + 0.03, 0.48, { y: 0, o: 1 }, 'power3.out']);
      }
      mv.sort((p, q) => p[0] - q[0]);
      return track(wrap, { y: 0, o: 1 }, mv);
    };

    // ---------- end card: covers everything the moment the last word ends (no dead stare) ----------
    // outro({ t, kicker, title:[lines], accentLine, name, handle, avatar, chips:[…], link, cta }) — content comes from the scene
    const outro = (o = {}) => {
      const tIn = o.t ?? Z.TL.speechEnd ?? Z.TL.segs[Z.TL.segs.length - 1].o1;
      Z.end = tIn + (o.hold ?? 3.3);   // the reel ends with the card, however long the tail was
      const e = document.createElement('div');
      e.className = `outro ${o.cls || ''}`;
      e.innerHTML = o.html;
      document.getElementById('stage').appendChild(e);
      track(e, { y: 1920, o: 1 }, [[tIn, 0.6, { y: 0 }, 'power3.out']], { blur: 0.006 });
      Z.sfx(tIn + 0.05, 'whoosh');
      if (o.sparkle !== false) Z.sfx(tIn + 0.75, 'sparkle', -2);
      const items = [...e.querySelectorAll('[data-in]')];
      S(items, 0, { opacity: 0 });
      items.forEach((it) => A(it, tIn + +it.dataset.in, 0.5, { opacity: 0, y: 40 }, { opacity: 1, y: 0 }, 'power3.out'));
      return e;
    };

    // ---------- fit: a title that may grow is measured once and shrunk until its longest line fits ----------
    // fit('hookT', '<span>line 1</span><span class="acc">line 2</span>', 972, 124) → html wrapped in a sized div.
    // The class gives the font; lines are block spans with white-space: nowrap.
    const fit = (cls, html, maxW, base) => {
      const m = Z.el('div', cls, html, document.getElementById('stage'));
      m.style.cssText += `;position:absolute;visibility:hidden;left:0;top:0;width:max-content;font-size:${base}px`;
      const w = m.offsetWidth; m.remove();
      return `<div style="font-size:${Math.min(base, (base * maxW) / w).toFixed(1)}px">${html}</div>`;
    };

    // ---------- logo(name, size): an SVG from the project's logo folder (Z.LOGO_DIR, default '../shared/logo/') ----------
    // Brand-coloured marks (listed in Z.COLOR_LOGOS) are <img>; one-colour marks are a mask filled with `color`.
    // Logos are not shipped with this repo: copy them from the machine (VS Code / app bundles) or simple-icons (CC0).
    const logo = (name, size = 52, color = '#fff') => {
      const dir = Z.LOGO_DIR || '../shared/logo/';
      return (Z.COLOR_LOGOS || []).includes(name)
        ? `<img class="lgimg" src="${dir}${name}.svg" style="width:${size}px;height:${size}px" alt="">`
        : `<i class="lg" style="width:${size}px;height:${size}px;background:${color};-webkit-mask-image:url(${dir}${name}.svg);mask-image:url(${dir}${name}.svg)"></i>`;
    };

    // ---------- shake: a short camera kick on a slam, a boom or a stamp (wrap the scenes in <div id="cam">) ----------
    const kicks = [];
    const shake = (t, amp = 12) => {
      if (!kicks.length) Z.hooks.push((tt) => {
        let x = 0, y = 0;
        for (const [t0, a] of kicks) { const d = tt - t0; if (d < 0 || d > 0.5) continue; const k = a * Math.exp(-d * 9); x += k * Math.sin(d * 75); y += k * Math.cos(d * 61); }
        const cam = document.getElementById('cam'); if (cam) cam.style.transform = `translate(${x.toFixed(2)}px, ${y.toFixed(2)}px)`;
      });
      kicks.push([t, amp]);
    };

    // ---------- faceCard: a medium-shot camera card that follows the face ----------
    // faceCard({ el:'#fcW', img:'#fimg', layer:'face', segs:['h','c'], track, x0:380, scale:1124/1800, cardW:960, imgW:1124,
    //            wins:[[0, t1], [t2, null]] })
    // track = tools/facecard.py output {fps, t0, cx:[source px]}. The frame pans inside the card so the face stays centred;
    // the card comes up for each window and leaves at its end (never grows on screen, never blurs the face).
    const faceCard = (o) => {
      const wrap = typeof o.el === 'string' ? $(o.el) : o.el, img = typeof o.img === 'string' ? $(o.img) : o.img;
      Z.bind(img, o.layer, o.segs);
      const T = o.track, x0 = o.x0 ?? 0, sc = o.scale ?? 1, cw = o.cardW ?? 960, iw = o.imgW ?? cw;
      const cxAt = (src) => { const f = (src - T.t0) * T.fps; const i = Math.max(0, Math.min(T.cx.length - 2, Math.floor(f))); const k = Math.max(0, Math.min(1, f - i)); return T.cx[i] * (1 - k) + T.cx[i + 1] * k; };
      const segAt = (t) => { let s = Z.TL.segs[0]; for (const g of Z.TL.segs) if (t >= g.o0 - 0.02) s = g; return s; };
      Z.hooks.push((t) => {
        const s = segAt(t); if (!o.segs.includes(s.id)) return;
        const src = s.a + Math.min(Math.max(t - s.o0, 0), s.o1 - s.o0);
        const tx = Math.max(cw - iw, Math.min(0, cw / 2 - (cxAt(src) - x0) * sc));
        img.style.transform = `translateX(${tx.toFixed(1)}px)`;
      });
      const mv = [];
      for (const [a, b] of o.wins || [[0, null]]) {
        if (a > 0) mv.push([a - 0.05, 0.55, { y: 0, o: 1, s: 1 }, 'back.out(1.3)']);
        if (b != null) mv.push([b - 0.32, 0.3, { y: 260, o: 0, s: 0.92 }, 'power2.in']);
      }
      const first = (o.wins || [[0]])[0][0] <= 0.001;
      return track(wrap, first ? { y: 0, o: 1, s: 1 } : { y: 260, o: 0, s: 0.92 }, mv);
    };

    // ---------- channelCard: the end card with the creator's channel (data from the creator profile) ----------
    // channelCard({ t, kicker, title:['Devamı', '<span class="acc">YouTube</span>', 'kanalımda.'],
    //   channel:{ name, handle, avatar, subs:24.3, subsUnit:'B abone', videos:67, videosUnit:'video', tagline },
    //   subscribe:['Abone ol', '🔔 Abone olundu'], chips:[…], link:'Link açıklamada ↓' })
    const channelCard = (o) => {
      const c = o.channel || {};
      const YT = '<svg class="ch-yt" viewBox="0 0 28 20"><rect width="28" height="20" rx="6" fill="#FF0033"/><path d="M11.2 5.6v8.8l7.4-4.4z" fill="#fff"/></svg>';
      const [b0, b1] = o.subscribe || ['Subscribe', '🔔 Subscribed'];
      const html = `<div class="kicker ch-k" data-in="0.1">${o.kicker || ''}</div>
        <div class="ch-t">${(o.title || []).map((l) => `<span>${l}</span>`).join('')}</div>
        <div class="ch-card" data-in="0.5"><div class="ch-row"><div class="ch-av"><img src="${c.avatar || ''}" alt=""></div>
          <div><div class="ch-nm">${c.name || ''}</div><div class="ch-hd">${YT}<span>${c.handle || ''}</span></div>
          <div class="ch-st"><b class="ch-subs">0</b> ${c.subsUnit || ''} <span class="ch-sep">·</span> <b>${c.videos ?? ''}</b> ${c.videosUnit || ''}</div></div></div>
          ${c.tagline ? `<div class="ch-tg">${c.tagline}</div>` : ''}
          <div class="ch-btn"><span class="b0">${b0}</span><span class="b1">${b1}</span></div></div>
        <div class="ch-chips">${(o.chips || []).map((x, i) => `<span class="chip ghost" data-in="${(0.85 + i * 0.1).toFixed(2)}">${x}</span>`).join('')}</div>
        <div class="kicker ch-ln" data-in="1.2">${o.link || ''}</div>`;
      const e = outro({ ...o, html, cls: `ch-outro ${o.cls || ''}` });
      const tIn = o.t ?? Z.TL.speechEnd ?? Z.TL.segs[Z.TL.segs.length - 1].o1;
      const subs = e.querySelector('.ch-subs'), sv = +c.subs || 0, dec = String(c.subs ?? '').includes('.') ? 1 : 0;
      counter(subs, tIn + 0.7, tIn + 1.5, 0, sv, (v) => v.toFixed(dec).replace('.', o.decimal ?? ','), 'power3.out');
      const btn = e.querySelector('.ch-btn'), tP = tIn + 1.75;
      A(btn, tP, 0.35, { scale: 0.9 }, { scale: 1 }, 'back.out(3)');
      Z.hooks.push((t) => btn.classList.toggle('on', t >= tP));
      Z.sfx(tP, 'click', -1);
      return e;
    };

    return { A, S, IN, OUT, clamp, ease, prog, track, scene, whip, pop, bg, swap, typer, counter, face, outro, fit, logo, shake, faceCard, channelCard };
  };
})();
