import { useEffect, useRef, useState } from "react";
import { gsap, useGSAP } from "../lib/gsap";
import { prefersReducedMotion } from "../lib/motion";
import { createSectionReveal } from "../lib/reveal";
import { MagneticButton } from "./MagneticButton";

const HOURLY_COST = 42; // custo médio hora/pessoa em operação administrativa
const EFFICIENCY = 0.65; // fração do tempo em planilhas que o Nexus elimina

export function EconomyCalculator() {
  const sectionRef = useRef<HTMLElement>(null);
  const valueRef = useRef<HTMLSpanElement>(null);
  const [hours, setHours] = useState(10);
  const [people, setPeople] = useState(5);

  const monthly = Math.round(hours * people * 4.33 * HOURLY_COST * EFFICIENCY);

  useGSAP(
    () => {
      const section = sectionRef.current;
      if (!section) return;
      const mm = gsap.matchMedia();
      mm.add("(prefers-reduced-motion: no-preference)", () => {
        createSectionReveal({
          section,
          items: section.querySelectorAll("[data-reveal]"),
          stagger: 0.1,
        });
      });
    },
    { scope: sectionRef }
  );

  // Número anima até o novo valor a cada mudança nos sliders
  useEffect(() => {
    const el = valueRef.current;
    if (!el) return;
    if (prefersReducedMotion()) {
      el.textContent = monthly.toLocaleString("pt-BR");
      return;
    }
    const from = Number(el.dataset.current ?? 0);
    const counter = { value: from };
    const tween = gsap.to(counter, {
      value: monthly,
      duration: 0.6,
      ease: "power2.out",
      onUpdate: () => {
        el.textContent = Math.round(counter.value).toLocaleString("pt-BR");
      },
    });
    el.dataset.current = String(monthly);
    return () => {
      tween.kill();
    };
  }, [monthly]);

  const sliderClass =
    "h-1.5 w-full cursor-pointer appearance-none rounded-full bg-white/10 accent-[#d9ff57]";

  return (
    <section
      ref={sectionRef}
      aria-labelledby="calculadora-titulo"
      className="border-b border-line bg-surface/40"
    >
      <div className="mx-auto grid max-w-[90rem] gap-14 px-[var(--gutter)] py-[var(--section-space)] lg:grid-cols-2 lg:items-center">
        <div>
          <p data-reveal className="mb-4 text-sm font-medium tracking-widest text-accent uppercase">
            Simule sua economia
          </p>
          <h2
            id="calculadora-titulo"
            data-reveal
            className="font-display text-balance text-[length:var(--text-xl)] leading-[1.05] font-semibold tracking-[-0.02em]"
          >
            Quanto as planilhas custam para a sua empresa?
          </h2>
          <p data-reveal className="mt-5 max-w-[30rem] leading-relaxed text-muted">
            Arraste os controles e veja quanto sua equipe economizaria por mês
            automatizando o trabalho manual com o Nexus.
          </p>

          <div data-reveal className="mt-10 space-y-8">
            <div>
              <div className="mb-3 flex items-baseline justify-between">
                <label htmlFor="calc-horas" className="text-sm font-medium">
                  Horas por semana em planilhas (por pessoa)
                </label>
                <span className="tabular font-display text-xl font-bold text-accent">
                  {hours}h
                </span>
              </div>
              <input
                id="calc-horas"
                type="range"
                min={1}
                max={30}
                value={hours}
                onChange={(e) => setHours(Number(e.target.value))}
                className={sliderClass}
              />
            </div>

            <div>
              <div className="mb-3 flex items-baseline justify-between">
                <label htmlFor="calc-pessoas" className="text-sm font-medium">
                  Pessoas envolvidas na operação
                </label>
                <span className="tabular font-display text-xl font-bold text-accent">
                  {people}
                </span>
              </div>
              <input
                id="calc-pessoas"
                type="range"
                min={1}
                max={50}
                value={people}
                onChange={(e) => setPeople(Number(e.target.value))}
                className={sliderClass}
              />
            </div>
          </div>
        </div>

        <div
          data-reveal
          className="noise relative overflow-hidden rounded-[var(--radius-lg)] border border-accent/25 bg-surface p-10 text-center"
        >
          <div
            aria-hidden="true"
            className="pointer-events-none absolute -top-1/3 left-1/2 h-[26rem] w-[26rem] -translate-x-1/2 rounded-full opacity-25"
            style={{
              background:
                "radial-gradient(circle, rgba(217,255,87,0.4) 0%, transparent 65%)",
            }}
          />
          <p className="text-sm tracking-widest text-muted uppercase">
            Economia estimada
          </p>
          <p className="tabular relative mt-4 font-display text-[clamp(2.8rem,5vw,4.5rem)] leading-none font-bold tracking-tight">
            <span className="align-top text-[0.45em] text-muted">R$ </span>
            <span ref={valueRef} data-current="0">
              {monthly.toLocaleString("pt-BR")}
            </span>
          </p>
          <p className="mt-2 text-sm text-muted">por mês</p>
          <p className="tabular mt-1 text-xs text-muted/70">
            ≈ {Math.round(hours * people * 4.33 * EFFICIENCY).toLocaleString("pt-BR")}{" "}
            horas de trabalho recuperadas
          </p>

          <div className="relative mt-8">
            <MagneticButton to="/cadastro" withArrow>
              Começar a economizar
            </MagneticButton>
          </div>
          <p className="mt-4 text-[11px] text-muted/60">
            Estimativa com custo médio de R$ {HOURLY_COST}/hora e {EFFICIENCY * 100}% de
            automação do trabalho manual.
          </p>
        </div>
      </div>
    </section>
  );
}
