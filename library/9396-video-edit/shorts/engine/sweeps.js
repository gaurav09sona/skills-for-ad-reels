// Full-screen sweeps over every cut (2026-11-25: "görüntümü blurlaştırmışsın, iğrenç" → "büyük ekran geçiş ekranı yap,
// kesintiler görünmez"). Never blur the face to hide a cut. A dark slab sweeps in from the right, covers the frame while
// the cut (and any inserted pause) happens, and leaves to the left. Chapter joins carry a big title on the slab.
// Covered: every join between pieces + every cut of the long video itself inside a piece (her face jumps there too;
// pass the cut list as `cuts`, in source seconds). Cuts closer than `merge` s share one cover. Captions stay above.
// Also: a piece's `air` can reach over a long-video cut, showing the other take for a few frames; frameFix holds the
// piece's own first/last frame there.
// usage (after engine.js, kit.js): const sw = Z.sweeps(K, { cuts: await (await fetch('../work/progjoins.json')).json(),
//   labels: { 'seg:r': '<small>01</small>Earshot', 'src:59.833': '…', s1: '…' }, extra: [[t, 's1']], merge: 1.5 })
(function () {
  const Z = window.Z;
  Z.sweeps = (K, o = {}) => {
    const stage = Z.$('#stage'), FPS = Z.FPS, cuts = o.cuts || [];
    const IN = o.in ?? 0.2, OUT = o.out ?? 0.22;
    const joins = [];
    Z.TL.segs.slice(1).forEach((s, i) => { const p = Z.TL.segs[i]; const h = Math.max(0.1, s.o0 - p.o1 + 0.06), c = (p.o1 + s.o0) / 2;
      joins.push({ s0: c - h / 2, s1: c + h / 2, keys: ['seg:' + s.id] }); });
    if (o.ownCuts !== false) for (const sg of Z.TL.segs) for (const j of cuts) {
      if (!(j > sg.a + 0.12 && j < sg.b - 0.12)) continue;
      const tj = sg.o0 + (j - sg.a);
      joins.push({ s0: tj - 0.05, s1: tj + 0.05, keys: ['src:' + j] });
    }
    joins.push(...(o.extra || []).map((x) => ({ s0: x[0] - 0.05, s1: x[0] + 0.05, keys: [x[1]] })));
    joins.sort((x, y) => x.s0 - y.s0);
    const keep = [];
    for (const j of joins) {
      const last = keep[keep.length - 1];
      if (last && j.s0 - last.s1 < (o.merge ?? 1.5)) { last.s1 = Math.max(last.s1, j.s1); last.keys.push(...j.keys); continue; }
      keep.push({ ...j, keys: [...j.keys] });
    }
    const labels = o.labels || {};
    const slabs = keep.map((j) => {
      const lab = j.keys.map((k) => labels[k]).find((x) => x != null);
      if (lab && j.s1 - j.s0 < 0.42) { const c = (j.s0 + j.s1) / 2; j.s0 = c - 0.21; j.s1 = c + 0.21; }
      const sl = Z.el('div', 'slab', lab ? `<div class="sl-t">${lab}</div>` : '', stage);
      K.track(sl, { x: 1150, o: 1 }, [[j.s0 - IN, IN, { x: 0 }, 'power2.in'], [j.s1, OUT, { x: -1150 }, 'power2.out']], { blur: 0 });
      Z.sfx(j.s0 - 0.02, 'swoosh', lab ? -6 : -10);
      return { ...j, lab };
    });
    Z.frameFix = (layer, t, f) => {
      for (const sg of Z.TL.segs) {
        if (t < sg.o0 || t >= sg.o1) continue;
        const src = sg.a + (t - sg.o0);
        if (Math.abs(f / FPS - src) > 0.1) return f;
        for (const j of cuts) {
          if (j > sg.a - 0.01 && j < sg.a + 0.4 && src < j) return Math.ceil(j * FPS);
          if (j > sg.b - 0.4 && j < sg.b + 0.01 && src >= j) return Math.floor(j * FPS) - 1;
        }
        return f;
      }
      return f;
    };
    return slabs;
  };
})();
