// A 12-second demo film: three hard-cut shots across two code-built sets, two characters, captions.
// Render it:  npx remotion render src/index.ts Demo out/demo.mp4
// One still per shot (fast check):  npx remotion still src/index.ts Demo out/s1.png --frame=60
import { makeFilm } from "../engine/film";
import { buildPlan, act, blinkAt, P, Shot } from "../engine/shots";
import { LK, SetDef } from "../engine/types";
import { OFFICE } from "./office";
import { STREET } from "./street";
import { BOSS, INVENTOR } from "./cast";

const SETS: Record<string, SetDef> = {
  office: { set: OFFICE, bg: "#2a1a14", light: -0.6, look: LK("#fff2e0", "#8a7aa0", "#ffd9a0", 0.82, 0.18, "#1a1024", 0.55) },
  street: { set: STREET, bg: "#f6b46a", light: -0.4, look: LK("#fff4e4", "#9a7aa0", "#fff0c8", 0.78, 0.22, "#3a1a2a", 0.4) },
};
const SHOTS: Shot[] = [
  { set: "street", a: 0, from: P(960, 520, 1.0), to: P(1200, 470, 1.12), ctx: { sign: "LONG BEACH", sub: "NOVEMBER 1947", at: 12 },
    cast: (f, s) => [act("walk", INVENTOR, 700 + f * 1.6, 960, 560, s, { mode: "stroll", phase: f * 0.18, expr: "smug", blink: blinkAt(f, 1), look: 0.4 })] },
  { set: "office", a: 120, from: P(960, 520, 1.02), to: P(960, 470, 1.22),
    cast: (f, s) => [act("behind", BOSS, 960, 900, 640, s, { mode: "sit", expr: f < 50 ? "stern" : "shock", blink: blinkAt(f, 2) })] },
  { set: "office", a: 240, from: P(760, 520, 1.3), to: P(860, 500, 1.4),
    cast: (f, s) => [act("behind", BOSS, 960, 900, 640, s, { mode: "sit", expr: "angry", talk: 0.5 + 0.5 * Math.sin(f * 0.9), blink: blinkAt(f, 2) }),
      act("front", INVENTOR, 520, 1060, 760, s, { expr: "grin", blink: blinkAt(f, 1), look: 0.6 })] },
];
const SUBS = [
  { at: 6, end: 116, text: "Long Beach, 1947. One man, one very wooden idea." },
  { at: 124, end: 236, text: "The Army wanted a plane made of metal." },
  { at: 244, end: 356, text: "...Out of WHAT?" },
];
export const DEMO_TOTAL = 360;
export const Demo = makeFilm(buildPlan(SETS, SHOTS, DEMO_TOTAL, [], SUBS));
