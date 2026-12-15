// snippet: mblur (directional motion blur: the signature of every whip, slam and fast dot)
// What: an SVG filter with a directional feGaussianBlur whose stdDeviation ("sx sy") is driven from the element's
//       velocity, so the smear lives exactly as long as the motion. Optional chromatic fringe (green left, magenta
//       right) for the hardest slams.
// Use: paste the JS block once (after painter.js). In a snippet:
//        const f = MB.make(defsEl, P + "-mb", { axis: "x" });   // defsEl = the snippet's <svg><defs>
//        el.style.filter = f.url;                                  // or MB.apply() per frame
//        MB.set(f, MB.fromV(vx), 0);                               // inside the painter
// Numbers that work: K = 0.003 blur px per px/s (about a half-frame shutter at 60 fps); whips cap at 70 to 95,
//      dots at 14 to 16, type slams at 18 to 24 isotropic. Region: x-smear x -50% w 200%, y-smear y -50% h 200%;
//      small fast dots -150% / 400%. A zero blur is "0 0" (passthrough).
// @@JS START
const MB = (function () {
  const NS = "http://www.w3.org/2000/svg";
  const REG = {
    x: ["-50%", "-30%", "200%", "160%"],
    y: ["-15%", "-50%", "130%", "200%"],
    both: ["-60%", "-60%", "220%", "220%"],
    dot: ["-150%", "-150%", "400%", "400%"],
    wide: ["-5%", "-30%", "110%", "160%"]
  };
  const G = "0 0 0 0 0  0 0 0 0 1  0 0 0 0 0.4  0 0 0 ", M = "0 0 0 0 1  0 0 0 0 0.165  0 0 0 0 0.427  0 0 0 ";
  function region(o) { return o.box || REG[o.axis || "x"]; }
  function markup(id, o) {
    o = o || {};
    const r = region(o);
    return '<filter id="' + id + '" x="' + r[0] + '" y="' + r[1] + '" width="' + r[2] + '" height="' + r[3] + '" color-interpolation-filters="sRGB"><feGaussianBlur id="' + id + '-g" stdDeviation="0 0"/></filter>';
  }
  function mk(tag, attrs, parent) { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); parent.appendChild(e); return e; }
  // build a filter into a <defs> at build time; returns { id, url, fe, fr } (fr = fringe nodes or null)
  function make(defs, id, o) {
    o = o || {};
    const r = region(o);
    const f = mk("filter", { id: id, x: r[0], y: r[1], width: r[2], height: r[3], "color-interpolation-filters": "sRGB" }, defs);
    if (o.userSpace) { f.setAttribute("filterUnits", "userSpaceOnUse"); f.setAttribute("x", o.userSpace[0]); f.setAttribute("y", o.userSpace[1]); f.setAttribute("width", o.userSpace[2]); f.setAttribute("height", o.userSpace[3]); }
    if (!o.fringe) return { id: id, url: "url(#" + id + ")", fe: mk("feGaussianBlur", { stdDeviation: "0 0" }, f), fr: null };
    const fe = mk("feGaussianBlur", { in: "SourceGraphic", stdDeviation: "0 0", result: "b" }, f);
    const go = mk("feOffset", { in: "b", dx: 0, dy: 0, result: "go" }, f);
    const gm = mk("feColorMatrix", { in: "go", type: "matrix", values: G + "0 0", result: "g" }, f);
    const mo = mk("feOffset", { in: "b", dx: 0, dy: 0, result: "mo" }, f);
    const mm = mk("feColorMatrix", { in: "mo", type: "matrix", values: M + "0 0", result: "m" }, f);
    const mg = mk("feMerge", {}, f);
    mk("feMergeNode", { in: "g" }, mg); mk("feMergeNode", { in: "m" }, mg); mk("feMergeNode", { in: "b" }, mg);
    return { id: id, url: "url(#" + id + ")", fe: fe, fr: [go, gm, mo, mm] };
  }
  function set(f, sx, sy) { f.fe.setAttribute("stdDeviation", Math.max(0, sx).toFixed(2) + " " + Math.max(0, sy).toFixed(2)); }
  // sharp elements carry no filter at all (cheaper, and no filter-region clipping at rest)
  function apply(el, f, sx, sy) {
    if (sx < 0.15 && sy < 0.15) { el.style.filter = "none"; f.fe.setAttribute("stdDeviation", "0 0"); return; }
    el.style.filter = f.url; set(f, sx, sy);
  }
  // chromatic split: d px apart, alpha a (0.5 at a fresh slam, 0 at rest)
  function fringe(f, d, a) {
    if (!f.fr) return;
    f.fr[0].setAttribute("dx", (-d).toFixed(2)); f.fr[2].setAttribute("dx", d.toFixed(2));
    f.fr[1].setAttribute("values", G + a.toFixed(3) + " 0"); f.fr[3].setAttribute("values", M + a.toFixed(3) + " 0");
  }
  function fromV(v, k, max) { return Math.min(max === undefined ? 95 : max, Math.abs(v) * (k === undefined ? 0.003 : k)); }
  return { markup: markup, make: make, set: set, apply: apply, fringe: fringe, fromV: fromV, K: 0.003 };
})();
// @@JS END
