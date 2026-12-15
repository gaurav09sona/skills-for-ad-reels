import { useRef, useState } from "react";
import { gsap, useGSAP } from "../lib/gsap";
import { prefersReducedMotion } from "../lib/motion";

interface PreloaderProps {
  onComplete: () => void;
}

export function Preloader({ onComplete }: PreloaderProps) {
  const rootRef = useRef<HTMLDivElement>(null);
  const [done, setDone] = useState(false);

  useGSAP(
    () => {
      if (prefersReducedMotion()) {
        setDone(true);
        onComplete();
        return;
      }

      const counter = { value: 0 };
      const tl = gsap.timeline({
        onComplete: () => {
          setDone(true);
          onComplete();
        },
      });

      tl.to(counter, {
        value: 100,
        duration: 1.1,
        ease: "power2.inOut",
        onUpdate: () => {
          const el = rootRef.current?.querySelector("[data-counter]");
          if (el) el.textContent = String(Math.round(counter.value));
        },
      })
        .to("[data-brand]", { y: -12, opacity: 0, duration: 0.4, ease: "power2.in" })
        .to(rootRef.current, {
          yPercent: -100,
          duration: 0.7,
          ease: "expo.inOut",
        });
    },
    { scope: rootRef }
  );

  if (done) return null;

  return (
    <div
      ref={rootRef}
      aria-hidden="true"
      className="fixed inset-0 z-[90] flex items-end justify-between bg-bg px-[var(--gutter)] pb-10"
    >
      <div data-brand className="font-display text-lg font-600 tracking-tight">
        Nexus<span className="text-accent">.</span>
      </div>
      <div data-brand className="font-display tabular text-[clamp(3rem,8vw,6rem)] leading-none text-muted">
        <span data-counter>0</span>%
      </div>
    </div>
  );
}
