/*
  backgrounds.js — Interflow Video Cut 背景氛围库（可选视觉层）
  ---------------------------------------------------------------------------
  把"会动的背景"抽成可复用的多变体模块（对标 curve-motion/curve-atmosphere.js）。
  每个背景是 make<Key>(canvas, opts) → { draw(t) }，draw(t) 是 **时间的闭式函数**
  （位置/亮度都由 t 直接算出，不存逐帧状态、不调 Math.random per-frame），所以
  HyperFrames 确定性 seek 捕获成立（同一 t 两次截图一致）。布局用一次性 seeded RNG
  在 make 时定死，motion 全走 t。

  用法（composition 级，和 curve-atmosphere 完全一样）：
    <canvas id="bg-atmo" width="1080" height="1920"
            style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none;"></canvas>
    <script src="vendor/backgrounds.js"></script>
    // 紧跟 const tl = gsap.timeline({...}) 之后：
    var bg = Backgrounds.make('dark-particles', document.getElementById('bg-atmo'),
                              { accent:'#7aa2ff', density:120, opacity:0.9 });
    tl.to({t:0},{ t:DURATION, duration:DURATION, ease:'none',
                  onUpdate:function(){ bg.draw(this.targets()[0].t); } }, 0);
    bg.draw(0);

  curve:* 键委托给 curve-atmosphere.js（须先加载它）。
*/
(function (global) {
  // 确定性 PRNG（LCG）— 只在 make 时跑，定死布局
  function rng(seed) {
    var s = (seed >>> 0) || 1;
    return function () { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
  }
  function mod(a, n) { return ((a % n) + n) % n; }
  function hexToRgb(h) {
    h = (h || '#ffffff').replace('#', '');
    if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
    return { r: parseInt(h.slice(0, 2), 16), g: parseInt(h.slice(2, 4), 16), b: parseInt(h.slice(4, 6), 16) };
  }
  var TAU = 6.28318530718;

  // ── 1) 暗黑粒子：视差深度场 + 微光呼吸 + 几颗柔焦 bokeh ──────────────────
  function darkParticles(cv, opts) {
    opts = opts || {};
    var ctx = cv.getContext('2d'), W = cv.width, H = cv.height;
    var ac = hexToRgb(opts.accent || '#7aa2ff');
    var N = opts.density || 120, rand = rng(opts.seed || 7), op = opts.opacity == null ? 1 : opts.opacity;
    var P = [], i;
    for (i = 0; i < N; i++) {
      var d = rand();
      P.push({ x0: rand() * W, y0: rand() * H, r: 1.2 + d * 3.4,
        vx: (rand() - 0.5) * (6 + d * 26), vy: (rand() - 0.5) * (6 + d * 26),
        tw: 0.4 + rand() * 1.7, ph: rand() * TAU, base: (0.22 + d * 0.6), tint: rand() < 0.34 });
    }
    var B = [];
    for (i = 0; i < 5; i++) B.push({ x0: rand() * W, y0: rand() * H, r: 130 + rand() * 240,
      vx: (rand() - 0.5) * 9, vy: (rand() - 0.5) * 9, a: 0.05 + rand() * 0.06 });
    function draw(t) {
      ctx.globalCompositeOperation = 'source-over';
      ctx.fillStyle = opts.bg || '#06080f'; ctx.fillRect(0, 0, W, H);
      ctx.globalCompositeOperation = 'lighter';
      for (var j = 0; j < B.length; j++) {
        var b = B[j], bx = mod(b.x0 + b.vx * t, W), by = mod(b.y0 + b.vy * t, H),
          g = ctx.createRadialGradient(bx, by, 0, bx, by, b.r);
        g.addColorStop(0, 'rgba(' + ac.r + ',' + ac.g + ',' + ac.b + ',' + (b.a * op) + ')');
        g.addColorStop(1, 'rgba(' + ac.r + ',' + ac.g + ',' + ac.b + ',0)');
        ctx.fillStyle = g; ctx.beginPath(); ctx.arc(bx, by, b.r, 0, TAU); ctx.fill();
      }
      for (var k = 0; k < P.length; k++) {
        var p = P[k], x = mod(p.x0 + p.vx * t, W), y = mod(p.y0 + p.vy * t, H),
          a = p.base * (0.45 + 0.55 * Math.sin(t * p.tw + p.ph)) * op;
        if (a < 0) a = 0;
        var c = p.tint ? ac : { r: 226, g: 232, b: 245 },
          gg = ctx.createRadialGradient(x, y, 0, x, y, p.r * 4);
        gg.addColorStop(0, 'rgba(' + c.r + ',' + c.g + ',' + c.b + ',' + a + ')');
        gg.addColorStop(1, 'rgba(' + c.r + ',' + c.g + ',' + c.b + ',0)');
        ctx.fillStyle = gg; ctx.beginPath(); ctx.arc(x, y, p.r * 4, 0, TAU); ctx.fill();
        ctx.fillStyle = 'rgba(' + c.r + ',' + c.g + ',' + c.b + ',' + Math.min(1, a * 1.6) + ')';
        ctx.beginPath(); ctx.arc(x, y, p.r * 0.7, 0, TAU); ctx.fill();
      }
      ctx.globalCompositeOperation = 'source-over';
    }
    return { draw: draw };
  }

  // ── 2) 星空：三层深度细星 + 闪烁 + 缓慢横向漂移 + 偶发亮星十字光 ─────────
  function starfield(cv, opts) {
    opts = opts || {};
    var ctx = cv.getContext('2d'), W = cv.width, H = cv.height;
    var N = opts.density || 260, rand = rng(opts.seed || 5), op = opts.opacity == null ? 1 : opts.opacity;
    var S = [], i;
    for (i = 0; i < N; i++) {
      var layer = (rand() * 3) | 0;
      S.push({ x0: rand() * W, y0: rand() * H, r: 0.6 + layer * 0.9 + rand() * 0.6,
        vx: -(4 + layer * 9), tw: 0.5 + rand() * 2.2, ph: rand() * TAU,
        base: 0.3 + rand() * 0.55, flare: rand() < 0.08 });
    }
    var ac = hexToRgb(opts.accent || '#cfe0ff');
    function draw(t) {
      ctx.globalCompositeOperation = 'source-over';
      ctx.fillStyle = opts.bg || '#04050c'; ctx.fillRect(0, 0, W, H);
      ctx.globalCompositeOperation = 'lighter';
      for (var k = 0; k < S.length; k++) {
        var s = S[k], x = mod(s.x0 + s.vx * t, W), y = s.y0,
          a = s.base * (0.4 + 0.6 * Math.sin(t * s.tw + s.ph)) * op;
        if (a < 0) a = 0;
        ctx.fillStyle = 'rgba(' + ac.r + ',' + ac.g + ',' + ac.b + ',' + a + ')';
        ctx.beginPath(); ctx.arc(x, y, s.r, 0, TAU); ctx.fill();
        if (s.flare && a > 0.4) {
          ctx.strokeStyle = 'rgba(' + ac.r + ',' + ac.g + ',' + ac.b + ',' + (a * 0.5) + ')';
          ctx.lineWidth = 1; var L = s.r * 6;
          ctx.beginPath(); ctx.moveTo(x - L, y); ctx.lineTo(x + L, y);
          ctx.moveTo(x, y - L); ctx.lineTo(x, y + L); ctx.stroke();
        }
      }
      ctx.globalCompositeOperation = 'source-over';
    }
    return { draw: draw };
  }

  // ── 3) 极光弥散：几团大号径向渐变沿慢轨漂移 + 暗角 ───────────────────────
  function aurora(cv, opts) {
    opts = opts || {};
    var ctx = cv.getContext('2d'), W = cv.width, H = cv.height;
    var rand = rng(opts.seed || 3), op = opts.opacity == null ? 1 : opts.opacity;
    var hues = opts.hues || ['#3b82f6', '#8b5cf6', '#14b8a6', '#ec4899'];
    var blobs = [], i;
    for (i = 0; i < 4; i++) blobs.push({ cx: 0.2 + rand() * 0.6, cy: 0.2 + rand() * 0.6,
      ax: 0.2 + rand() * 0.28, ay: 0.18 + rand() * 0.26, sx: 0.05 + rand() * 0.08,
      sy: 0.04 + rand() * 0.07, px: rand() * TAU, py: rand() * TAU,
      hue: hues[i % hues.length], r: 0.5 + rand() * 0.35 });
    function draw(t) {
      ctx.globalCompositeOperation = 'source-over';
      ctx.fillStyle = opts.bg || '#05060c'; ctx.fillRect(0, 0, W, H);
      ctx.globalCompositeOperation = 'lighter';
      for (var k = 0; k < blobs.length; k++) {
        var b = blobs[k], x = (b.cx + b.ax * Math.sin(t * b.sx + b.px)) * W,
          y = (b.cy + b.ay * Math.cos(t * b.sy + b.py)) * H,
          R = b.r * Math.max(W, H) * 0.62, c = hexToRgb(b.hue),
          g = ctx.createRadialGradient(x, y, 0, x, y, R);
        g.addColorStop(0, 'rgba(' + c.r + ',' + c.g + ',' + c.b + ',' + (0.22 * op) + ')');
        g.addColorStop(0.5, 'rgba(' + c.r + ',' + c.g + ',' + c.b + ',' + (0.08 * op) + ')');
        g.addColorStop(1, 'rgba(' + c.r + ',' + c.g + ',' + c.b + ',0)');
        ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, R, 0, TAU); ctx.fill();
      }
      ctx.globalCompositeOperation = 'source-over';
      var vg = ctx.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.3, W / 2, H / 2, Math.max(W, H) * 0.75);
      vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.55)');
      ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
    }
    return { draw: draw };
  }

  // ── 4) 网格 HUD：透视地平线 + 滚动地面格 + 收敛纵线 + 地平辉光 ───────────
  function gridHud(cv, opts) {
    opts = opts || {};
    var ctx = cv.getContext('2d'), W = cv.width, H = cv.height;
    var ac = hexToRgb(opts.accent || '#22d3ee'), op = opts.opacity == null ? 1 : opts.opacity;
    function draw(t) {
      ctx.globalCompositeOperation = 'source-over';
      ctx.fillStyle = opts.bg || '#04060a'; ctx.fillRect(0, 0, W, H);
      var horizon = H * 0.46;
      var hg = ctx.createLinearGradient(0, horizon - 220, 0, horizon + 420);
      hg.addColorStop(0, 'rgba(' + ac.r + ',' + ac.g + ',' + ac.b + ',0)');
      hg.addColorStop(0.5, 'rgba(' + ac.r + ',' + ac.g + ',' + ac.b + ',' + (0.12 * op) + ')');
      hg.addColorStop(1, 'rgba(' + ac.r + ',' + ac.g + ',' + ac.b + ',0)');
      ctx.fillStyle = hg; ctx.fillRect(0, horizon - 220, W, 640);
      var rows = 18, scroll = (t * 0.25) % 1, i;
      for (i = 0; i < rows; i++) {
        var p = (i + scroll) / rows, y = horizon + (H - horizon) * (p * p), a = (0.05 + 0.42 * p) * op;
        ctx.strokeStyle = 'rgba(' + ac.r + ',' + ac.g + ',' + ac.b + ',' + a + ')';
        ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
      }
      var cols = 14, vx = W / 2;
      for (i = 0; i <= cols; i++) {
        var fx = (i / cols) * 2 - 1, topx = vx + fx * (W * 0.06), botx = vx + fx * (W * 0.95),
          a2 = (0.07 + 0.18 * Math.abs(fx)) * op;
        ctx.strokeStyle = 'rgba(' + ac.r + ',' + ac.g + ',' + ac.b + ',' + a2 + ')';
        ctx.lineWidth = 1.4; ctx.beginPath(); ctx.moveTo(topx, horizon); ctx.lineTo(botx, H); ctx.stroke();
      }
      ctx.strokeStyle = 'rgba(' + ac.r + ',' + ac.g + ',' + ac.b + ',' + (0.7 * op) + ')';
      ctx.lineWidth = 2.5; ctx.beginPath(); ctx.moveTo(0, horizon); ctx.lineTo(W, horizon); ctx.stroke();
    }
    return { draw: draw };
  }

  // ── 5) 弥散渐变：多团大号径向渐变缓慢互相位移（高级暗调，最克制）────────
  function meshGradient(cv, opts) {
    opts = opts || {};
    var ctx = cv.getContext('2d'), W = cv.width, H = cv.height;
    var rand = rng(opts.seed || 9), op = opts.opacity == null ? 1 : opts.opacity;
    var hues = opts.hues || [opts.accent || '#6d5efc', '#2563eb', '#0f766e'];
    var pts = [], i;
    for (i = 0; i < hues.length; i++) pts.push({ x: rand(), y: rand(), sx: 0.035 + rand() * 0.05,
      sy: 0.03 + rand() * 0.05, px: rand() * TAU, py: rand() * TAU,
      ax: 0.16 + rand() * 0.16, ay: 0.16 + rand() * 0.16, hue: hues[i] });
    function draw(t) {
      ctx.globalCompositeOperation = 'source-over';
      ctx.fillStyle = opts.bg || '#0a0a14'; ctx.fillRect(0, 0, W, H);
      for (var k = 0; k < pts.length; k++) {
        var p = pts[k], x = (p.x + p.ax * Math.sin(t * p.sx + p.px)) * W,
          y = (p.y + p.ay * Math.cos(t * p.sy + p.py)) * H,
          R = Math.max(W, H) * 0.7, c = hexToRgb(p.hue),
          g = ctx.createRadialGradient(x, y, 0, x, y, R);
        g.addColorStop(0, 'rgba(' + c.r + ',' + c.g + ',' + c.b + ',' + (0.5 * op) + ')');
        g.addColorStop(1, 'rgba(' + c.r + ',' + c.g + ',' + c.b + ',0)');
        ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
      }
      var vg = ctx.createRadialGradient(W / 2, H * 0.42, Math.min(W, H) * 0.2, W / 2, H / 2, Math.max(W, H) * 0.7);
      vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.42)');
      ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
    }
    return { draw: draw };
  }

  var FACTORIES = {
    'dark-particles': darkParticles, 'starfield': starfield,
    'aurora': aurora, 'grid-hud': gridHud, 'mesh-gradient': meshGradient
  };

  // make(key, canvas, opts) — key 是上面之一，或 'curve:<曲线名>' 委托给 curve-atmosphere
  function make(key, cv, opts) {
    if (key && key.indexOf('curve:') === 0) {
      if (!global.CurveAtmosphere) throw new Error('backgrounds: curve:* 需要先加载 curve-atmosphere.js');
      var o = Object.assign({}, opts, { curve: key.slice(6) });
      return global.CurveAtmosphere.makeCurveAtmosphere(cv, o);
    }
    var f = FACTORIES[key]; if (!f) throw new Error('backgrounds: 未知背景 ' + key);
    return f(cv, opts || {});
  }

  var api = { make: make, keys: Object.keys(FACTORIES),
    curveKeys: ['rose', 'lissajous', 'lemniscate', 'hypotrochoid', 'cardioid', 'heart', 'fourier', 'butterfly'] };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  global.Backgrounds = api;
})(typeof window !== 'undefined' ? window : this);
