import { loadFont as loadSans } from "@remotion/google-fonts/Archivo";
import { loadFont as loadMono } from "@remotion/google-fonts/JetBrainsMono";
import { type EasingFunction, interpolate } from "remotion";
import { brand } from "../brand";
import { ease } from "../motion";

export const c = brand.colors;
export const sans = loadSans("normal", { weights: ["400", "700"], subsets: ["latin"] }).fontFamily;
export const mono = loadMono("normal", { weights: ["400"], subsets: ["latin"] }).fontFamily;
export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

export type Point = { x: number; y: number };

export const strictly = (at: number[]) => {
  const out: number[] = [];
  for (const a of at) out.push(out.length && a <= out[out.length - 1] ? out[out.length - 1] + 0.001 : a);
  return out;
};

export const keyed = <K extends { at: number }>(frame: number, keys: K[], value: (k: K) => number, easing: EasingFunction = ease.move) => {
  if (keys.length === 0) return 0;
  if (keys.length === 1) return value(keys[0]);
  return interpolate(frame, strictly(keys.map((k) => k.at)), keys.map(value), { ...clamp, easing });
};

export const between = (frame: number, a: number, b: number, easing: EasingFunction = ease.enter) =>
  interpolate(frame, strictly([a, b]), [0, 1], { ...clamp, easing });
