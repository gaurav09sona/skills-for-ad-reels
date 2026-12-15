import { useRef } from "react";
import { gsap, useGSAP } from "../lib/gsap";
import { prefersReducedMotion } from "../lib/motion";

const partners = [
  "Mercado Livre",
  "Nubank",
  "Totvs",
  "Shopify",
  "Stone",
  "iFood",
  "Conta Azul",
  "Bling",
];

/* Marquee infinito de integrações — pausa em hover, estático em reduced motion */
export function LogoStrip() {
  const rootRef = useRef<HTMLDivElement>(null);

  useGSAP(
    () => {
      if (prefersReducedMotion()) return;

      const track = rootRef.current?.querySelector("[data-track]");
      if (!track) return;

      const tween = gsap.to(track, {
        xPercent: -50,
        duration: 28,
        ease: "none",
        repeat: -1,
      });

      const pause = () => tween.pause();
      const play = () => tween.play();
      rootRef.current?.addEventListener("pointerenter", pause);
      rootRef.current?.addEventListener("pointerleave", play);

      return () => {
        rootRef.current?.removeEventListener("pointerenter", pause);
        rootRef.current?.removeEventListener("pointerleave", play);
      };
    },
    { scope: rootRef }
  );

  return (
    <div ref={rootRef} aria-label="Integrações disponíveis" className="border-y border-line py-8">
      <p className="mb-6 text-center text-xs font-medium tracking-[0.25em] text-muted/70 uppercase">
        Integra com as ferramentas que você já usa
      </p>
      <div
        className="relative overflow-hidden"
        style={{
          maskImage:
            "linear-gradient(to right, transparent, black 12%, black 88%, transparent)",
        }}
      >
      <p className="sr-only">
        Integra com {partners.join(", ")} e dezenas de outras ferramentas.
      </p>
      <div
        data-track
        aria-hidden="true"
        className="flex w-max items-center gap-16 pr-16"
      >
        {[...partners, ...partners].map((name, i) => (
          <span
            key={`${name}-${i}`}
            className="font-display text-lg font-medium whitespace-nowrap text-muted/60"
          >
            {name}
          </span>
        ))}
        </div>
      </div>
    </div>
  );
}
