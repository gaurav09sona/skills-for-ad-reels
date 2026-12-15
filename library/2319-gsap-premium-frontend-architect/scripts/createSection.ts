import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

export interface SectionRevealOptions {
  section: Element;
  items: gsap.DOMTarget;
  start?: string;
  stagger?: number;
  once?: boolean;
}

export function createSectionReveal({
  section,
  items,
  start = "top 78%",
  stagger = 0.08,
  once = true,
}: SectionRevealOptions): gsap.core.Tween {
  return gsap.from(items, {
    y: 36,
    opacity: 0,
    duration: 0.75,
    stagger,
    ease: "power3.out",
    scrollTrigger: {
      trigger: section,
      start,
      once,
    },
  });
}

export function createSectionParallax(
  section: Element,
  media: gsap.DOMTarget,
  distance = -10
): gsap.core.Tween {
  return gsap.to(media, {
    yPercent: distance,
    ease: "none",
    scrollTrigger: {
      trigger: section,
      start: "top bottom",
      end: "bottom top",
      scrub: 0.8,
    },
  });
}
