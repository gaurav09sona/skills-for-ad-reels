import { gsap } from "gsap";

export interface RevealTimelineOptions {
  title: gsap.DOMTarget;
  copy?: gsap.DOMTarget;
  actions?: gsap.DOMTarget;
  visual?: gsap.DOMTarget;
  delay?: number;
}

export function createRevealTimeline({
  title,
  copy,
  actions,
  visual,
  delay = 0,
}: RevealTimelineOptions): gsap.core.Timeline {
  const timeline = gsap.timeline({
    delay,
    defaults: {
      ease: "power3.out",
    },
  });

  timeline.from(title, {
    yPercent: 110,
    opacity: 0,
    duration: 0.9,
  });

  if (copy) {
    timeline.from(
      copy,
      {
        y: 24,
        opacity: 0,
        duration: 0.6,
      },
      "-=0.5"
    );
  }

  if (actions) {
    timeline.from(
      actions,
      {
        y: 16,
        opacity: 0,
        duration: 0.5,
      },
      "-=0.35"
    );
  }

  if (visual) {
    timeline.from(
      visual,
      {
        scale: 1.04,
        opacity: 0,
        duration: 1,
      },
      0.1
    );
  }

  return timeline;
}
