// Web-project reel layout (load after engine.js + kit.js). First built for the "Gilded Bough" reels.
// One stage grammar for the whole batch:
//   title block (top) · website panel 1080×608 (uncropped 16:9 screen recording, never zoomed) · face circle · captions.
//   When the long video has the creator's camera on screen, the panel sits high and her face circle is below it.
//   When it does not (full-screen graphics), the face circle leaves and the panel settles to the middle.
//   The long video's own camera bubble inside the panel is covered by a "halo" (the site's ring motif), so the
//   viewer never sees two faces and never a face over the site.
(function () {
  const Z = window.Z;
  Z.webpanel = Z.gilded = (K, o = {}) => {
    const { $, el } = Z;
    const { prog, ease, A, S } = K;
    const stage = $('#stage');
    const PW = 1080, PH = 608;
    const Y_HI = o.yHi ?? 300, Y_MID = o.yMid ?? 300;   // calm layout: panel 300–908, nothing pinned above
    const FD = o.faceD ?? 520, FY = o.faceY ?? 944;   // big face circle 944–1464, captions 1500–1560, UI below

    // ---------- DOM ----------
    const head = el('div', '', '', stage); head.id = 'head';
    const kick = el('div', '', o.kicker || '', head); kick.id = 'kick';
    const title = el('div', '', '', head); title.id = 'title';
    const panel = el('div', '', '', stage); panel.id = 'panel';
    panel.style.height = PH + 'px';
    const faceW = el('div', '', '', stage); faceW.id = 'faceW';
    const face = el('div', '', '<img alt="">', faceW); face.id = 'face';
    Object.assign(face.style, { left: `${540 - FD / 2}px`, top: `${FY}px`, width: `${FD}px`, height: `${FD}px` });
    const cap = el('div', 'cap', '', stage); cap.id = 'cap';
    // who is talking: fixed from the first frame (the face never slides in), riding the bottom of the circle
    if (o.speaker !== false) {
      const spk = el('div', 'spk', `<div class="spk-n">${o.speakerName || 'Name Surname'}</div><div class="spk-r">${o.speakerRole || 'Developer <span>·</span> YouTuber'}</div>`, stage);
      Z.hooks.push((t) => { const until = o.speakerUntil ?? Math.min(5, Z.TL.segs[0].o1); const v = 1 - prog(t, until - 0.3, until);
        spk.style.opacity = v.toFixed(3); spk.style.visibility = v < 0.01 ? 'hidden' : 'visible'; });
    }

    // ---------- halo ----------
    // source bubble (4K): centre (3344, 1688) r 436 → panel scale 1080/3840
    const sc = PW / 3840;
    const HALO = o.halo || { BR: [3344, 1688, 436] };
    const halos = {};
    for (const [k, [cx, cy, r]] of Object.entries(HALO)) {
      const R = r * sc + 5;
      const h = el('div', 'halo', '', panel);
      Object.assign(h.style, { left: `${cx * sc - R}px`, top: `${cy * sc - R}px`, width: `${2 * R}px`, height: `${2 * R}px`, opacity: 0 });
      const rings = [0.92, 0.74, 0.56, 0.38].map((f, i) => `<circle cx="${R}" cy="${R}" r="${(R * f).toFixed(1)}" fill="none" stroke="rgba(227,184,104,${0.5 - i * 0.08})" stroke-width="1.4" ${i === 0 ? 'stroke-dasharray="2 7"' : ''}/>`).join('');
      h.innerHTML = `<svg viewBox="0 0 ${2 * R} ${2 * R}"><g class="rot">${rings}</g><circle class="arc" cx="${R}" cy="${R}" r="${(R * 0.92).toFixed(1)}" fill="none" stroke="#e3b868" stroke-width="2.4" stroke-linecap="round" transform="rotate(-90 ${R} ${R})"/></svg>
        <div class="no" style="top:${R - 34}px">${o.haloNo || 'i'}</div><div class="lb" style="top:${R + 26}px">${o.haloLabel || 'scroll'}</div>`;
      halos[k] = { el: h, R, arc: h.querySelector('.arc'), rot: h.querySelector('.rot'), no: h.querySelector('.no') };
    }

    // ---------- views ----------
    // views([[t, {top, face, halo, src}] …]): top = layer name shown in the panel, face = camera visible,
    // halo = which source bubble to cover (or null). Everything below is a pure function of t.
    const layers = {};
    const addLayer = (name, segs, remap) => {
      const im = el('img', 'v', null, panel);
      im.style.height = PH + 'px';
      Z.bind(im, name, segs);
      if (remap) Z.remap[name] = remap;
      layers[name] = im;
      return im;
    };
    const addFace = (segs, remap) => { Z.bind(face.querySelector('img'), 'face', segs); if (remap) Z.remap.face = remap; };
    // iris: when the source bubble was only partly inside the recording (it slid in), open the circle only as far as
    // the bubble exists — the face keeps its scale (bubtrack.py writes media/face/mask.json: frame → radius fraction)
    const faceMask = {};
    const loadFaceMask = async (url = 'media/face/mask.json') => {
      try { Object.assign(faceMask, await (await fetch(url, { cache: 'no-store' })).json()); } catch (e) {}
    };
    const fimg = face.querySelector('img');
    Z.hooks.push((t) => {
      let f = 1;
      for (const s of Z.TL.segs) if (t >= s.o0 && t < s.o1) { const n = Math.round((s.a + t - s.o0) * Z.FPS); if (faceMask[n] != null) f = faceMask[n]; break; }
      const d = FD * f, off = (FD - d) / 2;
      Object.assign(face.style, { width: `${d.toFixed(1)}px`, height: `${d.toFixed(1)}px`, left: `${(540 - d / 2).toFixed(1)}px`, top: `${(FY + off).toFixed(1)}px` });
      Object.assign(fimg.style, { width: `${FD}px`, height: `${FD}px`, left: `${(-off).toFixed(1)}px`, top: `${(-off).toFixed(1)}px` });
    });
    let V = [];
    const views = (list) => { V = list.map(([t, v]) => [t, { face: true, halo: null, ...v }]); };
    const stateAt = (t) => { let i = 0; for (let k = 0; k < V.length; k++) if (t >= V[k][0]) i = k; return i; };
    const total = o.total ?? Z.end;
    Z.hooks.push((t) => {
      if (!V.length) return;
      const i = stateAt(t), [t0, v] = V[i], prev = i > 0 ? V[i - 1][1] : v;
      // panel position: eases between high and middle when the face comes or goes
      const pf = ease('power3.inOut')(prog(t, t0 - 0.25, t0 + 0.35));
      const yOf = (s) => (s.face ? Y_HI : Y_MID);
      const y = yOf(prev) + (yOf(v) - yOf(prev)) * pf;
      panel.style.top = `${y.toFixed(1)}px`;
      // face circle: slides down and out / up and in
      const fv = (s) => (s.face ? 1 : 0);
      let fo = fv(prev) + (fv(v) - fv(prev)) * ease('power2.inOut')(prog(t, t0 - 0.3, t0 + 0.2));
      if (o.faceIntro) fo *= ease('power3.out')(prog(t, 0.02, o.faceIntro));   // first-frame entrance of the face circle
      faceW.style.opacity = fo.toFixed(3);
      faceW.style.transform = `translateY(${((1 - fo) * 170).toFixed(1)}px)`;
      faceW.style.visibility = fo < 0.01 ? 'hidden' : 'visible';
      // top layer: quick crossfade on change
      const cf = prog(t, t0 - 0.08, t0 + 0.1);
      for (const [n, im] of Object.entries(layers)) {
        let op = 0;
        if (n === v.top) op = prev.top === v.top ? 1 : cf;
        else if (n === prev.top && prev.top !== v.top) op = 1 - prog(t, t0 + 0.1, t0 + 0.2);   // stays underneath until covered
        im.style.opacity = op.toFixed(3);
        im.style.zIndex = n === v.top ? 2 : 1;
        im.style.visibility = op < 0.01 ? 'hidden' : 'visible';
      }
      // halo: only while the shown footage has the bubble; the arc fills with the reel's progress
      for (const [k, h] of Object.entries(halos)) {
        const on = (s) => (s.halo === k ? 1 : 0);
        const ho = on(prev) + (on(v) - on(prev)) * prog(t, t0 - 0.05, t0 + 0.12);
        h.el.style.opacity = ho.toFixed(3);
        h.el.style.visibility = ho < 0.01 ? 'hidden' : 'visible';
        const L = 2 * Math.PI * h.R * 0.92, p = Math.min(1, t / total);
        h.arc.setAttribute('stroke-dasharray', `${(L * p).toFixed(1)} ${L.toFixed(1)}`);
        h.rot.setAttribute('transform', `rotate(${(t * 6) % 360} ${h.R} ${h.R})`);
      }
    });

    // ---------- title ----------
    const titles = (list) => K.swap(title, list, 26);

    // ---------- YouTube chip (the long video's real views) ----------
    const ytChip = (t0, t1, views, opt = {}) => {
      const YT = '<svg viewBox="0 0 28 20"><rect width="28" height="20" rx="6" fill="#FF0033"/><path d="M11.2 5.6v8.8l7.4-4.4z" fill="#fff"/></svg>';
      const c = el('div', 'ytc', `<div class="th"><img src="${opt.thumb || '../shared/thumb.jpg'}" alt=""></div>
        <div class="tx"><div class="t1">${YT}${opt.label || 'YouTube · uzun video'}</div><div class="t2"><b class="n">0</b> izlenme</div></div>`, stage);
      Object.assign(c.style, { left: '62px', top: `${opt.top ?? 112}px` });
      K.pop(c, t0, t1, { dy: -40, s0: 0.96, sfx: 'pop' });
      K.counter(c.querySelector('.n'), t0 + 0.1, t0 + 1.4, 0, views, (v) => Math.round(v).toLocaleString('tr-TR'));
      // the title block steps aside while the chip is up
      A(head, t0 - 0.1, 0.3, { opacity: 1 }, { opacity: 0 }, 'power2.in');
      A(head, t1, 0.4, { opacity: 0 }, { opacity: 1 }, 'power2.out');
      return c;
    };

    return { loadFaceMask, head, panel, face, faceW, cap, title, kick, halos, layers, addLayer, addFace, views, titles, ytChip, Y_HI, Y_MID, PW, PH, FD, FY };
  };
})();
