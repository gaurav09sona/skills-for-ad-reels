import { gsap } from "./gsap";
import { COARSE_POINTER_QUERY, prefersReducedMotion } from "./motion";

export function createMagneticEffect(
  element: HTMLElement,
  strength = 0.2
): () => void {
  if (
    prefersReducedMotion() ||
    window.matchMedia(COARSE_POINTER_QUERY).matches
  ) {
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
