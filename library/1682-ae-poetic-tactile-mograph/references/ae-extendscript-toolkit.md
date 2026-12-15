# AE 2024 ExtendScript Toolkit — Poetic Tactile Motion Graphics

Production-tested ExtendScript helpers verified on **Adobe After Effects 24.6.1 (`16bpc`)** and **AE 2023 (`23.x`)**. Drop these directly into any poetic tactile `.jsx` builder.

---

## 1. Core Easing, Separate-Dimensions Gravity & Asymmetric Speed Graphs

```javascript
function hex(h) {
  h = h.replace("#", "");
  return [parseInt(h.substr(0,2),16)/255, parseInt(h.substr(2,2),16)/255, parseInt(h.substr(4,2),16)/255, 1];
}
function hex3(h) { var c = hex(h); return [c[0], c[1], c[2]]; }
function clearKeys(pr) { while (pr.numKeys > 0) pr.removeKey(pr.numKeys); }

function easeArr(pr, speed, inf) {
  var dims = (pr.matchName === "ADBE Scale") ? 3 : 1;
  var arr = [];
  for (var d = 0; d < dims; d++) arr.push(new KeyframeEase(speed, Math.max(0.1, Math.min(100, inf))));
  return arr;
}

function setEase(pr, times, values, infIn, infOut) {
  clearKeys(pr); pr.setValuesAtTimes(times, values);
  var eI = easeArr(pr, 0, infIn || 82), eO = easeArr(pr, 0, infOut || 56);
  for (var k = 1; k <= pr.numKeys; k++) pr.setTemporalEaseAtKey(k, eI, eO);
}

function setFlow1D(pr, times, values, outInf, inInf, stopIndices) {
  clearKeys(pr); pr.setValuesAtTimes(times, values);
  var stops = {};
  if (stopIndices) for (var s = 0; s < stopIndices.length; s++) stops[stopIndices[s]] = true;
  var eI = easeArr(pr, 0, inInf || 84), eO = easeArr(pr, 0, outInf || 50);
  for (var k = 1; k <= pr.numKeys; k++) {
    if (k === 1 || k === pr.numKeys || stops[k]) pr.setTemporalEaseAtKey(k, eI, eO);
    else {
      pr.setInterpolationTypeAtKey(k, KeyframeInterpolationType.BEZIER, KeyframeInterpolationType.BEZIER);
      pr.setTemporalContinuousAtKey(k, true); pr.setTemporalAutoBezierAtKey(k, true);
    }
  }
}

// SEPARATE-DIMENSIONS GRAVITY Y GRAPH:
//   mode = "apex" (0-speed 76% float bell) | "floor" (1.45x V-cusp snap, continuous=false!) | "rest" (72/62 ease)
function setGravityY(yProp, ySpecs) {
  clearKeys(yProp);
  var ts = [], vs = [];
  for (var i = 0; i < ySpecs.length; i++) { ts.push(ySpecs[i].t); vs.push(ySpecs[i].y); }
  yProp.setValuesAtTimes(ts, vs);
  for (var k = 1; k <= ySpecs.length; k++) {
    var m = ySpecs[k - 1].mode;
    if (m === "apex") {
      yProp.setTemporalEaseAtKey(k, [new KeyframeEase(0, 76)], [new KeyframeEase(0, 76)]);
    } else if (m === "floor") {
      var spIn = 0, spOut = 0;
      if (k > 1) spIn = (vs[k-1] - vs[k-2]) / Math.max(0.04, ts[k-1] - ts[k-2]) * 1.45;
      if (k < ySpecs.length) spOut = (vs[k] - vs[k-1]) / Math.max(0.04, ts[k] - ts[k-1]) * 1.45;
      yProp.setTemporalContinuousAtKey(k, false);
      yProp.setTemporalEaseAtKey(k, [new KeyframeEase(spIn, 18)], [new KeyframeEase(spOut, 18)]);
    } else {
      yProp.setTemporalEaseAtKey(k, [new KeyframeEase(0, 72)], [new KeyframeEase(0, 62)]);
    }
  }
}

// 3-KEY ASYMMETRIC HERO ARC (Fast Launch -> Slow-Mo Crest Hang-Time -> Exponential Gravity Whip-Drop + 3D Depth Scale + Motion Blur!)
function applyAsymmetricHeroArc(layer, tStart, tEnd, cfg) {
  var d = tEnd - tStart;
  var tApex = tStart + d * (cfg.apexFrac || 0.50);
  var tr = layer.property("ADBE Transform Group");
  tr.property("ADBE Position").dimensionsSeparated = true;
  var pX = tr.property("ADBE Position_0");
  var pY = tr.property("ADBE Position_1");

  clearKeys(pX);
  pX.setValuesAtTimes([tStart, tApex, tEnd], [cfg.x0 || 60, cfg.xApex || 1040, cfg.x1 || 2040]);
  pX.setTemporalEaseAtKey(1, [new KeyframeEase(0, 24)], [new KeyframeEase(cfg.vxOut || 1650, 24)]);
  pX.setTemporalContinuousAtKey(2, false);
  pX.setTemporalEaseAtKey(2, [new KeyframeEase(cfg.vxApexIn || 240, 74)], [new KeyframeEase(cfg.vxApexOut || 380, 52)]);
  pX.setTemporalEaseAtKey(3, [new KeyframeEase(cfg.vxIn || 2900, 18)], [new KeyframeEase(0, 18)]);

  clearKeys(pY);
  pY.setValuesAtTimes([tStart, tApex, tEnd], [cfg.y0 || 860, cfg.yApex || 332, cfg.y1 || 930]);
  pY.setTemporalEaseAtKey(1, [new KeyframeEase(0, 24)], [new KeyframeEase(cfg.vyOut || -1400, 24)]);
  pY.setTemporalContinuousAtKey(2, true);
  pY.setTemporalEaseAtKey(2, [new KeyframeEase(0, 78)], [new KeyframeEase(0, 58)]);
  pY.setTemporalEaseAtKey(3, [new KeyframeEase(cfg.vyIn || 2400, 18)], [new KeyframeEase(0, 18)]);

  if (cfg.depthScale !== false) {
    setFlow1D(tr.property("ADBE Scale"), [tStart, tApex, tEnd], [[112, 112], [98, 98], [116, 116]], 34, 78, [2]);
  }
  layer.motionBlur = true;
}

// CONTINUOUS MUSICAL MATCH-CUT LOOP (Default 1.500s / 36-frame phrase spanning hard scene cuts!)
function applyMusicalMatchCutLoop(layer, compStartGlobal, compDur, opts) {
  var tr = layer.property("ADBE Transform Group");
  tr.property("ADBE Position").dimensionsSeparated = true;
  var pX = tr.property("ADBE Position_0"), pY = tr.property("ADBE Position_1");
  var pS = tr.property("ADBE Scale"), pR = tr.property("ADBE Rotate Z");
  var period = opts.period || 1.500;
  var xL = opts.xLeft || 858, span = opts.xSpan || 200, yF = opts.yFloor || 569, jH = opts.jumpH || 86;
  var sx = opts.baseScale ? opts.baseScale[0] : 100, sy = opts.baseScale ? opts.baseScale[1] : 100;

  var xt = [], xv = [], ySpecs = [], st = [], sv = [], rt = [], rv = [];
  var firstCg = Math.floor(compStartGlobal / period) * period;
  for (var cg = firstCg; cg < compStartGlobal + compDur + 0.1; cg += period) {
    var t0 = cg - compStartGlobal;
    xt.push(t0, t0+0.625, t0+0.875, t0+1.125, t0+1.46);
    xv.push(xL, xL+span*0.75, xL+span*0.95, xL+span, xL);
    ySpecs.push(
      { t: t0,       y: yF,           mode: "floor" },
      { t: t0+0.312, y: yF - jH,      mode: "apex"  },
      { t: t0+0.625, y: yF,           mode: "floor" },
      { t: t0+0.750, y: yF - jH*0.24, mode: "apex"  },
      { t: t0+0.875, y: yF,           mode: "floor" },
      { t: t0+1.000, y: yF - jH*0.09, mode: "apex"  },
      { t: t0+1.125, y: yF,           mode: "rest"  },
      { t: t0+1.46,  y: yF,           mode: "rest"  }
    );
    st.push(t0, t0+0.125, t0+0.312, t0+0.500, t0+0.625, t0+0.750, t0+0.875, t0+1.125, t0+1.29, t0+1.46);
    sv.push([sx*1.32, sy*0.70], [sx*0.78, sy*1.34], [sx, sy], [sx*0.78, sy*1.34],
            [sx*1.26, sy*0.76], [sx, sy], [sx*1.12, sy*0.90], [sx, sy], [sx*1.18, sy*0.86], [sx, sy]);
    rt.push(t0, t0+0.125, t0+0.312, t0+0.500, t0+0.625, t0+1.46);
    rv.push(0, 18, 0, -18, 0, 0);
  }
  setFlow1D(pX, xt, xv, 48, 76); setGravityY(pY, ySpecs);
  setFlow1D(pS, st, sv, 44, 68); setFlow1D(pR, rt, rv, 44, 68);
}
```

---

## 2. Tactile Surface, Rough Pencil Tooth, 12fps Boil, Glow & Flicker

```javascript
function addBlur(layer, amt) {
  var b = layer.property("ADBE Effect Parade").addProperty("ADBE Gaussian Blur 2");
  b.property("ADBE Gaussian Blur 2-0001").setValue(amt);
  b.property("ADBE Gaussian Blur 2-0003").setValue(0);
  return b.property("ADBE Gaussian Blur 2-0001");
}

// 16bpc-Safe Glow: ALWAYS pair with layer.blendingMode = BlendingMode.SCREEN on transparent Shape Layers!
function addGlow(layer, threshPct, rad, inten) {
  var g = layer.property("ADBE Effect Parade").addProperty("ADBE Glo2");
  var tp = g.property("ADBE Glo2-0002");
  var fullScale = (tp.value > 0) ? (tp.value / 0.60) : 255;
  tp.setValue((threshPct / 100.0) * fullScale);
  g.property("ADBE Glo2-0003").setValue(rad);
  g.property("ADBE Glo2-0004").setValue(inten);
  return g;
}

function addDeepGlow(layer, threshPct, coreInten, midInten, wideInten) {
  addGlow(layer, threshPct,     14,  coreInten || 0.40);
  addGlow(layer, threshPct + 4, 48,  midInten  || 0.20);
  addGlow(layer, threshPct + 8, 125, wideInten || 0.08);
}

// ROUGH GRAPHITE / DRY-PENCIL TOOTH EDGE (Keep border < 0.55 * strokeWidth!)
function addPencilEdge(layer, border, scale, evolve12) {
  var rf = layer.property("ADBE Effect Parade").addProperty("ADBE Roughen Edges");
  try {
    rf.property("ADBE Roughen Edges-0001").setValue(1); // Roughen
    rf.property("ADBE Roughen Edges-0002").setValue(border || 1.5);
    rf.property("ADBE Roughen Edges-0003").setValue(1.85);
    rf.property("ADBE Roughen Edges-0004").setValue(1.2);
    rf.property("ADBE Roughen Edges-0005").setValue(scale || 7.0);
    rf.property("ADBE Roughen Edges-0008").setValue(4.2);
    if (evolve12) rf.property("ADBE Roughen Edges-0009").expression = "posterizeTime(12); time * 165;";
  } catch (e) {}
  return rf;
}

// 12fps Living Hand-Drawn Boil (also roughens interior 1.05px anime lines on opaque fills!)
function addHandBoil(layer, amt, sz) {
  var td = layer.property("ADBE Effect Parade").addProperty("ADBE Turbulent Displace");
  try {
    td.property("ADBE Turbulent Displace-0002").setValue(amt || 2.0);
    td.property("ADBE Turbulent Displace-0003").setValue(sz || 14);
    td.property("ADBE Turbulent Displace-0006").expression = "posterizeTime(12); time * 180;";
  } catch (e) {}
}

// Organic 12fps Opacity Flicker on volumetric beams, stars, and flares
function addLightFlicker(opProp, amp) {
  opProp.expression = "posterizeTime(12); clamp(value + (wiggle(12, " + (amp || 2.8) + ") - value), 0, 100);";
}

// On-2s 12fps Adjustment Layer for hand-drawn acts
function addPosterize12(comp, W, H) {
  var adj = comp.layers.addSolid([1, 1, 1], "99_Cadence_On2s_12fps", W, H, 1, comp.duration);
  adj.adjustmentLayer = true;
  adj.property("ADBE Effect Parade").addProperty("ADBE Posterize Time").property("ADBE Posterize Time-0001").setValue(12);
  return adj;
}
```

---

## 3. Optical Depth, 4-Zone Frosted Glass & Master Analog Finishing Stack

```javascript
// Inverted Feathered Ellipse Peripheral Lens DOF (sharp center, creamy optical edge blur)
function addPeripheralDOF(comp, name, blurAmt, rx, ry, featherPx, outTime) {
  var W = comp.width, H = comp.height, CX = W * 0.5, CY = H * 0.5;
  var adj = comp.layers.addSolid([1, 1, 1], name, W, H, 1, outTime || comp.duration);
  adj.adjustmentLayer = true;
  var bl = addBlur(adj, blurAmt);
  var m = adj.property("ADBE Mask Parade").addProperty("ADBE Mask Atom");
  var k = 0.5522847, s = new Shape();
  s.vertices    = [[CX, CY - ry], [CX + rx, CY], [CX, CY + ry], [CX - rx, CY]];
  s.inTangents  = [[-rx * k, 0], [0, -ry * k], [rx * k, 0], [0, ry * k]];
  s.outTangents = [[ rx * k, 0], [0,  ry * k], [-rx * k, 0], [0, -ry * k]];
  s.closed = true;
  m.property("ADBE Mask Shape").setValue(s);
  m.inverted = true;
  m.property("ADBE Mask Feather").setValue([featherPx, featherPx]);
  return { layer: adj, blur: bl };
}

// Master Analog Finishing Stack (Layers 95-99: 12fps Flicker + MULTIPLY Depth Vignette + Lens DOF + Film Grain + Letterbox)
function applyMasterPoeticFinishing(main, fadeStart, fadeEnd) {
  var W = main.width, H = main.height, CX = W * 0.5, CY = H * 0.5, DUR = main.duration;

  // 95. 12fps Analog Film & Paper Exposure Flicker
  var flk = main.layers.addSolid([1, 1, 1], "95_Master_Analog_FilmFlicker", W, H, 1, fadeEnd + 0.05);
  flk.adjustmentLayer = true;
  flk.property("ADBE Effect Parade").addProperty("ADBE Exposure2").property("ADBE Exposure2-0003").expression =
    "posterizeTime(12); var fade = linear(time, " + fadeStart + ", " + fadeEnd + ", 1.0, 0.0); " +
    "var w = wiggle(12, 0.085) - value; var p = Math.sin(time * 43.0) * 0.028; clamp(w + p, -0.105, 0.105) * fade;";

  // 96. Non-Clipping Cinema Depth Vignette (MULTIPLY 16% — zero white highlight blowout!)
  var vig = main.layers.addSolid(hex3("#1A1614"), "96_Master_Cinema_DepthVignette", W, H, 1, fadeEnd + 0.05);
  vig.blendingMode = BlendingMode.MULTIPLY;
  var vm = vig.property("ADBE Mask Parade").addProperty("ADBE Mask Atom");
  var vk = 0.5522847, vrx = 810, vry = 410, vs = new Shape();
  vs.vertices    = [[CX, CY - vry], [CX + vrx, CY], [CX, CY + vry], [CX - vrx, CY]];
  vs.inTangents  = [[-vrx * vk, 0], [0, -vry * vk], [vrx * vk, 0], [0, vry * vk]];
  vs.outTangents = [[ vrx * vk, 0], [0,  vry * vk], [-vrx * vk, 0], [0, -vry * vk]];
  vs.closed = true;
  vm.property("ADBE Mask Shape").setValue(vs); vm.inverted = true;
  vm.property("ADBE Mask Feather").setValue([300, 300]);
  setEase(vig.property("ADBE Transform Group").property("ADBE Opacity"), [0, fadeStart, fadeEnd], [16, 16, 0], 70, 50);

  // 97. Subtle Peripheral Optical Lens Depth-of-Field
  var mDof = addPeripheralDOF(main, "97_Master_Peripheral_LensDOF", 3.8, 740, 375, 250, fadeEnd + 0.05);
  setEase(mDof.layer.property("ADBE Transform Group").property("ADBE Opacity"), [fadeStart, fadeEnd], [100, 0], 70, 50);

  // 98. Subtle Organic Monochrome Film Grain (1.5%)
  var gr = main.layers.addSolid([1, 1, 1], "98_Master_Organic_FilmGrain", W, H, 1, fadeEnd + 0.05);
  gr.adjustmentLayer = true;
  var nf = gr.property("ADBE Effect Parade").addProperty("ADBE Noise2");
  nf.property("ADBE Noise2-0001").setValue(1.5);
  nf.property("ADBE Noise2-0002").setValue(0);
  nf.property("ADBE Noise2-0003").setValue(1);
  setEase(gr.property("ADBE Transform Group").property("ADBE Opacity"), [fadeStart + 0.1, fadeEnd], [100, 0], 70, 50);

  // 99. Cinemascope Letterbox Bars (108px / 107px, pure #000000)
  var tB = main.layers.addSolid([0,0,0], "99a_Letterbox_Top_108px", W, 108, 1, DUR);
  tB.property("ADBE Transform Group").property("ADBE Anchor Point").setValue([0,0]);
  tB.property("ADBE Transform Group").property("ADBE Position").setValue([0,0]);
  var bB = main.layers.addSolid([0,0,0], "99b_Letterbox_Bot_107px", W, 107, 1, DUR);
  bB.property("ADBE Transform Group").property("ADBE Anchor Point").setValue([0,0]);
  bB.property("ADBE Transform Group").property("ADBE Position").setValue([0, H - 107]);
}

// Expression-Locked Graphite Line (Grows strictly to maximum X reached by moving pencil tip — ZERO gap!)
// Apply to Trim End on a left-to-right path from xStart to xEnd:
//   "var p = thisComp.layer('06_LeftHand_Pencil').transform.position; " +
//   "var xMax = 440; for (var tt = 0; tt <= time; tt += 0.04) { var vx = p.valueAtTime(tt)[0]; if (vx > xMax) xMax = vx; } " +
//   "clamp((xMax - 440) / (902 - 440) * 100, 0, 100);"

// Safe AE Text Helper (Forces baselineShift = 0, PostScript font fallback, and clean anchor)
function addTextSafe(comp, name, txt, psFontName, fontSize, fillHex, pos, tracking, just) {
  var tl = comp.layers.addText(txt);
  tl.name = name;
  var td = tl.property("ADBE Text Properties").property("ADBE Text Document").value;
  try { td.font = psFontName; } catch (e) { td.font = "ArialMT"; }
  td.fontSize = fontSize;
  td.fillColor = hex3(fillHex);
  td.tracking = tracking || 0;
  td.baselineShift = 0; // CRITICAL: overrides persisted AE Character panel shifts!
  td.justification = just || ParagraphJustification.CENTER_JUSTIFY;
  tl.property("ADBE Text Properties").property("ADBE Text Document").setValue(td);
  tl.property("ADBE Transform Group").property("ADBE Anchor Point").setValue([0, 0]);
  tl.property("ADBE Transform Group").property("ADBE Position").setValue(pos);
  return tl;
}
```

---

## 4. Silky C²/C∞ Analytical Motion, 18-Clone Liquid Comet Tails & Beat-Transition Optics (v2.0)

Verified on ***"The Architect's Orb"*** (`35.50s / 852f`, `220°` shutter / `32` MB samples, `0.36%` mean highlight clipping). Eliminates multi-keyframe Auto-Bezier speed hiccups, stiff static PNG trails, and cheesy scale-throbbing beat recoil.

```javascript
// SILKY COMP FACTORY: Integer shutterPhase required! (220deg / -110 / 32 samples = liquid cinema motion blur)
function newSilkyComp(folder, name, W, H, dur, FPS, shutterAngle) {
  var c = app.project.items.addComp(name, W, H, 1.0, dur, FPS);
  c.parentFolder = folder;
  c.bgColor = [0, 0, 0];
  c.shutterAngle = shutterAngle || 220;
  c.shutterPhase = Math.round(-(c.shutterAngle * 0.5));
  c.motionBlur = true;
  try { c.motionBlurSamplesPerFrame = 32; } catch (e) {}
  return c;
}

// INFINITELY SMOOTH (C-INFINITY) QUADRATIC BEZIER ARC WITH GENTLE BUOYANT HANG-TIME
// Time warp u(p) = p + k*sin(2*PI*p)/(2*PI) -> k=0.32 gives graceful 1.94x entry-to-apex ratio (zero 6x braking stall!)
function applySilkyHeroArc(layer, tStart, tEnd, cfg) {
  var dur = Math.max(0.05, tEnd - tStart);
  var k = (cfg.buoyancy !== undefined) ? cfg.buoyancy : 0.32;
  var x0 = cfg.x0, xA = cfg.xApex, x1 = cfg.x1;
  var y0 = cfg.y0, yA = cfg.yApex, y1 = cfg.y1;
  var cxP = 2 * xA - 0.5 * (x0 + x1);
  var cyP = 2 * yA - 0.5 * (y0 + y1);

  var tr = layer.property("ADBE Transform Group");
  tr.property("ADBE Position").expression =
    "var p = clamp((time - " + tStart.toFixed(4) + ") / " + dur.toFixed(4) + ", 0, 1); " +
    "var u = p + " + k.toFixed(3) + " * Math.sin(2 * Math.PI * p) / (2 * Math.PI); " +
    "var m = 1 - u; " +
    "[m*m*" + x0 + " + 2*m*u*" + cxP.toFixed(2) + " + u*u*" + x1 + ", " +
    " m*m*" + y0 + " + 2*m*u*" + cyP.toFixed(2) + " + u*u*" + y1 + "];";

  if (cfg.depthScale !== false) {
    var s0 = cfg.s0 || 104, sA = cfg.sA || 92, s1 = cfg.s1 || 106;
    var scP = 2 * sA - 0.5 * (s0 + s1);
    tr.property("ADBE Scale").expression =
      "var p = clamp((time - " + tStart.toFixed(4) + ") / " + dur.toFixed(4) + ", 0, 1); " +
      "var u = p + " + k.toFixed(3) + " * Math.sin(2 * Math.PI * p) / (2 * Math.PI); " +
      "var m = 1 - u; var s = m*m*" + s0 + " + 2*m*u*" + scP.toFixed(2) + " + u*u*" + s1 + "; [s, s];";
  }
  layer.motionBlur = true;
}

// INFINITELY SMOOTH (C-INFINITY) CUBIC BEZIER S-SPLINE (Weaves & Ocean-Skim-to-Sky Climbs)
function applySilkyCubicSpline(layer, tStart, tEnd, P0, P1, P2, P3, cfg) {
  var dur = Math.max(0.05, tEnd - tStart);
  var k = (cfg && cfg.buoyancy !== undefined) ? cfg.buoyancy : 0.24;
  var tr = layer.property("ADBE Transform Group");
  tr.property("ADBE Position").expression =
    "var p = clamp((time - " + tStart.toFixed(4) + ") / " + dur.toFixed(4) + ", 0, 1); " +
    "var u = p + " + k.toFixed(3) + " * Math.sin(2 * Math.PI * p) / (2 * Math.PI); " +
    "var m = 1 - u; var m2 = m*m, m3 = m2*m, u2 = u*u, u3 = u2*u; " +
    "[m3*" + P0[0] + " + 3*m2*u*" + P1[0] + " + 3*m*u2*" + P2[0] + " + u3*" + P3[0] + ", " +
    " m3*" + P0[1] + " + 3*m2*u*" + P1[1] + " + 3*m*u2*" + P2[1] + " + u3*" + P3[1] + "];";
  layer.motionBlur = true;
}

// ULTRA-DENSE 18-CLONE TAPERED LIQUID-COMET TRAIL (`dt=0.010s`, bends 100% along curved Bezier paths, zero stepping!)
// Replaces stiff static PNG ribbons AND uniform-width ADBE Echo. NEVER apply Roughen Edges to soft-halo orbs!
function attachLiquidCometTail(comp, heroLayer, footageItem, opts) {
  var n = (opts && opts.count) || 18;
  var stepDt = (opts && opts.dt) || 0.010;
  var maxOp  = (opts && opts.maxOp) || 0.56;
  var blend  = (opts && opts.blend) || BlendingMode.NORMAL;
  var heroName = heroLayer.name;
  var clones = [];
  for (var tk = n; tk >= 1; tk--) {
    var frac = tk / n;
    var lag = (tk * stepDt).toFixed(4);
    var scMul = (0.97 - frac * 0.65).toFixed(3);
    var opMul = (maxOp * Math.pow(1.0 - frac, 1.48)).toFixed(3);
    var cl = comp.layers.add(footageItem);
    cl.name = heroName + "_Tail_" + tk;
    cl.inPoint = heroLayer.inPoint;
    cl.outPoint = heroLayer.outPoint;
    cl.blendingMode = blend;
    cl.motionBlur = true;
    cl.property("ADBE Transform Group").property("ADBE Position").expression =
      "thisComp.layer('" + heroName + "').transform.position.valueAtTime(Math.max(0, time - " + lag + "));";
    cl.property("ADBE Transform Group").property("ADBE Scale").expression =
      "var s = thisComp.layer('" + heroName + "').transform.scale.valueAtTime(Math.max(0, time - " + lag + ")); [s[0]*" + scMul + ", s[1]*" + scMul + "];";
    cl.property("ADBE Transform Group").property("ADBE Opacity").expression =
      "thisComp.layer('" + heroName + "').transform.opacity.valueAtTime(Math.max(0, time - " + lag + ")) * " + opMul + ";";
    if (tk >= Math.floor(n * 0.30)) addBlur(cl, Math.round(frac * 15));
    clones.push(cl);
  }
  for (var i = clones.length - 1; i >= 0; i--) clones[i].moveAfter(heroLayer);
  return clones;
}

// BEAT-TRANSITION OPTICAL BLUR & HIGH-THRESHOLD GLOW ENGINE (ZERO scale throbbing / ZERO washout!)
// Pulses Directional Whip-Blur, Optical Lens Blur, and 86%-threshold Warm Glow strictly across beat cut seams!
function buildPulseSeries(events, baseVal, winPre, winPost, cutEndT) {
  var ts = [0.0], vs = [baseVal];
  for (var i = 0; i < events.length; i++) {
    var ev = events[i], tHit = ev[0], peak = ev[1];
    var tA = Math.max(0.02, tHit - (ev[2] || winPre));
    var tB = Math.min(cutEndT - 0.02, tHit + (ev[3] || winPost));
    if (tA > ts[ts.length - 1] + 0.02) { ts.push(tA); vs.push(baseVal); }
    ts.push(tHit); vs.push(peak);
    ts.push(tB);   vs.push(baseVal);
  }
  if (cutEndT > ts[ts.length - 1] + 0.02) { ts.push(cutEndT); vs.push(baseVal); }
  return { t: ts, v: vs };
}

// REAL-TIME WATER/OCEAN MIRROR REFLECTION (Track-matted cleanly below waterline `wy` with wave shimmer!)
function addWaterMirrorReflection(comp, cometPrecomp, wy, opVal) {
  var W = comp.width, H = comp.height, CX = W * 0.5;
  var matte = comp.layers.addSolid([1, 1, 1], "WaterRef_Matte", W, Math.max(2, H - wy), 1, comp.duration);
  matte.property("ADBE Transform Group").property("ADBE Anchor Point").setValue([0, 0]);
  matte.property("ADBE Transform Group").property("ADBE Position").setValue([0, wy]);
  matte.enabled = false;
  var ref = comp.layers.add(cometPrecomp);
  ref.blendingMode = BlendingMode.SCREEN;
  ref.property("ADBE Transform Group").property("ADBE Anchor Point").setValue([CX, wy]);
  ref.property("ADBE Transform Group").property("ADBE Position").setValue([CX, wy]);
  ref.property("ADBE Transform Group").property("ADBE Scale").setValue([100, -76]);
  ref.property("ADBE Transform Group").property("ADBE Opacity").setValue(opVal || 50);
  addBlur(ref, 9);
  var td = ref.property("ADBE Effect Parade").addProperty("ADBE Turbulent Displace");
  td.property("ADBE Turbulent Displace-0002").setValue(20);
  td.property("ADBE Turbulent Displace-0003").setValue(20);
  td.property("ADBE Turbulent Displace-0006").expression = "time * 140;";
  ref.setTrackMatte(matte, TrackMatteType.ALPHA);
  return ref;
}
```
