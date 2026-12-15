/* Scene library. Each scene: (p, R, t, s, C, motion)
   R = region {x,y,w,h, full, soft, dark}; t = seconds since the slide appeared (fixed when motion is off);
   s = the slide; C = palette. Scenes draw flat shapes in the palette, quietly enough that text stays readable.
   This file is the shared library and is refreshed on every build: put a deck's own scenes in custom-scenes.js. */
window.SCENES = window.SCENES || {};
{
  const S = window.SCENES;
  const ease = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 - Math.pow(1 - x, 3);
  const tone = (p, R, C, light, dark) => R.dark ? p.color(dark) : p.color(light);
  const alpha = (p, col, a) => { const c = p.color(col); c.setAlpha(a); return c; };

  // ---- the lineman: hard hat, tool belt; walks (phase) or climbs ----
  S._walker = (p, x, y, k, phase, C, dark, climbing = false) => {
    p.push(); p.translate(x, y); p.scale(k);
    const body = dark ? '#F3ECF2' : C.ink, hat = dark ? C.lilac : C.plum;
    p.stroke(body); p.strokeWeight(7); p.strokeCap(p.ROUND);
    const sw = climbing ? 0 : Math.sin(phase) * 0.6;
    // legs
    if (climbing) { const c = Math.sin(phase) * 10; p.line(0, -60, -10, -30 + c); p.line(-10, -30 + c, -2, 0 + c); p.line(0, -60, 10, -32 - c); p.line(10, -32 - c, 4, -4 - c); }
    else { p.line(0, -60, Math.sin(sw) * 26, -2); p.line(0, -60, -Math.sin(sw) * 26, -2); }
    // torso
    p.line(0, -60, 0, -112);
    // arms
    if (climbing) { const c = Math.cos(phase) * 12; p.line(0, -104, 16, -138 + c); p.line(0, -104, 16, -126 - c); }
    else { p.line(0, -104, -Math.sin(sw) * 22, -72); p.line(0, -104, Math.sin(sw) * 22, -72); }
    // tool belt
    p.noStroke(); p.fill(hat); p.rect(-11, -66, 22, 8, 2); p.rect(8, -66, 10, 16, 2);
    // head and hard hat
    p.fill(body); p.circle(0, -126, 22);
    p.fill(hat); p.arc(0, -130, 30, 26, p.PI, p.TWO_PI, p.CHORD); p.rect(-18, -131, 36, 4, 2);
    p.pop();
  };

  // ---- telephone poles with sagging wires; a lineman climbs the nearest pole ----
  S.poles = (p, R, t, s, C, motion) => {
    const base = R.y + R.h * (R.full ? 0.86 : 0.92);
    const line = R.dark ? alpha(p, C.lilac, 150) : R.soft ? alpha(p, C.ink3, 110) : p.color(C.ink2);
    const wood = R.dark ? alpha(p, C.lilac, 200) : R.soft ? alpha(p, C.ink3, 140) : p.color(C.ink);
    p.stroke(R.dark ? alpha(p, C.lilac, 90) : p.color(C.rule)); p.strokeWeight(2); p.line(R.x, base, R.x + R.w, base);
    const n = R.full ? 6 : 4;
    const poles = [];
    for (let i = 0; i < n; i++) {
      const u = i / (n - 1);
      const x = R.x + R.w * (0.12 + 0.82 * u);
      const h = (R.full ? R.h * 0.62 : R.h * 0.78) * (1 - 0.45 * u);
      poles.push({x, top: base - h, h});
    }
    // wires: three per crossarm, sway gently
    p.noFill(); p.stroke(line); p.strokeWeight(2);
    for (let w = 0; w < 3; w++) {
      for (let i = 0; i < n - 1; i++) {
        const a = poles[i], b = poles[i + 1];
        const off = (w - 1) * 0.11;
        const ax = a.x + off * a.h, bx = b.x + off * b.h;
        const ay = a.top + a.h * 0.06, by = b.top + b.h * 0.06;
        const sag = 26 + 6 * Math.sin(t * 1.1 + i + w);
        p.beginShape();
        for (let k = 0; k <= 20; k++) { const u = k / 20; p.vertex(ax + (bx - ax) * u, ay + (by - ay) * u + sag * 4 * u * (1 - u)); }
        p.endShape();
      }
    }
    // poles and crossarms
    for (const q of poles) {
      p.stroke(wood); p.strokeWeight(Math.max(5, q.h * 0.028)); p.line(q.x, base, q.x, q.top);
      p.strokeWeight(Math.max(4, q.h * 0.02)); p.line(q.x - q.h * 0.14, q.top + q.h * 0.06, q.x + q.h * 0.14, q.top + q.h * 0.06);
      p.noStroke(); p.fill(R.dark ? C.lilac : C.plum);
      for (let w = -1; w <= 1; w++) p.circle(q.x + w * q.h * 0.11, q.top + q.h * 0.06 - 5, Math.max(5, q.h * 0.018));
    }
    // the lineman climbs pole 0, pauses at the top, climbs down again
    const q = poles[0];
    const cyc = (t % 14) / 14;
    const up = cyc < 0.35 ? ease(cyc / 0.35) : cyc < 0.6 ? 1 : 1 - ease((cyc - 0.6) / 0.35);
    const climbY = base - (q.h * 0.78) * up;
    const k = Math.max(0.45, q.h / 620);
    S._walker(p, q.x - 12 * k, climbY, k, t * 6, C, R.dark, true);
    if (cyc > 0.38 && cyc < 0.58 && motion && Math.floor(t * 8) % 3 === 0) { // spark of work at the top
      p.noStroke(); p.fill(R.dark ? '#fff' : C.plum); p.circle(q.x + 14 * k, q.top + q.h * 0.08, 8 * k);
    }
  };

  // ---- copper becomes fiber: strands thicken and carry more and more data ----
  S.fiber = (p, R, t, s, C, motion) => {
    const n = R.h < 420 ? 4 : 6, grow = ease(Math.min(1, t / 6)), fit = Math.min(1, R.h / 520);
    for (let i = 0; i < n; i++) {
      const y0 = R.y + R.h * (0.18 + 0.64 * i / (n - 1));
      const thick = (2 + 16 * grow * (0.6 + 0.4 * Math.sin(i * 1.7) ** 2)) * fit;
      const col = p.lerpColor(p.color(R.dark ? C.lilac : C.ink3), p.color(R.dark ? '#fff' : C.plum), grow);
      p.noFill(); p.stroke(col); p.strokeWeight(thick); p.strokeCap(p.ROUND);
      const pts = [];
      for (let k = 0; k <= 40; k++) { const u = k / 40; pts.push([R.x + R.w * u, y0 + Math.sin(u * 5 + i + t * 0.6) * 10]); }
      p.beginShape(); pts.forEach(q => p.vertex(q[0], q[1])); p.endShape();
      // packets: count rises with capacity
      const m = 1 + Math.floor(grow * 6);
      p.noStroke(); p.fill(R.dark ? C.plumDeep : '#fff');
      for (let j = 0; j < m; j++) {
        const u = ((t * (0.08 + 0.05 * grow) + j / m + i * 0.13) % 1);
        const q = pts[Math.floor(u * 40)];
        p.rect(q[0] - thick * 0.9, q[1] - thick * 0.28, thick * 1.8, thick * 0.56, thick * 0.28);
      }
    }
  };

  // ---- central office with lines out to houses; calls light up the lines ----
  S.exchange = (p, R, t, s, C, motion) => {
    const cx = R.x + R.w * 0.5, cy = R.y + R.h * (R.full ? 0.7 : 0.62);
    const ink = R.dark ? C.lilac : R.soft ? C.ink3 : C.ink;
    const houses = 9;
    for (let i = 0; i < houses; i++) {
      const a = p.PI + p.PI * (i + 0.5) / houses;
      const r = Math.min(R.w, R.h * 1.6) * 0.42;
      const hx = cx + Math.cos(a) * r, hy = cy + Math.sin(a) * r * 0.7;
      const busy = Math.sin(t * 1.3 + i * 2.1) > 0.35;
      p.stroke(busy ? (R.dark ? '#fff' : C.plum) : alpha(p, ink, 120)); p.strokeWeight(busy ? 4 : 2);
      p.line(cx, cy - 30, hx, hy + 10);
      p.noStroke(); p.fill(ink);
      p.rect(hx - 16, hy - 6, 32, 22, 2); p.triangle(hx - 20, hy - 6, hx + 20, hy - 6, hx, hy - 24);
      if (busy && motion) { const u = (t * 0.7 + i * 0.3) % 1; p.fill(R.dark ? '#fff' : C.plum); p.circle(cx + (hx - cx) * u, cy - 30 + (hy + 10 - cy + 30) * u, 9); }
    }
    p.noStroke(); p.fill(R.dark ? C.lilac : C.plum); p.rect(cx - 70, cy - 60, 140, 100, 3);
    p.fill(R.dark ? C.plumDeep : '#fff');
    for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) p.rect(cx - 56 + c * 30, cy - 48 + r * 28, 16, 14, 1);
  };

  // ---- cell towers and signal arcs over a network of links ----
  S.network = (p, R, t, s, C, motion) => {
    const ink = R.dark ? C.lilac : R.soft ? C.ink3 : C.ink;
    const nodes = [];
    for (let i = 0; i < 7; i++) nodes.push([R.x + R.w * (0.1 + 0.8 * ((i * 0.61803) % 1)), R.y + R.h * (0.25 + 0.6 * ((i * 0.3819 + 0.2) % 1))]);
    p.strokeWeight(2);
    for (let i = 0; i < nodes.length; i++) for (let j = i + 1; j < nodes.length; j++) {
      const d = p.dist(...nodes[i], ...nodes[j]);
      if (d < R.w * 0.42) {
        p.stroke(alpha(p, ink, 110)); p.line(...nodes[i], ...nodes[j]);
        if (motion) { const u = (t * 0.35 + i * 0.17 + j * 0.11) % 1; p.noStroke(); p.fill(R.dark ? '#fff' : C.plum); p.circle(nodes[i][0] + (nodes[j][0] - nodes[i][0]) * u, nodes[i][1] + (nodes[j][1] - nodes[i][1]) * u, 7); }
      }
    }
    nodes.forEach(([x, y], i) => {
      if (i % 2 === 0) { // tower
        p.stroke(ink); p.strokeWeight(3); p.line(x, y + 40, x - 14, y + 40); p.line(x - 7, y + 40, x, y - 10); p.line(x + 7, y + 40, x, y - 10); p.line(x, y + 40, x + 14, y + 40);
        p.noFill(); p.stroke(R.dark ? C.lilac : C.plum);
        for (let k = 0; k < 3; k++) { const ph = ((t * 0.6 + k / 3) % 1); p.strokeWeight(2.5 * (1 - ph)); p.arc(x, y - 10, 30 + ph * 90, 30 + ph * 90, -p.PI * 0.8, -p.PI * 0.2); }
      } else { p.noStroke(); p.fill(ink); p.circle(x, y, 14); }
    });
  };

  // ---- a switchboard: cords connect jacks, calls come and go ----
  S.switchboard = (p, R, t, s, C, motion) => {
    const cols = 8, rows = 5;
    const gx = R.w / (cols + 1), gy = R.h * 0.6 / (rows + 1), oy = R.y + R.h * 0.12;
    const jack = (c, r) => [R.x + gx * (c + 1), oy + gy * (r + 1)];
    p.noStroke(); p.fill(R.dark ? alpha(p, C.lilac, 40) : C.tint); p.rect(R.x + gx * 0.4, oy + gy * 0.4, gx * (cols + 0.2), gy * (rows + 0.2), 6);
    for (let c = 0; c < cols; c++) for (let r = 0; r < rows; r++) { const [x, y] = jack(c, r); p.fill(R.dark ? C.lilac : C.ink); p.circle(x, y, 10); }
    for (let k = 0; k < 6; k++) {
      const seed = Math.floor(t / 2.2 + k * 0.37);
      const a = jack((seed * 5 + k) % cols, (seed * 3 + k) % rows), b = jack((seed * 7 + k * 3) % cols, (seed + k * 2) % rows);
      const life = (t / 2.2 + k * 0.37) % 1;
      const col = p.color(R.dark ? '#fff' : C.plum); col.setAlpha(255 * Math.min(1, Math.sin(life * Math.PI) * 1.6));
      p.noFill(); p.stroke(col); p.strokeWeight(4);
      p.bezier(a[0], a[1], a[0], a[1] + 120, b[0], b[1] + 120, b[0], b[1]);
    }
  };

  // ---- bar chart from slide.chart.data, bars grow in and sway slightly ----
  S.bars = (p, R, t, s, C, motion) => {
    const d = (s.chart && s.chart.data) || [];
    if (!d.length) return;
    const vals = d.map(r => +r[1]);
    const max = Math.max(...vals.map(Math.abs), 1), hasNeg = vals.some(v => v < 0);
    const top = R.y + 60, bot = R.y + R.h - 60;
    const zero = hasNeg ? top + (bot - top) * (Math.max(...vals, 0) / (Math.max(...vals, 0) - Math.min(...vals, 0))) : bot;
    const scale = (hasNeg ? (bot - top) / (Math.max(...vals, 0) - Math.min(...vals, 0)) : (bot - top) / max);
    const bw = R.w / d.length;
    p.stroke(R.dark ? C.lilac : C.ink3); p.strokeWeight(2); p.line(R.x, zero, R.x + R.w, zero);
    p.textAlign(p.CENTER, p.CENTER); p.textSize(d.length > 10 ? 15 : 19);
    d.forEach((r, i) => {
      const g = ease(Math.min(1, (t - i * 0.08) / 1.1));
      const sway = motion ? 1 + 0.025 * Math.sin(t * 1.4 + i * 0.9) : 1;
      const v = vals[i] * g * sway, h = v * scale;
      const x = R.x + bw * i + bw * 0.18;
      p.noStroke(); p.fill(v >= 0 ? (R.dark ? C.lilac : C.plum) : (R.dark ? '#B9A6B7' : C.ink3));
      p.rect(x, v >= 0 ? zero - h : zero, bw * 0.64, Math.abs(h), 3);
      p.fill(R.dark ? '#fff' : C.ink2);
      p.text(r[0], x + bw * 0.32, v >= 0 ? zero + 18 : zero - 18);
      if (g > 0.95) { p.fill(R.dark ? '#fff' : C.ink); p.text(`${r[1]}${(s.chart && s.chart.unit) || ''}`, x + bw * 0.32, v >= 0 ? zero - h - 16 : zero + Math.abs(h) + 16); }
    });
  };

  // ---- timeline: the line draws itself, dots appear, the lineman walks along ----
  S.timeline = (p, R, t, s, C, motion) => {
    const items = s.timeline || [];
    const y = R.y + 100;
    const prog = ease(Math.min(1, t / (0.8 + items.length * 0.35)));
    p.stroke(R.dark ? C.lilac : C.rule); p.strokeWeight(6); p.line(R.x, y, R.x + R.w, y);
    p.stroke(R.dark ? '#fff' : C.plum); p.line(R.x, y, R.x + R.w * prog, y);
    const at = u => R.x + R.w * (0.07 + 0.86 * u);   // matches the HTML labels (7%..93%)
    items.forEach((_, j) => {
      const u = items.length > 1 ? j / (items.length - 1) : 0.5;
      if (u <= prog + 0.001) { p.noStroke(); p.fill(R.dark ? '#fff' : C.plum); p.circle(at(u), y, 22); p.fill(R.dark ? C.plumDeep : '#fff'); p.circle(at(u), y, 9); }
    });
    S._walker(p, at(prog), y - 14, 0.62, motion && prog < 1 ? t * 8 : 0, C, R.dark);
  };

  // ---- a ledger: grid and a line that draws itself (finance, rates, ratios) ----
  S.ledger = (p, R, t, s, C, motion) => {
    const d = (s.chart && s.chart.data && s.chart.data.map(r => +r[1])) || [3, 4, 3.6, 5, 4.4, 6, 5.8, 7.2];
    p.stroke(R.dark ? alpha(p, C.lilac, 60) : C.rule); p.strokeWeight(1);
    for (let i = 0; i <= 6; i++) { const y = R.y + R.h * (0.15 + 0.7 * i / 6); p.line(R.x, y, R.x + R.w, y); }
    const mn = Math.min(...d), mx = Math.max(...d), g = ease(Math.min(1, t / 3));
    p.noFill(); p.stroke(R.dark ? '#fff' : C.plum); p.strokeWeight(5);
    p.beginShape();
    d.forEach((v, i) => { const u = i / (d.length - 1); if (u <= g) p.vertex(R.x + R.w * u, R.y + R.h * (0.85 - 0.7 * (v - mn) / (mx - mn || 1))); });
    p.endShape();
  };

  S.none = () => {};
}
