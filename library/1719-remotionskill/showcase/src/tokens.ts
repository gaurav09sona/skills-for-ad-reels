import {Easing} from "remotion";

export const COLORS = {
  bg: "#000000",
  surface: "#0A0A0A",
  elevated: "#111111",
  text: "#FAFAFA",
  secondary: "#A1A1AA",
  muted: "#71717A",
  border: "rgba(255,255,255,0.08)",
  flash: "#FFFFFF",
  accent: "#FAFAFA",
} as const;

export const FONTS = {
  sans: 'Inter, system-ui, -apple-system, sans-serif',
  mono: '"JetBrains Mono", ui-monospace, monospace',
} as const;

export const FPS = 30;
export const SIZE = {width: 1920, height: 1080} as const;

export const ease = {
  out: Easing.bezier(0.16, 1, 0.3, 1),
  snap: Easing.bezier(0.22, 1, 0.36, 1),
  punch: Easing.bezier(0.34, 1.2, 0.64, 1),
  in: Easing.bezier(0.7, 0, 0.84, 0),
};

export const T = 8; // transition frames
