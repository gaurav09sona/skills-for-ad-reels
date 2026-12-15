
/* ============================================================= RUANG 3D (momen 2D → 3D) */
/* Wadah apa pun (kartu, jendela, hp, kelompok, foto) bisa dimiringkan dalam perspektif: miring {x, y, z} derajat,
   jarak kamera `jarak` (px desain, bawaan 1800), dan `pisah` (px) memisahkan anak-anaknya jadi lapisan bertingkat
   (UI "meledak" jadi lapisan). Elemen digambar ke kanvas lepas lalu dipetakan ke jaring segitiga 10×10 di kanvas 2D
   (afin per segitiga ≈ perspektif), tanpa WebGL: cepat di GPU, sama di cloud tanpa GPU. */
function putar3(p, rx, ry, rz) {
  let [x, y, z] = p; const cx = Math.cos(rx), sx = Math.sin(rx), cy = Math.cos(ry), sy = Math.sin(ry), cz = Math.cos(rz), sz = Math.sin(rz);
  [y, z] = [y * cx - z * sx, y * sx + z * cx]; [x, z] = [x * cy + z * sy, -x * sy + z * cy]; [x, y] = [x * cz - y * sz, x * sz + y * cz]; return [x, y, z];
}
const KANVAS_LEPAS = [];
function kanvasLepas(i, w0, h0) { const cv = KANVAS_LEPAS[i] || (KANVAS_LEPAS[i] = document.createElement('canvas')); if (cv.width !== w0 || cv.height !== h0) { cv.width = w0; cv.height = h0; } const o = cv.getContext('2d'); o.setTransform(1, 0, 0, 1, 0, 0); o.clearRect(0, 0, w0, h0); return [cv, o]; }
/** gambar segitiga sumber (piksel kanvas) ke segitiga tujuan (piksel layar) dengan transform afin; tujuan dilebarkan 0,6 px supaya tanpa celah */
function petaSegitiga(c, cv, s0, s1, s2, d0, d1, d2) {
  const [x0, y0] = s0, [x1, y1] = s1, [x2, y2] = s2, den = (x0 - x2) * (y1 - y2) - (x1 - x2) * (y0 - y2); if (Math.abs(den) < 1e-9) return;
  const [u0, v0] = d0, [u1, v1] = d1, [u2, v2] = d2;
  const a = ((u0 - u2) * (y1 - y2) - (u1 - u2) * (y0 - y2)) / den, cc = ((x0 - x2) * (u1 - u2) - (x1 - x2) * (u0 - u2)) / den, e = u2 - a * x2 - cc * y2;
  const b = ((v0 - v2) * (y1 - y2) - (v1 - v2) * (y0 - y2)) / den, d = ((x0 - x2) * (v1 - v2) - (x1 - x2) * (v0 - v2)) / den, f = v2 - b * x2 - d * y2;
  const mx = (u0 + u1 + u2) / 3, my = (v0 + v1 + v2) / 3, lebar = (p) => { const dx = p[0] - mx, dy = p[1] - my, L = Math.hypot(dx, dy) || 1; return [p[0] + dx / L * .4, p[1] + dy / L * .4]; };
  const [p0, p1, p2] = [lebar(d0), lebar(d1), lebar(d2)];
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.beginPath(); c.moveTo(p0[0], p0[1]); c.lineTo(p1[0], p1[1]); c.lineTo(p2[0], p2[1]); c.closePath(); c.clip();
  c.setTransform(a, b, cc, d, e, f); c.drawImage(cv, 0, 0); c.restore();
}
function gambarMiring(c, el, P, lt, sisa, T) {
  const J = JENIS[el.jenis], mir = P.miring || {}, rx = (mir.x || 0) * Math.PI / 180, ry = (mir.y || 0) * Math.PI / 180, rz = (mir.z || 0) * Math.PI / 180;
  const m = c.getTransform(), sc = Math.hypot(m.a, m.b), mar = ux(60), bw = P._w + mar * 2, bh = P._h + mar * 2;
  const tw = Math.min(4096, Math.ceil(bw * sc)), th = Math.min(4096, Math.ceil(bh * sc)), s = tw / bw;
  const d = ux(P.jarak || 1800), pisah = ux(P.pisah || 0), aktifLama = REG.aktif; REG.aktif = false;
  const lapis = [];
  const render = (i, fn) => { const [cv, o] = kanvasLepas(i, tw, th); o.setTransform(s, 0, 0, s, bw / 2 * s, bh / 2 * s); o.globalAlpha = 1; fn(o); return cv; };
  if (pisah > 0 && el.isi) {
    lapis.push({ cv: render(0, o => J.gambar(o, Object.assign({}, el, { isi: null }), P, lt, sisa, T)), z: 0 });
    el.isi.forEach((a, i) => lapis.push({ cv: render(i + 1, o => { a._latarDi = warna(P.warna, 'kartu'); gambarElemen(o, a, T, { x: -P._w / 2, y: -P._h / 2, w: P._w, h: P._h }); }), z: pisah * (i + 1) }));
  } else lapis.push({ cv: render(0, o => { J.gambar(o, el, P, lt, sisa, T); if (el.isi && !J.isiSendiri) gambarIsi(o, el, P, T); }), z: 0 });
  REG.aktif = aktifLama;
  const proyeksi = (x, y, z) => { const q = putar3([x, y, z], rx, ry, rz), f = d / Math.max(1, d - q[2]); const p = m.transformPoint(new DOMPoint(q[0] * f, q[1] * f)); return [p.x, p.y]; };
  if (P.bayangan ?? G.bayangan) { // bayangan lembut di bawah lapisan dasar
    const sd = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => proyeksi(a * P._w / 2, b * P._h / 2, 0));
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.beginPath(); sd.forEach((p, i) => (i ? c.lineTo(p[0] - 1e4, p[1] + 26 * U * SK) : c.moveTo(p[0] - 1e4, p[1] + 26 * U * SK))); c.closePath();
    c.shadowColor = `rgba(0,0,0,${LATAR_TERANG ? .16 : .45})`; c.shadowBlur = 60 * U * SK; c.shadowOffsetX = 1e4; c.fillStyle = '#000'; c.fill(); c.restore();
  }
  const N = P.jaring || Math.max(3, Math.min(10, Math.round(Math.max(Math.abs(mir.x || 0), Math.abs(mir.y || 0)) / 3)));
  for (const L of lapis) {
    const g = []; for (let j = 0; j <= N; j++) { const r = []; for (let i = 0; i <= N; i++) r.push(proyeksi(-bw / 2 + bw * i / N, -bh / 2 + bh * j / N, L.z)); g.push(r); }
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
      const s00 = [tw * i / N, th * j / N], s10 = [tw * (i + 1) / N, th * j / N], s01 = [tw * i / N, th * (j + 1) / N], s11 = [tw * (i + 1) / N, th * (j + 1) / N];
      petaSegitiga(c, L.cv, s00, s10, s11, g[j][i], g[j][i + 1], g[j + 1][i + 1]);
      petaSegitiga(c, L.cv, s00, s11, s01, g[j][i], g[j + 1][i + 1], g[j + 1][i]);
    }
  }
}
