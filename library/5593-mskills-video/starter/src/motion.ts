import { Easing, spring } from "remotion";

export const ease = {
  enter: Easing.bezier(0.05, 0.7, 0.1, 1),
  exit: Easing.bezier(0.3, 0, 0.8, 0.15),
  move: Easing.bezier(0.2, 0, 0, 1),
};

export const dur = { short: 9, medium: 15, long: 24 };

export const stagger = { word: 3, item: 6 };

export const track = (frame: number, fps: number, start: number, keys: [number, number][]) => {
  let value = start;
  let previous = start;
  for (const [at, target] of keys) {
    value += (target - previous) * spring({ frame: frame - at, fps, config: { damping: 200 } });
    previous = target;
  }
  return value;
};
