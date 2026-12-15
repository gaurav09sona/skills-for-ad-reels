import {Easing} from "remotion";

export const COLORS = {
  background: "#fafafa",
  foreground: "#09090b",
  card: "#ffffff",
  muted: "#f4f4f5",
  mutedForeground: "#71717a",
  border: "#e4e4e7",
  primary: "#18181b",
  primaryForeground: "#fafafa",
  accent: "#2563eb",
  success: "#16a34a",
  warning: "#f59e0b",
  violet: "#7c3aed",
  grid: "rgba(24, 24, 27, 0.055)",
  black: "#fafafa",
  charcoal: "#ffffff",
  ivory: "#09090b",
  gold: "#2563eb",
  stone: "#71717a",
  flash: "#ffffff",
} as const;

export const VIDEO = {
  fps: 30,
  width: 1920,
  height: 1080,
  durationInFrames: 720,
} as const;

export const ease = {
  out: Easing.bezier(0.16, 1, 0.3, 1),
  in: Easing.bezier(0.7, 0, 0.84, 0),
  snap: Easing.bezier(0.22, 1, 0.36, 1),
  punch: Easing.bezier(0.34, 1.56, 0.64, 1),
};

export const SCENES = {
  hook: {from: 0, duration: 120},
  command: {from: 120, duration: 150},
  assemble: {from: 270, duration: 150},
  proof: {from: 420, duration: 150},
  cta: {from: 570, duration: 150},
} as const;

export const BEATS = {
  flash: 50,
  slop: 55,
  logo: 60,
  title: 65,
  read: 55,
  dials: 55,
  brand: 55,
  preflight: 55,
  craft: 55,
  cta: 100,
  hold: 30,
} as const;

export const TRANSITION = 10;
