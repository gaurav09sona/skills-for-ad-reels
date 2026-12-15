// YOUR EPISODE. Claude writes this file. Shots are hard cuts timed to the narration:
//   C("l03")          = cut just before line l03 starts
//   W("l03", "wood")  = the frame the word "wood" is spoken in line l03 (cut or trigger something exactly on it)
// timing.json is written by scripts/voice.py. The copy shipped here is an EXAMPLE (no audio yet).
import T from "./timing.json";
import { makeFilm } from "../engine/film";
import { buildPlan, timingHelpers, act, blinkAt, P, Shot, Timing } from "../engine/shots";
import { LK, SetDef } from "../engine/types";
import { OFFICE } from "../demo/office";
import { STREET } from "../demo/street";
import { BOSS, INVENTOR } from "../demo/cast";

const TM = T as Timing & { example?: boolean };
const { C, W, audio } = timingHelpers(TM);

// every set you build gets registered here with its light ("look")
const SETS: Record<string, SetDef> = {
  office: { set: OFFICE, bg: "#2a1a14", light: -0.6, look: LK("#fff2e0", "#8a7aa0", "#ffd9a0", 0.82, 0.18, "#1a1024", 0.55) },
  street: { set: STREET, bg: "#f6b46a", light: -0.4, look: LK("#fff4e4", "#9a7aa0", "#fff0c8", 0.78, 0.22, "#3a1a2a", 0.4) },
};

const SHOTS: Shot[] = [
  { set: "street", a: 0, from: P(960, 520, 1.0), to: P(1200, 470, 1.12), ctx: { sign: "LONG BEACH", sub: "NOVEMBER 1947", at: 10 },
    cast: (f, s) => [act("walk", INVENTOR, 700 + f * 1.6, 960, 560, s, { mode: "stroll", phase: f * 0.18, expr: "smug", blink: blinkAt(f, 1) })] },
  { set: "office", a: C("l01"), from: P(960, 520, 1.02), to: P(960, 470, 1.2),
    cast: (f, s) => [act("behind", BOSS, 960, 900, 640, s, { mode: "sit", expr: "stern", blink: blinkAt(f, 2) })] },
  // a cut ON a word: the reaction lands exactly when "wood" is said
  { set: "office", a: W("l01", "wood"), from: P(860, 500, 1.35), to: P(900, 490, 1.45),
    cast: (f, s) => [act("behind", BOSS, 960, 900, 640, s, { mode: "sit", expr: "shock", blink: blinkAt(f, 2) })] },
  { set: "office", a: C("l02"), from: P(760, 520, 1.3), to: P(860, 500, 1.4),
    cast: (f, s) => [act("behind", BOSS, 960, 900, 640, s, { mode: "sit", expr: "angry", talk: 0.6, blink: blinkAt(f, 2) }),
      act("front", INVENTOR, 520, 1060, 760, s, { expr: "grin", blink: blinkAt(f, 1), look: 0.6 })] },
];

export const EPISODE_TOTAL = TM.total;
export const Episode = makeFilm(buildPlan(SETS, SHOTS, TM.total, TM.example ? [] : audio, TM.subs));
