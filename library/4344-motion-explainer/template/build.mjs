#!/usr/bin/env node
// build.mjs: scenes.json -> index.html, one HyperFrames composition (plus clock.json and a report).
//
//   node build.mjs                      reads ./scenes.json, writes ./index.html and ./clock.json
//   node build.mjs --format 16:9        the same brief as a 1920 x 1080 film (9:16 is 1080 x 1920)
//   node build.mjs --look neon-night    try another look without editing scenes.json
//   node build.mjs --list               print the beat table and stop
//   node build.mjs --looks              print the looks and stop
//
// Everything the page needs is in this folder: snippets/ (the painters), fonts/, assets/. The page is regenerated
// on every build: edit scenes.json (or this file), never index.html. No em dash anywhere (the build refuses one).
//
// How it works, in one paragraph: every scene sits on the beat grid (BPM from the music, or 120). Each scene is one
// HyperFrames clip holding a scene camera (snippets/scene.html: how it arrives, breathes and leaves), a body of
// painters (the scene type: a headline, beat cuts, a screen, a stat...) and a cover layer for the transitions that
// cover the old scene (iris, truchet, dive). Painters are pure functions of time, so any frame renders the same
// whatever order the renderer asks for it. The incoming scene owns every transition.

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const ARGV = process.argv.slice(2);
const has = (f) => ARGV.includes(f);
const opt = (f, d) => { const i = ARGV.indexOf(f); return i >= 0 && i + 1 < ARGV.length ? ARGV[i + 1] : d; };
const BRIEF_PATH = path.resolve(ROOT, ARGV.find((a) => a.endsWith(".json")) || "scenes.json");
const OUT_HTML = path.resolve(ROOT, opt("--out", "index.html"));
const die = (m) => { console.error("build.mjs: " + m); process.exit(1); };

// ============================================================================ colour maths
const hx = (c) => { let s = String(c).trim().replace("#", ""); if (s.length === 3) s = s.split("").map((x) => x + x).join(""); return [0, 2, 4].map((i) => parseInt(s.slice(i, i + 2), 16)); };
const isHex = (c) => /^#([0-9a-f]{3}|[0-9a-f]{6})$/i.test(String(c || "").trim());
const toHex = (a) => "#" + a.map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, "0")).join("").toUpperCase();
const mix = (a, b, p) => { const x = hx(a), y = hx(b); return toHex(x.map((v, i) => v + (y[i] - v) * p)); };
const rgba = (c, a) => { const v = hx(c); return `rgba(${v[0]},${v[1]},${v[2]},${a})`; };
const lum = (c) => { const v = hx(c).map((x) => x / 255).map((x) => (x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4)); return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
const contrast = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + 0.05) / (y + 0.05); };
// c darkened (light bg) or lightened (dark bg) just enough to reach the target contrast: the hue survives
function readable(c, bg, target) {
  if (contrast(c, bg) >= target) return toHex(hx(c));
  const to = lum(bg) > 0.18 ? "#000000" : "#FFFFFF";
  for (let k = 1; k <= 20; k++) { const m = mix(c, to, k / 20); if (contrast(m, bg) >= target) return m; }
  return to;
}
const bestOn = (bg, dark = "#0A0A0A", light = "#FFFFFF") => (contrast(dark, bg) >= contrast(light, bg) ? dark : light);
const rgbDist = (a, b) => { const x = hx(a), y = hx(b); return Math.hypot(x[0] - y[0], x[1] - y[1], x[2] - y[2]); };
const distinct = (a, b) => contrast(a, b) > 1.6 || rgbDist(a, b) > 140;
const sat = (c) => { const [r, g, b] = hx(c).map((x) => x / 255), mx = Math.max(r, g, b), mn = Math.min(r, g, b); return mx === 0 ? 0 : (mx - mn) / mx; };

// ============================================================================ type metrics (for sizing before render)
// Advance widths per 1000 units of Archivo VF (wght 900) at five widths, Instrument Serif italic and Plus Jakarta Sans
// 800. Only used to size the lockup name and warn about long lines: every painter also fits itself at render time.
const MET = {"chars":"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,:;!?'-&/()%$#@+*·’“”…✓×¢","adv":{"vf62":[443,440,421,440,428,287,415,437,228,232,462,228,649,437,433,440,440,296,400,293,437,414,638,448,408,383,530,498,513,509,462,402,543,513,263,453,510,432,705,518,554,485,554,509,469,475,503,490,729,500,481,475,444,371,427,440,435,437,445,396,432,445,110,222,222,222,222,266,424,213,240,566,278,389,389,742,400,499,688,528,369,210,204,373,373,666,407,528,441],"vf75":[520,518,505,518,510,322,501,516,259,261,532,259,769,516,513,518,518,347,472,345,516,481,743,523,477,442,615,594,604,601,551,493,642,622,299,526,620,512,796,626,649,566,649,601,556,559,616,589,822,595,583,559,520,472,509,518,514,516,521,489,512,521,134,260,260,260,260,289,488,235,272,676,288,389,389,830,472,554,798,573,382,252,229,419,419,780,477,573,518],"vf100":[667,667,667,667,667,389,666,667,319,316,667,319,1000,667,667,667,667,444,611,444,667,611,944,667,611,556,778,778,778,778,722,667,833,833,369,667,833,667,972,833,833,722,833,778,722,722,833,778,1000,778,778,722,667,667,667,667,667,667,667,667,667,667,180,333,333,333,333,333,611,278,333,889,306,389,389,1000,611,660,1010,660,407,333,278,508,508,1000,612,660,667],"vf112":[735,728,735,728,736,455,729,725,331,328,718,331,1096,725,736,728,728,478,676,492,725,678,1051,746,678,618,862,851,855,852,788,734,919,917,381,714,907,724,1071,917,917,791,917,857,799,796,908,855,1110,866,868,796,736,698,735,737,740,737,738,709,744,738,233,356,356,351,356,361,674,300,373,973,307,389,389,1080,676,714,1120,703,419,374,300,556,556,1068,671,703,735],"vf125":[808,795,809,795,811,526,798,788,344,342,773,344,1201,788,810,795,795,515,747,545,788,750,1167,831,750,685,954,930,939,933,860,807,1012,1009,395,764,988,786,1178,1007,1008,865,1008,943,882,877,989,938,1230,961,966,877,811,731,809,813,819,813,815,755,828,815,290,381,381,371,381,391,743,324,416,1065,309,389,389,1166,747,773,1240,750,431,418,324,607,607,1141,735,750,808],"serif":[474,431,351,474,348,273,401,476,288,266,447,240,745,521,414,450,425,368,302,272,508,412,609,450,418,385,457,479,475,536,454,411,514,545,250,251,499,414,665,542,540,469,541,525,424,461,537,458,653,545,478,427,461,248,404,373,394,387,411,365,437,414,170,219,219,299,301,275,358,235,426,525,258,346,346,591,424,629,665,531,449,103,166,316,316,539,413,531,351],"jak":[572,667,600,667,615,393,662,573,229,229,548,229,908,573,655,667,667,338,509,388,573,517,797,487,536,449,652,693,781,742,612,581,821,736,256,383,654,531,836,736,878,643,878,641,646,512,700,652,984,597,623,584,732,371,600,609,630,616,597,543,628,597,170,286,270,286,306,282,499,245,498,734,429,295,295,974,646,790,929,606,479,286,270,420,420,686,540,606,600]}};
function textW(s, size, font = "vf100", ls = 0) {
  if (!MET.adv[font] && /^vf\d+$/.test(font)) {
    const wd = Math.max(62, Math.min(125, +font.slice(2))), keys = [62, 75, 100, 112, 125];
    const lo = Math.max(...keys.filter((k) => k <= wd)), hi = Math.min(...keys.filter((k) => k >= wd));
    const a = textW(s, size, "vf" + lo, ls), b = textW(s, size, "vf" + hi, ls);
    return hi === lo ? a : a + ((b - a) * (wd - lo)) / (hi - lo);
  }
  const t = MET.adv[font] || MET.adv.vf100;
  let tot = 0;
  for (const c of String(s)) { const i = MET.chars.indexOf(c); tot += i >= 0 ? t[i] : 600; }
  return (tot * size) / 1000 + ls * size * Math.max(0, [...String(s)].length - 1);
}

// ============================================================================ the looks
// A look is decided once and applied to every beat: themes (a token set per background), which theme each scene role
// sits on, the four beat-cut panels, type, the motion signature and the transition set. references/looks.md explains
// when to use which. Theme keys: bg fg fg2 acc onacc alarm (acct / alarmt, the readable text versions, are computed).
const LOOKS = {
  "poster-bold": {
    name: "Poster Bold", feel: "loud flat poster fields, extended type, everything smears (the motion-reel look)",
    themes: {
      ink: { bg: "#0C0C11", fg: "#F2EFE6", fg2: "#B8B5AC", acc: "#D9FB33", onacc: "#0C0C11", alarm: "#F4472B" },
      cream: { bg: "#ECE8DC", fg: "#0C0C11", fg2: "#4A4740", acc: "#2232F5", onacc: "#F2EFE6", alarm: "#C8321B" },
      blue: { bg: "#2232F5", fg: "#F2EFE6", fg2: "#D6D9FF", acc: "#D9FB33", onacc: "#0C0C11", alarm: "#F2EFE6" },
      lime: { bg: "#D9FB33", fg: "#0C0C11", fg2: "#2E3510", acc: "#2232F5", onacc: "#F2EFE6", alarm: "#0C0C11" },
      red: { bg: "#F4472B", fg: "#0C0C11", fg2: "#2A0F0A", acc: "#0C0C11", onacc: "#F2EFE6", alarm: "#0C0C11" },
    },
    roles: { hook: "ink", problem: "ink", answer: "blue", title: "lime", screen: "cream", world: ["#2232F5", "#F4472B", "#0C0C11"], stat: "ink", versus: "ink", cta: "ink",
      lockup: "red", race: "cream", morph: "blue", burst: "ink", word: "ink", wall: "lime", cycle: ["cream", "ink", "blue", "lime"] },
    cuts: [["red", "fg", "slam", 125], ["ink", "fg", "accel", 121], ["cream", "acc", "rise", 62], ["blue", "fg", "decel", 118]],
    type: { font: "vf", wdth: 112, wght: 900, ls: -0.01, upper: false, accent: "serif", kin: 125 },
    motion: { in: "drop", problem: "slam", emph: "squash", alarm: "elastic", exit: "scatter", shake: 24, fringe: true, confetti: true, grid: false },
    tx: { cycle: ["whip", "cut", "whip", "flash"], turn: "iris", section: "truchet", list: "cut", end: "whip" },
  },
  "neon-night": {
    name: "Neon Night", feel: "dark, one neon accent, soft glows, springy",
    themes: {
      night: { bg: "#0A0A0A", fg: "#F5EADB", fg2: "#A9A59D", acc: "#D4FF3B", onacc: "#0A0A0A", alarm: "#FF5F57" },
      surface: { bg: "#161616", fg: "#F5EADB", fg2: "#A9A59D", acc: "#D4FF3B", onacc: "#0A0A0A", alarm: "#FF5F57" },
      accent: { bg: "#D4FF3B", fg: "#0A0A0A", fg2: "#2B3310", acc: "#0A0A0A", onacc: "#D4FF3B", alarm: "#0A0A0A" },
      paper: { bg: "#F5EADB", fg: "#0A0A0A", fg2: "#4E4A43", acc: "#3A4A00", onacc: "#F5EADB", alarm: "#B3261E" },
    },
    roles: { hook: "night", problem: "night", answer: "night", title: "night", screen: "night", world: ["#161616", "#1F1F1F", "#101010"], stat: "night", versus: "night", cta: "night",
      lockup: "accent", race: "paper", morph: "night", burst: "night", word: "night", wall: "night", cycle: ["night", "surface"] },
    cuts: [["night", "fg", "slam", 125], ["accent", "fg", "rise", 62], ["night", "acc", "accel", 121], ["surface", "fg", "decel", 118]],
    type: { font: "vf", wdth: 100, wght: 900, ls: -0.01, upper: false, accent: "serif", kin: 118 },
    motion: { in: "drop", problem: "slam", emph: "pop", alarm: "elastic", exit: "pop", shake: 16, fringe: false, confetti: true, grid: false, glow: true },
    tx: { cycle: ["whip", "push-up", "whip", "cut"], turn: "iris", section: "iris", list: "cut", end: "whip" },
  },
  "cream-editorial": {
    name: "Cream Editorial", feel: "paper, ink and one accent: calm confidence, serif headlines, no shake",
    themes: {
      paper: { bg: "#F2EFE6", fg: "#14130F", fg2: "#4A4740", acc: "#2232F5", onacc: "#F2EFE6", alarm: "#C8321B" },
      ink: { bg: "#14130F", fg: "#F2EFE6", fg2: "#B4B0A6", acc: "#8FA0FF", onacc: "#14130F", alarm: "#FF6B52" },
      accent: { bg: "#2232F5", fg: "#F2EFE6", fg2: "#D6D9FF", acc: "#F2EFE6", onacc: "#2232F5", alarm: "#F2EFE6" },
    },
    roles: { hook: "paper", problem: "paper", answer: "accent", title: "paper", screen: "paper", world: ["#E6E1D3", "#DDE3F5", "#EDE4D6"], stat: "paper", versus: "ink", cta: "paper",
      lockup: "accent", race: "paper", morph: "accent", burst: "ink", word: "paper", wall: "paper", cycle: ["paper", "ink", "paper"] },
    cuts: [["paper", "fg", "rise", 70], ["ink", "fg", "rise", 70], ["paper", "alarm", "rise", 70], ["accent", "fg", "decel", 90]],
    type: { font: "serif", wdth: 70, wght: 800, ls: -0.01, upper: false, accent: "vf", kin: 70 },
    motion: { in: "rise", problem: "rise", emph: "drop", alarm: "drop", exit: "whip", exitDir: "up", shake: 0, fringe: false, confetti: false, grid: false },
    tx: { cycle: ["push-up", "cut", "whip", "cut"], turn: "iris", section: "truchet", list: "cut", end: "push-up" },
  },
  "mono-swiss": {
    name: "Mono Swiss", feel: "black, off-white, one signal colour; condensed uppercase, a visible grid, no bounce",
    themes: {
      white: { bg: "#F3F3F0", fg: "#111111", fg2: "#4E4E4E", acc: "#E3261B", onacc: "#FFFFFF", alarm: "#E3261B" },
      black: { bg: "#111111", fg: "#F3F3F0", fg2: "#A3A39F", acc: "#FF3B2F", onacc: "#111111", alarm: "#FF3B2F" },
      signal: { bg: "#E3261B", fg: "#FFFFFF", fg2: "#FFE1DC", acc: "#111111", onacc: "#FFFFFF", alarm: "#111111" },
    },
    roles: { hook: "black", problem: "black", answer: "white", title: "white", screen: "white", world: ["#E9E9E5", "#111111", "#E3261B"], stat: "black", versus: "black", cta: "white",
      lockup: "black", race: "white", morph: "signal", burst: "black", word: "white", wall: "signal", cycle: ["white", "black"] },
    cuts: [["white", "fg", "accel", 70], ["black", "fg", "decel", 66], ["signal", "fg", "accel", 70], ["white", "alarm", "decel", 66]],
    type: { font: "vf", wdth: 66, wght: 900, ls: 0, upper: true, accent: "same", kin: 62 },
    motion: { in: "rise", problem: "slam", emph: "slam", alarm: "slam", exit: "whip", exitDir: "left", shake: 8, fringe: false, confetti: false, grid: true },
    tx: { cycle: ["cut", "whip", "push-up", "cut"], turn: "flash", section: "whip", list: "cut", end: "cut" },
  },
  "signal-dark": {
    name: "Signal Dark", feel: "deep navy, one electric signal colour, mono readouts, built wipes (AI, data, infrastructure)",
    themes: {
      navy: { bg: "#0B1020", fg: "#E8EEFF", fg2: "#95A1C6", acc: "#3DF5FF", onacc: "#0B1020", alarm: "#FF4D6D" },
      panel: { bg: "#131B35", fg: "#E8EEFF", fg2: "#9AA6CB", acc: "#3DF5FF", onacc: "#0B1020", alarm: "#FF4D6D" },
      signal: { bg: "#3DF5FF", fg: "#0B1020", fg2: "#123B45", acc: "#0B1020", onacc: "#3DF5FF", alarm: "#0B1020" },
      blue: { bg: "#3D5BFF", fg: "#FFFFFF", fg2: "#DDE3FF", acc: "#3DF5FF", onacc: "#0B1020", alarm: "#FFFFFF" },
    },
    roles: { hook: "navy", problem: "navy", answer: "blue", title: "navy", screen: "navy", world: ["#131B35", "#3D5BFF", "#0E1428"], stat: "navy", versus: "navy", cta: "navy",
      lockup: "signal", race: "panel", morph: "blue", burst: "navy", word: "navy", wall: "navy", cycle: ["navy", "panel", "blue"] },
    cuts: [["navy", "acc", "slam", 100], ["blue", "fg", "accel", 110], ["signal", "fg", "rise", 70], ["panel", "fg", "decel", 110]],
    type: { font: "vf", wdth: 88, wght: 800, ls: 0, upper: false, accent: "same", kin: 110 },
    motion: { in: "rise", problem: "slam", emph: "punch", alarm: "slam", exit: "whip", exitDir: "up", shake: 10, fringe: false, confetti: false, grid: true },
    tx: { cycle: ["whip", "cut", "truchet", "whip"], turn: "iris", section: "truchet", list: "cut", end: "whip" },
  },
};
const MOTION_FROM = { dark: "neon-night", light: "cream-editorial" };
// Brand: the look built from the site's own colours (and display font, when it is open-licensed and in fonts/)
function brandLook(brand, base) {
  const c = brand.colors || {};
  const bg = isHex(c.bg) ? c.bg : "#FFFFFF", ink = isHex(c.ink) ? c.ink : bestOn(bg);
  const acc = isHex(c.accent) ? c.accent : "#2232F5", alarm = isHex(c.alarm) ? c.alarm : "#E3261B";
  const light = lum(bg) > 0.4;
  const dark = light ? (lum(ink) < 0.05 ? ink : "#0A0A0A") : bg;
  const paper = light ? bg : (isHex(c.paper) ? c.paper : "#F4F4F2");
  const src = LOOKS[brand.motion || base || MOTION_FROM[light ? "light" : "dark"]] || LOOKS["cream-editorial"];
  const L = JSON.parse(JSON.stringify(src));
  L.name = "Brand (" + (brand.name || "site") + " colours)"; L.feel = "the site's own palette with the " + src.name + " motion signature";
  const accOnDark = readable(acc, dark, 3), accOnPaper = readable(acc, paper, 3);
  L.themes = {
    base: { bg, fg: ink, fg2: mix(ink, bg, 0.3), acc, onacc: bestOn(acc), alarm },
    dark: { bg: dark, fg: paper, fg2: mix(paper, dark, 0.32), acc: accOnDark === toHex(hx(acc)) ? acc : acc, onacc: bestOn(acc), alarm: readable(alarm, dark, 3) },
    paper: { bg: paper, fg: light ? ink : dark, fg2: mix(light ? ink : dark, paper, 0.3), acc: accOnPaper === toHex(hx(acc)) ? acc : acc, onacc: bestOn(acc), alarm },
    accent: { bg: acc, fg: bestOn(acc), fg2: mix(bestOn(acc), acc, 0.25), acc: bestOn(acc), onacc: acc, alarm: bestOn(acc) },
  };
  // colour worlds for screens: the brand accent first (a saturated field makes the product pop), then the dark, then a tint
  L.roles = { hook: "dark", problem: "dark", answer: "accent", title: "base", screen: "base", world: [acc, dark, light ? mix(bg, ink, 0.06) : mix(bg, "#FFFFFF", 0.06)],
    stat: "dark", versus: "dark", cta: "base", lockup: "accent", race: "paper", morph: "accent", burst: "dark", word: "base", wall: "accent", cycle: ["base", "dark", "paper"] };
  L.cuts = [["accent", "fg", "slam", 118], ["dark", "fg", "accel", 110], ["base", "fg", "rise", 66], ["dark", "acc", "decel", 110]];
  const bf = (brand.font || brand.fonts || {}).display;
  if (bf) { L.type.brandFont = bf; L.type.font = "vf"; L.type.upper = !!brand.upper; }
  return L;
}

// ============================================================================ the brief
if (has("--looks")) {
  for (const [k, L] of Object.entries(LOOKS)) console.log(`${k.padEnd(16)} ${L.name}: ${L.feel}\n${"".padEnd(17)}transitions ${L.tx.cycle.join(", ")}; turn ${L.tx.turn}; section ${L.tx.section}`);
  console.log(`${"brand".padEnd(16)} the site's own colours with a motion signature borrowed from one of the above ("brand.motion")`);
  process.exit(0);
}
if (!fs.existsSync(BRIEF_PATH)) die(`no ${path.basename(BRIEF_PATH)}: copy scenes.example.json to scenes.json and fill it in`);
const BRIEF = JSON.parse(fs.readFileSync(BRIEF_PATH, "utf8"));
let FORMAT = opt("--format", BRIEF.format || "9:16");
if (FORMAT === "both") FORMAT = "9:16";
if (!["9:16", "16:9"].includes(FORMAT)) die(`format must be 9:16 or 16:9, got ${FORMAT}`);
const F9 = FORMAT === "9:16";
const W = F9 ? 1080 : 1920, H = F9 ? 1920 : 1080;
const FPS = +(BRIEF.fps || 30);
const BRAND = BRIEF.brand || {};
const LOOK_KEY = opt("--look", BRIEF.look || "poster-bold");
if (LOOK_KEY !== "brand" && !LOOKS[LOOK_KEY]) die(`unknown look ${LOOK_KEY}: one of ${Object.keys(LOOKS).join(", ")}, brand`);
const LOOK = LOOK_KEY === "brand" ? brandLook(BRAND, BRIEF.brandMotion) : JSON.parse(JSON.stringify(LOOKS[LOOK_KEY]));
// a brand accent can take over the accent of any look except Poster Bold (its flat palette IS the look)
if (LOOK_KEY !== "brand" && LOOK_KEY !== "poster-bold" && BRIEF.useBrandAccent && isHex((BRAND.colors || {}).accent)) {
  const a = BRAND.colors.accent;
  for (const t of Object.values(LOOK.themes)) { if (t.acc && lum(t.acc) > 0.02 && sat(t.acc) > 0.3) { t.acc = a; t.onacc = bestOn(a); } }
}
for (const t of Object.values(LOOK.themes)) {
  t.acct = readable(t.acc, t.bg, 3.0);          // the accent as large text on this background
  t.alarmt = readable(t.alarm, t.bg, 3.0);
  t.fg2 = readable(t.fg2, t.bg, 4.5);
}
const TY = LOOK.type, MO = LOOK.motion;
const CAPS = !!(BRIEF.captions && (BRIEF.audio || {}).narration);
const SIGNOFF = [];
const warn = (m) => SIGNOFF.push(m);
const TH = (name) => LOOK.themes[name] || LOOK.themes[Object.keys(LOOK.themes)[0]];

// safe areas: readable content lives inside these (references/safe-zones.md). 9:16: the app's buttons run down the
// right from x 950 (y 1000 to 1500), so centred content keeps x 140 to 940 at every height.
const SAFE = F9
  ? { x0: 140, x1: 940, top: 250, bottom: CAPS ? 1250 : 1420, head: 168 }
  : { x0: 110, x1: 1810, top: 110, bottom: CAPS ? 830 : 960, head: 64 };
SAFE.w = SAFE.x1 - SAFE.x0; SAFE.cx = (SAFE.x0 + SAFE.x1) / 2; SAFE.cy = (SAFE.top + SAFE.bottom) / 2; SAFE.h = SAFE.bottom - SAFE.top;
// text is fitted a little narrower than the box: the camera and the painters push in (about 5%) through a hold
SAFE.fit = F9 ? Math.round(SAFE.w / 1.05) : SAFE.w;

// ============================================================================ the clock
// BPM and the first downbeat from the music's beat file (npx hyperframes beats .), the brief, or 120 / 0.
const AUD = BRIEF.audio || {};
const MUSIC = AUD.music && fs.existsSync(path.join(ROOT, AUD.music)) ? AUD.music : null;
if (AUD.music && !MUSIC) warn(`music file ${AUD.music} not found: building without music`);
let BPM = +((BRIEF.tempo || {}).bpm || 120), BEAT0 = +((BRIEF.tempo || {}).beat0 || 0), GRID_FROM = BRIEF.tempo ? "scenes.json tempo" : "default 120 bpm";
const MUSIC_START = +(AUD.musicStart || 0);
if (MUSIC && !(BRIEF.tempo && BRIEF.tempo.lock)) {
  const bf = path.join(ROOT, "beats", MUSIC + ".json");
  if (fs.existsSync(bf)) {
    const bt = (JSON.parse(fs.readFileSync(bf, "utf8")).beats || []).map((b) => b.time).filter((t) => t >= MUSIC_START - 0.01);
    if (bt.length >= 8) {
      const iv = bt.slice(1).map((t, i) => t - bt[i]).sort((a, b) => a - b), med = iv[Math.floor(iv.length / 2)];
      const good = bt.slice(1).map((t, i) => t - bt[i]).filter((d) => Math.abs(d - med) < med * 0.12);
      const period = good.reduce((a, b) => a + b, 0) / good.length;
      BPM = 60 / period;
      // phase: least squares over the first 32 beats, relative to the music's own start
      const n = Math.min(32, bt.length);
      let ph = 0; for (let i = 0; i < n; i++) ph += (bt[i] - MUSIC_START) - i * period; ph /= n;
      BEAT0 = ((ph % period) + period) % period;
      GRID_FROM = `beats/${MUSIC}.json`;
    }
  } else warn(`no beat grid for the music yet: run  npx hyperframes beats .  then build again (using ${BPM} bpm for now)`);
}
if (BPM < 70 || BPM > 180) { const b0 = BPM; while (BPM < 70) BPM *= 2; while (BPM > 180) BPM /= 2; warn(`tempo ${b0.toFixed(1)} bpm folded to ${BPM.toFixed(1)} bpm`); }
const BEAT = 60 / BPM, HB = BEAT / 2;
const r3 = (x) => Math.round(x * 1000) / 1000;
const frame = (x) => Math.round(x * FPS) / FPS;

// ============================================================================ scenes: defaults, lengths, narration
const SC = (BRIEF.scenes || []).map((s, i) => Object.assign({ i }, s));
if (!SC.length) die("scenes.json has no scenes");
const TYPES = ["headline", "beat-cuts", "whip-word", "type-wall", "title", "burst", "race", "morph", "screen", "versus", "stat", "cta", "lockup"];
for (const s of SC) if (!TYPES.includes(s.type)) die(`scene ${s.i + 1}: unknown type "${s.type}" (one of ${TYPES.join(", ")})`);
const splitWords = (line) => String(line).trim().split(/\s+/).filter(Boolean);
function defaultBeats(s) {
  const nw = (s.lines || []).reduce((a, l) => a + splitWords(l).length, 0);
  switch (s.type) {
    case "headline": return Math.max(4, Math.ceil(nw * 0.5 + 2.5) + (s.strike ? 2 : 0));
    case "beat-cuts": return (s.words || []).length * (s.step || 1) + 1;
    case "whip-word": return 3;
    case "type-wall": return 4;
    case "title": return 4;
    case "burst": return 4;
    case "race": return 5;
    case "morph": return 4;
    case "screen": return Math.max(5, (s.shots || []).reduce((a, x) => a + (x.beats || 3), 0));
    case "versus": return 3 + Math.max(1, (s.rows || []).length);          // chips a beat apart, the win, the glint, then out
    case "stat": return 4;
    case "cta": return Math.max(6, Math.ceil(nw * 0.5 + 5));
    case "lockup": return 6;
  }
  return 4;
}
// narration: one line per scene (s.say), generated by tools/narrate.mjs into assets/vo/<scene>.wav + .json (word times)
const VO = {};
const NARR = AUD.narration;
const VO_LEAD = 0.12;
if (NARR) {
  for (const s of SC) {
    if (!s.say) continue;
    const id = "s" + String(s.i + 1).padStart(2, "0");
    const wav = path.join(ROOT, "assets", "vo", id + ".wav"), js = path.join(ROOT, "assets", "vo", id + ".json");
    if (!fs.existsSync(wav)) { warn(`scene ${s.i + 1} has a line to say but no assets/vo/${id}.wav: run  node tools/narrate.mjs`); continue; }
    const words = fs.existsSync(js) ? JSON.parse(fs.readFileSync(js, "utf8")) : [];
    const pr = spawnSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav], { encoding: "utf8" });
    const dur = parseFloat(pr.stdout) || (words.length ? words[words.length - 1].end : 0);
    VO[s.i] = { id, file: `assets/vo/${id}.wav`, dur, words };
  }
}
for (const s of SC) {
  s.beats = +(s.beats || defaultBeats(s));
  if (VO[s.i]) {
    const need = Math.ceil((VO[s.i].dur + VO_LEAD + 0.35) / BEAT);
    if (need > s.beats) { s.beats = need; s.stretched = true; }
  }
}
// starts: scene 0 starts at 0 and absorbs the lead-in to the first downbeat, every other scene starts on a beat
const T0 = [], LEN = [];
{ let t = 0, g = BEAT0; SC.forEach((s, i) => { T0.push(r3(i ? g : 0)); g += s.beats * BEAT; LEN.push(r3((i ? 0 : BEAT0) + s.beats * BEAT)); t = g; }); }
const END = r3(frame(T0[SC.length - 1] + LEN[SC.length - 1]));
LEN[SC.length - 1] = r3(END - T0[SC.length - 1]);
if (BRIEF.length && Math.abs(END - BRIEF.length) > BEAT * 0.75) {
  const d = Math.round((BRIEF.length - END) / BEAT);
  warn(`the film is ${END.toFixed(2)}s, the brief asks for ${BRIEF.length}s: ${d > 0 ? "add" : "remove"} ${Math.abs(d)} beat(s) across the scenes`);
}

// ============================================================================ transitions: resolve the kind of every cut
const KIND_ALIAS = { whip: F9 ? "whip-up" : "whip-left", push: "push-up" };
const COVER = new Set(["iris", "truchet", "dive", "morph", "pop-iris"]);
const PRE = { cut: 0, flash: 0, "whip-left": 0.2, "whip-right": 0.2, "whip-up": 0.2, "whip-down": 0.2, "push-up": 0.3, iris: 0.37, truchet: 0.42, dive: 0.02, morph: 0.02, "pop-iris": 0.3 };
const POST = { cut: 0, flash: 0, "whip-left": 0.02, "whip-right": 0.02, "whip-up": 0.02, "whip-down": 0.02, "push-up": 0.31, iris: 0.03, truchet: 0.02, dive: 0.02, morph: 0.02, "pop-iris": 0.03 };
const IN = SC.map(() => "cut");
let cyc = 0;
for (let i = 1; i < SC.length; i++) {
  const s = SC[i], p = SC[i - 1];
  let k = s.in;
  if (!k) {
    if (p.type === "whip-word" && p.dot !== false) k = "dive";
    else if (p.type === "headline" && p.strike) k = LOOK.tx.turn;
    else if (p.type === "burst") k = "pop-iris";
    else if (p.type === "morph" && p.fill !== false) k = "morph";
    else if (s.type === "beat-cuts") k = LOOK.tx.list;
    else if (s.type === "screen" && p.type !== "screen") k = LOOK.tx.section;
    else if (s.type === "lockup") k = LOOK.tx.end;
    else { k = LOOK.tx.cycle[cyc % LOOK.tx.cycle.length]; cyc++; }
  }
  k = KIND_ALIAS[k] || k;
  if (k === "dive" && !(p.type === "whip-word" && p.dot !== false)) { warn(`scene ${i + 1}: "dive" needs a whip-word with a dot before it; using iris`); k = "iris"; }
  if (k === "morph" && p.type !== "morph") { warn(`scene ${i + 1}: "morph" needs a morph scene before it; using iris`); k = "iris"; }
  if (!(k in PRE)) die(`scene ${i + 1}: unknown transition "${k}" (cut, whip, whip-left, whip-right, whip-up, whip-down, push, flash, iris, truchet, dive, morph)`);
  IN[i] = k;
}
const OUTK = SC.map((s, i) => (i + 1 < SC.length && (IN[i + 1].startsWith("whip") || IN[i + 1] === "push-up") ? IN[i + 1] : "none"));
const A = SC.map((s, i) => r3(i ? T0[i] - PRE[IN[i]] : 0));
const B = SC.map((s, i) => r3(i + 1 < SC.length ? T0[i + 1] + POST[IN[i + 1]] : END));
const NX = (i) => (i + 1 < SC.length ? SC[i + 1] : null);

// ============================================================================ snippets
const SN = path.join(ROOT, "snippets");
const SNIP = {};
function snip(name) {
  if (SNIP[name]) return SNIP[name];
  const f = path.join(SN, name + (name === "painter" || name === "mblur" ? ".js" : ".html"));
  if (!fs.existsSync(f)) die(`missing snippets/${path.basename(f)}`);
  const src = fs.readFileSync(f, "utf8");
  const block = (a, b) => { const i = src.indexOf(a), j = src.indexOf(b); return i < 0 || j < 0 ? "" : src.slice(i + a.length, j).replace(/^\n+|\n+$/g, ""); };
  SNIP[name] = { css: block("/* @@CSS START */", "/* @@CSS END */"), html: block("<!-- @@HTML START -->", "<!-- @@HTML END -->"), js: block("// @@JS START", "// @@JS END") };
  return SNIP[name];
}
const USED = [];
const use = (name) => { snip(name); if (!USED.includes(name)) USED.push(name); return SNIP[name]; };
const fnName = (n) => "ms_" + n.replace(/-/g, "_");
const J = [];                     // painter calls, in paint order
const js = (v) => JSON.stringify(v).replace(/</g, "\\u003c").replace(new RegExp("[\\u2028\\u2029]", "g"), " ");
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const nb = (s) => String(s).replace(/ /g, String.fromCharCode(160));   // painters that split words into letters collapse plain spaces

// ============================================================================ sound and rhythm registries
const SFX = [], HITS = [];
const SFX_OK = AUD.sfx !== false;
const SFXVOL = +(AUD.sfxVolume === undefined ? 1 : AUD.sfxVolume);

// ============================================================================ helpers shared by the scene builders
// markup in copy: *word* = accent, !word! = alarm (the problem colour). Returns [{text, kind}]
function parseWords(line) {
  return splitWords(line).map((w) => {
    let kind = "plain";
    const m1 = /^\*(.+)\*([.,!?:;]*)$/.exec(w), m2 = /^!(.+)!([.,!?:;]*)$/.exec(w);
    if (m1) { kind = "accent"; w = m1[1] + m1[2]; } else if (m2) { kind = "alarm"; w = m2[1] + m2[2]; }
    else if (w.startsWith("*") || w.endsWith("*")) { kind = "accent"; w = w.replace(/^\*|\*(?=[.,!?:;]*$)/g, ""); }
    return { text: w, kind };
  });
}
const plain = (s) => String(s).replace(/[*!](?=\S)|(?<=\S)[*!](?=[.,?:;]*(\s|$))/g, "");
const norm = (w) => String(w).toLowerCase().replace(/[^a-z0-9$%]/g, "");
// a bright accent on a light background (yellow on grey) goes muddy when darkened for contrast: set the word on a
// marker block of the true accent instead, the way the brand's own site highlights words
const useMark = (th) => contrast(th.acc, th.bg) < 1.8 && contrast(th.onacc, th.acc) >= 4.5 && distinct(th.acc, th.bg);
function headSize(nLines) {
  if (F9) return nLines <= 2 ? 128 : nLines === 3 ? 116 : nLines === 4 ? 102 : 90;
  return nLines <= 2 ? 150 : nLines === 3 ? 128 : 108;
}
// the kicker: a small scramble label above the scene's content
function kicker(ctx, text, opts = {}) {
  if (!text) return "";
  const th = ctx.th;
  const P = ctx.P + "k";
  const size = F9 ? 26 : 20;
  const item = { text: nb(String(text).toUpperCase()), t: opts.t === undefined ? 0.02 : opts.t, mode: "decode", per: ctx.problem ? 0.028 : 0.016, font: "mono", weight: 600,
    spacing: 0.18, size, color: th.fg2, align: F9 || opts.center ? "center" : "left", x: SAFE.x0, y: opts.y === undefined ? (F9 ? 188 : 60) : opts.y };
  if (opts.out !== undefined) item.out = opts.out;
  ctx.sfx("tick", item.t + 0.02, 0.25);
  return ctx.fx("scramble", P, { items: [item] });
}

// ============================================================================ scene builders
// Each builder fills ctx.body (content hosts, in paint order), may fill ctx.cover, registers painter calls with
// ctx.fx(), sounds with ctx.sfx(local s, ...) and rhythm hits with ctx.hit(local s). Local time 0 = the scene's
// downbeat; L = its length in seconds; ctx.th = its theme tokens.
const BUILD = {};

BUILD.headline = function (ctx) {
  const s = ctx.sc, th = ctx.th, lines = (s.lines || [s.text || "Your headline"]).map(parseWords);
  const problem = !!s.strike || s.tone === "problem";
  ctx.problem = problem;
  const nLines = lines.length, size = s.size || headSize(nLines);
  const baseMode = s.mode || (problem ? MO.problem : MO.in);
  const emphMode = s.emph || (problem ? MO.alarm : MO.emph);
  const step = s.step === undefined ? HB : s.step * BEAT;
  const out = [];
  let k = 0;
  const vo = VO[s.i], spoken = vo ? vo.words.map((w) => ({ n: norm(w.text), t: w.start + VO_LEAD })) : [];
  let si = 0;
  const L0 = lines.map((ws) => ({
    size, font: TY.font === "serif" ? "serif" : "vf", wdth: TY.wdth, wght: TY.wght, ls: TY.ls, upper: TY.upper, lh: TY.font === "serif" ? 1.0 : 1.02,
    words: ws.map((w) => {
      let t = ctx.enter + 0.02 + k * step; k++;
      // narrated: land the word ON its spoken onset when the line says it
      if (spoken.length) { const n = norm(w.text); for (let j = si; j < spoken.length; j++) if (spoken[j].n === n) { t = spoken[j].t; si = j + 1; break; } }
      const W0 = { text: w.text, t: r3(t), mode: baseMode };
      if (k === 1 && ["rise", "punch", "pop"].includes(baseMode)) W0.t = r3(t - 0.1);
      if (k === 1 && s.i === 0) W0.t = ["rise", "punch", "pop"].includes(W0.mode) ? -0.3 : 0;
      if (w.kind === "accent") {
        W0.color = th.acct; W0.mode = emphMode;
        if (useMark(th)) { W0.color = th.onacc; W0.mark = th.acc; }
        if (TY.accent === "serif") W0.font = "serif"; else if (TY.accent === "vf") { W0.font = "vf"; W0.wdth = TY.kin; W0.wght = 800; }
        if (MO.confetti || MO.shake) W0.ring = th.acct;
      } else if (w.kind === "alarm") {
        W0.color = th.alarmt; W0.mode = problem ? MO.alarm : emphMode;
        if (MO.shake) W0.shake = Math.round(MO.shake * 0.5);
      }
      out.push(W0);
      return W0;
    }),
  }));
  const lastT = Math.max(...out.map((w) => w.t));
  if (lastT > ctx.L - 0.6) warn(`scene ${s.i + 1}: the last word lands at ${lastT.toFixed(2)}s of a ${ctx.L.toFixed(2)}s scene: give it more beats`);
  for (const w of out) { ctx.hit(w.t, "word"); if (w.mode === "slam" || w.mode === "elastic") ctx.sfx("thud", w.t, 0.5); else if (w.mode === "drop" || w.mode === "squash") ctx.sfx("pop", w.t - 0.02, 0.35); }
  // optional wall of the problem word behind it (pressure) or an ambient band (a hold that is never still)
  if (s.field) {
    ctx.body.push(ctx.fx("outline-field", ctx.P + "f", { word: nb(plain(s.field).toUpperCase()), rows: F9 ? 9 : 5, size: F9 ? 150 : 206, pitch: F9 ? 190 : 214,
      speed: problem ? 700 : 60, solid: [], stroke: 2.2, color: th.fg, opacity: problem ? 0.12 : 0.1, punch: 1.2, punchDur: 0.3, sep: 60 }));
  }
  ctx.body.push(kicker(ctx, s.kicker));
  // the exit: before a cut or a cover the words leave by the look's own physics; a whip or push moves the scene itself
  const nk = ctx.outKind === "none" ? (NX(s.i) ? IN[s.i + 1] : "end") : ctx.outKind;
  let exit = null;
  if (!s.strike && nk !== "end" && !nk.startsWith("whip") && nk !== "push-up" && s.exit !== "none") {
    const mode = s.exit || MO.exit;
    exit = { t: r3(ctx.L - (mode === "drop" ? 0.46 : 0.34)), mode, dir: s.exitDir || MO.exitDir || (F9 ? "up" : "left"), stagger: 0.035 };
    ctx.sfx("whoosh", exit.t - 0.04, 0.3);
    ctx.hit(exit.t, "exit");
  }
  const band = s.band || [SAFE.top, SAFE.bottom];
  const P = ctx.P + "h";
  const params = { lines: L0, band, width: SAFE.fit, align: s.align || "center", mode: baseMode, color: th.fg, out: exit, float: 5, push: 0.025, publish: P,
    grow: s.grow || (F9 ? 1.45 : 1.2) };
  const shakes = [];
  let strikeHtml = "";
  if (s.strike) {
    const hitT = r3(typeof s.strike === "object" && s.strike.at !== undefined ? s.strike.at * BEAT : Math.max(lastT + 0.6, ctx.L - BEAT - 0.1));
    const X = { t: hitT, x: true, xColor: th.alarmt, ray: th.alarmt, ring: th.fg, specks: [th.alarmt, th.fg, th.alarmt, mix(th.alarmt, th.bg, 0.3)], shake: MO.shake ? MO.shake + 12 : 0,
      flash: MO.shake ? th.alarmt : null, flashA: 0.4, bg: null, xWidth: F9 ? 22 : 26, box: P, n: MO.confetti ? 44 : 18, rays: 16, rayMin: F9 ? 240 : 330, rayMax: F9 ? 460 : 590,
      ringR: F9 ? 900 : 1150 };
    shakes.push([hitT, MO.shake ? MO.shake + 8 : 0]);
    // accelerate into the turn: pressure hits that come faster and harder until the X lands
    for (let t = lastT + HB, gap = HB * 1.5, n = 0; t < hitT - 0.18; t += gap, gap = Math.max(0.12, gap * 0.72), n++) {
      shakes.push([r3(t), (MO.shake ? 3 : 1.5) + n * (MO.shake ? 2 : 1)]); ctx.hit(t, "pressure"); ctx.sfx("tick", t, 0.3 + n * 0.05);
    }
    ctx.sfx("riser", hitT - 1.25, 0.35); ctx.sfx("crash", hitT - 0.02, 0.8);
    ctx.hit(hitT, "strike");
    ctx.exitPoint = [W / 2, (band[0] + band[1]) / 2];   // the iris into the answer grows from the X centre (the block is centred in its band)
    params.shakes = shakes;
    strikeHtml = ctx.fx("hit-burst", ctx.P + "x", X);
  }
  ctx.body.push(ctx.fx("headline", P, params));
  if (strikeHtml) ctx.body.push(strikeHtml);
};

BUILD["beat-cuts"] = function (ctx) {
  const s = ctx.sc, words = (s.words || ["ONE", "TWO", "THREE"]).slice(0, 6), step = (s.step || 1) * BEAT;
  const panels = words.map((w0, k) => {
    const c = LOOK.cuts[k % LOOK.cuts.length], th = TH(c[0]);
    const word = String(w0).toUpperCase(), n = [...word].length;
    const size = F9 ? (n <= 3 ? 380 : n <= 5 ? 300 : n <= 7 ? 230 : 180) : (n <= 4 ? 520 : n <= 6 ? 400 : n <= 8 ? 320 : 250);
    const last = k === words.length - 1;
    const p = { at: r3(k * step), bg: th.bg, word: nb(word), color: c[1] === "acc" ? th.acct : c[1] === "alarm" ? th.alarmt : th.fg, entry: c[2], size, wdth: c[3] };
    if (last && s.dot !== false && (c[2] === "decel" || c[2] === "accel")) p.dot = th.alarmt;
    if (s.labels && s.labels[k]) { p.label = nb(String(s.labels[k]).toUpperCase()); if (c[2] === "decel") p.labelRight = true; }
    ctx.hit(p.at, "cut"); ctx.sfx(k === 0 ? "impact" : "tick", p.at, k === 0 ? 0.45 : 0.4);
    if (c[2] === "accel" || c[2] === "decel") ctx.sfx("whoosh", p.at - 0.06, 0.22);
    return p;
  });
  ctx.bg = panels[0].bg;
  ctx.body.push(ctx.fx("beat-cuts", ctx.P + "b", { panels, labelColor: rgba(TH(LOOK.cuts[1][0]).fg, 0.6), labelY: F9 ? 1190 : null, labelSize: F9 ? 26 : 18, fit: F9 ? SAFE.fit / W : 0.86 }));
  ctx.lastBg = panels[panels.length - 1].bg;
};

BUILD["whip-word"] = function (ctx) {
  const s = ctx.sc, th = ctx.th, word = nb(String(s.word || "FAST").toUpperCase());
  const size = s.size || (F9 ? 230 : 320), dot = s.dot === false ? null : th.alarmt;
  const inAt = ctx.enter, lead = 0.14;
  const next = NX(s.i), dive = next && IN[s.i + 1] === "dive";
  ctx.sfx("whoosh", inAt - lead - 0.04, 0.45); ctx.sfx("thud", inAt - lead + 0.3, 0.45); ctx.hit(inAt - lead + 0.3, "land");
  if (dive) {
    const z0 = r3(ctx.L - 0.24);
    ctx.body.push(ctx.fx("zoom-through", ctx.P + "z", { word, size, wdth: TY.kin, color: th.fg, dot: dot || th.acct, bg: null, z0: r3(z0 + lead), rate: F9 ? 210 : 172, drift: s.drift === undefined ? -40 : s.drift,
      fit: SAFE.fit, cy: SAFE.cy, inFrom: 1150, inAt, inDur: 0.32 }, lead));
    ctx.diveColour = dot || th.acct;
    ctx.sfx("boom", z0 + 0.18, 0.55); ctx.hit(z0, "dive");
  } else {
    const nk = NX(s.i) ? IN[s.i + 1] : "end";
    const out = nk === "cut" || nk === "flash" || COVER.has(nk) ? r3(ctx.L - 0.26) : null;
    ctx.body.push(ctx.fx("whip", ctx.P + "w", { word, size, wdth: TY.kin, color: th.fg, dot, inAt, inFrom: 1150, drift: s.drift === undefined ? -30 : s.drift, outAt: out === null ? null : r3(out + lead),
      outAxis: F9 ? "y" : "x", outDist: F9 ? -2200 : -2300, fit: SAFE.fit, y: null }, lead));
    if (out) { ctx.sfx("whoosh", out - 0.05, 0.3); ctx.hit(out, "exit"); }
  }
  ctx.body.push(kicker(ctx, s.kicker));
};

BUILD["type-wall"] = function (ctx) {
  const s = ctx.sc, th = ctx.th, word = nb(String(s.word || "NOW").toUpperCase());
  const cutAt = r3(Math.max(0.38, HB * 2 - 0.1));
  const fitW = F9 ? SAFE.fit : W - 16, dsize = Math.round(Math.max(120, Math.min(F9 ? 420 : 560, fitW / Math.max(0.5, textW(plain(s.word || "NOW").toUpperCase(), 1, "vf125")))));
  ctx.body.push(ctx.gate(ctx.fx("letter-drop", ctx.P + "d", { word, size: dsize, color: th.fg, fit: fitW, fringe: !!MO.fringe }), 0, cutAt));
  ctx.body.push(ctx.gate(ctx.fx("outline-field", ctx.P + "f", F9
    ? { word, rows: 9, size: 150, pitch: 190, solid: [4], color: th.fg, speed: 2200, punch: 1.5, punchAt: cutAt, stroke: 3 }
    : { word, rows: 5, size: 206, pitch: 214, solid: [2], color: th.fg, speed: 2550, punch: 1.55, punchAt: cutAt }), cutAt, 99));
  ctx.sfx("impact", 0.02, 0.55); ctx.sfx("whoosh", cutAt - 0.05, 0.4);
  ctx.hit(0.02, "drop"); ctx.hit(cutAt, "wall");
  for (let t = cutAt + BEAT; t < ctx.L - 0.2; t += BEAT) ctx.hit(t, "wall");
};

BUILD.title = function (ctx) {
  const s = ctx.sc, th = ctx.th, lines = (s.lines || [s.text || "TITLE"]).slice(0, 2).map((l) => nb(plain(l).toUpperCase()));
  const land = r3(ctx.enter + 0.12);
  const L = lines.map((t, i) => ({ text: t, size: i ? 190 : 250, rest: [...t].length <= 5 ? 90 : [...t].length <= 8 ? 72 : 64 }));
  const nk = NX(s.i) ? IN[s.i + 1] : "end";
  const collapse = s.collapse === true || (s.collapse !== false && COVER.has(nk) && nk !== "dive") ? r3(ctx.L - 0.3) : null;
  ctx.body.push(ctx.fx("width-wave", ctx.P + "t", { lines: L, fit: F9 ? SAFE.fit : 1500, mode: s.mode || "impact", land, color: th.fg, kicker: s.kicker ? nb(String(s.kicker)) : "",
    collapse, dotColor: th.acct }));
  ctx.sfx("impact", land, 0.5); ctx.hit(land, "title");
  for (let t = land + BEAT; t < ctx.L - 0.3; t += BEAT) ctx.hit(t, "breath");
  if (collapse) ctx.sfx("pop", collapse, 0.3);
};

BUILD.burst = function (ctx) {
  const s = ctx.sc, th = ctx.th;
  const text = (s.ring || [BRAND.name, BRAND.url].filter(Boolean).join(" · ") || "YOUR BRAND").toUpperCase() + " · ";
  const speed = Math.max(1, (2.07 - 0.27) / Math.max(0.8, ctx.L - 0.05));
  ctx.body.push(ctx.fx("radial-orbit", ctx.P + "r", { cy: F9 ? SAFE.cy : null, ray: th.acct, ring: rgba(th.fg, 0.35), dot: th.acct, endDot: th.fg, bg: null,
    text: nb(text), textColor: th.fg, textSize: F9 ? 20 : 16, speed, scale: F9 ? 1.25 : 1 }, r3(0.27 / speed)));
  const bo = 0.27 / speed;
  ctx.sfx("pop", 0.02, 0.3); ctx.sfx("whoosh", 1.05 / speed - bo, 0.4); ctx.sfx("impact", 1.1 / speed + 0.1 - bo, 0.35);
  [0.3, 0.64, 1.1, 1.6, 1.99].forEach((t) => ctx.hit(Math.max(0, t / speed - bo), "burst"));
  ctx.body.push(kicker(ctx, s.kicker));
};

BUILD.race = function (ctx) {
  const s = ctx.sc, th = ctx.th;
  const labels = (s.labels || ["linear", "ease-in-out", "expo-out"]).slice(0, 6).map((l) => String(l).toLowerCase());
  const EASES = { 2: ["power1.inOut", "expo.out"], 3: ["none", "power2.inOut", "expo.out"], 4: ["none", "power2.inOut", "expo.out", "back.out(2.5)"],
    5: ["none", "power2.inOut", "expo.out", "back.out(2.5)", "elastic.out(1,0.3)"], 6: ["none", "power2.inOut", "expo.out", "back.out(2.5)", "elastic.out(1,0.3)", "bounce.out"] };
  const eases = s.eases || EASES[labels.length] || EASES[3];
  const race0 = r3(Math.min(0.72, HB * 2 + 0.2) + 0.12), raceD = Math.min(0.95, Math.max(0.6, ctx.L - race0 - 0.9));
  const colors = [th.fg, th.acct, th.alarmt];
  const common = { eases, labels, colors, title: s.title || "", meta: (s.meta || "").toUpperCase(), bg: null, ink: th.fg, ui0: 0.05, uiStep: 0.04, race0, raceD };
  const p = F9 ? Object.assign(common, { dir: "up", ay: SAFE.bottom - 120, by: SAFE.top + 260, gap: labels.length > 4 ? 140 : 170, titleSize: 64, titleY: SAFE.top - 30 })
    : Object.assign(common, { y0: Math.round(560 - ((labels.length - 1) * 92) / 2 + 40), gap: 92 });
  ctx.body.push(ctx.fx("ease-dots", ctx.P + "e", p, 0.12));
  const ro = race0 - 0.12;
  ctx.sfx("whoosh", ro - 0.05, 0.4); ctx.sfx("pop", ro + raceD, 0.4);
  for (let i = 0; i < labels.length; i++) ctx.hit(0.04 * i, "row");
  ctx.hit(ro, "race"); ctx.hit(ro + raceD * 0.5, "race"); ctx.hit(ro + raceD, "arrive");
};

BUILD.morph = function (ctx) {
  const s = ctx.sc, th = ctx.th, shapes = (s.shapes || ["circle", "triangle", "star", "square"]).slice(0, 4);
  const n = shapes.length - 1, fill = s.fill !== false && NX(s.i) && IN[s.i + 1] === "morph";
  const span = ctx.L - (fill ? 0.55 : 0.35) - 0.3, stepT = Math.max(0.28, span / Math.max(1, n));
  const at = shapes.slice(1).map((_, k) => r3(0.3 + k * stepT));
  const fillAt = fill ? r3(ctx.L - 0.2) : null;
  const cy = F9 ? SAFE.cy - 60 : 500;
  const ml = 0.09;
  ctx.body.push(ctx.fx("shape-morph", ctx.P + "m", { shapes, at: at.map((x) => r3(x + ml)), cy, r: F9 ? 190 : 150, ringR: F9 ? 330 : 262, pSize: F9 ? 19 : 15, color: th.fg, echo: th.acct, bg: null,
    fillAt: fillAt === null ? null : r3(fillAt + ml), labels: false }, ml));
  if (s.words && s.words.length) {
    const items = s.words.slice(0, shapes.length).map((w, k) => ({ text: nb(String(w).toUpperCase()), t: k ? at[k - 1] + 0.05 : 0.1, out: k < shapes.length - 1 ? at[k] : null, mode: "decode", per: 0.02,
      align: "center", y: cy + (F9 ? 420 : 290), size: F9 ? 56 : 48, weight: 800, font: "disp", spacing: 0.02, color: th.fg, overlap: true }));
    ctx.body.push(ctx.fx("scramble", ctx.P + "w", { items }));
  }
  ctx.hit(0.1, "pop"); at.forEach((t) => { ctx.hit(t + 0.09, "morph"); ctx.sfx("pop", t + 0.05, 0.35); });
  if (fill) { ctx.sfx("whoosh", fillAt - 0.1, 0.4); ctx.fillColour = th.fg; }
  ctx.body.push(kicker(ctx, s.kicker));
};

// ---- screens: captures from tools/capture.mjs (captures/shots.json) or any image with a base size
const SHOTS = fs.existsSync(path.join(ROOT, "captures", "shots.json")) ? JSON.parse(fs.readFileSync(path.join(ROOT, "captures", "shots.json"), "utf8")) : null;
function screenZoom(card, base, cam) {
  const K = card.w / base.w, IH = base.h * K, S = cam[0], hw = card.w / (2 * S), hh = card.h / (2 * S);
  const X = Math.min(Math.max(cam[1] * K, hw), Math.max(hw, card.w - hw)), Y = Math.min(Math.max(cam[2] * K, hh), Math.max(hh, IH - hh));
  return { S, X, Y, K };
}
function screenPoint(card, base, cam, px, py) {
  const z = screenZoom(card, base, cam);
  return [card.x + card.w / 2 + z.S * (px * z.K - z.X), card.y + card.h / 2 + z.S * (py * z.K - z.Y)];
}
BUILD.screen = function (ctx) {
  const s = ctx.sc, th = ctx.th;
  const want = s.device || (F9 ? "phone" : "desktop");
  const shots = (s.shots || []).map((x) => (typeof x === "string" ? { shot: x } : x));
  if (!shots.length) shots.push({});
  // resolve every shot to an image, its base size and its measured targets
  const R = shots.map((x) => {
    if (x.img) return { img: x.img, base: x.base || { w: 1440, h: 900 }, targets: x.targets || {}, device: x.base && x.base.w < 600 ? "phone" : "desktop", x };
    const dev = SHOTS && SHOTS[want] && SHOTS[want].shots[x.shot] ? want : SHOTS && SHOTS.desktop && SHOTS.desktop.shots[x.shot] ? "desktop" : SHOTS && SHOTS.phone && SHOTS.phone.shots[x.shot] ? "phone" : null;
    if (!dev) { warn(`scene ${s.i + 1}: no capture named "${x.shot}" (run node tools/capture.mjs <url>); showing a placeholder`); return { img: null, base: { w: 1440, h: 900 }, targets: {}, device: "desktop", x }; }
    const e = SHOTS[dev].shots[x.shot], vp = SHOTS[dev].viewport;
    return { img: e.file, base: { w: vp.w, h: vp.h }, targets: e.targets || {}, device: dev, x };
  });
  const phone = R[0].device === "phone";
  const base = R[0].base;
  if (R.some((r) => r.device !== R[0].device)) warn(`scene ${s.i + 1}: mixing phone and desktop captures in one screen scene; the first decides the frame`);
  // the window: a phone in 9:16, a browser window in 16:9 (or a browser window in 9:16 when only desktop captures exist)
  let card, frame = s.frame || (phone ? "phone" : "browser");
  if (F9 && phone) { const w = 640, y = 364; card = { x: (W - w) / 2, y, w, h: Math.min(Math.round(w * base.h / base.w), SAFE.bottom - y - 24), r: 44 }; }
  else if (F9) { const w = SAFE.fit; const h = Math.round(w * base.h / base.w); card = { x: Math.round((W - w) / 2), y: Math.round(SAFE.cy - h / 2 + 20), w, h, r: 20 }; }
  else if (phone) { const h = SAFE.bottom - 170; const w = Math.round(Math.min(h * base.w / base.h, 560)); card = { x: Math.round(W * 0.62 - w / 2), y: 170, w, h, r: 40 }; }
  else { const top = 150 + 46, h = SAFE.bottom - top; const w = Math.min(1340, Math.round(h * base.w / base.h)); card = { x: Math.round((W - w) / 2), y: top, w, h: Math.round(w * base.h / base.w), r: 18 }; }
  card.w = Math.round(card.w); card.h = Math.round(card.h);
  // shot times: cumulative beats (default: the scene split evenly)
  const nS = R.length, per = (ctx.L - 0.2) / nS;
  let acc = 0;
  const TS = R.map((r, k) => { const t = r.x.beats ? acc : k * per; acc += r.x.beats ? r.x.beats * BEAT : per; return r3(k === 0 ? 0 : t); });
  const camOf = (r) => {
    const z = r.x.zoom;
    if (Array.isArray(z) && z.length === 3) return z;                     // a camera [S, cx, cy]
    const tg = Array.isArray(z) && z.length === 4 ? { x: z[0], y: z[1], w: z[2], h: z[3] } : z && r.targets[z];   // a rectangle or a target name
    if (tg) {
      const S = Math.max(1, Math.min(s.maxZoom || 2.2, Math.min((card.w * 0.72) / (tg.w * card.w / r.base.w), (card.h * 0.5) / (tg.h * card.w / r.base.w))));
      return [r3(S), tg.x + tg.w / 2, tg.y + tg.h / 2];
    }
    if (z) warn(`scene ${s.i + 1}: no target "${z}" in capture ${r.x.shot || r.img}`);
    return [1, r.base.w / 2, 0];
  };
  const shotParams = R.map((r, k) => ({ t: TS[k], img: r.img, cam: camOf(r), push: r.x.push || (k && r.img !== R[k - 1].img ? "side" : undefined) }));
  // the colour world behind it
  const worlds = LOOK.roles.world || [th.bg];
  const wcol = s.world || worlds[ctx.screenIndex % worlds.length];
  const wth = { bg: wcol, fg: bestOn(wcol, "#0A0A0A", "#FFFFFF") };
  ctx.bg = wcol;
  ctx.body.push(ctx.fx("colour-world", ctx.P + "c", { color: wcol, word: nb(String(s.band || BRAND.name || "").toUpperCase() || " "), role: "", card: null, bandSize: F9 ? 150 : 140,
    topBand: F9, bottomBand: true, grid: true }));
  const statusBg = s.statusBg || (isHex((BRAND.colors || {}).bg) ? BRAND.colors.bg : "#FFFFFF");
  ctx.body.push(ctx.fx("screen", ctx.P + "s", { card, frame, url: s.url || BRAND.url || "", base, show: ctx.enter ? r3(ctx.enter) : -0.3, shots: shotParams, drift: true,
    dark: lum(wcol) < 0.2 && frame === "browser", statusBg }));
  // overlays glued to the screen go into its slot
  const slot = [];
  R.forEach((r, k) => {
    const cam = shotParams[k].cam, t = TS[k], t1 = k + 1 < nS ? TS[k + 1] : ctx.L;
    const settle = k === 0 ? 0.55 : (shotParams[k].push ? 0.4 : 0.5);
    const hlKey = r.x.highlight, tg = hlKey && (Array.isArray(hlKey) ? { x: hlKey[0], y: hlKey[1], w: hlKey[2], h: hlKey[3] } : r.targets[hlKey]);
    if (hlKey && !tg) warn(`scene ${s.i + 1}: no target "${hlKey}" to highlight`);
    if (tg) {
      const p0 = screenPoint(card, r.base, cam, tg.x - 6, tg.y - 6), p1 = screenPoint(card, r.base, cam, tg.x + tg.w + 6, tg.y + tg.h + 6);
      const hc = readable(th.acct === th.fg ? "#2232F5" : LOOK.themes[Object.keys(LOOK.themes)[0]].acc, "#FFFFFF", 3);
      slot.push(ctx.fx("highlight-burst", ctx.P + "hl" + k, { items: [{ x: r3(p0[0]), y: r3(p0[1]), w: r3(p1[0] - p0[0]), h: r3(p1[1] - p0[1]), t: r3(t + settle), end: r3(t1 - 0.08) }],
        color: hc, stroke: F9 ? 7 : 6, rx: 14 }));
      ctx.sfx("pop", t + settle, 0.3); ctx.hit(t + settle, "highlight");
    }
    const tapKey = r.x.tap || r.x.click, tt = tapKey && (Array.isArray(tapKey) ? { x: tapKey[0], y: tapKey[1], w: 0, h: 0 } : r.targets[tapKey]);
    if (tapKey && !tt) warn(`scene ${s.i + 1}: no target "${tapKey}" to tap or click`);
    if (tt) {
      const pt = screenPoint(card, r.base, cam, tt.x + tt.w / 2, tt.y + tt.h / 2), at = r3(Math.min(t1 - 0.45, t + settle + 0.35));
      if (phone) slot.push(ctx.fx("tap-ripple", ctx.P + "tp" + k, { taps: [{ x: r3(pt[0]), y: r3(pt[1]), t: at }], color: readable(th.acct, "#FFFFFF", 3) }));
      else {
        slot.push(ctx.fx("cursor", ctx.P + "cu" + k, { moves: [{ t: at, x: r3(pt[0] + 6), y: r3(pt[1] + 4), dur: 0.5 }], from: [r3(pt[0] + 280), r3(pt[1] + 260)], clicks: [at], hideAt: r3(t1 - 0.05) }));
        slot.push(ctx.fx("tap-ripple", ctx.P + "tp" + k, { taps: [{ x: r3(pt[0]), y: r3(pt[1]), t: at }], color: readable(th.acct, "#FFFFFF", 3) }));
      }
      ctx.sfx("click", at, 0.5); ctx.hit(at, "tap");
    }
    if (k) { ctx.sfx(shotParams[k].push ? "whoosh" : "tick", t - 0.05, 0.3); ctx.hit(t, "shot"); }
  });
  // the slot is the screen host's own full-frame box: inject the overlays there so they ride the drift and punch
  ctx.slotFor(ctx.P + "s", slot.join(""));
  // header: the step chip and title (site words), or a kicker
  if (s.title) {
    const x = F9 ? 60 : SAFE.x0, y = F9 ? 176 : 56;
    const chipW = 190, tsize = Math.max(30, Math.min(F9 ? 50 : 54, Math.floor(((F9 ? 960 : 1700) - chipW) / Math.max(1, textW(plain(s.title), 1, "jak")))));
    ctx.body.push(ctx.fx("step-title", ctx.P + "st", { steps: [{ t: ctx.enter ? r3(ctx.enter + 0.05) : -0.12, title: nb(plain(s.title)) }], labels: [nb(String(s.chip || (s.step ? "STEP " + s.step : BRAND.name || "LIVE")).toUpperCase())],
      x, y, size: tsize, chipBg: wth.fg, chipInk: wcol, color: wth.fg, font: "disp" }));
    ctx.sfx("whoosh", 0.05, 0.25); ctx.hit(0.1, "title");
  } else ctx.body.push(kicker(ctx, s.kicker));
  for (let t = BEAT; t < ctx.L - 0.3; t += BEAT) if (!HITS.some((h) => Math.abs(h[0] - (ctx.T0 + t)) < 0.3)) ctx.hit(t, "drift");
};

BUILD.versus = function (ctx) {
  const s = ctx.sc, th = ctx.th, rows = (s.rows || []).slice(0, 4);
  if (!rows.length) rows.push({ old: "The old way", new: "The new way" });
  const N = rows.length;
  const chips = rows.map((_, k) => r3(ctx.enter + 0.4 + k * BEAT));
  const win = r3(chips[N - 1] + BEAT), glint = r3(win + 0.35);
  const gap = 170, colW = F9 ? 310 : 560;
  const top = F9 ? Math.round(SAFE.cy - (110 + N * gap) / 2 - 20) : Math.round(540 - (110 + N * gap) / 2);
  const split = (t) => { const w = splitWords(t); if (w.length < 4) return [t]; const h = Math.ceil(w.length / 2); return [w.slice(0, h).join(" "), w.slice(h).join(" ")]; };
  const vhtml = ctx.fx("versus-card", ctx.P + "v", { left: nb(String(s.left || "BEFORE").toUpperCase()), right: nb(String(s.right || BRAND.name || "AFTER").toUpperCase()),
    rows: rows.map((r) => ({ old: split(r.old || ""), neu: r.new || r.neu || "" })), tCard: r3(ctx.enter + 0.1), chips: chips.map((x) => r3(x + 0.1)), win: r3(win + 0.1), glint: r3(glint + 0.1),
    top, gap, colW, coral: th.alarmt, lime: th.acct, ink: th.bg, bg: null }, 0.1);
  ctx.body.push(vhtml);
  ctx.sfx("impact", 0.1, 0.5); ctx.hit(0.1, "vs");
  chips.forEach((t) => { ctx.sfx("pop", t, 0.45); ctx.hit(t, "chip"); });
  ctx.sfx("sparkle", win, 0.4); ctx.hit(win, "win"); ctx.hit(glint, "glint");
};

BUILD.stat = function (ctx) {
  const s = ctx.sc, th = ctx.th;
  if (s.value === undefined) die(`scene ${s.i + 1}: a stat needs a value`);
  if (!s.source) die(`scene ${s.i + 1}: a stat needs a source (where on the site this number is published). Never invent a number.`);
  const at = r3(ctx.enter + 0.1), dur = Math.min(1.1, Math.max(0.6, ctx.L * 0.35)), sl = 0.1;
  ctx.body.push(ctx.fx("stat", ctx.P + "n", { value: +s.value, from: s.from || 0, decimals: s.decimals || 0, prefix: s.prefix || "", suffix: s.suffix || "", at, dur,
    size: F9 ? 330 : 360, wdth: 100, color: th.fg, accent: th.acct, label: s.label || "", labelSize: F9 ? 46 : 48, labelColor: th.fg, source: s.source, sourceColor: th.fg2,
    band: [SAFE.top, SAFE.bottom], width: SAFE.fit }, sl));
  ctx.sfx("riser", Math.max(0, at - sl + dur - 0.9), 0.25); ctx.sfx("impact", at - sl + dur, 0.55);
  ctx.hit(0, "count"); ctx.hit(at - sl + dur, "land");
  for (let t = at - sl + dur + BEAT; t < ctx.L - 0.3; t += BEAT) ctx.hit(t, "breath");
  ctx.body.push(kicker(ctx, s.kicker));
};

BUILD.cta = function (ctx) {
  const s = ctx.sc, th = ctx.th;
  const lines = (s.lines || [s.headline || "Get started"]).map(parseWords);
  const size = s.size || (F9 ? 112 : 132);
  let k = 0;
  const L0 = lines.map((ws) => ({ size, font: TY.font === "serif" ? "serif" : "vf", wdth: TY.wdth, wght: TY.wght, ls: TY.ls, upper: TY.upper, lh: 1.02,
    words: ws.map((w) => { const t = r3(ctx.enter + 0.02 + (k++) * HB - (k === 1 && ["rise", "punch", "pop"].includes(MO.in) ? 0.1 : 0)); const o = { text: w.text, t, mode: MO.in };
      if (w.kind === "accent") { o.color = th.acct; o.mode = MO.emph; if (useMark(th)) { o.color = th.onacc; o.mark = th.acc; } if (TY.accent === "serif") o.font = "serif"; else if (TY.accent === "vf") { o.font = "vf"; o.wdth = TY.kin; o.wght = 800; } }
      return o; }) }));
  const words = L0.reduce((a, l) => a.concat(l.words), []);
  words.forEach((w) => ctx.hit(w.t, "word"));
  const lastT = Math.max(...words.map((w) => w.t));
  const band = F9 ? [SAFE.top, SAFE.cy + 60] : [SAFE.top - 10, SAFE.cy + 40];
  ctx.body.push(ctx.fx("headline", ctx.P + "h", { lines: L0, band, width: SAFE.fit, align: "center", mode: MO.in, color: th.fg, out: null, float: 4, push: 0.02,
    grow: s.grow || (F9 ? 1.3 : 1.15) }));
  const btnAt = r3(lastT + HB), click = r3(btnAt + BEAT * 2 - 0.02);
  const cy = F9 ? SAFE.cy + 250 : SAFE.cy + 210;
  const P = ctx.P + "c";
  ctx.body.push(ctx.fx("cta", P, { text: s.button || "Get started", url: s.url || BRAND.url || "", cx: W / 2, cy, h: F9 ? 132 : 116, size: F9 ? 50 : 44, padX: F9 ? 64 : 58,
    bg: th.acc, ink: th.onacc, ring: th.acct, urlColor: th.fg2, urlSize: F9 ? 34 : 28, at: btnAt, click: s.click === false ? null : click, beat: BEAT, width: SAFE.fit }));
  if (s.click !== false) {
    ctx.body.push(ctx.fx("cursor", ctx.P + "cu", { moves: [{ t: click, x: W / 2 + 120, y: cy, dur: 0.6 }], from: [W / 2 + (F9 ? 360 : 620), cy + (F9 ? 420 : 300)], clicks: [click],
      target: { key: P, fx: 0.78, fy: 0.62 }, size: F9 ? 58 : 48 }));
    ctx.sfx("click", click, 0.6); ctx.hit(click, "click");
    for (let t = click + BEAT; t < ctx.L - 0.2; t += BEAT) ctx.hit(t, "pulse");
  }
  ctx.sfx("pop", btnAt, 0.5); ctx.hit(btnAt, "button");
  ctx.body.push(kicker(ctx, s.kicker));
};

BUILD.lockup = function (ctx) {
  const s = ctx.sc, th = ctx.th;
  const name = s.name || BRAND.name || "Brand", tag = s.tagline || "";
  const markScale = 0.42;
  const maxFs = F9 ? 150 : 210, avail = (F9 ? SAFE.fit : W - 360);
  let fs0 = maxFs;
  for (; fs0 > 60; fs0 -= 4) { const slotW = 2 * 190 * markScale + fs0 * 0.12; if (textW(name, fs0, "vf115") + slotW <= avail) break; }
  const url = (s.url || BRAND.url || "").toUpperCase();
  const logo = s.logo === false ? null : (s.logo || BRAND.logo || null);
  if (logo && !fs.existsSync(path.join(ROOT, logo))) warn(`scene ${s.i + 1}: logo ${logo} not found; the lockup keeps the starburst glyph`);
  const specks = MO.confetti ? [th.fg, th.fg, th.onacc === th.bg ? th.fg : th.acc, mix(th.bg, "#FFFFFF", 0.5)] : [];
  ctx.body.push(ctx.fx("starburst-lockup", ctx.P + "l", { name: nb(name), tag: nb(tag), meta: url ? [{ t: nb(url), a: 0.62, b: 0.62 + 0.012 * url.length }] : [], cta: s.button ? nb(s.button) : null,
    ctaAt: 1.1, fs: fs0, wdth: 115, markScale, bg: null, ink: th.fg, star: th.fg, specks, ctaBg: th.fg, ctaInk: th.bg, push: 0.02, metaSize: F9 ? 26 : 20,
    fitW: Math.round(SAFE.fit * (F9 ? 0.92 : 0.62)), maxW: Math.round(SAFE.fit * (F9 ? 1 : 0.7)), grow: F9 ? 1.5 : 1.25,
    logo: logo && fs.existsSync(path.join(ROOT, logo)) ? logo : null }, 0.05));
  ctx.sfx("sparkle", 0.02, 0.5); ctx.sfx("impact", 0.3, 0.35); ctx.sfx("whoosh", 0.48, 0.3);
  [0.02, 0.3, 0.5, 0.72, 1.1].forEach((t) => ctx.hit(t, "lockup"));
  for (let t = 1.1 + BEAT; t < ctx.L - 0.3; t += BEAT) ctx.hit(t, "hold");
};

// ============================================================================ build every scene
const SCENE_HTML = [];
let screenCount = 0;
const ROOT_BG = [];
for (let i = 0; i < SC.length; i++) {
  const s = SC[i];
  const P = "s" + String(i + 1).padStart(2, "0");
  const role = s.bg && LOOK.themes[s.bg] ? s.bg : null;
  const defRole = { headline: s.strike || s.tone === "problem" ? "problem" : i === 0 ? "hook" : (SC[i - 1] && SC[i - 1].strike ? "answer" : null), "whip-word": "word", "type-wall": "wall", title: "title",
    burst: "burst", race: "race", morph: "morph", screen: "screen", versus: "versus", stat: "stat", cta: "cta", lockup: "lockup" }[s.type];
  let thName = role || (defRole && LOOK.roles[defRole]) || LOOK.roles.cycle[i % LOOK.roles.cycle.length];
  if (Array.isArray(thName)) thName = thName[0];
  const th = TH(thName);
  const ctx = {
    i, sc: s, P, th, thName, T0: T0[i], L: LEN[i], A: A[i], B: B[i], inKind: IN[i], outKind: OUTK[i], body: [], cover: [], bg: th.bg, screenIndex: screenCount,
    enter: COVER.has(IN[i]) ? 0.16 : 0,
    slots: {},
    fx(name, pfx, params, lead = 0) {
      const sn = use(name);
      J.push(`${fnName(name)}(tl, ${r3(this.T0 - lead)}, ${r3(this.B - this.T0 + lead)}, U, "${pfx}", ${js(params)});`);
      return sn.html.replace(/__P__/g, pfx);
    },
    // a host that must only show inside [a, b) local seconds (a gate painter toggles it)
    gate(html, a, b) { const id = this.P + "g" + (this.gates = (this.gates || 0) + 1); J.push(`msGate(U, "${id}", ${r3(this.T0)}, ${r3(this.B - this.T0)}, ${r3(a)}, ${r3(b)});`); return `<div id="${id}" class="ms-gate">${html}</div>`; },
    slotFor(pfx, html) { this.slots[pfx] = html; },
    sfx(name, t, vol) { if (SFX_OK && s.sfx !== false) SFX.push([name, r3(this.T0 + t), vol * SFXVOL]); },
    hit(t, what) { HITS.push([r3(this.T0 + t), what]); },
  };
  if (s.type === "screen") screenCount++;
  // painters of this scene live in its clip window
  J.push(`U.win(${r3(A[i])}, ${r3(B[i])});`);
  const scnAt = J.length;
  BUILD[s.type](ctx);
  s._ctx = ctx;
  // the cover this scene arrives under (it owns the transition)
  const k = IN[i], prev = i ? SC[i - 1]._ctx : null;
  const tl0 = r3(T0[i] - A[i]);          // local time of the downbeat inside the cover painters' own frame
  let reveal = 0;
  if (k === "iris" || k === "pop-iris") {
    const col = COVER_COLOUR(ctx, prev);
    const fringe = MO.glow || MO.confetti ? mix(col, "#FFFFFF", 0.6) : null;
    const pop = k === "pop-iris";
    const lay = { at: 0, dur: pop ? 0.26 : 0.3, color: col, pop: 34, ease: pop ? "power2.in" : "power3.in", blur: 16, fringe, fringeW: 30 };
    if (pop) { lay.cx = W / 2; lay.cy = F9 ? SAFE.cy : H / 2; }
    else if (prev && prev.exitPoint) { lay.cx = prev.exitPoint[0]; lay.cy = prev.exitPoint[1]; }
    const iris = { layers: [lay], hole: { at: r3(tl0 + 0.05), dur: 0.28, cx: W / 2, cy: H / 2, ease: "power2.in", blur: 26 } };
    const html = coverFx(ctx, "iris", P + "i", iris, tl0 + 0.05 + 0.3);
    ctx.cover.push(html);
    reveal = tl0 + 0.02;
    ctx.sfx("whoosh", -0.38, 0.4); ctx.sfx("impact", 0, 0.45); ctx.hit(0, "iris");
  } else if (k === "truchet") {
    const col = COVER_COLOUR(ctx, prev), prevTh = prev ? prev.th : th;
    // arcs in the incoming colour, the wave flashes a colour that reads on the cells (never the cell colour itself)
    const arc = contrast(ctx.bg, col) >= 1.6 ? ctx.bg : ctx.th.fg;
    const wave = [ctx.th.acct, ctx.th.fg, "#FFFFFF", "#0A0A0A", prevTh.alarmt].find((c) => isHex(c) && contrast(c, col) >= 2.5 && distinct(c, arc)) || arc;
    const html = coverFx(ctx, "truchet", P + "t", { fill: hx(col), arc: hx(arc), arc2: hx(wave), ink: hx(ctx.bg), ts: F9 ? 120 : 128, lw: 18, grow: 0.36,
      waves: [{ at: 0.3, keep: true }], clear: [r3(tl0 + 0.1), r3(tl0 + 0.44)] }, tl0 + 0.5);
    ctx.cover.push(html);
    reveal = tl0;
    ctx.sfx("glitch", -0.42, 0.3); ctx.sfx("whoosh", 0.08, 0.3); ctx.hit(0, "truchet");
  } else if (k === "dive" || k === "morph") {
    const col = k === "dive" ? prev.diveColour : prev.fillColour;
    const html = coverFx(ctx, "iris", P + "d", { layers: [{ at: 0, dur: 0.01, color: col, r0: 2600, r1: 2600, blur: 0, blurBuild: false }],
      hole: { at: 0.04, dur: 0.3, cx: W / 2, cy: H / 2, ease: "power2.in", blur: 26 } }, 0.38);
    ctx.cover.push(html);
    reveal = tl0 + 0.01;
    ctx.hit(0.04, "reveal");
  } else if (k === "flash") { ctx.sfx("impact", 0, 0.55); ctx.hit(0, "flash"); }
  else if (k === "cut") { if (i) { ctx.sfx("impact", 0, 0.35); ctx.hit(0, "cut"); } }
  else if (k.startsWith("whip")) { ctx.sfx("whoosh", -0.26, 0.45); ctx.hit(0, "whip"); }
  else if (k === "push-up") { ctx.sfx("swell", -0.5, 0.4); ctx.hit(0, "push"); }
  // the scene camera: registered first so it paints before its content
  const cam = { t0: tl0, t1: i + 1 < SC.length ? r3(T0[i + 1] - A[i]) : null, inKind: COVER.has(k) ? "cover" : k, outKind: OUTK[i], reveal: r3(reveal), bg: ctx.bg,
    push: s.push || 1.025, shake: k === "flash" ? (MO.shake || 10) : 0, flash: "#FFFFFF" };
  use("scene");
  J.splice(scnAt, 0, `ms_scene(tl, ${r3(A[i])}, ${r3(B[i] - A[i])}, U, "${P}", ${js(cam)});`);
  J.push("U.win(null);");
  // narration clip for this scene
  let html = SNIP.scene.html.replace(/__P__/g, P).replace("<!--BODY-->", ctx.body.filter(Boolean).join("\n")).replace("<!--COVER-->", ctx.cover.join("\n"));
  for (const [pfx, sl] of Object.entries(ctx.slots)) {
    const tag = `<div id="${pfx}-slot" class="ms-scr-slot"></div>`;
    if (!html.includes(tag)) die(`internal: no slot for ${pfx}`);
    html = html.replace(tag, `<div id="${pfx}-slot" class="ms-scr-slot">${sl}</div>`);
  }
  SCENE_HTML.push(`<div id="${P}" class="clip sc" data-start="${A[i]}" data-duration="${r3(B[i] - A[i])}" data-track-index="${1 + (i % 2)}" style="z-index:${10 + i}">\n${html.replace(`id="${P}"`, `id="${P}-scn"`)}\n</div>`);
  ROOT_BG.push([A[i], ctx.bg]);
}
// the colour a cover floods with: the incoming scene's accent if it differs from what it covers, else its background
function COVER_COLOUR(ctx, prev) {
  const pbg = prev ? (prev.lastBg || prev.bg) : "#000000", nbg = ctx.bg;
  const cands = [ctx.th.acc, ctx.th.fg, ctx.th.alarm].filter(isHex);
  for (const c of cands) if (distinct(c, pbg) && distinct(c, nbg)) return c;
  for (const c of cands) if (distinct(c, pbg)) return c;
  return distinct(nbg, pbg) ? nbg : ctx.th.acc;
}
// a cover painter in the incoming scene's cover layer, registered at the clip start (its local 0 = A)
// once the cover has opened it is hidden (a finished canvas still counts as covering the text for the layout audit)
function coverFx(ctx, name, pfx, params, until) {
  const sn = use(name);
  J.push(`${fnName(name)}(tl, ${r3(ctx.A)}, ${r3(ctx.B - ctx.A)}, U, "${pfx}", ${js(params)});`);
  J.push(`msGate(U, "${pfx}-cg", ${r3(ctx.A)}, ${r3(ctx.B - ctx.A)}, 0, ${r3(until)});`);
  return `<div id="${pfx}-cg" class="ms-gate">${sn.html.replace(/__P__/g, pfx)}</div>`;
}

// ============================================================================ captions (narrated films only)
let CAP_HTML = "";
if (CAPS) {
  const caps = [];
  const MAXC = F9 ? 24 : 42;
  for (const s of SC) {
    const v = VO[s.i];
    if (!v || !v.words.length) continue;
    const t0 = T0[s.i] + VO_LEAD;
    // chunk: a block per sentence (or less), at most two lines of MAXC characters
    let block = [], line = [], len = 0;
    const flush = () => { if (line.length) { block.push(line); line = []; len = 0; } };
    const push = () => { flush(); if (block.length) { caps.push(block); block = []; } };
    v.words.forEach((w, j) => {
      const t = w.text.trim(); if (!t) return;
      if (len + t.length + (len ? 1 : 0) > MAXC) { flush(); if (block.length >= 2) push(); }
      line.push({ text: t, t: r3(t0 + w.start), e: r3(t0 + w.end) }); len += t.length + 1;
      if (/[.!?]$/.test(t) && j < v.words.length - 1) push();
    });
    push();
  }
  const blocks = caps.map((b, k) => { const ws = b.flat(); return { t0: r3(ws[0].t - 0.06), t1: r3(ws[ws.length - 1].e + 0.4), lines: b.map((l) => l.map((w) => ({ text: w.text, t: w.t }))) }; });
  blocks.forEach((b, k) => { if (k + 1 < blocks.length && b.t1 > blocks[k + 1].t0) b.t1 = blocks[k + 1].t0; });
  use("caption-band");
  const capTh = TH(LOOK.roles.hook);
  J.push(`ms_caption_band(tl, 0, ${END}, U, "caps", ${js({ caps: blocks, bottom: F9 ? 420 : 70, left: F9 ? 60 : 260, width: F9 ? 880 : 1400, size: F9 ? 46 : 42, font: "disp",
    bg: "rgba(10,10,10,0.86)", ink: "#FFFFFF", lit: readable(capTh.acc, "#0A0A0A", 4.5), radius: 18, waive: true })});`);
  CAP_HTML = `<div id="capclip" class="clip" data-start="0" data-duration="${END}" data-track-index="8" style="z-index:80">${SNIP["caption-band"].html.replace(/__P__/g, "caps")}</div>`;
}

// ============================================================================ optional HUD (showreel looks)
let HUD_HTML = "";
if (BRIEF.hud) {
  use("hud");
  const ch = SC.map((s, i) => ({ T: T0[i], chap: `${String(i + 1).padStart(2, "0")} · ${String(s.hudLabel || s.type).toUpperCase()}`, mode: lum(SC[i]._ctx.bg) > 0.4 ? "light" : "dark" }));
  J.push(`ms_hud(tl, 0, ${END}, U, "hud", ${js(Object.assign({ brand: (BRAND.name || "").toUpperCase(), title: (BRIEF.hud.title || "IN MOTION").toUpperCase(), end: END, fps: FPS, bpm: Math.round(BPM), beat0: BEAT0, chapters: ch },
    F9 ? { preset: "portrait" } : {}))});`);
  HUD_HTML = `<div id="hudclip" class="clip" data-start="0" data-duration="${END}" data-track-index="9" style="z-index:90">${SNIP.hud.html.replace(/__P__/g, "hud")}</div>`;
}

// ============================================================================ audio
const AUDIO = [];
if (MUSIC) {
  const vol = AUD.musicVolume === undefined ? (NARR ? 0.35 : 0.85) : +AUD.musicVolume;
  AUDIO.push(`<audio id="music" data-start="0" data-duration="${END}" data-track-index="20" src="${esc(MUSIC)}" data-media-start="${MUSIC_START}" data-volume="${vol}" data-fade-in="0.04" data-fade-out="${Math.min(1.6, END / 8).toFixed(2)}"></audio>`);
}
for (const [i, v] of Object.entries(VO)) {
  const t = r3(T0[+i] + VO_LEAD), d = r3(Math.min(v.dur, END - t - 0.02));
  if (d > 0.05) AUDIO.push(`<audio id="vo${v.id}" data-start="${t}" data-duration="${d}" data-track-index="21" src="${v.file}" data-volume="${NARR.volume === undefined ? 1 : NARR.volume}"></audio>`);
}
const SFX_DIR = path.join(ROOT, "assets", "sfx");
const DUR = {};
function sfxDur(name) {
  if (name in DUR) return DUR[name];
  const f = path.join(SFX_DIR, name + ".wav");
  if (!fs.existsSync(f)) return (DUR[name] = 0);
  // WAV: read the header instead of spawning ffprobe for every sound
  try {
    const b = fs.readFileSync(f);
    const rate = b.readUInt32LE(24), bytes = b.readUInt32LE(28);
    let off = 12, data = 0;
    while (off < b.length - 8) { const id = b.toString("ascii", off, off + 4), sz = b.readUInt32LE(off + 4); if (id === "data") { data = sz; break; } off += 8 + sz; }
    return (DUR[name] = rate && bytes ? data / bytes : 0);
  } catch (e) { return (DUR[name] = 0); }
}
if (SFX_OK) {
  const seen = new Set(), lanes = {}, missing = new Set();
  let n = 0;
  SFX.sort((a, b) => a[1] - b[1]);
  for (const [name, t0, vol] of SFX) {
    const t = Math.max(0, t0), key = name + "@" + t.toFixed(2);
    if (seen.has(key) || t >= END - 0.05) continue;
    seen.add(key);
    const d0 = sfxDur(name);
    if (!d0) { missing.add(name); continue; }
    const d = r3(Math.min(d0, END - t - 0.01));
    if (d <= 0.03) continue;
    let tr = 30;
    while ((lanes[tr] || -1) > t - 0.01) tr++;
    lanes[tr] = t + d;
    AUDIO.push(`<audio id="fx${n++}" data-start="${r3(t)}" data-duration="${d}" data-track-index="${tr}" src="assets/sfx/${name}.wav" data-volume="${Math.min(1, vol).toFixed(2)}"></audio>`);
  }
  if (missing.size) warn(`sound effects missing from assets/sfx (skipped): ${[...missing].sort().join(", ")}. Run  node tools/make-sfx.mjs`);
}

// ============================================================================ the page
const baseCss = snip("base").css;
const brandFontCss = (() => {
  const f = TY.brandFont;
  if (!f) return "";
  const css = path.join(ROOT, "fonts", "brand-fonts.css");
  if (!fs.existsSync(css)) { warn(`brand font ${f}: run  node tools/fetch-font.mjs "${f}"  (open-licensed fonts only), using the look's type for now`); TY.brandFont = null; return ""; }
  return fs.readFileSync(css, "utf8");
})();
const headFamily = TY.brandFont ? `"${TY.brandFont}", "Archivo VF", sans-serif` : null;
const rootBgJs = `(function () { const root = document.getElementById("root"), K = ${js(ROOT_BG.map((k) => [r3(k[0]), k[1]]))};
        U.paint(0, END, function (t) { let c = K[0][1]; for (const k of K) if (t >= k[0]) c = k[1]; root.style.background = c; }); })();`;
const gateJs = `function msGate(U, id, T, D, a, b) { const el = document.getElementById(id); U.paint(T, D, function (lt) { el.style.visibility = lt >= a && lt < b ? "" : "hidden"; }); }`;
const css = USED.map((n) => SNIP[n].css).filter(Boolean).join("\n");
const firstBg = ROOT_BG[0][1];
const page = `<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=${W}, height=${H}" />
    <!-- ${esc(BRAND.name || "Motion explainer")}: ${FORMAT}, look ${esc(LOOK.name)}. Generated by build.mjs from scenes.json; edit those, never this file. -->
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
${baseCss}
${brandFontCss}
      html, body { width: ${W}px; height: ${H}px; overflow: hidden; background: ${firstBg}; }
      #root { background: ${firstBg}; }
      .sc { position: absolute; left: 0; top: 0; width: 100%; height: 100%; }
      .ms-gate { position: absolute; left: 0; top: 0; width: 100%; height: 100%; }
${headFamily ? `      .ms-hl2-ln.vf, .ms-sb-name.vf { font-family: ${headFamily}; }\n      .ms-sb-tag.serif { font-family: "Inter", sans-serif; font-style: normal; font-weight: 600; letter-spacing: -0.02em; }` : ""}
${css}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="${END}" data-width="${W}" data-height="${H}" data-fps="${FPS}">
${SCENE_HTML.join("\n")}
${CAP_HTML}
${HUD_HTML}
${AUDIO.join("\n")}
    </div>
    <script>
${snip("painter").js}
${snip("mblur").js}
${USED.map((n) => SNIP[n].js).filter(Boolean).join("\n")}
${gateJs}
      const U = msPainter(${W}, ${H});
      const END = ${END};
      const tl = msTimeline(U, END);
      ${rootBgJs}
${J.map((l) => "      " + l).join("\n")}
      msBoot(tl, U, "main");
    </script>
  </body>
</html>
`;

// ============================================================================ the report
const table = SC.map((s, i) => `${String(i + 1).padStart(2)}  ${T0[i].toFixed(2).padStart(6)}s  ${String(s.beats).padStart(2)} beats  ${s.type.padEnd(10)} in ${IN[i].padEnd(10)} ${s._ctx ? s._ctx.thName : ""}${s.stretched ? "  (stretched to its narration)" : ""}`);
if (has("--list")) { console.log(table.join("\n")); console.log(`END ${END}s  ${BPM.toFixed(2)} bpm  beat0 ${BEAT0.toFixed(3)}`); process.exit(0); }
if (page.includes(String.fromCharCode(0x2014))) die("an em dash made it into the page: fix the copy in scenes.json");
fs.writeFileSync(OUT_HTML, page);
fs.writeFileSync(path.join(ROOT, "clock.json"), JSON.stringify({ format: FORMAT, look: LOOK_KEY, bpm: +BPM.toFixed(3), beat: +BEAT.toFixed(4), beat0: +BEAT0.toFixed(3), grid: GRID_FROM, END,
  scenes: SC.map((s, i) => ({ n: i + 1, type: s.type, start: T0[i], length: LEN[i], clip: [A[i], B[i]], in: IN[i] })) }, null, 1));
console.log(`${path.basename(OUT_HTML)}  ${FORMAT} ${W}x${H}  look ${LOOK.name}  END ${END}s  ${BPM.toFixed(1)} bpm (${GRID_FROM})  ${SC.length} scenes`);
console.log(table.join("\n"));
const hs = [...new Set(HITS.map((h) => h[0]).filter((t) => t >= 0 && t <= END - 0.35))].sort((a, b) => a - b);
const gaps = [];
for (let i = 0, prev = 0; i <= hs.length; i++) { const t = i < hs.length ? hs[i] : END - 0.35; if (t - prev > 1.2) gaps.push([prev, t]); prev = t; }
console.log("tempo: " + (gaps.length ? "GAPS over 1.2s without a hit: " + gaps.map((g) => `${g[0].toFixed(2)}-${g[1].toFixed(2)}`).join(", ") : "every gap between hits is under 1.2s"));
const low = [];
const usedThemes = new Set(SC.map((s) => s._ctx.thName));
for (const [k, t] of Object.entries(LOOK.themes)) {
  if (!usedThemes.has(k) && !LOOK.cuts.some((c) => c[0] === k)) continue;
  for (const [fg, bg, lim] of [["fg", "bg", 4.5], ["fg2", "bg", 4.5], ["acct", "bg", 3], ["onacc", "acc", 4.5]]) if (contrast(t[fg], t[bg]) < lim) low.push(`${k}.${fg} on ${bg} ${contrast(t[fg], t[bg]).toFixed(2)}:1`);
}
console.log("contrast: " + (low.length ? "LOW " + low.join(", ") : "every text colour passes on its background"));
console.log(`sound: ${AUDIO.filter((a) => a.includes('id="fx')).length} effects${MUSIC ? ", music " + MUSIC : ", no music"}${Object.keys(VO).length ? ", narration " + Object.keys(VO).length + " lines" : ""}`);
for (const m of SIGNOFF) console.log("SIGN-OFF: " + m);
