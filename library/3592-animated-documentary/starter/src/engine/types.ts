// Shared types. A SET is a list of layers drawn back -> front; each layer has a parallax depth (par: <1 far, 1 = the
// character plane, >1 foreground) and either draws scenery or hosts characters (cast slot). A SHOT (Seg) is one set
// filmed for a span of frames with one slow camera move. A PLAN is the whole film.
import type { Pen } from "./pen";
import type { HOutfit, HOpts } from "./rig";

export type Layer = { par: number; draw?: (p: Pen, f: number) => void; cast?: string };
/** scene light: amb/shade tint characters (lit side / far side), key = light colour coming from screen point (kx, ky)
 *  in 0..1 units, pool = the shadow colour gathering away from it, vig = vignette strength */
export type Look = { amb: string; shade: string; key: string; kx: number; ky: number; pool: string; vig: number };
export const LK = (amb: string, shade: string, key: string, kx: number, ky: number, pool: string, vig: number): Look => ({ amb, shade, key, kx, ky, pool, vig });
/** camera key: [shot-local frame, x, y, zoom, roll degrees] in world units (1920 x 1080 frame at zoom 1) */
export type K5 = [number, number, number, number, number];
export type CamK = { x: number; y: number; z: number; r: number };
/** a character placed in a set: slot = which cast layer, x/y = feet position in world units, h = height in px */
export type CActor = { slot: string; o: HOutfit; op: HOpts; x: number; y: number; h: number; noShadow?: boolean };
export type Seg = {
  id: string; a: number; b: number; set: Layer[]; bg: string; light: number; look: Look; keys: K5[];
  /** per-shot switches the set's draw code reads from CTX (event frames are shot-local) */
  ctx?: Record<string, unknown>;
  /** optional CSS filter grade for this shot */
  grade?: string;
};
export type SetDef = { set: Layer[]; bg: string; light: number; look: Look };
export type Sub = { at: number; end: number; text: string };
export type Plan = {
  SEGS: Seg[]; TOTAL: number;
  /** narration clips: [file in public/, start frame] */
  AUDIO: [string, number][];
  SUBS: Sub[];
  cast: (s: Seg, f: number, frame: number) => CActor[];
};
