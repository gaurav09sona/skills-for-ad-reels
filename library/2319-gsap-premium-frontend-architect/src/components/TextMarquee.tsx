import { useRef } from "react";
import { gsap, useGSAP } from "../lib/gsap";
import { prefersReducedMotion } from "../lib/motion";

const words = ["Financeiro", "Vendas", "Estoque", "Clientes", "Relatórios", "Metas"];

/* Banda tipográfica gigante — alterna texto cheio e vazado, anda com o scroll */
export function TextMarquee() {
  const rootRef = useRef<HTMLDivElement>(null);

  useGSAP(
    () => {
      if (prefersReducedMotion()) return;

      const track = rootRef.current?.querySelector("[data-track]");
      if (!track) return;

      gsap.to(track, {
        xPercent: -50,
        duration: 34,
        ease: "none",
        repeat: -1,
      });

      // Leve deslocamento extra com o scroll — profundidade
      gsap.to(track, {
        x: -160,
        ease: "none",
        scrollTrigger: {
          trigger: rootRef.current,
          start: "top bottom",
          end: "bottom top",
          scrub: 1,
        },
      });
    },
    { scope: rootRef }
  );

  return (
    <div
      ref={rootRef}
      aria-hidden="true"
      className="overflow-hidden border-y border-line py-6 select-none"
    >
      <div data-track className="flex w-max items-center gap-10 pr-10">
        {[...words, ...words].map((word, i) => (
          <span key={`${word}-${i}`} className="flex items-center gap-10">
            <span
              className={`font-display text-[clamp(3rem,7vw,6rem)] leading-none font-bold whitespace-nowrap ${
                i % 2 === 0 ? "text-ink/90" : "text-outline"
              }`}
            >
              {word}
            </span>
            <span className="h-2.5 w-2.5 shrink-0 rounded-full bg-accent" />
          </span>
        ))}
      </div>
    </div>
  );
}
