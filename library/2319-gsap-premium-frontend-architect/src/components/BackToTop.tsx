import { useEffect, useRef, useState } from "react";
import { gsap, useGSAP } from "../lib/gsap";
import { prefersReducedMotion } from "../lib/motion";
import { createMagneticEffect } from "../lib/magnetic";

/* Botão voltar ao topo — aparece após rolar, magnético no desktop */
export function BackToTop() {
  const buttonRef = useRef<HTMLButtonElement>(null);
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    const onScroll = () => setVisible(window.scrollY > 700);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  useGSAP(
    () => {
      if (!buttonRef.current) return;
      if (prefersReducedMotion()) return;
      if (visible) {
        gsap.fromTo(
          buttonRef.current,
          { y: 16, opacity: 0, scale: 0.9 },
          { y: 0, opacity: 1, scale: 1, duration: 0.35, ease: "power3.out" }
        );
        return createMagneticEffect(buttonRef.current, 0.25);
      }
    },
    { dependencies: [visible] }
  );

  const scrollTop = () => {
    window.scrollTo({
      top: 0,
      behavior: prefersReducedMotion() ? "auto" : "smooth",
    });
  };

  if (!visible) return null;

  return (
    <button
      ref={buttonRef}
      type="button"
      onClick={scrollTop}
      aria-label="Voltar ao topo"
      className="fixed right-6 bottom-6 z-40 flex h-12 w-12 items-center justify-center rounded-full border border-line bg-surface-2/90 text-lg backdrop-blur-md transition-colors duration-200 hover:border-accent/50 hover:text-accent"
    >
      ↑
    </button>
  );
}
