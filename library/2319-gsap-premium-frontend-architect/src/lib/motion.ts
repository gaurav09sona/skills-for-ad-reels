export const MOTION_QUERY = "(prefers-reduced-motion: reduce)";
export const COARSE_POINTER_QUERY = "(pointer: coarse)";
export const DESKTOP_QUERY = "(min-width: 64rem)";

export function prefersReducedMotion(): boolean {
  return (
    typeof window !== "undefined" && window.matchMedia(MOTION_QUERY).matches
  );
}

export const motion = {
  duration: {
    micro: 0.16,
    fast: 0.24,
    normal: 0.45,
    slow: 0.72,
    scene: 1.1,
  },
  ease: {
    enter: "power3.out",
    exit: "power2.in",
    move: "power2.inOut",
    ambient: "sine.inOut",
  },
} as const;
