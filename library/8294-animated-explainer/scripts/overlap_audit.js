(() => {
  const EPS = 2;
  const IGNORE = new Set(["fx", "background", "particle", "decor"]);

  const intersect = (a, b) => {
    const w = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);
    const h = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y);
    return w > EPS && h > EPS ? { w, h, pen: Math.min(w, h) } : null;
  };

  const pairKey = (a, b) => [a, b].sort().join("|");

  const allowed = (a, b, t) => {
    if (Array.isArray(a.allow) && a.allow.includes(b.id)) return true;
    if (Array.isArray(b.allow) && b.allow.includes(a.id)) return true;
    for (const entry of window.auditAllow ?? []) {
      if (!Array.isArray(entry) || entry.length < 2) continue;
      if (pairKey(entry[0], entry[1]) !== pairKey(a.id, b.id)) continue;
      if (entry.length >= 4 && (t < entry[2] || t > entry[3])) continue;
      return true;
    }
    return false;
  };

  const safe = (box, w, h) => {
    const m = 0.05 * Math.min(w, h);
    return box.x >= m && box.y >= m && box.x + box.w <= w - m && box.y + box.h <= h - m;
  };

  window.__overlapAudit = (step = 0.5) => {
    const end = Number(window.END ?? 0);
    const boxesAt = window.auditBoxes;
    const out = { step, samples: 0, duration: end, violations: [], safe_area: [] };
    if (typeof boxesAt !== "function") {
      out.error = "window.auditBoxes(t) is not defined";
      return out;
    }
    const canvas = document.querySelector("canvas");
    const cw = canvas?.width ?? 1920;
    const ch = canvas?.height ?? 1080;

    for (let t = 0; t <= end + 1e-6; t += step) {
      const time = Math.min(Number(t.toFixed(3)), end);
      const boxes = (boxesAt(time) ?? []).filter((b) => b && !b.hidden && !IGNORE.has(b.kind));
      out.samples += 1;

      for (let i = 0; i < boxes.length; i++) {
        if (!safe(boxes[i], cw, ch)) {
          out.safe_area.push({ t: time, id: boxes[i].id });
        }
        for (let j = i + 1; j < boxes.length; j++) {
          const a = boxes[i];
          const b = boxes[j];
          if (allowed(a, b, time)) continue;
          const hit = intersect(a, b);
          if (!hit) continue;
          if (a.kind === "character" && b.kind === "character") {
            const smaller = Math.min(a.w * a.h, b.w * b.h);
            if (hit.w * hit.h < smaller * 0.12) continue;
          }
          out.violations.push({
            t: time,
            a: a.id,
            b: b.id,
            kinds: [a.kind, b.kind],
            pen: Number(hit.pen.toFixed(1))
          });
        }
      }
    }

    out.clean = out.violations.length === 0 && out.safe_area.length === 0;
    out.summary = `${out.violations.length} collisions, ${out.safe_area.length} safe-area warnings across ${out.samples} samples`;
    return out;
  };

  return "overlap audit ready: call __overlapAudit(0.5)";
})();
