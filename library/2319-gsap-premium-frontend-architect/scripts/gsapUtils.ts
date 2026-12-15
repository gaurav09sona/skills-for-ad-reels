import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

export const MOTION_QUERY = "(prefers-reduced-motion: reduce)";

export function prefersReducedMotion(): boolean {
  return typeof window !== "undefined" && window.matchMedia(MOTION_QUERY).matches;
}

export function registerGsapPlugins(): void {
  if (typeof window !== "undefined") {
    gsap.registerPlugin(ScrollTrigger);
  }
}

export function refreshAfterFonts(): void {
  if (typeof document === "undefined") return;

  void document.fonts.ready.then(() => {
    ScrollTrigger.refresh();
  });
}

export function createMagneticEffect(
  element: HTMLElement,
  strength = 0.2
): () => void {
  if (prefersReducedMotion() || window.matchMedia("(pointer: coarse)").matches) {
    return () => undefined;
  }

  const xTo = gsap.quickTo(element, "x", {
    duration: 0.35,
    ease: "power3.out",
  });

  const yTo = gsap.quickTo(element, "y", {
    duration: 0.35,
    ease: "power3.out",
  });

  const onPointerMove = (event: PointerEvent): void => {
    const rect = element.getBoundingClientRect();
    const x = event.clientX - (rect.left + rect.width / 2);
    const y = event.clientY - (rect.top + rect.height / 2);

    xTo(x * strength);
    yTo(y * strength);
  };

  const onPointerLeave = (): void => {
    xTo(0);
    yTo(0);
  };

  element.addEventListener("pointermove", onPointerMove);
  element.addEventListener("pointerleave", onPointerLeave);

  return () => {
    element.removeEventListener("pointermove", onPointerMove);
    element.removeEventListener("pointerleave", onPointerLeave);
    gsap.set(element, { clearProps: "x,y" });
  };
}
